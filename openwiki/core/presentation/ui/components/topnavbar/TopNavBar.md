---
type: UI component
title: Top Navigation Bar
description: Describes the centered Material 3 top app bar, its optional navigation actions and custom action composables, theme-driven colors, and the boundary of its pinned-scroll setup.
tags: [presentation, navigation, Compose, Material 3]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-b7996f28f1c33990f7cc5598
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/icon/IconButtonComponent.kt
  - id: openwiki-source-bbb945172428844e18f77f09
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarPinnedScrollBehavior.kt
  - id: openwiki-source-1339a6dbdee2e427e5c31056
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/utils/Utils.kt
  - id: openwiki-source-eb85d7580b615eea5425ab90
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt
  - id: openwiki-source-55d0dcf874e3c3880b388961
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Top Navigation Bar

`TopNavBarComponent` is a centered Material 3 app bar for a screen title, optional back and close actions, and caller-supplied action composables. It uses the app's local theme palette and typography. ([`TopNavBarComponent.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt#L30-L83))

## Content and actions

The required `title` is rendered by `CenterAlignedTopAppBar` in the primary content color with the theme's `body.large` typography. `onNavigateBack` and `onNavigateClose` are nullable callbacks: when present, the component renders a back button in the navigation slot and a close button among the actions; when absent, those buttons are omitted. Both built-in buttons are enabled, use the tertiary small icon-button style, and provide localized content descriptions. ([`TopNavBarComponent.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt#L30-L83))

The `actions` parameter accepts a list of composable lambdas, defaulting to an empty list. Each is invoked in list order before the optional close button, so custom actions precede close in the app bar's action slot. The custom content is caller-owned; the component does not prescribe its control type or behavior. ([`TopNavBarComponent.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt#L30-L77))

The title uses `LocalPalette.current.contentPalette.primary` and `LocalTypographies.current.body.large`. Both the normal and scrolled app-bar container colors use `LocalPalette.current.backgroundPalette.surface`. ([`TopNavBarComponent.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt#L37-L83))

## Pinned scrolling behavior

The top bar itself does not accept a scroll behavior parameter or pass one to `CenterAlignedTopAppBar`. The preview creates `pinnedScrollBehavior()` and attaches its `nestedScrollConnection` to the vertically scrolling content, but does not provide that behavior to the app bar. Therefore, do not assume that using `TopNavBarComponent` alone wires a pinned app-bar scroll interaction; scroll coordination must be handled by the surrounding screen if needed. ([`TopNavBarComponent.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt#L30-L83), [`TopNavBarComponent.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt#L87-L129))

The helper `pinnedScrollBehavior()` creates the toolbar library's `ToolbarPinnedScrollBehavior`, whose nested-scroll connection updates the toolbar state's content offset and whose `isPinned` flag is true. This is the toolbar behavior API, not an argument exposed by `TopNavBarComponent`. By contrast, the separate `ToolbarComponent` explicitly accepts an `IToolbarScrollBehavior`; its preview passes the behavior to that component and attaches its connection to the scrolling list. See [Toolbar](../toolbar/Toolbar.md) for that component. ([`Utils.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/utils/Utils.kt#L41-L47), [`ToolbarPinnedScrollBehavior.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarPinnedScrollBehavior.kt#L13-L43), [`ToolbarComponent.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L49-L64), [`ToolbarComponent.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L613-L645))

The built-in back and close controls are `IconButtonComponent` instances, which expose the supplied content description on the icon and invoke their callback from the button's click handler when enabled. ([`IconButtonComponent.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/icon/IconButtonComponent.kt#L23-L74))
