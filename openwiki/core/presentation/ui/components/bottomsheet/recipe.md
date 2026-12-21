---
type: UI recipe
title: Bottom Sheet Recipes
description: Shows how to compose `BottomSheetComponent`, use its state-aware content slot, choose a semantic style, and coordinate dismissal with the host.
tags: [Compose, Bottom sheets, SheetState, UI recipes]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-0cf78a6d6374c91a5eb8c322
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/utils/navigator/bottomSheet/BottomSheetHost.kt
  - id: openwiki-source-080875d54994ba50ebf4724e
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/utils/navigator/bottomSheet/BottomSheetNavigator.kt
  - id: openwiki-source-f9dc87a14feb4e6505487f30
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomsheet/BottomSheetComponent.kt
  - id: openwiki-source-1ebcd49c7bef92d70cbeae7c
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomsheet/model/BottomSheetStyle.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Bottom Sheet Recipes

[`BottomSheetComponent`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomsheet/BottomSheetComponent.kt) is a styled wrapper around Material 3 `ModalBottomSheet`. It owns the remembered `SheetState`; callers provide a title, optional text, optional content, style, and dismissal callback. The component has no `visible` parameter, so a host typically decides whether to compose it and updates that decision from `onDismiss`.

This recipe covers the styled composable. The navigation-backed [`BottomSheetHost`](../../../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/utils/navigator/bottomSheet/BottomSheetHost.kt) is a separate mechanism; see the [bottom-sheet overview](BottomSheet.md) when a sheet represents a navigation destination.

## Compose a sheet and dismiss it from content

The optional `content` slot receives the same `SheetState` used by the modal sheet. Use that state when a content action should hide the sheet, launching the suspend `hide()` operation in a coroutine. The host should also update its visibility state in `onDismiss`:

```kotlin
@Composable
fun DetailsSheetHost(showSheet: Boolean, onDismiss: () -> Unit) {
    val scope = rememberCoroutineScope()

    if (showSheet) {
        BottomSheetComponent(
            modifier = Modifier,
            bottomSheetStyleType = BottomSheetStyleType.Info,
            title = "Details",
            text = null,
            content = { sheetState ->
                TextButton(
                    onClick = {
                        scope.launch { sheetState.hide() }
                    }
                ) {
                    Text("Done")
                }
            },
            onDismiss = onDismiss,
        )
    }
}
```

In the host, make `onDismiss` clear or otherwise update the state that controls `showSheet`. If content does not need to control the sheet, omit it (`content = null`); the component still provides its own close button.

## Choose a semantic visual style

Set `bottomSheetStyleType` to one of `BottomSheetStyleType.Warning`, `Info`, `Success`, or `Error`. Each option resolves to a corresponding semantic icon, content color, and low-emphasis background from the current palette; choose the variant that matches the meaning of the message rather than styling these colors manually. The mapping is defined in [`BottomSheetStyle.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomsheet/model/BottomSheetStyle.kt).

The component lays out its close control and an icon/title row, then the optional body text and content slot. It supplies horizontal spacing through the sheet's window insets and disables Material 3's default drag handle, so provide the message and actions in the intended order through the component arguments and content slot.

## Understand dismissal paths

The wrapper passes `onDismiss` as `ModalBottomSheet.onDismissRequest` and also calls it when `SheetState` proposes a transition to `SheetValue.Hidden`; the `confirmValueChange` callback always returns `true`, so it does not block the transition. Its close button launches `hide()` in a coroutine. Content can do the same with its provided state, as in the example above. Keep the host callback safe to receive from the modal dismissal callback or a transition to hidden.

```mermaid
flowchart TD
    A["Host composes BottomSheetComponent"] --> B["ModalBottomSheet uses remembered SheetState"]
    B --> C{"How is dismissal requested?"}
    C --> D["Close button or slot content calls hide()"]
    D --> E["Hidden transition is accepted and onDismiss runs"]
    C --> F["Modal onDismissRequest"]
    F --> G["onDismiss runs"]
```

This flow shows the wrapper's two dismissal routes and the state-driven route used by its close button and optional content.
