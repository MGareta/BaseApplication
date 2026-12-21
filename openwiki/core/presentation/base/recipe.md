---
type: implementation recipe
title: Presentation Base Recipes
description: Practical patterns for defining a BaseViewModel contract, collecting state and effects, loading initialization data through Navigation 2 BaseFlow, and extending the Navigation 3 BaseActivity safely.
tags: [presentation, viewmodel, coroutines, navigation, compose]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-8bcf26d22c745d267476cff3
    resource: repo://core/data/src/main/java/com/core/data/network/model/ApiResult.kt
  - id: openwiki-source-a8f6f071ebaabf16a777b580
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt
  - id: openwiki-source-624bcd35dfd907d3ffe26bf6
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/model/UiResult.kt
  - id: openwiki-source-fa3f21287e473ab9ea0b5af1
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/screen/BaseFlow.kt
  - id: openwiki-source-2605241fb6d0ff529d3cf13d
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/viewmodel/BaseViewModel.kt
  - id: openwiki-source-f31ccb31e5518a8f79a3e7ea
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/viewmodel/IBaseContract.kt
  - id: openwiki-source-9ade9fd0b236966d699bbe38
    resource: repo://core/presentation/src/main/java/com/core/presentation/coroutines/CoroutinesUseCaseRunner.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Presentation Base Recipes

This page shows how to use the presentation base as a set of related but distinct responsibilities: a ViewModel contract and streams, Navigation 2 graph-scoped initialization, and the Navigation 3 activity shell. The base APIs are documented in [Presentation Base](Base.md).

## Define a contract and implement a ViewModel

Keep persistent screen data in `ViewState`, user intents in `ViewEvent`, and transient UI actions in `ViewEffect`. The marker interfaces do not prescribe fields or serialization; the feature defines concrete types and supplies them as the three `BaseViewModel` type parameters.

```kotlin
data class ExampleState(
    val result: UiResult<String> = UiResult.Loading(),
) : IBaseContract.ViewState

sealed interface ExampleEvent : IBaseContract.ViewEvent {
    data object Retry : ExampleEvent
}

sealed interface ExampleEffect : IBaseContract.ViewEffect {
    data object ShowSavedMessage : ExampleEffect
}

class ExampleViewModel : BaseViewModel<ExampleState, ExampleEvent, ExampleEffect>() {
    override fun setInitialState() = ExampleState()

    override fun handleUiEvents(event: ExampleEvent) {
        when (event) {
            ExampleEvent.Retry -> loadInitData()
        }
    }

    override fun loadInitData() {
        setState { copy(result = UiResult.Loading()) }
        withUseCaseScope(
            onError = { failure ->
                setState {
                    copy(result = UiResult.Error(failure.message ?: "Unexpected failure"))
                }
            },
        ) {
            // Replace with the feature's suspend use case returning ApiResult<String>.
            when (val response = loadExampleUseCase()) {
                is ApiResult.Success -> setState {
                    copy(result = UiResult.Success(response.data))
                }
                is ApiResult.Error -> setState {
                    copy(result = UiResult.Error(response.response ?: "Request failed"))
                }
                is ApiResult.Exception -> setState {
                    copy(result = UiResult.Error(response.exception.message ?: "Request failed"))
                }
                is ApiResult.NoContent -> setState {
                    copy(result = UiResult.NoContent())
                }
            }
        }
    }

    fun onRetry() = setEvent(ExampleEvent.Retry)

    fun onSaved() {
        setState { copy(result = UiResult.Success("Ready")) }
        setEffect { ExampleEffect.ShowSavedMessage }
    }
}
```

`setState` takes a reducer over the current state; use it for state transitions rather than exposing a mutable flow to UI code. The base subscribes to events in `viewModelScope` and routes them to `handleUiEvents`. Use `setEvent` to submit an event and `setEffect` to send a transient effect. `viewState` is exposed as a `StateFlow`; `effect` is exposed as a flow backed by a conflated channel. If another effect arrives before a pending value is received, the channel can replace the pending value. Avoid using effects for information that must remain visible after collection; represent that information in state instead.

`BaseViewModel` implements `CoroutinesUseCaseRunner` with its use-case scope fixed to `viewModelScope`. `withUseCaseScope` is suitable for work such as the example initialization above; its optional error callback handles thrown exceptions, while the feature still maps returned `ApiResult` variants. For a subscription-driven result, `withUseCaseScopeLazily` instead returns `StateFlow<UiResult<T>>` and converts success/no-content itself while requiring feature-provided error and exception mappings. Choose based on whether a repeatable work invocation or a shared state flow fits the feature; do not treat the lazy helper as a retry trigger by itself.

`UiResult<T>` is a useful state field when the screen needs to distinguish `Loading`, `Success(data)`, `Error(message)`, and `NoContent`. It is a model only; the base does not automatically translate these variants into loading behavior or UI.

## Collect state and effects in Compose

Collect the durable state as Compose state, and collect effects in a composition-scoped coroutine. Keep the effect handler focused on the UI action; state remains the source of truth for what the screen displays.

```kotlin
@Composable
fun ExampleRoute(viewModel: ExampleViewModel) {
    val state by viewModel.viewState.collectAsState()

    LaunchedEffect(viewModel) {
        viewModel.effect.collect { effect ->
            when (effect) {
                ExampleEffect.ShowSavedMessage -> showSavedMessage()
            }
        }
    }

    ExampleScreen(
        state = state,
        onRetry = viewModel::onRetry,
    )
}
```

`setEvent` is protected in `BaseViewModel`, so a route or UI should not call it directly. Expose a public intent method on the feature ViewModel (for example `onRetry()`) that calls `setEvent`, then pass that method to the UI. The event stream is a default `MutableSharedFlow` with no replay; the effect channel retains at most one pending effect rather than an effect history. Do not rely on either stream as a durable queue or replay log.

## Load graph-scoped initialization through Navigation 2 `BaseFlow`

Use `BaseFlow` in a Navigation 2 destination when the ViewModel is scoped to the navigation graph. It resolves the graph back-stack entry, constructs a Hilt-aware provider using the graph's store and factory, and supplies the ViewModel to the content lambda. `loadInitData()` is invoked only when that ViewModel is newly inserted into the graph store; revisiting the destination with the same graph-scoped ViewModel reuses it without calling the initialization hook again.

```kotlin
BaseFlow(
    navHostController = navController,
    viewModelClass = ExampleViewModel::class.java,
    navigationGraph = graph,
    currentNavBackStackEntry = backStackEntry,
) { baseViewModel ->
    val viewModel = baseViewModel as ExampleViewModel
    ExampleRoute(viewModel = viewModel)
}
```

Implement `loadInitData()` so it can safely be called at ViewModel creation and when the feature explicitly retries. Keep this Navigation 2 ownership pattern separate from the Navigation 3 `BaseActivity`: `BaseActivity` does not use `BaseFlow` to create graph-scoped ViewModels.

## Extend the Navigation 3 `BaseActivity` safely

Subclass `BaseActivity` to provide the required `onSessionWarning()` behavior. Inside a `LaunchedEffect`, the activity collects session-manager commands through `distinctUntilChanged()` and `collectLatest`: `Warning` calls that override, while `TimeOut` calls the overridable `onSessionTimeout()`, whose default implementation invalidates the session in a lifecycle coroutine. It also restarts the session timeout from `onUserInteraction()`. Override timeout behavior only when the application intentionally needs different semantics.

The activity owns the Navigation 3 host setup: it applies edge-to-edge system bars, installs the theme and navigation display, registers graphs through the injected factory, uses the injected graph manager's back stack, and configures dialog/bottom-sheet scene strategies and entry decorators. Keep feature destinations and graph registration in the navigation factory rather than recreating this host in each activity.

The bottom navigation bar is displayed when the current destination maps to an `INavigationGraphBottomNavBar`. Its `onTabSelected` callback is currently empty: do not treat selecting a tab as a navigation action supplied by `BaseActivity`; navigation must be wired elsewhere if required.

```kotlin
@AndroidEntryPoint
class MainActivity : BaseActivity() {
    override fun onSessionWarning() {
        // Present the application's warning UI.
    }
}
```

## Runtime flow

```mermaid
sequenceDiagram
    participant Flow as Navigation 2 BaseFlow
    participant Store as Graph ViewModel store
    participant VM as Feature ViewModel
    participant UI as Compose UI
    Flow->>Store: Resolve graph-scoped ViewModel
    alt ViewModel is new
        Flow->>VM: loadInitData()
    else ViewModel already exists
        Flow->>VM: Reuse instance
    end
    Flow->>UI: Provide ViewModel
    UI->>VM: Submit event through public intent method
    VM->>VM: handleUiEvents and update state or emit effect
    VM-->>UI: Expose state and effect streams
```
This flow depicts Navigation 2 `BaseFlow` initialization and the ViewModel/UI relationship; Navigation 3 `BaseActivity` is a separate host responsibility.

## Source references

- [IBaseContract.kt](../../../../core/presentation/src/main/java/com/core/presentation/base/viewmodel/IBaseContract.kt)
- [BaseViewModel.kt](../../../../core/presentation/src/main/java/com/core/presentation/base/viewmodel/BaseViewModel.kt)
- [BaseFlow.kt](../../../../core/presentation/src/main/java/com/core/presentation/base/screen/BaseFlow.kt)
- [UiResult.kt](../../../../core/presentation/src/main/java/com/core/presentation/base/model/UiResult.kt)
- [CoroutinesUseCaseRunner.kt](../../../../core/presentation/src/main/java/com/core/presentation/coroutines/CoroutinesUseCaseRunner.kt)
- [ApiResult.kt](../../../../core/data/src/main/java/com/core/data/network/model/ApiResult.kt)
- [BaseActivity.kt](../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt)
