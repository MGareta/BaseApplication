# Screens and UI

## Use when
A `[view]` task that writes stateless screen composables or uses any theme token or design-system component. `design.md` → *Presentation contract* is binding; the ViewModel agent implements it in parallel. Views, entries and screens never touch the data layer or analytics: they only read `UiState` and send events to the ViewModel.

## Steps
1. Put one `view/<Screen>Screen.kt` in the **root** of `view/` for each entry, with the same `<Screen>` name. Extra or complex composables go only in `view/components/`.
2. A stateless screen takes its own `<Screen>UiModel` as `state` and `onEvent`. The entry passes `state.<screen>` from the collected `UiState`. Screens are `internal fun <Screen>Screen(…)`; previews stay `private`.
3. Style only from the design system:
   - colours from `LocalPalette.current`, spacing and sizes from `LocalDimensions.current`, text styles from `LocalTypographies.current`. No `Color(0x…)`, no `MaterialTheme.*`.
   - use design-system components where they exist (TopNavBarComponent, BlockButtonComponent, AlertComponent, BottomSheetComponent, the form fields, …) and pass every parameter explicitly.
4. Handle insets (edge-to-edge). In bottom-nav graphs use `nestedScroll(LocalBottomNavBarScrollConnection.current)` and `Modifier.bottomNavBarPadding()`.
5. Before writing any screen, read the known-core-bug rules V-K1…V-K5 in the rubric and apply their workarounds.
6. If the screen has form fields, follow `forms.md` (the `FormState` lives in the screen).
7. Every stateless screen composable has a `@Preview` wrapped in `Theme { }`.
8. Components such as the collapsing toolbar are used only when the design says so; how they are called is in `openwiki/core-presentation/components-navigation.md` (*Usage examples*).

## Snippet
A stateless screen with the four load states, in a graph that shows the bottom nav bar (`nestedScroll` and `bottomNavBarPadding`) and in one that does not.
```kotlin
@Composable
internal fun OrderListScreen(state: OrderListUiModel, onEvent: (OrdersContract.Event) -> Unit) {
    Column(
        Modifier
            .fillMaxSize()
            .background(LocalPalette.current.backgroundPalette.base)
            .nestedScroll(LocalBottomNavBarScrollConnection.current)   // only in a graph that shows the bottom nav
            .verticalScroll(rememberScrollState())
            .windowInsetsPadding(WindowInsets.statusBars)
            .bottomNavBarPadding(),                                    // only in a graph that shows the bottom nav
    ) {
        when {
            state.isLoading -> CircularProgressIndicator()
            state.error != null -> AlertComponent(Modifier, AlertStyleType.Error, AlertFamilyType.Message(null), "Couldn't load", state.error, null)
            else -> state.orders.forEach { order -> OrderRow(order, onClick = { onEvent(OrdersContract.Event.OrderClicked(order.id)) }) }
        }
    }
}

@Preview
@Composable
private fun OrderListScreenPreview() = Theme { OrderListScreen(state = OrderListUiModel(), onEvent = {}) }
```
`LocalBottomNavBarScrollConnection` is provided by `BaseActivity`; `bottomNavBarPadding()` crashes outside it, so a preview that uses it needs the provider. In a graph without the bottom nav, leave both modifiers out.

## Variants
**A `UiResult` resource** (the entry passes the collected value in):
```kotlin
when (summary) {
    is UiResult.Loading -> CircularProgressIndicator()
    is UiResult.Success -> OrderSummaryCard(summary.data)
    is UiResult.Error -> AlertComponent(Modifier, AlertStyleType.Error, AlertFamilyType.Message(null), "Couldn't load", summary.message, null)
    is UiResult.NoContent -> Unit
}
```
**A paged list** (`PagingComponent` is not usable; use `paging-compose` directly):
```kotlin
val items = orders.collectAsLazyPagingItems()      // the entry passes the Flow<PagingData<OrderUi>>
LazyColumn(Modifier.nestedScroll(LocalBottomNavBarScrollConnection.current)) {
    items(count = items.itemCount, key = items.itemKey { it.id }) { index -> items[index]?.let { OrderRow(it) } }
    if (items.loadState.append is LoadState.Loading) item { CircularProgressIndicator() }
}
```
**A collapsing toolbar** (only when the design says so; the exact component parameters are in `components-navigation.md`):
```kotlin
val behavior = exitUntilCollapsedScrollBehavior()   // or enterAlwaysScrollBehavior() / pinnedScrollBehavior()
Column(Modifier.fillMaxSize()) {
    ToolbarComponent(
        modifier = Modifier,
        scrollBehavior = behavior,
        toolbarFamilyType = ToolbarFamilyType.Animate(
            expandedContent = { OrdersHeader(state) },
            collapsedContent = { TopNavBarComponent(title = state.title, onNavigateBack = { onEvent(OrdersContract.Event.Back) }) },
        ),
    )
    LazyColumn(Modifier.weight(1f).nestedScroll(behavior.nestedScrollConnection)) { /* … */ }
}
```
A screen never holds the navigator; going back is an event that the entry turns into `goBack()`.

## Rules
V-1, V-2, V-K1…V-K5, V-I1, S-1, L-1, VIS-1.

## Reference
`openwiki/core-presentation/theme.md`, `theme-tokens.md`, `components-navigation.md`, `components-layout.md`, `form-fields.md`, `ui-utils.md`.
