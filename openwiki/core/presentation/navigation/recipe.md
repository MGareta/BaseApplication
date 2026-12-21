---
type: implementation recipe
title: Navigation 2 Recipes
description: Practical guidance for assembling typed Navigation 2 graph entries with the supported builder and consuming navigation directions through the manager and directions contracts.
tags: [navigation, android, compose, presentation]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-89701c6bba4493fb1de0687e
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/di/NavigationModule.kt
  - id: openwiki-source-5fb6d1ddf5f799889ccd55de
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/factory/INavigationGraphFactory.kt
  - id: openwiki-source-616653efae90f3d8c4d3415f
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/factory/NavigationGraphFactoryImpl.kt
  - id: openwiki-source-1695047fa76a21c06c7e4272
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/manager/INavigationManager.kt
  - id: openwiki-source-0accb637bcc6ec9ef73f4f00
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/manager/NavigationManagerImpl.kt
  - id: openwiki-source-946ab0ca1405bcc355c94a0f
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/directions/INavigationDirections.kt
  - id: openwiki-source-60d6ef93390fb45a130b2c84
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/directions/NavigationIntent.kt
  - id: openwiki-source-fcd6f5e2be1b6bddb6a3d997
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/entry/INavigationGraphEntry.kt
  - id: openwiki-source-417d8498d7a9d485e48f1230
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/entry/type/INavigationGraphBottomSheetEntry.kt
  - id: openwiki-source-2fb8f41677937e4e8a4fb3d1
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/entry/type/INavigationGraphDialogEntry.kt
  - id: openwiki-source-92875c0fd0b5d67e8da24335
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/entry/type/INavigationGraphScreenEntry.kt
  - id: openwiki-source-622f7d9fd97aa9f4b2ac3166
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/graph/INavigationGraph.kt
  - id: openwiki-source-730f75e1ea33225aec34ed87
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/utils/NavigationGraphBuilderExtensions.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Navigation 2 Recipes

Use this page for the Navigation 2 registration and command path described by the core presentation contracts. For the typed graph model and runtime background, see [Navigation 2 Foundation](Navigation.md).

## Assemble graphs from typed entries

The factory exposes a map from each `INavigationGraph` to its set of `INavigationGraphEntry<*, *>` registrations. Pass that factory map to `NavGraphBuilder.addGraphs` so the builder sees the same graph/entry associations. Each entry binds an `INavigationDestination` type to a `BaseViewModel` type and supplies a `params` map from Kotlin types to Navigation `NavType`s. A graph supplies its starting destination and optional graph-level transitions.

```kotlin
navGraphBuilder.addGraphs(
    navController = stableNavController,
    navigationGraphs = graphFactory.navigationGraphsWithDestinations,
)
```

The core Hilt module accepts class-keyed maps of graph entries and graph instances, and the factory joins entries to graphs with matching keys, omitting unmatched keys. This recipe stays at that core map-to-builder contract and does not assume feature- or application-level Hilt contribution syntax.

Within the map, use the presentation entry contract that matches the UI: `INavigationGraphScreenEntry`, `INavigationGraphDialogEntry`, or `INavigationGraphBottomSheetEntry`. The builder dispatches these three types to separate Navigation Compose destination builders. Entries should be kept typed to their destination and ViewModel; the builder derives those types from the entry's generic supertype at runtime.

Preserve the concrete destination and ViewModel arguments where the builder can reflect them: it reads the first generic supertype's first two arguments. It verifies that the destination satisfies `INavigationDestination` and that the ViewModel's immediate Java superclass is `BaseViewModel`; failed checks throw `IllegalStateException`. An indirect entry base class or an intermediate ViewModel superclass can therefore violate the runtime assumptions even when the Kotlin declarations look conceptually typed.

| Entry contract | Presentation-specific configuration |
| --- | --- |
| `INavigationGraphScreenEntry` | Enter/exit and pop transitions, plus `sizeTransform` |
| `INavigationGraphDialogEntry` | `DialogProperties` |
| `INavigationGraphBottomSheetEntry` | `SecureFlagPolicy` and `skipPartiallyExpanded` |

All three contracts provide `onComposableStarted`, `onComposableStopped`, and `Render(controller, viewModel)`. The builder creates content through `BaseFlow`, installs the lifecycle callbacks, and invokes `Render` with the matching ViewModel. Keep the shared destination/ViewModel behavior in the entry and choose the subtype only for its presentation-specific settings.

```mermaid
flowchart TD
    Factory["Graph factory map"] --> Add["NavGraphBuilder.addGraphs"]
    Add --> Screen["Screen entry builder"]
    Add --> Dialog["Dialog entry builder"]
    Add --> Sheet["Bottom-sheet entry builder"]
```

This shows how the graph-to-entry map is assembled into a nested graph and dispatched by entry presentation type.

## Request and consume navigation directions

Use `INavigationManager` where a component needs to request a command. Its API covers navigation to a typed destination with a `NavOptionsBuilder` lambda, navigating up, popping the current entry, and popping until a typed destination with `inclusive` and optional `saveState` settings.

```kotlin
navigationManager.navigate(destination) {
    // Configure NavOptionsBuilder options when needed.
}
navigationManager.navigateUp()
navigationManager.popCurrentBackStack()
navigationManager.popBackStackUntil(
    destination = destination,
    inclusive = false,
    saveState = true,
)
```

Collect `INavigationDirections.directions` in the navigation-host integration and dispatch each intent there. The handoff below is deliberately host-owned: core exposes the flow but does not provide `hostDispatcher` or a collector that mutates a `NavHostController`.

```kotlin
// Run in a coroutine scope owned by the navigation host.
directions.directions.collect { intent ->
    hostDispatcher.dispatch(intent)
}
```

```mermaid
sequenceDiagram
    participant Caller
    participant Manager as INavigationManager
    participant Queue as Buffered intent channel
    participant Collector as Host collector
    Caller->>Manager: Request a navigation command
    Manager->>Queue: trySend NavigationIntent
    Queue-->>Collector: Emit through directions Flow
    Collector->>Collector: Dispatch with host navigation API
```
This shows core command delivery up to the host-owned dispatch boundary.

Handle the sealed intent variants according to the host's navigation API:

| Intent | Fields to forward / operation requested |
| --- | --- |
| `NavigationIntent.Navigate` | `destination` and `builder` |
| `NavigationIntent.NavigateUp` | navigate up |
| `NavigationIntent.PopCurrentBackStack` | pop the current entry |
| `NavigationIntent.PopBackStackUntil` | `route`, `inclusive`, and `saveState` |

`NavigationManagerImpl` implements both interfaces with a buffered `Channel<NavigationIntent>` and exposes its receive side as a `Flow`. Its command methods call `trySend` and do not inspect the result. Hilt provides the manager and directions binding as singletons, with directions obtained from that manager instance. This separates command production from host-side dispatch; it does not mean a call to `navigate` directly invokes a controller operation.
