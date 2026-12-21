---
type: implementation recipe
title: Bottom Navigation Recipes
description: Recipes for assembling the bottom navigation bar from graph models, keeping its selected graph aligned with app navigation, and connecting scroll behavior through the supported callback contract.
tags: [Compose, navigation, bottom-navigation, scroll]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-a8f6f071ebaabf16a777b580
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt
  - id: openwiki-source-f96123c650a78c26f62af83d
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt
  - id: openwiki-source-b3508f5255558ebce079d78a
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/manager/INavigationGraphManager.kt
  - id: openwiki-source-3b3980b934bf2fa4b7612b09
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/type/INavigationGraphBottomNavBar.kt
  - id: openwiki-source-0253254addf75e1786030c7e
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/BottomNavBarComponent.kt
  - id: openwiki-source-651fc9133ddfe76a7794616c
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/BottomNavBarScrollConnection.kt
  - id: openwiki-source-81acf737326325dc3adebcb2
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/model/BottomNavBarInlineBehavior.kt
  - id: openwiki-source-6e4a4b45a7e7be69c51d473e
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/utils/ComposeUtils.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Bottom Navigation Recipes

`BottomNavBarComponent` renders items from a `Set<INavigationGraphBottomNavBar>`. Each graph model provides its order, icon resource, label, notification-count flow, and whether it is rendered as a FAB ([graph model](../../../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/type/INavigationGraphBottomNavBar.kt)). The bar sorts the models by `order`; regular tabs and FAB items are rendered separately. The selected graph is supplied by the caller, and taps are reported as `onTabSelected(graph)` ([component](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/BottomNavBarComponent.kt)). Although `notificationCount` is part of the model contract, this component does not collect it or render a badge.

For the standard host setup, `INavigationGraphFactory.navigationGraphBottomNavBar` provides graph keys that implement the bottom-bar model. BaseActivity obtains this set from the factory and derives the current graph by resolving the back stack's last destination; it passes that graph as `selectedNavGraph` when it is a bottom-bar graph ([factory contract](../../../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/INavigationGraphFactory.kt), [factory implementation](../../../../../../core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt), [BaseActivity](../../../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt)).

## Build the bar and own selection state

Keep selection outside `BottomNavBarComponent` and pass the current graph back as `selectedNavGraph`. A small standalone composition can manage that selection directly:

```kotlin
val bottomNavGraphs: Set<INavigationGraphBottomNavBar> = /* feature graph models */
val initialSelectedGraph: INavigationGraphBottomNavBar? = /* graph for the active screen */
var selectedNavGraph by remember {
    mutableStateOf(initialSelectedGraph)
}

BottomNavBarComponent(
    modifier = Modifier,
    bottomNavGraphs = bottomNavGraphs,
    selectedNavGraph = selectedNavGraph,
    scrollConnection = rememberBottomNavBarScrollConnection(),
    onTabSelected = { graph ->
        if (!graph.isFab) {
            selectedNavGraph = graph
        }
        // Handle FAB actions and navigation separately.
    }
)
```

This pattern demonstrates regular-tab selection only: updating the variable changes the highlighted tab but does not navigate. In an app connected to Navigation3, derive `selectedNavGraph` from the currently displayed destination's graph, and let the callback owner decide how a tapped graph maps to a destination. [`INavigationGraphManager`](../../../../../../core/presentation/src/main/java/com/core/presentation/navigation3/manager/INavigationGraphManager.kt) provides back-stack operations such as `goToDestination(destination)` and `goBack()`; it does not define a tab-selection method or a graph-to-destination mapping. BaseActivity demonstrates deriving the selected graph from the current back-stack destination, but its supplied `onTabSelected` callback is empty and does not navigate or update selection. A real host must implement the mapping and callback policy.

## Connect bottom-bar scroll behavior

Create one `BottomNavBarScrollConnection` with `rememberBottomNavBarScrollConnection()` and share that instance with the bar and the scrolling content. [`rememberBottomNavBarScrollConnection`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/utils/ComposeUtils.kt) defaults to an expanded bar (`initialIsInline = false`), the themed `space48` scroll threshold, and [`BottomNavBarInlineBehavior.OnScrollDown`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/model/BottomNavBarInlineBehavior.kt). [`BottomNavBarScrollConnection`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/BottomNavBarScrollConnection.kt) tracks consumed vertical scroll and changes inline state after accumulated movement crosses the threshold; a direction reversal clears the accumulator. The component reports its measured height to the connection. A tab/FAB tap calls `expand()` before invoking the supplied `onTabSelected` callback.

The host's `CompositionLocalProvider` makes the connection available to descendants, but does not itself attach it to nested scrolling. Apply `.nestedScroll(scrollConnection)` to the scrolling content to deliver events to the connection. The following shape shares one connection with the bar and scrollable content:

```kotlin
val scrollConnection = rememberBottomNavBarScrollConnection()

CompositionLocalProvider(
    LocalBottomNavBarScrollConnection provides scrollConnection
) {
    LazyColumn(
        modifier = Modifier
            .nestedScroll(scrollConnection)
            .bottomNavBarPadding()
    ) {
        // items(...)
    }

    BottomNavBarComponent(
        modifier = Modifier,
        bottomNavGraphs = bottomNavGraphs,
        selectedNavGraph = selectedNavGraph,
        scrollConnection = scrollConnection,
        onTabSelected = onTabSelected
    )
}
```

Use [`Modifier.bottomNavBarPadding()`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/utils/ComposeUtils.kt) for content that should reserve space below the bar. It reads the connection from `LocalBottomNavBarScrollConnection` and animates bottom padding to `bottomBarHeight + extraPadding` (default extra padding is the themed `space16` dimension). The CompositionLocal only makes the connection available; scroll events still have to reach it through the scrollable content's nested-scroll setup.

## Choose inline behavior

Pass `initialIsInline`, `scrollThreshold`, and `inlineBehavior` to the factory when the defaults do not fit. `BottomNavBarInlineBehavior.Never` disables scroll-driven changes. With `OnScrollDown`, sufficient negative consumed vertical movement makes an expanded bar inline and sufficient positive movement expands an inline bar; `OnScrollUp` reverses those transitions. The connection also exposes `expand()` and `inline()` for explicit transitions; each resets its accumulated scroll. The bar itself calls `expand()` on item taps, so callers should use its `onTabSelected` callback for navigation rather than attempting to replace the component's internal scroll response.

```mermaid
sequenceDiagram
    participant Factory as Graph factory
    participant Host as Navigation host
    participant Bar as Bottom bar
    participant Conn as Scroll connection
    participant Content as Scrollable content
    participant Manager as Navigation manager
    Factory->>Host: Provide bottom-navigation graph models
    Host->>Bar: Pass models, current graph, and connection
    Bar->>Conn: Report measured height
    Content->>Conn: Send consumed vertical deltas when nested scroll is attached
    Conn-->>Bar: Update inline state after threshold
    Bar-->>Host: Call onTabSelected with tapped graph
    opt Host chooses to push a mapped destination
        Host->>Manager: goToDestination(mapped destination)
    end
```

*The diagram separates host-owned navigation selection from scroll-driven bar presentation; the final navigation action is supplied by the host.*

See [Bottom Navigation](BottomNavBar.md) for the component's visual and interaction details and [Navigation3 recipes](../../../navigation3/recipe.md) for the surrounding graph-navigation patterns.
