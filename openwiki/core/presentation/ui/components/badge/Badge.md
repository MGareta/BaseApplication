---
type: UI component
title: Badges
description: Describes the badge component’s palette-based styles, typography sizes, circular-to-pill sizing behavior, nullable label handling, and accessibility description semantics.
tags: [presentation, UI, badge, accessibility]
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

# Badges

`BadgeComponent` is a compact label whose background and content colors are selected independently from its typography. Its visible text, shape sizing, and accessibility description are controlled separately; in particular, the description is not inferred from the visible label. See the [badge implementation](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/badge/BadgeComponent.kt#L21-L72).

## Styles and sizes

The built-in styles use paired colors from the active theme palette:

| Style | Background | Content |
| --- | --- | --- |
| `Alert` | `backgroundPalette.warningLow` | `contentPalette.warning` |
| `Inbox` | `backgroundPalette.accentLow` | `contentPalette.accent` |
| `Info` | `backgroundPalette.infoLow` | `contentPalette.info` |
| `Notification` | `backgroundPalette.accent` | `contentPalette.onAccent` |

`Custom` accepts an explicit background and content color. These choices are resolved by `rememberBadgeStyle` against the current palette; built-in styles therefore follow the active theme. See the [style model](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/badge/model/BadgeStyle.kt#L10-L56).

`Small`, `Medium`, and `Large` select the corresponding `label.small`, `label.medium`, and `label.large` typography from the active theme. `Custom` takes a `TextStyle` directly. This API changes text styling, not a fixed badge dimension: the component derives its dimensions from measured text and padding. See the [size model](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/badge/model/BadgeSize.kt#L10-L45).

## Shape and sizing

The component paints a `CircleShape` background and measures the padded text. Its custom layout keeps the measured height and sets width to the greater of measured width and height, centering the measured content horizontally when the width is expanded. A short label therefore has a circular footprint; wider measured content makes the background pill-shaped. The component does not declare a fixed badge width: its width is calculated from the measured child and height. Horizontal padding is `space4` from `LocalDimensions`. See the [layout and padding implementation](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/badge/BadgeComponent.kt#L40-L78).

## Text and accessibility

`text` is nullable, and `null` is rendered as an empty string ([component implementation](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/badge/BadgeComponent.kt#L76-L78)). The component still applies its style, padding, background, and semantics when the visible label is empty.

Pass `AccessibilityState.Description` with a meaningful description for assistive technology. `BadgeComponent` assigns that description as the semantics `text` value using an `AnnotatedString`; it does not derive the semantics value from `text`, so callers provide the accessible wording independently of the visible count or label. The preview illustrates this separation by pairing visible `"1"` with description `"100 left"`. The description state is defined in [AccessibilityUtils.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/utils/AccessibilityUtils.kt#L22-L33), and applied in the [component](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/badge/BadgeComponent.kt#L65-L71); the example is in the [preview](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/badge/BadgeComponent.kt#L83-L96).
