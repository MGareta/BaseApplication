# ViewModel, contract and UI models

## Use when
A `[viewmodel]` task: the feature's presentation contract, its single `@HiltViewModel`, the per-screen UI models and mappers. `design.md` → *Presentation contract* is binding; the view agent builds against the same contract in parallel, so do not deviate. Inject only the types listed in `.orchestrator/handoff/data-api-surface.json`.

## Steps
1. Write `viewModel/<Feature>Contract.kt` once per feature, however many screens it has: `UiState` holds one default-initialised `<Screen>UiModel` instance per screen, and one `Event` hierarchy and one `Effect` hierarchy cover all screens.
2. Write one `model/ui/<Screen>UiModel.kt` data class per screen, holding everything that screen shows. Form fields live there (see `forms.md`).
3. Write `viewModel/<Feature>ViewModel.kt` once: `@HiltViewModel`, constructor-injected manager (and `<Feature>Analytics` when the change has analytics, see `analytics.md`).
   - `setInitialState()` returns a constant `UiState()`; never reference subclass properties there.
   - Change state only through `setState { copy(<screen> = <screen>.copy(...)) }`; a private helper such as `update<Screen> { copy(...) }` keeps this short.
   - Emit one-off navigation and messages through `setEffect { ... }`. `handleUiEvents` is a `when` over all events.
   - Load data in `loadInitData()` through the use case runner; its blocks must not throw. The runner's API, including `UiResult` and paging, is in `openwiki/core-presentation/coroutines.md` (*Usage examples*).
4. Map domain models to UI models in `model/ui/` mappers. The UI never sees DTOs.
5. The ViewModel reaches data only through `I<Feature>Manager` and its domain models.
6. If preflight reported PRE-P1 (Navigation3 has no Hilt ViewModel factory), still write `@HiltViewModel` ViewModels exactly as above, since that is the wiki pattern, and state in your summary that runtime creation depends on P1. Do not invent workarounds.

## Snippet
A complete single-screen feature. The contract, the UI model and the ViewModel are three files; the names are illustrative.
```kotlin
// viewModel/OrdersContract.kt: exactly one per feature
internal class OrdersContract {
    data class UiState(
        val orderList: OrderListUiModel = OrderListUiModel(),
    ) : IBaseContract.ViewState

    sealed interface Event : IBaseContract.ViewEvent {
        data object Retry : Event
        data class OrderClicked(val id: String) : Event
    }

    sealed interface Effect : IBaseContract.ViewEffect {
        data class OpenOrder(val id: String) : Effect
    }
}

// model/ui/OrderListUiModel.kt: one per screen, everything the screen shows
internal data class OrderListUiModel(
    val isLoading: Boolean = false,
    val orders: List<OrderUi> = emptyList(),
    val error: String? = null,
)

// viewModel/OrdersViewModel.kt: exactly one per feature
@HiltViewModel
internal class OrdersViewModel @Inject constructor(
    private val ordersManager: I<Feature>Manager,   // the data layer's manager interface
    private val analytics: OrdersAnalytics,   // only when the change has [analytics] tasks, see analytics.md
) : BaseViewModel<OrdersContract.UiState, OrdersContract.Event, OrdersContract.Effect>() {

    override fun setInitialState() = OrdersContract.UiState()

    override fun handleUiEvents(event: OrdersContract.Event) = when (event) {
        OrdersContract.Event.Retry -> loadInitData()
        is OrdersContract.Event.OrderClicked -> setEffect { OrdersContract.Effect.OpenOrder(event.id) }
    }

    override fun loadInitData() = withUseCaseScope(
        loadingUpdater = { loading -> updateOrderList { copy(isLoading = loading) } },
        onError = { e -> updateOrderList { copy(error = e.message) } },
        block = arrayOf(suspend {
            ordersManager.getOrders()
                .onSuccess { orders -> updateOrderList { copy(orders = orders.map { it.toOrderUi() }, error = null) } }
                .onError { _, body -> updateOrderList { copy(error = body) } }
        }),
    )

    private fun updateOrderList(block: OrderListUiModel.() -> OrderListUiModel) =
        setState { copy(orderList = orderList.block()) }
}
```
`handleUiEvents` and `loadInitData` are `override`s of `BaseViewModel`; the entry calls `loadInitData()` (Navigation3 does not). Every `Event` of every screen is handled in the one `when`.

## Variants
Use them only when `design.md` → *Presentation contract* asks for them.

**A resource that loads once as its own flow** (`UiResult`, no `UiState` field). The entry collects it and passes the value to the stateless screen, which renders the four cases (see `screen-ui.md`).
```kotlin
val summary: StateFlow<UiResult<OrderSummary>> = withUseCaseScopeLazily(
    onError = { UiResult.Error(it.response ?: "Error ${it.httpCode}") },
    onException = { UiResult.Error(it.exception.message ?: "Unexpected error") },
    block = { ordersManager.getSummary() },
)
```
**A paged list.** The manager returns `ApiResult<PagingResponse<Int, Order>>` (`pageId` is the next page or null); the ViewModel maps to the UI model.
```kotlin
val orders: Flow<PagingData<OrderUi>> = withUseCaseScopePaging<Int, Order>(
    pageSize = 20,
    block = { page -> ordersManager.getOrdersPage((page as Int?) ?: 1) },
).map { data -> data.map { it.toOrderUi() } }
```
`PagingComponent` is unusable (V-K4); the screen uses `collectAsLazyPagingItems()` from `androidx.paging.compose` (`screen-ui.md`).

## Rules
VIS-1, L-1, S-1, VM-1…VM-6, V-K5 (`docs/orchestrator/reference/rubric.md`).

## Reference
`openwiki/core-presentation/base-architecture.md`, `coroutines.md`, `forms.md` (if forms), `core-dependencies/dependency-visibility.md`.
