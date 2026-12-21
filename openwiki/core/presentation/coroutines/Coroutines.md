---
type: concept
title: Coroutine and Paging Use Cases
description: Explains how presentation use cases launch concurrent work, translate network results into UI state, and expose paged data through Paging 3. Covers ViewModel scope binding, callback and exception boundaries, paging keys, and the inactive Compose paging example.
tags: [coroutines, presentation, use-cases, state-flow, paging]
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
  - id: openwiki-source-77b3a42313c3514d770f5043
    resource: repo://core/presentation/src/main/java/com/core/presentation/coroutines/Utils.kt
  - id: openwiki-source-0cf78a6d6374c91a5eb8c322
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/utils/navigator/bottomSheet/BottomSheetHost.kt
  - id: openwiki-source-84dd3fea3ac3f1c41c8095b7
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/list/model/PagingResponse.kt
  - id: openwiki-source-40149f5fd35e52c77e91275f
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/list/PagingComponent.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Coroutine and Paging Use Cases

[`CoroutinesUseCaseRunner`](../../../../core/presentation/src/main/java/com/core/presentation/coroutines/CoroutinesUseCaseRunner.kt) is a presentation-layer contract for use cases that need a coroutine scope and common adapters for asynchronous work. It exposes `useCaseCoroutineScope` but does not create it. The standard [`BaseViewModel`](../../../../core/presentation/src/main/java/com/core/presentation/base/viewmodel/BaseViewModel.kt) implementation binds that property to AndroidX `viewModelScope`; another implementation can supply a different scope. The runner's launch, state-flow, and cached paging helpers all use this property. This complements the presentation abstractions in [Presentation Base](../base/Base.md) and converts the data-layer [network result model](../../data/network/Network.md) for UI consumption.

## Launching work in the use-case scope

`withUseCaseScope` launches one outer coroutine in `useCaseCoroutineScope`. It invokes `loadingUpdater(true)`, starts each supplied suspend block as a child coroutine, and waits for all launched jobs with `joinAll`. The blocks return `Unit`, so this is a parallel-operation helper rather than a result collector; they communicate through their own side effects or state holders. The `catch (e: Exception)` forwards the exception it receives from the guarded section to the optional `onError` callback. Its `finally` block invokes `loadingUpdater(false)` and then `onComplete`.

```mermaid
flowchart TD
  A["withUseCaseScope called"] --> B["Launch in useCaseCoroutineScope"]
  B --> C["Invoke loadingUpdater true"]
  C --> D["Launch each block as a child"]
  D --> E["Wait for all children with joinAll"]
  E --> F{"Exception caught?"}
  F -->|No| G["Invoke loadingUpdater false"]
  F -->|Yes| H["Invoke onError"]
  H --> G
  G --> I["Invoke onComplete"]
```

The `try` begins after `loadingUpdater(true)`, so an exception from that callback is not sent to `onError` and bypasses the `finally` callbacks. Inside the guarded region, `onError` is optional; if a loading or completion callback itself throws, that callback sequence is not separately protected.

## Converting an API result to UI state

`withUseCaseScopeLazily` runs a suspending block that returns `ApiResult<T>` and exposes its mapped value as `StateFlow<UiResult<T>>`. The mapping is explicit: `Success` carries its data into `UiResult.Success`; `Error` is delegated to the caller's `onError` mapper; `Exception` goes to the separate `onException` mapper; and `NoContent` becomes `UiResult.NoContent`. Both error mappers must return `UiResult.Error`, so the runner leaves the message policy to the caller rather than deriving one from the HTTP status, response body, or throwable. [ApiResult](../../../../core/data/src/main/java/com/core/data/network/model/ApiResult.kt) distinguishes HTTP errors from thrown exceptions, while [UiResult](../../../../core/presentation/src/main/java/com/core/presentation/base/model/UiResult.kt) is the state vocabulary exposed to presentation consumers.

The flow is converted with `stateIn` in `useCaseCoroutineScope`, uses `SharingStarted.WhileSubscribed()`, and starts with the caller-supplied `initialValue` (default `UiResult.Loading()`). The initial loading value is a default state, not a separate loading callback or an explicit loading transition produced by the block. The upstream flow emits one mapped result for each collection. The helper does not catch exceptions thrown by the block or either mapper, so those failures are not converted into `UiResult.Error`; only a returned `ApiResult.Exception` follows the `onException` mapping path.

```mermaid
flowchart TD
  A["Suspending block returns ApiResult"] --> B{"Result variant"}
  B -->|Success| C["UiResult.Success with data"]
  B -->|Error| D["Caller onError mapper"]
  B -->|Exception| E["Caller onException mapper"]
  B -->|NoContent| F["UiResult.NoContent"]
  C --> G["StateFlow in useCaseCoroutineScope"]
  D --> G
  E --> G
  F --> G
  G --> H["WhileSubscribed sharing and initialValue"]
```

The diagram summarizes the result mapping and the shared state-flow output.

## Adapting API responses to Paging 3

`withUseCaseScopePaging` creates a `Pager` and a custom `PagingSource`, returning a `Flow<PagingData<ITEM>>` cached in `useCaseCoroutineScope`. Its `PagingConfig` uses the requested `pageSize`. For a successful response, the source emits `PagingResponse.data`, sets `prevKey` to the key used for the request, and calculates `nextKey` from the response's `pageId`; the default `calculateNextPage` returns that page ID unchanged. The paging block's input is `Any?`, while the generated `PagingSource` uses the generic `KEY`. [`PagingResponse`](../../../../core/presentation/src/main/java/com/core/presentation/ui/components/list/model/PagingResponse.kt) pairs a nullable page ID with the item list.

`NoContent` becomes an empty page with no next key, ending further forward paging. There is no refresh-key restoration: `getRefreshKey` always returns `null`. `keyReuseSupported` is configurable and defaults to `false`.

### Failure paths and the Compose example

For an `ApiResult.Error` or `ApiResult.Exception`, the corresponding optional callback is invoked, then the source returns `LoadResult.Error` with a newly constructed empty `Exception()`. The `LoadResult` therefore does not carry the original HTTP details or throwable. By contrast, an `Exception` thrown by the paging block, a paging callback, or response adaptation is caught by the surrounding `try` and returned as `LoadResult.Error` with that exception. The `PagingSource` catches `Exception`, not every possible `Throwable`.

[`PagingComponent.kt`](../../../../core/presentation/src/main/java/com/core/presentation/ui/components/list/PagingComponent.kt) currently contains only commented-out code. The commented example shows a `LazyColumn` collecting paging items and rendering prepend, refresh, and append loading/error states, with item content and a hash-based key, but it is not an active composable in the checked source. The working adapter here is the runner's paging flow factory, not a live Compose component.

## Adjacent flow utility

The separate [`Utils.kt`](../../../../core/presentation/src/main/java/com/core/presentation/coroutines/Utils.kt) extension `zipWithPreviousCount` emits each navigation back-stack list paired with the previous list's size. It is used by `BottomSheetHost` to account for the prior stack size while determining how many sheets to render; it does not participate in the use-case, result-mapping, or Paging 3 adapters above.

For broader context, see the [presentation overview](../Presentation.md) and [Presentation Base](../base/Base.md).
