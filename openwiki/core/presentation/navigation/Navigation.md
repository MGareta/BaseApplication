---
type: architecture concept
title: Navigation 2 Foundation
description: The androidx.navigation and NavHostController-based navigation foundation defines typed graphs, destinations, and graph entries, aggregates registrations through Hilt, and exposes navigation commands as typed intents. It builds screen, dialog, and bottom-sheet destinations while keeping graph-scoped ViewModel creation and per-entry lifecycle hooks consistent.
tags: [navigation, android, compose, dependency-injection]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-fa3f21287e473ab9ea0b5af1
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/screen/BaseFlow.kt
  - id: openwiki-source-89701c6bba4493fb1de0687e
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/di/NavigationModule.kt
  - id: openwiki-source-616653efae90f3d8c4d3415f
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/factory/NavigationGraphFactoryImpl.kt
  - id: openwiki-source-1695047fa76a21c06c7e4272
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/manager/INavigationManager.kt
  - id: openwiki-source-0accb637bcc6ec9ef73f4f00
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/manager/NavigationManagerImpl.kt
  - id: openwiki-source-3bbe76af27d49d659aa7c86c
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/destination/INavigationDestination.kt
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
  - id: openwiki-source-6579d5b1f5b13169c9428a0c
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/graph/INavigationGraphBottomNavBar.kt
  - id: openwiki-source-dc0c3a3675fd1a171dd4123e
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/graph/INavigationGraphLauncher.kt
  - id: openwiki-source-730f75e1ea33225aec34ed87
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/utils/NavigationGraphBuilderExtensions.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Navigation 2 Foundation

This page describes the `androidx.navigation` / `NavHostController` navigation API. It is separate from the [Navigation 3 runtime](../navigation3/Navigation3.md), which has its own back-stack model.

## Typed graph and destination contracts

The API separates route identity from the graph and its presentation entry. `INavigationDestination` is the marker for a typed destination. An `INavigationGraph` provides a starting destination and optional transitions for forward and pop navigation. An `INavigationGraphEntry<DESTINATION, VIEWMODEL>` binds a destination type to a `BaseViewModel` type and supplies the `KType`-to-`NavType` map used to decode route arguments. The entry subtypes select how a destination is rendered; they are not interchangeable route identities. ([destination contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/destination/INavigationDestination.kt#L1-L6), [graph contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/graph/INavigationGraph.kt#L1-L22), [entry contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/entry/INavigationGraphEntry.kt#L1-L12))

A graph is associated with its registered entries by class key. `NavigationModule` provides a singleton factory from Hilt multibinding maps: destination-entry sets and graph instances are keyed by `Class<*>`. `NavigationGraphFactoryImpl` joins those maps, retaining only keys that have both a graph and entries. Thus the factory works from the combined registration rather than an independently declared list. ([Hilt providers](../../../../core/presentation/src/main/java/com/core/presentation/navigation/di/NavigationModule.kt#L14-L35), [graph association](../../../../core/presentation/src/main/java/com/core/presentation/navigation/factory/NavigationGraphFactoryImpl.kt#L7-L22))

The launcher role is an explicit graph marker, and the factory requires exactly one such graph: it fails if none or more than one is present. Bottom-navigation graphs use a separate marker that supplies tab order, icon resource, label, notification-count `StateFlow`, and an `isFab` flag. The factory exposes those graphs and checks destination membership by comparing the destination string with reflected entry supertype arguments. ([graph markers](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/graph/INavigationGraphLauncher.kt#L1-L6), [bottom-navigation metadata](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/graph/INavigationGraphBottomNavBar.kt#L1-L19), [launcher and bottom-navigation selection](../../../../core/presentation/src/main/java/com/core/presentation/navigation/factory/NavigationGraphFactoryImpl.kt#L24-L51), [factory API](../../../../core/presentation/src/main/java/com/core/presentation/navigation/factory/INavigationGraphFactory.kt#L6-L14))

## Graph assembly and destination presentation

`NavGraphBuilder.addGraphs` turns the graph-to-entry mapping into nested Navigation Compose graphs. Each nested graph uses its declared starting destination, route keyed by the graph class, and graph-level forward/pop transitions. It dispatches each entry subtype to a distinct destination builder: Compose screen, dialog, or bottom sheet. ([graph registration](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/utils/NavigationGraphBuilderExtensions.kt#L22-L54))

```mermaid
flowchart TD
    Reg["Hilt graph and entry maps"] --> Factory["NavigationGraphFactoryImpl"]
    Factory --> Groups["graph to entry sets"]
    Groups --> Add["NavGraphBuilder.addGraphs"]
    Add --> Screen["Compose screen destination"]
    Add --> Dialog["Dialog destination"]
    Add --> Sheet["Bottom-sheet destination"]
```

This shows how Hilt registrations become nested graphs with one of three destination presentations.

Each typed entry subtype extends `INavigationGraphEntry` and defines the same basic contract: start/stop callbacks and a composable `Render` receiving a stable `NavHostController` holder and the typed ViewModel. Screens add per-entry enter/exit and pop transitions plus `sizeTransform`; dialogs expose `DialogProperties`; bottom sheets expose `SecureFlagPolicy` and `skipPartiallyExpanded`. The builder obtains the destination and ViewModel classes, uses the graph context via `BaseFlow`, invokes callbacks, calls `Render`, and shares the entry's `params` type map across all three. It applies the subtype-specific settings to the corresponding Navigation Compose builder. ([screen entry contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/entry/type/INavigationGraphScreenEntry.kt#L11-L34), [dialog entry contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/entry/type/INavigationGraphDialogEntry.kt#L9-L22), [bottom-sheet entry contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/entry/type/INavigationGraphBottomSheetEntry.kt#L10-L24), [screen builder](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/utils/NavigationGraphBuilderExtensions.kt#L56-L103), [dialog builder](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/utils/NavigationGraphBuilderExtensions.kt#L105-L148), [bottom-sheet builder](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/utils/NavigationGraphBuilderExtensions.kt#L150-L192))

At runtime, the builder extracts the destination and ViewModel generic arguments reflectively from the entry class's first supertype. It rejects a ViewModel unless its immediate Java superclass is `BaseViewModel`, and rejects a destination that does not satisfy the `INavigationDestination` marker check; either validation path throws `IllegalStateException`. Entry implementations therefore need generic supertype metadata that this reflection can inspect, not just a compile-time-compatible declaration. ([runtime type extraction and checks](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/utils/NavigationGraphBuilderExtensions.kt#L194-L232))

`BaseFlow` finds the graph's `NavBackStackEntry` and uses its ViewModel store with a Hilt factory, so the ViewModel is scoped to the graph rather than created in an unrelated screen-local store. It keys the provider by `viewModelClass.simpleName` and calls `loadInitData()` only when that key is not already in the graph store; later retrievals reuse the stored instance without repeating that initialization. ([BaseFlow](../../../../core/presentation/src/main/java/com/core/presentation/base/screen/BaseFlow.kt#L17-L50))

## Direction channel and commands

`INavigationManager` is the command-facing API: callers can navigate to a typed destination with a `NavOptionsBuilder` lambda, navigate up, pop the current back stack entry, or pop until a destination with explicit `inclusive` and optional `saveState` settings. `NavigationIntent` models these as a sealed set of four intent forms. ([manager API](../../../../core/presentation/src/main/java/com/core/presentation/navigation/manager/INavigationManager.kt#L7-L16), [intent variants](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/directions/NavigationIntent.kt#L8-L23))

`NavigationManagerImpl` implements both the manager and directions interface. Each command uses non-suspending `trySend` on a buffered `Channel<NavigationIntent>` and ignores the send result; `directions` exposes its receive side as a `Flow`. Hilt provides the manager and directions binding as singletons, with `INavigationDirections` cast from the injected manager, so command producers and the directions consumer share one channel-backed object. ([manager implementation](../../../../core/presentation/src/main/java/com/core/presentation/navigation/manager/NavigationManagerImpl.kt#L10-L43), [Hilt bindings](../../../../core/presentation/src/main/java/com/core/presentation/navigation/di/NavigationModule.kt#L28-L35))

The channel carries typed intents rather than invoking `NavHostController` directly. `INavigationDirections` exposes only the `Flow<NavigationIntent>` contract, and neither the interface nor manager API specifies a collector or controller-side dispatch. Consuming the flow and mapping its intents to controller operations is therefore a separate host-integration responsibility. ([directions contract](../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/directions/INavigationDirections.kt#L1-L9), [manager implementation](../../../../core/presentation/src/main/java/com/core/presentation/navigation/manager/NavigationManagerImpl.kt#L10-L43))
