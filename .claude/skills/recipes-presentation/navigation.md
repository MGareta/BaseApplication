# Navigation: destinations, entries, graph and module

## Use when
A `[view]` task that adds a screen, dialog or bottom sheet, or changes how features navigate. `design.md` → *Navigation* is binding. The coordinator uses the destination naming below when writing that section; the testing agent uses it for the registration test.

## Steps
1. **Destination.** Create `common/navigation/src/main/java/com/common/navigation/destination/<feature>/<Screen>ScreenNavDestination.kt` in package `com.common.navigation.destination.<feature>`: a **public** `@Serializable data object` or `data class <Screen>ScreenNavDestination(val id: String)` extending `INavigationDestination()` (from `com.core.presentation.navigation3.model.destination`).
   - One top-level class per file, named like the file, and one entry per destination class.
   - Arguments are primitives or IDs only: the module cannot see feature types, so never reference feature models, contracts or UI models.
   - Imports are limited to `com.core.presentation.navigation3.model.destination.` and `kotlinx.serialization.`.
   - `<feature>:presentation` already depends on `:common:navigation` because `FeaturePresentationPlugin` adds it; never declare it in a build file. If it cannot resolve the shared module, report it to the coordinator.
2. **Entry.** One `navigation/<Screen>Entry.kt` per destination. It extends `INavigationEntry<<Screen>ScreenNavDestination, ViewModel>()`, or `INavigationEntryDialog` (`dialogProperties`) / `INavigationEntryBottomSheet` (`modalBottomSheetProperties`). The entry imports its destination from `com.common.navigation.destination.<feature>`.
3. **`Render` of every entry.**
   - `val state by viewModel.viewState.collectAsStateWithLifecycle()`
   - `LaunchedEffect(Unit) { viewModel.loadInitData() }`
   - collect `viewModel.effect` in **one** `LaunchedEffect` and map effects to `navigator.get().goToDestination(...)` or `goBack()`
   - pass `viewModel::handleUiEvents` to a stateless screen composable (see `screen-ui.md`).
4. **Graph.** `navigation/<Feature>NavGraph.kt`. Use `INavigationGraphLauncher` or `INavigationGraphBottomNavBar` only if *Navigation* says so (bottom-nav tab taps are inert today).
5. **Navigation module.** `di/<Feature>NavigationModule.kt` with two `@Provides @IntoMap @ClassKey(<Feature>NavGraph::class)` functions: the graph as `INavigationGraph`, and `Set<INavigationEntry<INavigationDestination, ViewModel>>` with all entries. Keep those return types as the public core types; never widen a feature type to public to make something compile.
6. **Another feature's screen.** Import that feature's `<Screen>ScreenNavDestination` from `com.common.navigation.destination.<other>` and call `navigator.get().goToDestination(...)`. Never import anything else from another feature. If the destination you need does not exist yet, report it to the coordinator; do not create it in another feature's folder.
7. Never import `com.core.presentation.navigation.*` (legacy) or `androidx.navigation.*`.
8. **Other entry kinds and graph roles** (start graph, dialog, bottom sheet, bottom-nav tab): use them only when `design.md` → *Navigation* says so. How they are written is in `openwiki/core-presentation/navigation3.md` (*Usage examples*). Bottom-nav tab navigation is not wired yet (tab taps are a no-op), so a design that needs it declares that platform dependency BLOCKED in the proposal instead of implementing it.

## Snippet
The full chain for one screen: destination, entry, graph, Hilt module.
```kotlin
// :common:navigation, destination/orders/OrderListScreenNavDestination.kt
@Serializable
data object OrderListScreenNavDestination : INavigationDestination()

// :common:navigation, destination/orders/OrderDetailScreenNavDestination.kt
@Serializable
data class OrderDetailScreenNavDestination(val id: String) : INavigationDestination()

// :orders:presentation, navigation/OrderListEntry.kt
internal class OrderListEntry @Inject constructor(
    override val navigator: dagger.Lazy<INavigationGraphManager>,
) : INavigationEntry<OrderListScreenNavDestination, OrdersViewModel>() {

    @Composable
    override fun Render(params: OrderListScreenNavDestination, viewModel: OrdersViewModel) {
        val state by viewModel.viewState.collectAsStateWithLifecycle()

        LaunchedEffect(Unit) { viewModel.loadInitData() }          // Navigation3 does not call it for you
        LaunchedEffect(Unit) {
            viewModel.effect.collect { effect ->
                when (effect) {
                    is OrdersContract.Effect.OpenOrder -> navigator.get().goToDestination(OrderDetailScreenNavDestination(effect.id))
                }
            }
        }

        OrderListScreen(state = state.orderList, onEvent = viewModel::handleUiEvents)
    }
}

// navigation/OrdersNavGraph.kt
internal class OrdersNavGraph @Inject constructor() : INavigationGraph()

// di/OrdersNavigationModule.kt: both functions use the same @ClassKey
@Module
@InstallIn(ActivityRetainedComponent::class)
internal class OrdersNavigationModule {
    @Provides @IntoMap @ClassKey(OrdersNavGraph::class)
    fun graph(graph: OrdersNavGraph): INavigationGraph = graph

    @Provides @IntoMap @ClassKey(OrdersNavGraph::class)
    fun entries(list: OrderListEntry, detail: OrderDetailEntry): Set<INavigationEntry<INavigationDestination, ViewModel>> = setOf(list, detail)
}
```
Every entry of a feature uses the one `OrdersViewModel`, so the instance is shared inside the graph. `goBack()` is on the same manager.

## Variants
Use them only when `design.md` → *Navigation* asks for them.

**Start (launcher) graph.** Exactly one graph app-wide: extend `INavigationGraphLauncher` instead of `INavigationGraph`, and put an entry whose destination is a Kotlin `object` **first** in the set. If another graph already has that role, that is a spec question for the coordinator, not something to remove yourself.

**Dialog and bottom-sheet entries** (the destination and the ViewModel share the graph):
```kotlin
internal class ConfirmCancelEntry @Inject constructor(
    override val navigator: dagger.Lazy<INavigationGraphManager>,
) : INavigationEntryDialog<ConfirmCancelScreenNavDestination, OrdersViewModel>() {
    override val dialogProperties = DialogProperties(dismissOnClickOutside = true)

    @Composable
    override fun Render(params: ConfirmCancelScreenNavDestination, viewModel: OrdersViewModel) {
        AlertComponent(/* … */ alertFamilyType = AlertFamilyType.Message(trailingComponent = null) /* … */)
    }
}

internal class SortSheetEntry @Inject constructor(
    override val navigator: dagger.Lazy<INavigationGraphManager>,
) : INavigationEntryBottomSheet<SortSheetScreenNavDestination, OrdersViewModel>() {
    @OptIn(ExperimentalMaterial3Api::class)
    override val modalBottomSheetProperties = ModalBottomSheetProperties()

    @Composable
    override fun Render(params: SortSheetScreenNavDestination, viewModel: OrdersViewModel) {
        SortOptions(onPick = { /* … */ navigator.get().goBack() })
    }
}
```
A transient status sheet owned by one screen uses `BottomSheetComponent` inside the screen instead (`components-layout.md`).

**Bottom-nav tab.** The graph also implements `INavigationGraphBottomNavBar`:
```kotlin
internal class OrdersNavGraph @Inject constructor() : INavigationGraph(), INavigationGraphBottomNavBar {
    override val order = 2
    override val icon = R.drawable.ic_orders
    override val label = "Orders"
    override val notificationCount: StateFlow<Int> = MutableStateFlow(0)   // never flowOf(0) as a StateFlow
    override val isFab = false
}
```
The bar shows while a destination of a bottom-nav graph is on top, and the screens of such a graph apply the scroll modifiers (`screen-ui.md`). Tab taps do nothing today because `BaseActivity` is a core file: if the design needs working tabs, write a `core-change` request, do not wire it yourself.

## Rules
CN-1, V-N1…V-N4, VIS-1, S-1, L-1.

## Reference
`openwiki/core-presentation/navigation3.md`.
