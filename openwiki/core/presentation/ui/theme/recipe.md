---
type: usage recipe
title: Theme Recipes
description: Wrap Compose UI in `Theme` and read its palette, color, dimension, and typography locals from descendant composables. Explains what each local represents and how system appearance affects the provided semantic palette.
tags: [Compose, theme, UI, design system]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-a8f6f071ebaabf16a777b580
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt
  - id: openwiki-source-c6d5b218feefd64464a8d067
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/colors/blue/BlueColors.kt
  - id: openwiki-source-084aa007f2dc01113065a8d9
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/colors/Colors.kt
  - id: openwiki-source-7fb703cb4c16e983f097c8e5
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/Dimensions.kt
  - id: openwiki-source-874cbb250bcefc31253b44ad
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/DpDimensions.kt
  - id: openwiki-source-953b10fe019498977830ae46
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/space/SpaceDimensions.kt
  - id: openwiki-source-3849ebbf84a6f0c2df326662
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/background/base/BaseBackgroundPalette.kt
  - id: openwiki-source-bfa384872811da5e2e36ed8f
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/ColorsPalette.kt
  - id: openwiki-source-680e8bba24d38864326f1e16
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/content/base/BaseContentPalette.kt
  - id: openwiki-source-c42a9cf0d5d09701692a32e8
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/Theme.kt
  - id: openwiki-source-c9f53596ebef75359d5ce5ac
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/body/BodyTypographies.kt
  - id: openwiki-source-de680a649bd6ac118a244e3a
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/Typographies.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Theme Recipes

`Theme` installs the presentation design-system values in Compose's composition. Wrap the UI that needs them, then read the locals from a composable inside that wrapper. The locals are `LocalPalette`, `LocalColors`, `LocalDimensions`, and `LocalTypographies` ([theme implementation](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/Theme.kt)).

## Wrap content and read the locals

Keep local reads in a descendant composable, inside the content provided to `Theme`:

```kotlin
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import com.core.presentation.ui.theme.LocalColors
import com.core.presentation.ui.theme.LocalDimensions
import com.core.presentation.ui.theme.LocalPalette
import com.core.presentation.ui.theme.LocalTypographies
import com.core.presentation.ui.theme.Theme

@Composable
fun ThemedScreen() {
    Theme {
        ThemedScreenContent()
    }
}

@Composable
private fun ThemedScreenContent() {
    val palette = LocalPalette.current
    val colors = LocalColors.current
    val dimensions = LocalDimensions.current
    val typographies = LocalTypographies.current

    Column(
        modifier = Modifier
            .background(palette.backgroundPalette.base)
            .padding(dimensions.dp.space.space16)
    ) {
        Text(
            text = "Theme-backed content",
            style = typographies.body.medium,
            color = palette.contentPalette.primary
        )
        Text(text = "Named swatch", color = colors.blue.blue50)
    }
}
```

A component that calls `.current` must be composed beneath `Theme`: each local has an error-producing fallback when no provider is present. For an app-level integration example, [`BaseActivity`](../../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt) calls `Theme { ... }` around its navigation content.

## Choose the value for the job

- **`LocalPalette.current`** is the semantic palette. It groups colors into `backgroundPalette`, `borderPalette`, and `contentPalette`; use these roles for UI surfaces, outlines, and foreground content. `Theme` selects a light or dark palette and a contrast variant based on the system appearance.
- **`LocalColors.current`** is the fixed named-color set (`blue`, `gray`, `green`, `orange`, `red`, `turquoise`, `yellow`, plus `white` and `black`). Prefer the semantic palette for role-based UI colors; use a named color when the design calls for that specific hue.
- **`LocalDimensions.current`** groups reusable `dp`, `em`, and `sp` dimensions. Read the relevant group and token rather than embedding a repeated design-system value; for example, `BaseActivity` uses `LocalDimensions.current.dp.space.space16` for horizontal padding.
- **`LocalTypographies.current`** groups text styles under `body`, `display`, `label`, and `title`. Read the appropriate group for text styling rather than rebuilding the system's typography values in each screen.

The semantic palette follows system dark mode and contrast. Contrast values of `1.0` or higher select high contrast; values of at least `0.5` select medium contrast; lower values select default contrast. On Android API 34 and later, `Theme` listens for contrast changes; on earlier versions, the contrast value is `0f`, so the default variant is used. `LocalColors` supplies the named swatches rather than a dark/light or contrast variant. Typography is built from the dimensions and current contrast level.

`Theme` also provides `LocalDensity` with the current density but a `fontScale` of `1f`. That overrides inherited font scaling inside the themed subtree; account for this when expecting system text-size scaling.

For the component and token definitions, see [`ColorsPalette`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/palette/ColorsPalette.kt), [`Dimensions`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/Dimensions.kt), and [`Typographies`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/Typographies.kt).
