---
type: implementation recipe
title: List Recipes
description: Shows how to render indexed in-memory items with the active non-lazy grid and how the coroutine runner turns paged API responses into a PagingData flow. Clarifies that the grid and paging flow are separate contracts and does not rely on the commented paging renderer.
tags: [presentation, Compose, grid, paging]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-9ade9fd0b236966d699bbe38
    resource: repo://core/presentation/src/main/java/com/core/presentation/coroutines/CoroutinesUseCaseRunner.kt
  - id: openwiki-source-9daa537c6c6fb90afe86592b
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/multiselect/checkbox/MultiCheckboxComponent.kt
  - id: openwiki-source-2bf94f7fa07fbea5bf50b7b8
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/multiselect/chip/MultiChipComponent.kt
  - id: openwiki-source-84dd3fea3ac3f1c41c8095b7
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/list/model/PagingResponse.kt
  - id: openwiki-source-9d3e5ca0878ac37096dc3a1a
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/list/NonLazyGridComponent.kt
  - id: openwiki-source-40149f5fd35e52c77e91275f
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/list/PagingComponent.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# List Recipes

There are two active building blocks here, but they do different jobs. [`NonLazyGridComponent`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/list/NonLazyGridComponent.kt) renders a known item count through indexed composable content. [`CoroutinesUseCaseRunner.withUseCaseScopePaging`](../../../../../../core/presentation/src/main/java/com/core/presentation/coroutines/CoroutinesUseCaseRunner.kt#L66-L121) adapts page responses into `Flow<PagingData<ITEM>>`. The grid does not take that flow as input, so use these as separate recipes rather than assuming a built-in paging-to-grid adapter.

## Render an in-memory collection

Pass the current collection size as `itemCount`; the callback receives each valid zero-based index and can read the corresponding item:

```kotlin
@Composable
fun ChoiceGrid(choices: List<String>) {
    NonLazyGridComponent(
        modifier = Modifier,
        columns = 2,
        itemCount = choices.size,
        verticalSpacing = 8.dp,
        horizontalSpacing = 8.dp,
    ) { index ->
        Text(choices[index])
    }
}
```

The component builds a `Column` of `Row`s. Each row has `columns` equally weighted cells; the callback runs only for indices less than `itemCount`, so unused cells in a partial final row remain empty. Supply a positive column count: the row calculation divides by and takes a remainder using `columns`, and the component does not validate it. It also adds selectable-group and collection semantics to the grid and position semantics to valid items. See the [component contract](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/list/NonLazyGridComponent.kt#L19-L85).

This pattern is used by the multi-select checkbox and chip components: each sets `itemCount` from its selectable collection, looks up the current choice by the callback index, and supplies spacing from presentation dimensions ([checkbox usage](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/multiselect/checkbox/MultiCheckboxComponent.kt#L83-L95), [chip usage](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/multiselect/chip/MultiChipComponent.kt#L83-L95)).

## Produce paging data from a paged use case

When the use case returns `ApiResult<PagingResponse<Int, Product>>`, the runner can adapt it into a Paging 3 flow. This example assumes the API accepts a nullable integer page and returns a page identifier from which the next integer page can be calculated:

```kotlin
val products: Flow<PagingData<Product>> = withUseCaseScopePaging(
    pageSize = 30,
    calculateNextPage = { pageId -> pageId?.plus(1) },
    block = { page -> loadProducts(page as? Int) },
)
```

The example belongs in a receiver that provides `withUseCaseScopePaging`, such as a runner-backed ViewModel. Its block receives the requested page as `Any?`, so adapt that value to the page type expected by the use case. `calculateNextPage` defaults to the identity function; supply a calculation that matches the API's cursor or page-number rules when the response's `pageId` is not already the next key. `pageSize` configures the Pager's `PagingConfig`, and `keyReuseSupported` defaults to `false`.

[`PagingResponse`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/list/model/PagingResponse.kt#L1-L3) carries a nullable `pageId` and a list of items. For a successful load, the runner emits that data, uses the requested page as `prevKey`, and calculates `nextKey` from the response `pageId`. `ApiResult.NoContent` becomes an empty page with no next key. `ApiResult.Error` and `ApiResult.Exception` invoke their optional callbacks and yield a paging error; the error result contains a new generic `Exception()`. An `Exception` thrown during a load, including by the supplied block or an error callback, is caught and retained as the paging error. The Pager flow is cached in `useCaseCoroutineScope`; the source's `getRefreshKey` returns `null`. See [`withUseCaseScopePaging`](../../../../../../core/presentation/src/main/java/com/core/presentation/coroutines/CoroutinesUseCaseRunner.kt#L66-L121).

```mermaid
flowchart LR
    A["In-memory items"] --> B["Count and indexed content"] --> C["NonLazyGridComponent"]
    D["Paged use case"] --> E["withUseCaseScopePaging"] --> F["Pager and PagingSource"] --> G["Flow of PagingData"]
```

The branches show the active grid input and paging output as distinct paths; the runner does not feed the grid directly.

## Keep the UI and paging boundary explicit

`NonLazyGridComponent` accepts `itemCount` and a synchronous composable callback receiving an `Int`; it does not collect `Flow<PagingData<ITEM>>`. This page therefore stops at the paging flow and does not present an integration that the active APIs do not establish. [`PagingComponent.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/list/PagingComponent.kt#L1-L76) contains only commented-out code, so do not call it as a working renderer. For further paging key and callback details, see [Coroutine and Paging Recipes](../../../coroutines/recipe.md); for the broader list component overview, see [List Components](List.md).
