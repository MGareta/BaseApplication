---
type: UI component
title: Bottom Navigation Bar
description: Describes how navigation-graph metadata determines bottom-bar order and selected state, how tab and FAB items are presented accessibly, and how inline behavior is coordinated with scrolling and BaseActivity.
tags: [bottom-navigation, compose, navigation3, accessibility, scrolling]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-a8f6f071ebaabf16a777b580
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt
  - id: openwiki-source-f96123c650a78c26f62af83d
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt
  - id: openwiki-source-3b3980b934bf2fa4b7612b09
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/type/INavigationGraphBottomNavBar.kt
  - id: openwiki-source-0253254addf75e1786030c7e
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/BottomNavBarComponent.kt
  - id: openwiki-source-1d183a442fe2d5e5a1dd52b2
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/model/BottomNavBarStyle.kt
  - id: openwiki-source-651fc9133ddfe76a7794616c
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/BottomNavBarScrollConnection.kt
  - id: openwiki-source-81acf737326325dc3adebcb2
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/model/BottomNavBarInlineBehavior.kt
  - id: openwiki-source-6e4a4b45a7e7be69c51d473e
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/utils/ComposeUtils.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Bottom Navigation Bar

The bottom bar is a presentation of navigation graphs, not an independent navigation controller. Graphs that implement [`INavigationGraphBottomNavBar`](../../../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/graph/type/INavigationGraphBottomNavBar.kt) contribute their order, icon, label, notification-count flow, and `isFab` classification. [`BottomNavBarComponent`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/BottomNavBarComponent.kt) sorts those graphs by `order`, renders normal tabs separately from FAB-like actions, and reports a chosen graph through a callback. The host supplies the currently selected graph.

## Ordering, classification, and selection

The factory derives its bottom-navigation set from registered graph keys that implement `INavigationGraphBottomNavBar`; a graph contributes only if it is in the graph-to-entry registry. The component sorts this set by ascending `order`, then renders `isFab == false` entries as equal-weight tabs inside the main pill and `isFab == true` entries as separate circular icon buttons. The supplied `order` is also used as each item's accessibility column index rather than being renumbered, so graph implementations should provide intentional ordering metadata. The sorted list is created in a keyless `remember`, so the component assumes its graph set is stable for the lifetime of that composition; a changed input set alone does not refresh the ordering.

For regular tabs, selection is determined by equality with `selectedNavGraph`. A selected tab receives the selected visual style and Compose selected state via `selectable`. FAB entries are always styled as unselected and use button semantics, even though their click is reported through the same graph callback. A click on either kind first expands the bar and then calls `onTabSelected(graph)`. The component does not itself assign routes or mutate the navigation back stack; the host owns that action.

`INavigationGraphBottomNavBar.notificationCount` is part of the graph contract, but this component does not collect or render it. Supplying a count alone therefore does not produce a badge in this UI.

## Visual and accessibility semantics

Regular tabs sit in a rounded, bordered container with an elevation shadow. The selected style uses the theme accent background; the unselected style uses the base background. Both use the theme's `onAccent` content color and border indication. Each tab is a `Role.Tab` selectable item, exposes the graph label as its content description, and receives collection-item coordinates. The row is marked as a traversal group and a one-row accessibility collection. In expanded mode the visible label text is shown alongside the icon but hidden from accessibility to avoid duplicating the tab's content description. Inline mode omits that visible text.

FAB-like entries use circular icon buttons with `Role.Button`; their icon's content description is the graph label. They also receive collection-item coordinates based on `order`, but unlike regular tabs they do not expose selected state. The collection's column count is the size of the full sorted graph set, including FAB entries.

The style is derived from the theme palette and dimensions via [`rememberBottomNavBarStyle`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/model/BottomNavBarStyle.kt); selected and unselected backgrounds therefore follow the active theme rather than hard-coded colors. See [Theme](../../theme/Theme.md) for the theme system.

## Inline behavior and scroll connection

The bar has two presentations: expanded (icon and label for regular tabs) and inline (reduced vertical padding and icon-only regular tabs), with a fade transition between them. [`BottomNavBarScrollConnection`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/BottomNavBarScrollConnection.kt) owns the inline state and accumulates the consumed vertical scroll delta received by `onPostScroll`. A direction reversal clears the accumulator. After the configured threshold, `OnScrollDown` makes the bar inline on a negative accumulated delta and expands it on a positive delta; `OnScrollUp` reverses those transitions. `Never` ignores scrolling. Each threshold-triggered state change resets the accumulator. Selecting a tab or FAB also calls `expand()` and clears it.

[`rememberBottomNavBarScrollConnection`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/utils/ComposeUtils.kt) defaults to an expanded initial state, a threshold of `space48`, and [`BottomNavBarInlineBehavior.OnScrollDown`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/scrollconnection/model/BottomNavBarInlineBehavior.kt). The component measures its height into the connection. `Modifier.bottomNavBarPadding()` reads that connection and animates bottom padding to the measured bar height plus its default `space16` extra gap, keeping content padding in sync with bar size.

The host owns the connection instance: `BaseActivity` remembers it and exposes it through `LocalBottomNavBarScrollConnection`. Providing it does not attach it to a nested-scroll chain. In the inspected implementation, `BaseActivity` and `BottomNavBarComponent` do not apply `Modifier.nestedScroll` with this connection, and `bottomNavBarPadding()` only adds padding. A screen that needs scroll-driven inline changes must attach the provided connection to its nested-scroll chain; otherwise, the bar still changes presentation when a tab or FAB is selected, but not from scroll deltas.

```mermaid
sequenceDiagram
    participant Host as BaseActivity
    participant Conn as Scroll connection
    participant Bar as Bottom navigation bar
    participant Content as Screen content

    Host->>Conn: Remember shared instance and provide locally
    Host->>Bar: Pass graph set current graph and connection
    Bar->>Conn: Store measured bar height
    opt Consumer attaches connection to nested scroll
        Content->>Conn: Send consumed vertical scroll deltas
        Conn-->>Bar: Change inline state after threshold
    end
    Bar->>Conn: Expand after item selection
    Bar-->>Host: Call onTabSelected with graph
```

*The diagram shows the host-owned connection and the optional nested-scroll event path alongside direct item selection.*

## BaseActivity integration

[`BaseActivity`](../../../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt) creates one remembered scroll connection inside the themed Compose content and provides it through `LocalBottomNavBarScrollConnection`. It obtains the bottom-navigation graph set from the factory. The current graph is resolved from the last destination in the back stack; the factory returns the first registered graph with a matching destination entry, does not enforce unique destination ownership, and throws `IllegalArgumentException` when no graph matches. If the resolved graph implements `INavigationGraphBottomNavBar`, the bar is composed, aligned to the bottom with navigation-bar insets applied, and transitioned with a vertical slide when the current graph changes.

The current `BaseActivity` call passes an empty `onTabSelected` lambda. Thus, although the component reports tab and FAB selections and expands in response, this host does not connect those events to navigation. A host must provide that navigation action for selecting a bar item to change destinations.

For the surrounding navigation runtime, see [Navigation3 Runtime](../../../navigation3/Navigation3.md).
