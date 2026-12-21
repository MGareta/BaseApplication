---
type: UI component recipe
title: Top Navigation Bar Recipes
description: Compose title-only, back, close, and custom-action top bars with the exact optional callback contract. Explains when built-in controls appear and where custom actions are placed.
tags: [Compose, top-navigation, UI-recipes, callbacks]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-b7996f28f1c33990f7cc5598
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/icon/IconButtonComponent.kt
  - id: openwiki-source-55d0dcf874e3c3880b388961
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Top Navigation Bar Recipes

`TopNavBarComponent` requires a `title`. Its `actions` argument is a list of composable slots and defaults to `emptyList()`. The built-in navigation callbacks are independently optional and have the exact types `onNavigateBack: (() -> Unit)? = null` and `onNavigateClose: (() -> Unit)? = null`. Leave a callback out (or pass `null`) to omit that control; passing `{}` is still a non-null callback, so it displays a control whose click does nothing.

## Title only

Omit both navigation callbacks and keep the default empty action list:

```kotlin
TopNavBarComponent(title = "Inbox")
```

## Back navigation

Supply the screen's existing `() -> Unit` handler as `onNavigateBack`:

```kotlin
TopNavBarComponent(
    title = "Details",
    onNavigateBack = onBack
)
```

The component provides the back icon button; callers provide only its callback.

## Close navigation

Supply a separate handler as `onNavigateClose` to show the close control without a back control:

```kotlin
TopNavBarComponent(
    title = "Edit profile",
    onNavigateClose = onClose
)
```

The two callbacks are independent. If a composition needs both built-in controls, pass both handlers; if it needs neither, omit both.

## Custom action (optionally with close)

Use `actions` for caller-owned composable content. Each slot is `@Composable () -> Unit`, not a plain click callback. For example, a standard Material 3 text button can be supplied as an action:

```kotlin
TopNavBarComponent(
    title = "Edit profile",
    actions = listOf<@Composable () -> Unit>({
        TextButton(onClick = onSave) {
            Text("Save")
        }
    }),
    onNavigateClose = onClose
)
```

This snippet assumes `onSave` and `onClose` are `() -> Unit` values in the surrounding composable and that `TextButton` and `Text` are imported from Material 3. Custom actions run in list order in the actions area; when `onNavigateClose` is non-null, the built-in close control follows them. Custom slots are not transformed into the built-in icon-button style or wired to either navigation callback.

## Built-in control behavior

The back and close controls are enabled, small, tertiary icon buttons with their respective built-in icons and accessibility descriptions. The component forwards each non-null navigation callback to its button's `onClick`; the icon-button component invokes that handler when enabled.

For the component API and implementation, see [TopNavBarComponent.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt) and [IconButtonComponent.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/icon/IconButtonComponent.kt). See also the [top navigation bar overview](TopNavBar.md) and [toolbar recipes](../toolbar/recipe.md) for neighboring patterns.
