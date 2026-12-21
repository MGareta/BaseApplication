---
type: UI recipe
title: Tab Recipes
description: Shows how to compose enum-keyed tabs using icon, text, or combined styles and render content for the selected enum value. Explains the component's initial-selection and ordering constraints.
tags: [presentation, ui, compose, tabs, recipe]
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

# Tab Recipes

`TabComponent` takes an enum-keyed `Map<TAB, TabStyleType>` and a composable content lambda. Use one map entry per tab: the enum key identifies the selection, and its `TabStyleType` supplies the tab's appearance. The component supports `IconText` (drawable resource and label), `Icon` (drawable resource only), and `Text` (label only). See [Tabs](Tab.md) for the component overview.

## Compose tabs and selected content

Use an ordered map so the visual tab order is explicit. In the example, each enum branch displays the body associated with that tab; replace the sample drawable and body content with app resources and composables.

```kotlin
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import com.core.presentation.ui.components.tab.TabComponent
import com.core.presentation.ui.components.tab.model.TabStyleType

private enum class LibraryTab {
    FEATURED,
    RECENT,
    SAVED
}

private val libraryTabStyles: Map<LibraryTab, TabStyleType> = linkedMapOf(
    LibraryTab.FEATURED to TabStyleType.IconText(
        icon = android.R.drawable.star_on,
        text = "Featured"
    ),
    LibraryTab.RECENT to TabStyleType.Text(
        text = "Recent"
    ),
    LibraryTab.SAVED to TabStyleType.Icon(
        icon = android.R.drawable.star_on
    )
)

@Composable
fun LibraryTabs() {
    TabComponent(
        modifier = Modifier,
        tabs = libraryTabStyles,
        currentTab = LibraryTab.FEATURED,
        content = { tab ->
            when (tab) {
                LibraryTab.FEATURED -> Text("Featured content")
                LibraryTab.RECENT -> Text("Recent content")
                LibraryTab.SAVED -> Text("Saved content")
            }
        }
    )
}
```

The `content` lambda receives the selected enum key, not the style or tab index. Use an exhaustive `when` to keep each selection's body associated with its corresponding key. The selected tab's label and icon use the theme accent color; unselected ones use the primary content color. For palette and typography context, see the [theme recipe](../../theme/recipe.md).

```mermaid
flowchart TD
    A["Ordered enum-to-style map"] --> B["Render tabs in key order"]
    C["currentTab on first composition"] --> D["Remember selected index"]
    D --> B
    B --> E["Click updates selected index"]
    E --> B
    E --> F["Resolve enum key at selected index"]
    A --> F
    F --> G["Render matching content branch"]
```

The flow shows how the map, remembered selected index, and enum-based content dispatch work together.

## Selection and map stability

`currentTab` initializes the component's remembered selection index; it does not continuously control selection after composition. Clicks update that internal index, and the component exposes no selection callback. Keep `tabs` non-empty and ensure `currentTab` is one of its keys, since the component uses the selected index to look up a key for the content lambda. Also keep the map's key order stable while the component is retained: selection is stored by position, so reordering keys can make the retained index refer to a different enum value.
