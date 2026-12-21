---
type: concept
title: Presentation Theme
description: Explains how Compose theme locals expose colors, palettes, dimensions, and typography, including system dark-mode and contrast resolution. Summarizes the token families, Inter font resources, and how presentation components consume the theme.
tags: [presentation, compose, theme, design-system]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-21cee3b568647480a85dcfd2
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/block/model/BlockButtonSize.kt
  - id: openwiki-source-84984a164d47b964cc075c06
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/block/model/BlockButtonStyle.kt
  - id: openwiki-source-084aa007f2dc01113065a8d9
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/colors/Colors.kt
  - id: openwiki-source-7fb703cb4c16e983f097c8e5
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/Dimensions.kt
  - id: openwiki-source-1521f22249296c43535167f7
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/border/BorderDimensions.kt
  - id: openwiki-source-874cbb250bcefc31253b44ad
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/DpDimensions.kt
  - id: openwiki-source-0db45834b42b7436d5b3dbc8
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/radius/RadiusDimensions.kt
  - id: openwiki-source-953b10fe019498977830ae46
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/space/SpaceDimensions.kt
  - id: openwiki-source-22adc76f24172bc1dcef901c
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/target/TargetDimensions.kt
  - id: openwiki-source-e60f51738531fadfaf0055a7
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/em/EmDimensions.kt
  - id: openwiki-source-c6bcc643716e9d1ea58ec174
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/sp/body/BodyDimensions.kt
  - id: openwiki-source-05be52a7ee154389851f65a1
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/sp/display/DisplayDimensions.kt
  - id: openwiki-source-af48a0c776422ed7d5e7a916
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/sp/label/LabelDimensions.kt
  - id: openwiki-source-1bc33a8a49b673bf0bb957af
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/sp/SpDimensions.kt
  - id: openwiki-source-1e148abaad484ea497c943a4
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/sp/title/TitleDimensions.kt
  - id: openwiki-source-3849ebbf84a6f0c2df326662
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/background/base/BaseBackgroundPalette.kt
  - id: openwiki-source-c955e599c4748a54261a3506
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/background/DarkBackgroundPalette.kt
  - id: openwiki-source-32aac9ace42e3821685a2dca
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/background/LightBackgroundPalette.kt
  - id: openwiki-source-8a3ea7b0e45fd3fe8df0b291
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/border/base/BaseBorderPalette.kt
  - id: openwiki-source-5af95aa9df88b96139ec93a5
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/border/DarkBorderPalette.kt
  - id: openwiki-source-553e69b7dbf6559d5ac0545a
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/border/LightBorderPalette.kt
  - id: openwiki-source-bfa384872811da5e2e36ed8f
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/ColorsPalette.kt
  - id: openwiki-source-680e8bba24d38864326f1e16
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/content/base/BaseContentPalette.kt
  - id: openwiki-source-1bfa18c29ea74f9ea6fdf781
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/content/DarkContentPalette.kt
  - id: openwiki-source-0bdae297755479eeb6c81412
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/palette/content/LightContentPalette.kt
  - id: openwiki-source-c42a9cf0d5d09701692a32e8
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/Theme.kt
  - id: openwiki-source-94c0f2afc239dc880998cc09
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/base/BaseTypography.kt
  - id: openwiki-source-c9f53596ebef75359d5ce5ac
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/body/BodyTypographies.kt
  - id: openwiki-source-7d00c552e0e1398bc3253723
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/display/DisplayTypographies.kt
  - id: openwiki-source-fe3362aa476e563226fffe5c
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/label/LabelTypographies.kt
  - id: openwiki-source-db96337e9bc65d9f3b7b2b87
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/title/TitleTypographies.kt
  - id: openwiki-source-de680a649bd6ac118a244e3a
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/Typographies.kt
  - id: openwiki-source-810680f30524ffecc1703fad
    resource: repo://core/presentation/src/main/res/font/inter_black.xml
  - id: openwiki-source-16b2cf6c10f65a51665d7e24
    resource: repo://core/presentation/src/main/res/font/inter_bold.xml
  - id: openwiki-source-44c09e919b48c6d31ab6b022
    resource: repo://core/presentation/src/main/res/font/inter_extrabold.xml
  - id: openwiki-source-6fb1cc6614839fd45decd2d4
    resource: repo://core/presentation/src/main/res/font/inter_medium.xml
  - id: openwiki-source-ab7aa68b273cb9fdeb5a5f8f
    resource: repo://core/presentation/src/main/res/font/inter_semibold.xml
  - id: openwiki-source-47f84f74b71ccd3a3536915b
    resource: repo://core/presentation/src/main/res/font/inter.xml
  - id: openwiki-source-d3fc3bfb61ab4beba1f0dcda
    resource: repo://core/presentation/src/main/res/values/font_certs.xml
  - id: openwiki-source-4eda50c6e989b93d46d2bd06
    resource: repo://core/presentation/src/main/res/values/preloaded_fonts.xml
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Presentation Theme

The presentation module’s `Theme` composable is the boundary that assembles the design tokens for Compose UI. It provides four design-token locals: `LocalPalette` for semantic background, border, and content colors; `LocalColors` for named color families and black/white; `LocalDimensions` for `dp`, `sp`, and `em` tokens; and `LocalTypographies` for body, display, label, and title styles. It also overrides `LocalDensity` for content inside the theme. The four token locals intentionally fail with an error if read outside a `Theme` provider, so theme-aware UI must be composed under `Theme`. See [`Theme.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/Theme.kt#L23-L88), [`Colors.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/colors/Colors.kt#L12-L24), [`Dimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/Dimensions.kt#L8-L13), and [`Typographies.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/Typographies.kt#L12-L40).

## System appearance and contrast selection

`Theme` reads dark-mode state from Compose’s `isSystemInDarkTheme()` and observes system contrast through `UiModeManager` on Android API 34 and later. Before API 34, contrast defaults to `0f`; on supported versions, a contrast-change listener updates the remembered value and is removed when its effect is disposed. The palette resolver combines appearance and contrast: values at least `1.0f` select high contrast, values at least `0.5f` select medium contrast, and lower values select default contrast, independently for light and dark palettes. The palette is remembered against both appearance and contrast; typography is rebuilt when contrast changes. The implementation and cleanup are in [`Theme.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/Theme.kt#L41-L135).

```mermaid
flowchart TD
    A["Read system dark mode"] --> G["Select light or dark palette family"]
    B["Read contrast or default to 0"] --> D{"Contrast level"}
    D -->|"at least 1.0"| H["High contrast"]
    D -->|"at least 0.5"| M["Medium contrast"]
    D -->|"below 0.5"| N["Default contrast"]
    H --> P["Resolve matching palette variant"]
    M --> P
    N --> P
    G --> P
    P --> F["Provide theme locals"]
```

The flow shows the appearance and contrast inputs selecting a light/dark palette variant before theme locals are provided.

## Token model

The theme separates semantic roles from reusable named colors. `ColorsPalette` groups background, border, and content roles, and each light and dark palette offers default, medium, and high contrast variants. Background roles cover base/surface, accent and low-emphasis status fills, overlay, and disabled; border roles cover subtle/standard, on-accent, active, error, and disabled; content roles cover primary/secondary, links, accent, status colors, and disabled/on-accent text. The concrete light and dark variants change these role colors for appearance and contrast. The palette contracts keep the roles stable across variants, so consumers can request (for example) `contentPalette.primary` or `borderPalette.disabled` without selecting a light/dark color themselves. `Colors` separately exposes blue, gray, green, orange, red, turquoise, and yellow families plus white and black. This division lets components choose a semantic role from the palette rather than infer a role from a raw hue. See [`ColorsPalette.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/palette/ColorsPalette.kt#L12-L69), [`BaseBackgroundPalette.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/palette/background/base/BaseBackgroundPalette.kt#L7-L18), [`BaseBorderPalette.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/palette/border/base/BaseBorderPalette.kt#L7-L14), [`BaseContentPalette.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/palette/content/base/BaseContentPalette.kt#L7-L18), [`LightBackgroundPalette.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/palette/background/LightBackgroundPalette.kt#L12-L65), [`DarkBackgroundPalette.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/palette/background/DarkBackgroundPalette.kt#L12-L65), [`LightBorderPalette.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/palette/border/LightBorderPalette.kt#L12-L48), [`DarkBorderPalette.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/palette/border/DarkBorderPalette.kt#L12-L48), [`LightContentPalette.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/palette/content/LightContentPalette.kt#L12-L66), [`DarkContentPalette.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/palette/content/DarkContentPalette.kt#L12-L66), and [`Colors.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/colors/Colors.kt#L12-L24).

`Dimensions` bundles `dp`, `sp`, and `em` scales. The `dp` scale groups border, radius, space, and target dimensions: borders are 0/1/2/3/8 dp, radii 4/8/16 dp, spaces 0/2/4/8/12/14/16/24/32/48/64/80/96 dp, and targets 24/40/48/56 dp. The `sp` scale groups body, display, label, and title sizes; `em` provides tight, normal, and relaxed line-height multipliers of `1.2`, `1.4`, and `1.5`. `Typographies` builds small, medium, and large styles in body, display, label, and title families from the size and line-height bundles plus the current contrast level. Body sizes are 14/16/18 sp, labels 12/14/16 sp, titles 20/24/28 sp, and display 32/40/48 sp. Body, display, and label weights/letter spacing switch at contrast `1.0`; titles use semi-bold below `0.5`, bold from `0.5`, and extra-bold from `1.0`. Line height is computed as font size multiplied by the selected `em` line-height multiplier. See [`Dimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/Dimensions.kt#L8-L13), [`DpDimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/DpDimensions.kt#L7-L14), [`BorderDimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/border/BorderDimensions.kt#L1-L11), [`RadiusDimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/radius/RadiusDimensions.kt#L1-L9), [`SpaceDimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/space/SpaceDimensions.kt#L1-L19), [`TargetDimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/target/TargetDimensions.kt#L1-L10), [`SpDimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/sp/SpDimensions.kt#L7-L14), [`BodyDimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/sp/body/BodyDimensions.kt#L1-L9), [`DisplayDimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/sp/display/DisplayDimensions.kt#L1-L9), [`LabelDimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/sp/label/LabelDimensions.kt#L1-L9), [`TitleDimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/sp/title/TitleDimensions.kt#L1-L11), [`EmDimensions.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/em/EmDimensions.kt#L7-L11), [`BodyTypographies.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/body/BodyTypographies.kt#L12-L54), [`DisplayTypographies.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/display/DisplayTypographies.kt#L12-L55), [`LabelTypographies.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/label/LabelTypographies.kt#L12-L55), [`TitleTypographies.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/title/TitleTypographies.kt#L12-L55), and [`BaseTypography.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/base/BaseTypography.kt#L43-L60).

`Theme` remembers the dimension and general-color bundles, while the palette is keyed to the selected appearance and contrast. Typography is keyed to contrast. It also provides a `Density` that preserves the ambient density but sets font scale to `1f`; therefore, text in this theme does not inherit the platform font-scale multiplier through `LocalDensity`. See [`Theme.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/Theme.kt#L45-L88).

## Fonts and component use

The Android font XML declares Inter through the Google Play services font provider, with resources for regular, medium, semi-bold, bold, extra-bold, and black weights. `BaseTypography` assembles these into a Compose `FontFamily`, maps each `FontWeight` to its matching resource, and builds styles with that family; line height is derived from font size and the selected `em` multiplier. `preloaded_fonts.xml` lists all six resources, and `font_certs.xml` supplies development and production provider certificate arrays. These are provider-backed font declarations rather than locally bundled font binaries. See [`BaseTypography.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/typographies/base/BaseTypography.kt#L25-L60), [`inter.xml`](../../../../../core/presentation/src/main/res/font/inter.xml#L1-L7), [`inter_medium.xml`](../../../../../core/presentation/src/main/res/font/inter_medium.xml#L1-L7), [`inter_semibold.xml`](../../../../../core/presentation/src/main/res/font/inter_semibold.xml#L1-L7), [`inter_bold.xml`](../../../../../core/presentation/src/main/res/font/inter_bold.xml#L1-L7), [`inter_extrabold.xml`](../../../../../core/presentation/src/main/res/font/inter_extrabold.xml#L1-L7), [`inter_black.xml`](../../../../../core/presentation/src/main/res/font/inter_black.xml#L1-L7), [`preloaded_fonts.xml`](../../../../../core/presentation/src/main/res/values/preloaded_fonts.xml#L1-L10), and [`font_certs.xml`](../../../../../core/presentation/src/main/res/values/font_certs.xml#L1-L17).

[`strings.xml`](../../../../../core/presentation/src/main/res/values/strings.xml#L3-L20) contains user-facing and accessibility strings (such as button labels and selection status), not theme tokens or font configuration, so it is not part of the theme model.

Theme-aware components depend on being composed under `Theme` to read its locals; they use the provided token roles directly rather than resolving system appearance themselves. For example, the block button style derives background, content, and border colors from `LocalPalette` and border widths from `LocalDimensions`, reacting to enabled and interaction states. Its size model combines target heights, spacing, padding, and body styles from `LocalDimensions` and `LocalTypographies`. This makes the theme the shared source for button appearance and sizing; see [`BlockButtonStyle.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/block/model/BlockButtonStyle.kt#L26-L179) and [`BlockButtonSize.kt`](../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/block/model/BlockButtonSize.kt#L31-L102). For component API and usage, see the [button component](../components/button/Button.md); for wider context, see the [presentation base](../../base/Base.md) and [theme recipe](recipe.md).
