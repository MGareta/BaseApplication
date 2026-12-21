---
type: runtime architecture
title: Navigation3 Runtime
description: Explains how Hilt-aggregated graphs and entries become Navigation3 providers, how the observable destination stack drives graph-scoped ViewModel cleanup, and how scenes and BaseActivity connect the runtime.
tags: [navigation3, navigation, compose, hilt, viewmodel, runtime]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-a8f6f071ebaabf16a777b580
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt
  - id: openwiki-source-5f31cbb6e624fb9b0eb9aadc
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/di/NavigationModule.kt
  - id: openwiki-source-f96123c650a78c26f62af83d
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt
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
  - id: openwiki-source-ea052543c1f7bb3f0c11e875
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/scenes/BottomSheetSceneStrategy.kt
  - id: openwiki-source-a89c19e02799004e36b25c2f
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/type/INavigationEntryBottomSheet.kt
  - id: openwiki-source-0578df6d08242dd4da921474
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/type/INavigationEntryDialog.kt
  - id: openwiki-source-0253254addf75e1786030c7e
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/BottomNavBarComponent.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Navigation3 Runtime

Navigation3 assembles navigation as a graph-to-entry registry. Feature contributions are collected through Hilt multibindings, the factory joins graph and entry contributions and registers entries with Navigation3, and an activity-retained manager owns the Compose-observable destination stack and graph-scoped `ViewModelStore`s. `BaseActivity` composes that stack with the entry providers, decorators, and scene strategies.

## Runtime path

```mermaid
sequenceDiagram
    participant Hilt as Hilt retained component
    participant Factory as NavigationGraphFactory
    participant Manager as NavigationGraphManager
    participant Activity as BaseActivity
    participant Nav as Navigation3 NavDisplay
    participant Decorator as Shared store decorator

    Hilt->>Factory: Inject graph and entry maps
    Hilt->>Manager: Provide retained scope and factory
    Activity->>Factory: Resolve launcher and register entries
    Factory-->>Nav: Entry providers and scene metadata
    Activity->>Manager: Read observable back stack
    Manager-->>Nav: SnapshotStateList destinations
    Nav->>Decorator: Decorate destination content
    Decorator->>Manager: Get parent graph ViewModelStore
    Nav->>Decorator: Pop callback when an entry is popped
    Decorator->>Manager: onPop
    Manager->>Manager: Reconcile stores against destinations still stacked
```

*The diagram traces Hilt assembly through entry rendering and graph-store cleanup.*

## Hilt aggregation and launcher validation

[`NavigationModule`](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/di/NavigationModule.kt) installs providers in Hilt's `ActivityRetainedComponent`. The factory receives two maps: [`INavigationGraph`](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/INavigationGraph.kt) implementations keyed by class and sets of entries keyed by class. The module also provides the retained `CoroutineScope` used by the manager, with a `SupervisorJob` and `Dispatchers.Main.immediate`.

[`NavigationGraphFactoryImpl`](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt) lazily joins the graph and entry maps by their shared class keys. It retains only keys present in both maps, so a graph with no corresponding entry-set contribution (or an entry set with no graph) is omitted. Its launcher lookup searches this joined registry for an `INavigationGraphLauncher`; an `INavigationGraphLauncher` subclass marks the designated start graph, and access fails with `IllegalStateException` if there is no launcher or more than one. The manager uses the first entry in the launcher's entry set as the start destination, and that destination class must be a Kotlin `object` because initialization reads its reflective `objectInstance`. The factory does not separately reject an empty launcher entry set, so that `first()` lookup fails if the launcher contributes no entries.

Entries derive their destination and ViewModel classes from generic type arguments on [`INavigationEntry`](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/INavigationEntry.kt). The base entry discovers those types by walking generic superclasses and accepting concrete `Class` or `ParameterizedType` arguments; if it cannot find usable type arguments, it throws `NoSuchElementException`, so entry subclasses must preserve concrete generic metadata. [`INavigationDestination`](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/destination/INavigationDestination.kt) is a Navigation3 `NavKey`; the factory maps each entry's destination class to provider content, obtains the destination's ViewModel through Compose's `viewModel` with a Hilt factory, then invokes the entry's `Render` implementation. The reverse destination-to-graph lookup selects the first matching graph and throws `IllegalArgumentException` when there is no match; it does not explicitly reject a destination found in multiple graphs.

## Back stack and graph-scoped ViewModels

[`INavigationGraphManager`](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/manager/INavigationGraphManager.kt) exposes a `SnapshotStateList<INavigationDestination>`, push/pop operations, and a `ViewModelStore` lookup for each graph. [`NavigationGraphManagerImpl`](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/manager/NavigationGraphManagerImpl.kt) initializes the list lazily from the launcher and launches a `snapshotFlow` over stack snapshots in the retained scope. `goToDestination` appends a destination; `goBack` removes the last element when present but does not protect the launcher/root entry. Since the stack is Compose snapshot state, a mutation is observable by `NavDisplay` and recomposes the navigation UI.

On observed stack changes, the manager maps each remaining destination back to a graph and compares those active graph identifiers with the stores it holds. A graph store is retained while at least one of its destinations remains anywhere in the stack; when none remain, the manager calls `ViewModelStore.clear()` and removes that store. [`SharedViewModelStoreNavEntryDecorator`](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/decorators/viewModel/SharedViewModelStoreNavEntryDecorator.kt) resolves a destination's parent graph, obtains that graph's store, and supplies a `NavigationGraphViewModelStoreOwner` through `LocalViewModelStoreOwner`, allowing sibling entries in that graph to share ViewModels. This owner replaces the store while exposing the activity's default ViewModel factory and creation extras, so Hilt ViewModel creation remains available inside the graph scope. The decorator's pop callback also calls [`INavigationGraphListener`](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/listener/INavigationGraphListener.kt)`'s `onPop()`, which asks the manager to reconcile stores.

This scope is distinct from the per-entry Navigation3 saveable-state decorator used by the activity: the graph decorator provides shared ViewModel ownership, while the saveable-state decorator is installed separately.

## Entry registration and scenes

The factory registers all entries from the joined graph map. Entries derived from `INavigationEntryBottomSheet` provide `ModalBottomSheetProperties`, which the factory stores as bottom-sheet metadata; entries derived from `INavigationEntryDialog` provide `DialogProperties`, stored as dialog metadata. Other entries receive no scene metadata. `BaseActivity` installs both `BottomSheetSceneStrategy` and Navigation3's `DialogSceneStrategy` into `NavDisplay`.

[`BottomSheetSceneStrategy`](../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/scenes/BottomSheetSceneStrategy.kt) examines the last entry's metadata. On a match, it creates an overlay scene that retains the preceding entries underneath and renders the selected entry inside a Material 3 `ModalBottomSheet`. Dismissal is wired to the strategy's `onBack` callback; when metadata is absent, the strategy returns `null` for another strategy to handle. Dialogs use the factory's dialog metadata and the activity-provided dialog strategy.

## BaseActivity integration

[`BaseActivity`](../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt) is the runtime host. In its Compose content it obtains the graph factory and manager, registers entries through `entryProvider`, and passes the manager's stack to `NavDisplay`. It installs the saveable-state and graph-shared-ViewModel decorators alongside the bottom-sheet and dialog strategies. The activity also derives the current bottom-navigation graph from `backStack.last()` and renders `BottomNavBarComponent` only when that graph implements `INavigationGraphBottomNavBar`. The component expands its scroll-aware bar and calls `onTabSelected` for tab or FAB selection, but `BaseActivity` currently supplies an empty lambda, so this host does not connect those selections to navigation. Because the manager has no root guard, popping the sole destination can leave the list empty; the activity's subsequent `last()` lookup then has no element.

The activity keeps the factory and manager as injected `dagger.Lazy` dependencies; the graph registry and bottom-navigation graph set are read during composition.
