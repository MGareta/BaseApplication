---
type: concept
title: Presentation Base
description: Explains how BaseViewModel separates UI state, events, and effects, how UiResult represents content outcomes, and how BaseFlow scopes ViewModels to navigation graphs. Covers the common activity integration and lifecycle boundaries.
tags: [presentation, viewmodel, ui-state, navigation3, lifecycle]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-ccd30048ab20dbfa613aead8
    resource: repo://core/data/src/main/java/com/core/data/session/manager/ISessionManager.kt
  - id: openwiki-source-6f2692c1c425450e61349839
    resource: repo://core/data/src/main/java/com/core/data/session/model/SessionCommand.kt
  - id: openwiki-source-423851df6fa5276438a79cd2
    resource: repo://core/presentation/src/androidTest/java/com/core/presentation/BaseTest.kt
  - id: openwiki-source-a8f6f071ebaabf16a777b580
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt
  - id: openwiki-source-624bcd35dfd907d3ffe26bf6
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/model/UiResult.kt
  - id: openwiki-source-fa3f21287e473ab9ea0b5af1
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/screen/BaseFlow.kt
  - id: openwiki-source-139d2012788e30b590fedcae
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/utils/Extensions.kt
  - id: openwiki-source-2605241fb6d0ff529d3cf13d
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/viewmodel/BaseViewModel.kt
  - id: openwiki-source-f31ccb31e5518a8f79a3e7ea
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/viewmodel/IBaseContract.kt
  - id: openwiki-source-691c0708e5faef6c7d032df6
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/manager/NavigationGraphManagerImpl.kt
  - id: openwiki-source-c612bea63c86a3798eafddc8
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/decorators/viewModel/SharedViewModelStoreNavEntryDecorator.kt
  - id: openwiki-source-c42a9cf0d5d09701692a32e8
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/Theme.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Presentation Base

The presentation base layer defines a small contract for screen state and one-off UI work, then supplies a Compose helper that resolves those ViewModels from a navigation-graph owner. `BaseActivity` is the application-level integration point for Navigation3, theme content, and session lifecycle behavior; those integrations are described below after following the actual activity implementation.

## ViewModel state, events, and effects

[`BaseViewModel`](../../../../core/presentation/src/main/java/com/core/presentation/base/viewmodel/BaseViewModel.kt) parameterizes a screen by three [`IBaseContract`](../../../../core/presentation/src/main/java/com/core/presentation/base/viewmodel/IBaseContract.kt) marker types: `ViewState`, `ViewEvent`, and `ViewEffect`. A subclass supplies its initial state, event handler, and `loadInitData()` implementation.

The ViewModel owns the state stream. Its initial value is obtained lazily from `setInitialState()`, held as a `MutableStateFlow`, and exposed read-only as a `StateFlow`. Subclasses update it through `setState`, which applies a reducer with `MutableStateFlow.update`.

Events and effects have separate paths:

- `setEvent` launches an emission into a `MutableSharedFlow`; a collector in `viewModelScope` forwards collected events to `handleUiEvents`.
- `setEffect` evaluates its builder and launches a send to a `Channel` with `Channel.CONFLATED` capacity. The channel is exposed as a flow for UI collection; pending effects may be conflated rather than queued without bound.
- The use-case runner scope is the same `viewModelScope`, so work launched through that contract follows the ViewModel lifecycle.

```mermaid
flowchart LR
    UI["UI sends event"] --> EV["MutableSharedFlow"]
    EV --> HANDLER["handleUiEvents"]
    HANDLER --> STATE["setState reducer"]
    STATE --> SF["StateFlow exposed to UI"]
    HANDLER --> FX["setEffect"]
    FX --> CH["Conflated Channel exposed as Flow"]
    CH --> UI
```

This shows the event-handler paths to persistent screen state and transient effects.

## Modeling operation outcomes with `UiResult`

[`UiResult`](../../../../core/presentation/src/main/java/com/core/presentation/base/model/UiResult.kt) is a covariant sealed result with four cases: `Success(data)`, `Error(message)`, `Loading`, and `NoContent`. It gives UI-facing operations a shared vocabulary, but it does not prescribe a loading/error policy or encode additional fields in the non-success cases.

The [`getOrElse` and `getOrNull` helpers`](/core/presentation/src/main/java/com/core/presentation/base/utils/Extensions.kt) treat only `Success` as a value: `getOrElse` returns its `data` and invokes the fallback for every other case, while `getOrNull` consequently returns `null` for all non-success cases. Callers that need to distinguish loading, error, and no-content must match those variants directly.

## Navigation-graph-scoped ViewModel setup

[`BaseFlow`](../../../../core/presentation/src/main/java/com/core/presentation/base/screen/BaseFlow.kt) resolves a `BaseViewModel` against the graph entry rather than the current screen entry. It remembers the graph back-stack entry keyed by the current entry, constructs a Hilt ViewModel factory from that graph’s default factory, and creates a provider backed by the graph entry’s `viewModelStore`. This is the mechanism for sharing a ViewModel across screens in the same graph.

The ViewModel is retrieved under its class simple name. When the graph store does not already contain that key, `BaseFlow` obtains the instance and calls `loadInitData()`; when it does exist, the stored ViewModel is reused without repeating that initialization call. The helper passes the resolved base ViewModel to its composable content callback. This helper uses `androidx.navigation.NavHostController`; it is separate from the Navigation3 `NavDisplay` path installed by `BaseActivity` below. For Navigation3, [`INavigationGraphManager`](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/manager/INavigationGraphManager.kt) owns the back stack and graph-associated stores, and the manager implementation clears stores when their graph is no longer represented in the stack.

```mermaid
sequenceDiagram
    participant UI as Composable content
    participant Flow as BaseFlow
    participant Graph as Navigation graph entry
    participant VM as BaseViewModel
    UI->>Flow: Compose with current entry and graph
    Flow->>Graph: Resolve graph back-stack entry
    Flow->>Graph: Look up ViewModel by class simple name
    alt ViewModel not already in graph store
        Graph-->>Flow: Create ViewModel
        Flow->>VM: loadInitData()
    else ViewModel already exists
        Graph-->>Flow: Reuse stored ViewModel
    end
    Flow-->>UI: Invoke content with ViewModel
```

The graph entry owns the ViewModel instance, so screens using the same graph can share it and initialization is not repeated for an already-stored instance.

## Activity integration: Navigation3, theme, and session

[`BaseActivity`](../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt) is the Hilt-enabled `ComponentActivity` composition root. Before installing content it follows the system night-mode setting and enables edge-to-edge system bars. Inside `Theme`, it builds a Navigation3 `NavDisplay` from `INavigationGraphManager.backStack`, registers destinations through `INavigationGraphFactory`, and enables dialog and bottom-sheet scene strategies alongside saveable entry state.

The shared ViewModel entry decorator resolves a destination to its graph and installs a graph-backed `LocalViewModelStoreOwner`. [`NavigationGraphManagerImpl`](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/manager/NavigationGraphManagerImpl.kt) observes the back stack and clears a graph's `ViewModelStore` when no remaining destination belongs to it; clearing the store invokes the contained ViewModels' `onCleared()`. This is the Navigation3 graph lifecycle and should not be conflated with `BaseFlow`'s `NavHostController` lookup.

[`Theme`](../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/Theme.kt) derives its palette from system dark mode and contrast, then provides `LocalPalette`, `LocalColors`, `LocalDimensions`, and `LocalTypographies` to the composition. It preserves the current density while supplying a font scale of `1f` through `LocalDensity`.

The activity collects [`ISessionManager.commands`](../../../../core/data/src/main/java/com/core/data/session/manager/ISessionManager.kt) in a `LaunchedEffect`, removes consecutive duplicate commands, and dispatches `SessionCommand.Warning` to the abstract `onSessionWarning()` callback. `SessionCommand.TimeOut` calls the open `onSessionTimeout()` hook; its default implementation launches `invalidateSession()` in `lifecycleScope`, so a subclass can replace that timeout response. Each `onUserInteraction()` also launches `restartSessionTimeout()`. These are requests to the session manager; the base activity does not define the manager's timeout policy. See [Sessions](../../data/session/Session.md) for timer, cache, and command-delivery behavior.

```mermaid
flowchart TD
    ACT["BaseActivity content"] --> THEME["Theme and composition locals"]
    THEME --> NAV["Navigation3 NavDisplay"]
    NAV --> DEC["Shared graph-store decorator"]
    DEC --> STORE["Graph ViewModelStore"]
    STORE --> STACK["Back stack changes"]
    STACK --> ACTIVE["Recompute active graphs"]
    ACTIVE --> CLEAR["Clear stores for removed graphs"]
    ACT --> CMD["Collect session commands"]
    CMD --> WARN["Warning callback"]
    CMD --> TIMEOUT["Timeout hook"]
    TIMEOUT --> INVALIDATE["Default invalidation"]
    ACT --> INPUT["User interaction"]
    INPUT --> RESTART["Restart session timeout"]
```

This shows the activity's Navigation3 graph-store lifecycle and its separate session-command and user-interaction paths.

## Test support

[`BaseTest`](../../../../core/presentation/src/androidTest/java/com/core/presentation/BaseTest.kt) provides an Android-test base that injects through a `HiltAndroidRule` and installs an `UnconfinedTestDispatcher` as `Dispatchers.Main` before each test. Its `test` helper runs a block in a `TestScope`; cleanup resets `Dispatchers.Main`. This is test harness setup, not an assertion about production dispatcher behavior.
