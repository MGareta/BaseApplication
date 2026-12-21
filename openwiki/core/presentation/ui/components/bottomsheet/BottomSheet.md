---
type: UI component
title: Bottom Sheets
description: Explains the Material 3 modal bottom-sheet wrapper, its style and state-aware content contract, and the separate Navigation3 overlay-scene integration.
tags: [Compose, Material 3, Bottom sheets, Navigation3]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-a8f6f071ebaabf16a777b580
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt
  - id: openwiki-source-417d8498d7a9d485e48f1230
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/entry/type/INavigationGraphBottomSheetEntry.kt
  - id: openwiki-source-f96123c650a78c26f62af83d
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/factory/NavigationGraphFactoryImpl.kt
  - id: openwiki-source-ea052543c1f7bb3f0c11e875
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/scenes/BottomSheetSceneStrategy.kt
  - id: openwiki-source-f9dc87a14feb4e6505487f30
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomsheet/BottomSheetComponent.kt
  - id: openwiki-source-1ebcd49c7bef92d70cbeae7c
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomsheet/model/BottomSheetStyle.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Bottom Sheets

The presentation layer has two related but distinct bottom-sheet mechanisms: [`BottomSheetComponent`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomsheet/BottomSheetComponent.kt) is a reusable, styled Material 3 UI wrapper; [`BottomSheetSceneStrategy`](../../../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/scenes/BottomSheetSceneStrategy.kt) adapts a Navigation3 back-stack entry into an overlay scene. The component is not itself the Navigation3 strategy, so use the mechanism that matches the host and navigation flow.

## Styled Material 3 component

`BottomSheetComponent` takes a `BottomSheetStyleType`, required title, optional body text, optional composable content, and an `onDismiss` callback. Its content slot receives the active Material 3 `SheetState` (`@Composable (SheetState) -> Unit`), allowing slot content to use the same state—for example, to hide the sheet after an action. The component remembers the modal sheet state and passes it to `ModalBottomSheet`.

The style contract in [`BottomSheetStyle.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomsheet/model/BottomSheetStyle.kt) has four semantic variants: `Warning`, `Info`, `Success`, and `Error`. Each resolves to a matching low-emphasis background color, semantic content color, and icon from the current palette. The resolved style is remembered against both the selected style type and palette. The wrapper supplies a close button, title row with the matching icon, optional body text, and then the content slot; it suppresses Material 3's drag handle and adds horizontal spacing to the default sheet insets.

Dismissal has two paths in the wrapper: `onDismiss` is used as `ModalBottomSheet.onDismissRequest`, and the sheet state's `confirmValueChange` calls it when a transition to `SheetValue.Hidden` is proposed. The confirmation always returns `true`, so it does not veto sheet-state changes. The close button launches `sheetState.hide()` in a coroutine; content can likewise act on the provided `SheetState`.

## Navigation3 overlay strategy

Navigation3 uses entry metadata, not `BottomSheetComponent`'s style API. The navigation graph factory attaches metadata from each [`INavigationEntryBottomSheet`](../../../../../../core/presentation/src/main/java/com/core/presentation/navigation3/model/entry/type/INavigationEntryBottomSheet.kt) using that entry's `ModalBottomSheetProperties`. `BaseActivity` installs a remembered `BottomSheetSceneStrategy` in `NavDisplay` before the dialog strategy. The helper `BottomSheetSceneStrategy.bottomSheet(...)` creates the metadata map, and the strategy checks the last back-stack entry for a value of `ModalBottomSheetProperties`. If it finds one, it builds a `BottomSheetScene` that keeps earlier entries beneath the sheet and renders the selected entry's `Content` inside Material 3 `ModalBottomSheet`. A dismiss request invokes the strategy scope's `onBack` callback; the scene documentation says navigation should pop the bottom-sheet entry when this callback runs. If the stack is empty or the last entry has no matching properties, the strategy returns `null` so another scene strategy can handle the entries.

```mermaid
flowchart TD
    A[INavigationEntryBottomSheet] --> B[Factory attaches sheet properties metadata]
    B --> C[NavDisplay runs the bottom-sheet strategy]
    C --> D{"Top entry has sheet metadata?"}
    D -->|No| E[Return null to strategy chain]
    D -->|Yes| F[Create overlay with earlier entries underneath]
    F --> G[Render entry Content in ModalBottomSheet]
    G --> H[Dismiss request calls onBack]
```

This flow shows how Navigation3 entry metadata selects an overlay scene, while an unmarked top entry is left for another scene strategy.

The separate [`INavigationGraphBottomSheetEntry`](../../../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/entry/type/INavigationGraphBottomSheetEntry.kt) contract belongs to the `NavHostController` navigation model: it exposes secure-flag and partial-expansion settings, start/stop lifecycle callbacks, and a composable `Render` method. It is distinct from both the styled `BottomSheetComponent` API and Navigation3's metadata-based entry strategy.
