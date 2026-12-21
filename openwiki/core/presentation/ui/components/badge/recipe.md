---
type: usage recipe
title: Badge Recipes
description: Recipes for combining supported badge styles and sizes, including custom variants. Shows how to provide the required accessibility description for each badge.
tags: [badge, Compose, accessibility, presentation]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-400fcfb76ea571c119ddd8ad
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/badge/BadgeComponent.kt
  - id: openwiki-source-f8fb6ac3cb4a38bedfdd825b
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/badge/model/BadgeSize.kt
  - id: openwiki-source-0a43ff430363c2f805422aee
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/badge/model/BadgeStyle.kt
  - id: openwiki-source-6ca0c45addf0b6ca6953d9b1
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/AccessibilityUtils.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Badge Recipes

`BadgeComponent` combines a style and a size independently. Each of the four preset styles can be used with each of the three preset sizes:

| Style | Small | Medium | Large |
| --- | --- | --- | --- |
| `BadgeStyleType.Alert` | Supported | Supported | Supported |
| `BadgeStyleType.Inbox` | Supported | Supported | Supported |
| `BadgeStyleType.Info` | Supported | Supported | Supported |
| `BadgeStyleType.Notification` | Supported | Supported | Supported |

The preset sizes use the theme's `label.small`, `label.medium`, and `label.large` text styles. Preset style colors also come from the theme palette: Alert uses warning colors, Inbox accent-low/accent colors, Info info-low/info colors, and Notification accent/on-accent colors. See [Theme recipes](../../theme/recipe.md) for broader theme usage.

## Use a preset combination

Pass the chosen style and size separately. `accessibilityState` is required; provide a `Description` that conveys what the badge means, not just an ambiguous visual count or symbol.

```kotlin
BadgeComponent(
    modifier = Modifier,
    badgeStyleType = BadgeStyleType.Notification,
    badgeSizeType = BadgeSizeType.Small,
    text = "1",
    accessibilityState = AccessibilityState.Description(
        description = "1 unread notification"
    )
)
```

The component uses `text` for its visible label (`null` is rendered as an empty string) and places `accessibilityState.description` in the Compose text semantics; the accessible wording is supplied independently, not inferred from the visible label. Its `CircleShape` background becomes pill-shaped when measured content is wider than its height. The layout uses the greater of measured width and height and centers the content horizontally when it expands the width; the size is content-derived rather than fixed.

## Customize a style or size

For a custom color pair, supply both background and content colors:

```kotlin
badgeStyleType = BadgeStyleType.Custom(
    backgroundColor = backgroundColor,
    contentColor = contentColor
)
```

For a custom size, provide the `TextStyle` to use:

```kotlin
badgeSizeType = BadgeSizeType.Custom(textStyle = textStyle)
```

Either custom option can be paired with a preset or custom value of the other type. Keep foreground and background colors distinguishable and keep the accessibility description meaningful for custom labels as well.
