---
type: concept
title: Navigation3 Recipes
description: Practical Navigation3 recipes for defining destinations and entries, registering feature graphs, navigating between routes, and sharing graph-scoped ViewModel state. Includes a clearly hypothetical Catalog example and notes on launcher and persistence constraints.
tags: [navigation3, navigation, graph-scoped-state, recipes]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T22:52:59.123Z
sources:
  - id: openwiki-source-227c7e5a223b1d29bac38761
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/factory/INavigationGraphFactory.kt
  - id: openwiki-source-f96123c650a78c26f62af83d
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt
  - id: openwiki-source-b3508f5255558ebce079d78a
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/manager/INavigationGraphManager.kt
  - id: openwiki-source-691c0708e5faef6c7d032df6
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/manager/NavigationGraphManagerImpl.kt
  - id: openwiki-source-987dc7d831ad44ee39bf600a
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/destination/INavigationDestination.kt
  - id: openwiki-source-e8b13a3752a96095685bba51
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/decorators/viewModel/NavigationGraphViewModelStoreOwner.kt
  - id: openwiki-source-c612bea63c86a3798eafddc8
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/decorators/viewModel/SharedViewModelStoreNavEntryDecorator.kt
  - id: openwiki-source-ad838c034f33134312606ac4
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/INavigationEntry.kt
  - id: openwiki-source-3b3980b934bf2fa4b7612b09
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/type/INavigationGraphBottomNavBar.kt
  - id: openwiki-source-7ad42b88289d16592fc3e082
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/type/INavigationGraphLauncher.kt
generated: { by: "claude-code", at: "2026-12-21T22:52:59.123Z" }
---

# Navigation3 Recipes

This page shows how the public Navigation3 contracts fit together. A graph groups entries, a destination represents a route key, and an entry binds a destination type to rendering and ViewModel types. The factory supplies the registry and launcher boundary; the manager exposes back-stack operations and graph-keyed ViewModel stores. The hypothetical Catalog example below applies these APIs, but no Catalog feature or its DI bindings are implemented in this repository.

## 1. Model a route and its entry

A route type extends `INavigationDestination`, which itself extends Navigation3's `NavKey`. An `INavigationEntry<DESTINATION, VM>` declares the destination and ViewModel types it handles, implements `Render(params, viewModel)`, and has access to an `INavigationGraphManager` through its lazy `navigator` property. The entry resolves those generic types from its class hierarchy for the factory to use ([destination](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/destination/INavigationDestination.kt#L4-L21), [entry type resolution](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/INavigationEntry.kt#L38-L132)).

```kotlin
abstract class INavigationDestination : NavKey

abstract class INavigationEntry<out DESTINATION : INavigationDestination, out VM : ViewModel> {
    abstract val navigator: Lazy<INavigationGraphManager>

    @Composable
    abstract fun Render(params: @UnsafeVariance DESTINATION, viewModel: @UnsafeVariance VM)
}
```

These signatures are the public contracts; the hypothetical Catalog example later in this page applies them. A concrete consumer supplies its own route data and UI. Add serialization support only as required by the host's Navigation3 setup; these contracts alone do not establish process-death back-stack restoration.

## 2. Group entries and expose the launcher

Use an `INavigationGraph` as the logical grouping key for its `INavigationEntry` set. The factory contract exposes `navigationGraphsWithDestinations` as a graph-to-entry-set map, alongside `navigationGraphLauncher` as one graph and its associated entry set. Its `register(scope)` operation is the boundary for registering destinations with a Navigation3 `EntryProviderScope<INavigationDestination>` ([factory contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/INavigationGraphFactory.kt#L30-L91), [graph contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/INavigationGraph.kt#L4-L22)).

In this repository's factory implementation, graph and entry registries are joined by shared class keys and incomplete pairs are omitted; `register` flattens the joined entry sets and adds a provider keyed by each `entry.destination` class ([factory implementation](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt#L62-L89), [provider registration](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt#L138-L176)). When that provider renders, it uses the current `LocalViewModelStoreOwner`, requires a default ViewModel factory, creates the entry's ViewModel through `HiltViewModelFactory` with the owner's creation extras, and calls `Render` with the destination and ViewModel ([provider content](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt#L155-L174)). The launcher is an `INavigationGraphLauncher`, a specialized graph type. The implementation requires exactly one launcher in the joined registry, and the manager seeds its lazy back stack from the first launcher entry; that start destination must be a Kotlin `object` because the manager reads its `objectInstance` ([launcher contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/type/INavigationGraphLauncher.kt#L4-L22), [launcher validation](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt#L94-L109), [initial stack](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/manager/NavigationGraphManagerImpl.kt#L57-L74)). These are implementation details, not a promise of process-death back-stack persistence.

```kotlin
interface INavigationGraphFactory {
    val navigationGraphsWithDestinations:
        Map<INavigationGraph, Set<INavigationEntry<INavigationDestination, ViewModel>>>
    val navigationGraphLauncher:
        Map.Entry<INavigationGraph, Set<INavigationEntry<INavigationDestination, ViewModel>>>
    val navigationGraphBottomNavBar: Set<INavigationGraphBottomNavBar>

    fun register(scope: EntryProviderScope<INavigationDestination>)
    fun getNavigationGraphFromDestination(destination: INavigationDestination): INavigationGraph
}
```

The contract also exposes `navigationGraphBottomNavBar` as a set; its items are not a replacement for graph or entry registration.

### Hypothetical feature: Catalog

The following consumer-side sketch invents the `Catalog` name and UI; neither a Catalog feature nor these types exist in this repository. Imports are omitted. `CatalogGraph` is a regular feature graph here, not the application's launcher graph.

```kotlin
@Serializable
data object CatalogHome : INavigationDestination()

@Serializable
data class CatalogItem(val itemId: String) : INavigationDestination()

object CatalogGraph : INavigationGraph()

@HiltViewModel
class CatalogViewModel @Inject constructor() : ViewModel()

class CatalogHomeEntry @Inject constructor(
    override val navigator: Lazy<INavigationGraphManager>,
) : INavigationEntry<CatalogHome, CatalogViewModel>() {
    @Composable
    override fun Render(params: CatalogHome, viewModel: CatalogViewModel) {
        Button(onClick = {
            navigator.get().goToDestination(CatalogItem(itemId = "sample-42"))
        }) {
            Text("Open sample item")
        }
    }
}

class CatalogItemEntry @Inject constructor(
    override val navigator: Lazy<INavigationGraphManager>,
) : INavigationEntry<CatalogItem, CatalogViewModel>() {
    @Composable
    override fun Render(params: CatalogItem, viewModel: CatalogViewModel) {
        Column {
            Text("Item: ${params.itemId}")
            Button(onClick = { navigator.get().goBack() }) {
                Text("Back")
            }
        }
    }
}
```

To connect this hypothetical feature, provide `CatalogGraph` in the graph registry and a set containing both entries in the destination registry under the same `CatalogGraph` class key. `NavigationGraphFactoryImpl` joins these registries by key and omits incomplete graph/entry pairs; `NavigationModule` provides the factory from those maps ([factory join](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt#L40-L75), [factory provider](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/di/NavigationModule.kt#L24-L32)). The presentation host calls `register(scope)` when it builds the Navigation3 entry provider ([host wiring](../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt#L130-L134)). The repository does not contain a consumer feature's Hilt contribution declarations, so their exact module bindings are intentionally not invented here.

From a registered entry, use `navigator.get().goToDestination(...)` to push a route and `navigator.get().goBack()` to pop. With the shared-store decorator enabled, entries in the same graph that use `CatalogViewModel` resolve it against that graph's ViewModel store, as described below.

The application still needs exactly one `INavigationGraphLauncher`. If Catalog is chosen as that launcher, change its graph type to `INavigationGraphLauncher`; the manager takes the launcher's first entry and requires that entry's destination to be a Kotlin `object`. Since the public contract exposes an entry `Set`, do not assume arbitrary set ordering chooses `CatalogHome` first; configure and verify the consumer's launcher registration accordingly ([launcher contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/type/INavigationGraphLauncher.kt#L4-L22), [initial stack selection](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/manager/NavigationGraphManagerImpl.kt#L57-L63)).

## 3. Use a graph boundary for shared ViewModel state

The manager exposes a reactive `SnapshotStateList<INavigationDestination>` back stack, with `goToDestination` to push a destination and `goBack` to remove the top destination. It also exposes `getViewModelStore(graph)`, keyed by `INavigationGraph`, so destinations belonging to the same graph can use graph-scoped ViewModels ([manager contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/manager/INavigationGraphManager.kt#L23-L82)). In the current implementation, a store is created on first access and keyed internally by the graph class's qualified name ([store lookup](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/manager/NavigationGraphManagerImpl.kt#L85-L96)).

A `NavigationGraphViewModelStoreOwner` is an internal `ViewModelStoreOwner` that wraps the supplied store, default provider factory, and creation extras ([owner](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/decorators/viewModel/NavigationGraphViewModelStoreOwner.kt#L8-L25)). The shared-store entry decorator resolves which graph contains the rendered destination, gets that graph's store from the manager, then provides the owner through `LocalViewModelStoreOwner`; this is the step that makes ViewModels requested while rendering sibling entries share that graph store ([decorator](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/decorators/viewModel/SharedViewModelStoreNavEntryDecorator.kt#L72-L106)). Merely grouping entries under a graph does not itself change the ViewModel owner.

```kotlin
interface INavigationGraphManager {
    val backStack: SnapshotStateList<INavigationDestination>
    fun getViewModelStore(graph: INavigationGraph): ViewModelStore
    fun goToDestination(destination: INavigationDestination)
    fun goBack()
}
```

In the current manager implementation, a `snapshotFlow` observes back-stack snapshots and clears a graph's `ViewModelStore` only when no remaining destination maps to that graph; the shared-store decorator also forwards Navigation3 pop events to the manager for reconciliation ([stack observation and cleanup](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/manager/NavigationGraphManagerImpl.kt#L57-L74) [cleanup logic](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/manager/NavigationGraphManagerImpl.kt#L159-L179), [pop forwarding](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/decorators/viewModel/SharedViewModelStoreNavEntryDecorator.kt#L72-L91)). Therefore, popping one destination does not necessarily end a graph's scope if another destination from that graph remains on the stack. The public manager contract does not define process-death persistence for either the back stack or graph stores.

```mermaid
stateDiagram-v2
    [*] --> NotCreated
    NotCreated --> Active: getViewModelStore(graph)
    Active --> Active: Stack changes and graph remains represented
    Active --> Cleared: Stack changes and graph has no destinations
    Cleared --> Active: getViewModelStore(graph) creates a new store
```

*The current manager implementation creates graph stores on demand and clears them after their graph disappears from the observed destination stack.*

## 4. Describe bottom-navigation items

`INavigationGraphBottomNavBar` is an immutable presentation contract with an integer `order`, drawable resource `icon`, `label`, `StateFlow<Int>` `notificationCount`, and `isFab` flag ([bottom-nav contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/type/INavigationGraphBottomNavBar.kt#L1-L19)). The factory exposes a set of these items; its current implementation collects registered graph keys that also implement this interface ([factory property](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/INavigationGraphFactory.kt#L70-L72), [implementation](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt#L111-L118)). The interface itself declares no destination or navigation action, so do not treat a bottom-nav item as a route or assume selecting it changes the back stack.

## Contract map

```mermaid
flowchart TD
    Factory["INavigationGraphFactory"] -->|exposes| GraphMap["graph to entry-set map"]
    GraphMap -->|groups| Graph["INavigationGraph"]
    GraphMap -->|contains| Entry["INavigationEntry set"]
    Entry -->|handles| Destination["INavigationDestination"]
    Factory -->|selects| Launcher["launcher graph and entries"]
    Factory -->|registers into| Provider["EntryProviderScope"]
    Factory -->|exposes| Bottom["bottom-navigation item set"]
    Manager["INavigationGraphManager"] -->|tracks| BackStack["destination back stack"]
    Manager -->|keys store by| Graph
```

*The diagram connects the factory's graph and entry registry to the manager's destination stack and graph-keyed stores.*

## Registration and rendering handoff

The presentation host supplies the factory's `register` function to `EntryProviderScope` and gives Navigation3 the manager's back stack and the shared-store decorator. The decorator supplies the graph-specific owner before the entry provider creates the ViewModel and calls `Render` ([host wiring](../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt#L112-L136), [factory rendering](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt#L155-L174), [shared-store decorator](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/decorators/viewModel/SharedViewModelStoreNavEntryDecorator.kt#L72-L106)).

```mermaid
sequenceDiagram
    participant Host as Presentation host
    participant Factory as NavigationGraphFactory
    participant Scope as EntryProviderScope
    participant Nav as Navigation3 runtime
    participant Decorator as Shared store decorator
    participant Manager as NavigationGraphManager
    participant Content as Entry content
    Host->>Factory: register into scope
    Factory->>Scope: provide content for each destination class
    Nav->>Decorator: render destination entry
    Decorator->>Manager: get store for parent graph
    Manager-->>Decorator: return graph ViewModelStore
    Decorator->>Content: provide graph-scoped ViewModelStoreOwner
    Content->>Content: resolve ViewModel and call Render
```

*The diagram traces provider registration through destination rendering with a graph-scoped ViewModel owner.*

For broader Navigation3 context, see [Navigation3](Navigation3.md) and [base presentation recipes](../base/recipe.md).

## Source contracts

- [INavigationGraphFactory](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/INavigationGraphFactory.kt#L14-L91)
- [INavigationGraphManager](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/manager/INavigationGraphManager.kt#L14-L82)
- [INavigationDestination](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/destination/INavigationDestination.kt#L4-L21)
- [INavigationEntry](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/INavigationEntry.kt#L15-L132)
- [INavigationGraph](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/INavigationGraph.kt#L4-L22)
- [INavigationGraphLauncher](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/type/INavigationGraphLauncher.kt#L4-L22)
- [INavigationGraphBottomNavBar](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/type/INavigationGraphBottomNavBar.kt#L1-L19)
- [NavigationGraphViewModelStoreOwner](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/decorators/viewModel/NavigationGraphViewModelStoreOwner.kt#L8-L25)
