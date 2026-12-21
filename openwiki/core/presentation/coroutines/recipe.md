---
type: implementation recipe
title: Coroutine and Paging Recipes
description: Practical recipes for running use cases concurrently, mapping ApiResult values into UI state, and adapting paged responses into a Flow of PagingData. Clarifies callback behavior, paging keys, and the boundaries between these helpers.
tags: [coroutines, use-cases, ui-state, paging]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-8bcf26d22c745d267476cff3
    resource: repo://core/data/src/main/java/com/core/data/network/model/ApiResult.kt
  - id: openwiki-source-624bcd35dfd907d3ffe26bf6
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/model/UiResult.kt
  - id: openwiki-source-2605241fb6d0ff529d3cf13d
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/viewmodel/BaseViewModel.kt
  - id: openwiki-source-9ade9fd0b236966d699bbe38
    resource: repo://core/presentation/src/main/java/com/core/presentation/coroutines/CoroutinesUseCaseRunner.kt
  - id: openwiki-source-84dd3fea3ac3f1c41c8095b7
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/list/model/PagingResponse.kt
  - id: openwiki-source-40149f5fd35e52c77e91275f
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/list/PagingComponent.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Coroutine and Paging Recipes

The presentation coroutine helpers cover three related jobs: launching independent suspend work from a ViewModel, exposing one use-case result as UI state, and adapting page responses into Paging 3 data. The recipes below use the active runner APIs; they return state or flows and do not depend on a list composable.

## Run independent use-case blocks together

`BaseViewModel` implements `CoroutinesUseCaseRunner` and supplies `viewModelScope` as `useCaseCoroutineScope`. Its `withUseCaseScope` helper starts a coroutine, calls the optional loading callback with `true`, launches every supplied suspend block as a child, and waits for all of them with `joinAll()`. After the guarded work, it calls the loading callback with `false` and then the completion callback from `finally`. Exceptions from the guarded work are passed to `onError`.

```kotlin
override fun loadInitData() {
    withUseCaseScope(
        { isLoading -> setState { copy(isLoading = isLoading) } },
        { error -> setState { copy(errorMessage = error.message) } },
        null,
        { loadProfileUseCase() },
        { loadPreferencesUseCase() },
    )
}
```

This is an illustrative ViewModel call: adapt the state fields and use-case names to the feature. The function parameters are ordered as `loadingUpdater`, `onError`, `onComplete`, then the vararg suspend blocks. Because each block is launched before `joinAll()`, use this helper for work that can proceed independently; the blocks return `Unit` and the helper does not combine use-case results. The `try` starts after `loadingUpdater(true)`, so an exception from that callback is not passed to `onError` and does not run the `finally` callbacks. For state that must be calculated from one result, use an explicit result-returning flow instead.

`BaseViewModel` exposes state as a read-only `StateFlow` and provides `setState` to update it through a reducer. The base class already scopes the runner to `viewModelScope`, so a subclass does not need to supply a separate scope. See [BaseViewModel](../../../../core/presentation/src/main/java/com/core/presentation/base/viewmodel/BaseViewModel.kt#L17-L64) and [CoroutinesUseCaseRunner](../../../../core/presentation/src/main/java/com/core/presentation/coroutines/CoroutinesUseCaseRunner.kt#L16-L43).

## Map an `ApiResult` into UI state

`withUseCaseScopeLazily` runs one suspend block that returns `ApiResult<T>`, maps the response to `UiResult<T>`, and exposes the result as a `StateFlow`. `Success` carries the response data; `Error` and `Exception` use caller-provided mappings that must each return `UiResult.Error`; `NoContent` becomes `UiResult.NoContent`. The initial value defaults to `UiResult.Loading()` (or can be supplied as `initialValue`), and the state is shared with `SharingStarted.WhileSubscribed()`. The upstream flow emits one mapped result when collected; the default loading value is not a separate loading callback or transition.

```kotlin
val profile: StateFlow<UiResult<Profile>> = withUseCaseScopeLazily(
    onError = { result ->
        UiResult.Error(result.response ?: "The request failed")
    },
    onException = { result ->
        UiResult.Error(result.exception.message ?: "An unexpected error occurred")
    },
    block = { loadProfileUseCase() },
)
```

`ApiResult.Error` provides an HTTP code and optional response text; `ApiResult.Exception` carries a `Throwable`. Translate those into the UI-facing message or error representation the feature needs. The helper does not catch exceptions thrown directly by the suspend block or either mapping callback, so handle such failures in the use case or around the flow if that is part of the feature’s contract. The `ApiResult` and `UiResult` variants are defined in [ApiResult.kt](../../../../core/data/src/main/java/com/core/data/network/model/ApiResult.kt#L1-L19) and [UiResult.kt](../../../../core/presentation/src/main/java/com/core/presentation/base/model/UiResult.kt#L1-L11).

```mermaid
flowchart TD
    A["Use-case response"] --> B{"Consumer"}
    B --> C["withUseCaseScopeLazily"]
    C --> D{"ApiResult variant"}
    D --> E["UiResult.Success with data"]
    D --> F["Caller maps Error"]
    D --> G["Caller maps Exception"]
    D --> H["UiResult.NoContent"]
    B --> I["withUseCaseScopePaging"]
    I --> J{"ApiResult variant"}
    J --> K["Page data and calculated next key"]
    J --> L["Empty page and no next key"]
    J --> M["LoadResult.Error and optional callback"]
```

The diagram contrasts the single-result state path with the page-loading path. The page path's error callback is optional, whereas the lazy UI-state path requires mappings for its error and exception results.

## Adapt paging responses into a `Flow<PagingData<T>>`

Use `withUseCaseScopePaging` when a suspend use case returns `ApiResult<PagingResponse<KEY, ITEM>>`. It builds a Paging 3 `Pager` and `PagingSource`, then returns the pager's flow cached in the runner's scope. Each load passes `params.key` to the supplied block. A success produces a page from `PagingResponse.data`; its previous key is the requested key, and its next key is calculated from `PagingResponse.pageId`. `NoContent` yields an empty page with no next key. `Error` and `Exception` invoke their optional callbacks and become `LoadResult.Error`.

```kotlin
val items: Flow<PagingData<Item>> = withUseCaseScopePaging(
    pageSize = 30,
    calculateNextPage = { pageId -> pageId?.plus(1) },
    onError = { result -> reportPagingError(result.httpCode, result.response) },
    onException = { result -> reportPagingException(result.exception) },
    block = { page -> loadItems(page as? Int) },
)
```

This example assumes an integer page-number API: `loadItems` accepts a nullable `Int` for the initial request, and the returned `pageId` is the integer from which the next page number should be derived. The helper's page-block argument is `Any?`, so adapt the cast and calculation for a typed cursor or another API contract. `calculateNextPage` defaults to the identity function, so it does not advance a non-null key by itself; supply a calculation that matches the server’s paging semantics. The `pageSize` configures Paging 3's `PagingConfig`.

`PagingResponse` consists of a nullable `pageId` and a list of items. The runner currently returns `null` from `getRefreshKey`, uses `keyReuseSupported = false` by default, and caches the paging flow in `useCaseCoroutineScope`. On `ApiResult.Error` or `ApiResult.Exception`, the optional callback receives the original result, but the `LoadResult.Error` built by the runner wraps a new generic `Exception`; on an exception thrown during loading or by a callback, the caught exception is retained in `LoadResult.Error`. See [PagingResponse.kt](../../../../core/presentation/src/main/java/com/core/presentation/ui/components/list/model/PagingResponse.kt#L1-L3) and [CoroutinesUseCaseRunner](../../../../core/presentation/src/main/java/com/core/presentation/coroutines/CoroutinesUseCaseRunner.kt#L45-L121).

This recipe stops at the returned flow. It does not document `PagingComponent` as a supported composable; [PagingComponent.kt](../../../../core/presentation/src/main/java/com/core/presentation/ui/components/list/PagingComponent.kt#L1-L76) currently contains only commented-out code. For broader coroutine conventions see [Coroutines](Coroutines.md).
