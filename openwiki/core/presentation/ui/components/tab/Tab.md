---
type: UI component
title: Tabs
description: Explains how the enum-keyed tab component maps styles to tabs, remembers an internal selection index, and renders content for the selected enum value. Clarifies that `currentTab` initializes selection rather than controlling it after composition.
tags: [presentation, ui, compose, tabs]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-3aa637354036e1b9ec7e023c
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/tab/model/TabStyle.kt
  - id: openwiki-source-07ed30ace9046a7ad4bcc625
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/tab/TabComponent.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Tabs

`TabComponent` renders a tab row from an enum-keyed map of styles and invokes a content lambda with the enum value for the selected tab. Its selection is held internally as an index: `currentTab` supplies the initial index, while later clicks update the remembered index. The containing `Column` is marked as a semantics traversal group. See the [tab implementation](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/tab/TabComponent.kt) and [style model](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/tab/model/TabStyle.kt).

## Style choices

Each map value is a `TabStyleType`: `IconText` supplies both an icon resource and text, `Icon` supplies only an icon, and `Text` supplies only text. The component conditionally renders the supplied text and icon; selected labels and icons use the theme accent color, while unselected ones use the primary content color. Text uses the theme's medium body style, and icons use the themed 24 dp target size. [Theme](../../theme/Theme.md) provides the palette, typography, and dimensions used here.

## Selection and content flow

The component caches `tabs.keys.toList()` with `remember(key1 = tabs)` for the displayed row order. On first composition, it finds `currentTab` in `tabs.keys` and stores that index with `remember`. Clicking a tab changes the remembered index. Content lookup reads `tabs.keys.elementAt(selectedTab)`, so the lambda receives an enum key rather than the style or index.

```mermaid
flowchart TD
    A["tabs map"] --> B["remember ordered key snapshot"]
    C["currentTab on first composition"] --> D["initialize remembered selected index"]
    B --> E["render tab row from keys and styles"]
    D --> E
    E --> F["click updates selected index"]
    F --> E
    E --> G["resolve key at selected index"]
    G --> H["invoke content with enum key"]
```

This diagram shows initialization, click-driven selection, and key-based content dispatch.

`currentTab` is therefore an initial value, not a continuously observed selection input: changing it later does not itself reset the remembered index. Selection is stored by position rather than by enum identity, so a change in key ordering can associate the retained index with a different key. Because the row uses a remembered key-list snapshot while content lookup reads `tabs.keys` directly, those two mappings can also diverge if the map changes. Keep the map and its key ordering stable while this composable is retained. Also keep `currentTab` in a non-empty `tabs` map: initialization uses `indexOf`, and content lookup uses `elementAt` at the resulting selected index.

The tab row and its indicator reflect the internal selected index. There is no selection callback parameter; use the `content` lambda to render the selected tab's body. For an example of composing content by enum value, see the [tab recipe](recipe.md).
