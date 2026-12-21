---
type: concept
title: Buttons
description: Button APIs for block, icon-only, and inline hyperlink actions, including their theme-backed style and size options, interaction states, enabled behavior, and accessibility contracts.
tags: [presentation, ui-components, buttons, accessibility, compose]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-1d183a442fe2d5e5a1dd52b2
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/model/BottomNavBarStyle.kt
  - id: openwiki-source-0e25faed01e9f6f8edc5f998
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/block/BlockButtonComponent.kt
  - id: openwiki-source-21cee3b568647480a85dcfd2
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/block/model/BlockButtonSize.kt
  - id: openwiki-source-84984a164d47b964cc075c06
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/block/model/BlockButtonStyle.kt
  - id: openwiki-source-cf964016ec19c79096ac02fe
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/hyperlink/HyperlinkButtonComponent.kt
  - id: openwiki-source-1778a1e4cc16458aa2513875
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/hyperlink/model/HyperlinkButtonSize.kt
  - id: openwiki-source-b66b32d5dbd539e1e1135550
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/hyperlink/model/HyperlinkButtonType.kt
  - id: openwiki-source-b7996f28f1c33990f7cc5598
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/icon/IconButtonComponent.kt
  - id: openwiki-source-05e848d042475b120b939f88
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/icon/model/IconButtonSize.kt
  - id: openwiki-source-863764e34fccd0502cd449d9
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/icon/model/IconButtonStyle.kt
  - id: openwiki-source-22adc76f24172bc1dcef901c
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/dimensions/dp/target/TargetDimensions.kt
  - id: openwiki-source-6ca0c45addf0b6ca6953d9b1
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/AccessibilityUtils.kt
  - id: openwiki-source-f5ace90654bb6a8f0a4c9efd
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/BorderIndication.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Buttons

The button components provide three different interaction shapes: labeled block actions, icon-only actions, and links embedded in text. Block and icon buttons share the same primary, secondary, and tertiary style vocabulary, while hyperlink actions are styled inline matches in a text string. Their sizes and behavior come from theme-backed models: callers select semantic sizes or supply custom values, with block/icon buttons accepting custom dimensions and hyperlinks accepting a custom text style. See [Theme](../../theme/Theme.md) for the palette, dimensions, and typography that these models consume.

## Block and icon buttons

[`BlockButtonComponent`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/block/BlockButtonComponent.kt) takes a text label, optional leading and trailing drawable resource IDs, a `BlockButtonStyleType`, a `BlockButtonSizeType`, an `enabled` flag, a click callback, and an `AccessibilityState.Click` value. [`IconButtonComponent`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/icon/IconButtonComponent.kt) instead takes one drawable resource ID and a nullable `contentDescription`, plus its style/size selectors, enabled state, accessibility state, and callback.

Both style selectors offer `Primary`, `Secondary`, and `Tertiary`. Their built-in size options are `Small`, `Medium`, and `Large`; both also accept a `Custom` value. Block custom sizing carries `DpSize`, `PaddingValues`, inter-item spacing, and a `TextStyle`; icon custom sizing carries `DpSize` and `PaddingValues`.

The predefined block sizes use theme target heights of 40, 48, and 56 dp respectively, with unspecified width so the label/content determines the width. Small/medium/large use body small/medium/large typography. Their vertical padding is 8/12/16 dp; horizontal padding is 12/16/16 dp for primary/secondary, and zero for tertiary. The spacing between label and icon slots is 12/16/16 dp. The predefined icon sizes are square 40, 48, and 56 dp targets with 12, 12, and 16 dp of internal icon padding, respectively. These values are sourced from the theme's dimensions and typographies; custom options pass caller-supplied values through unchanged. See [`BlockButtonSizeType`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/block/model/BlockButtonSize.kt) and [`IconButtonSizeType`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/icon/model/IconButtonSize.kt).

## Style and interaction states

Block and icon style models use the same palette rules. Enabled primary buttons use the accent background and on-accent content. Enabled secondary buttons are transparent with accent content and an active border in their resting/pressed appearance. Enabled tertiary buttons are transparent with accent content and no resting/pressed border. Hover and focus add an on-accent border to all three styles; primary remains filled, while secondary and tertiary remain transparent. Pressing primary removes that border; pressing secondary keeps its active border; pressing tertiary has no border. Disabled primary and tertiary use disabled background/content without a border; disabled secondary stays transparent, uses disabled content, and has a disabled border.

Each block/icon component owns a remembered interaction source, and its style model observes hover, focus, and press interactions. Disabled state takes priority over hover, focus, or press; otherwise the style selection checks hover before focus and focus before press. These style rules are implemented in [`BlockButtonStyleType`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/block/model/BlockButtonStyle.kt) and [`IconButtonStyleType`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/icon/model/IconButtonStyle.kt).

```mermaid
flowchart TD
    Begin["Resolve style"] --> Disabled{"disabled?"}
    Disabled -- Yes --> DisabledStyle["Use disabled appearance"]
    Disabled -- No --> Hover{"hovered?"}
    Hover -- Yes --> HoverStyle["Use hover appearance"]
    Hover -- No --> Focus{"focused?"}
    Focus -- Yes --> FocusStyle["Use focus appearance"]
    Focus -- No --> Press{"pressed?"}
    Press -- Yes --> PressStyle["Use pressed appearance"]
    Press -- No --> RestStyle["Use resting appearance"]
```

This diagram shows the shared precedence used by the block and icon style resolvers; the actual colors and borders depend on the selected style.

Both components merge descendant semantics. When `enabled` is false, they mark the node disabled and set its state description to `accessibilityState.disabledReason`. The icon's `contentDescription` is passed to the icon for accessibility; block leading/trailing icons are decorative (`contentDescription = null`) while the text supplies the button label.

The icon button passes `enabled` to its underlying Compose button and also guards the callback. The block button sets the underlying `OutlinedButton` to `enabled = true`, applies disabled semantics itself, and guards its callback with the supplied `enabled` flag. In both cases the callback runs only when the component's `enabled` argument is true.

The separate [`BorderIndication`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/utils/BorderIndication.kt) helper draws a press overlay and a hover/focus outline with an overlay; it is not configured by these block or icon components. `BottomNavBarStyle` constructs this helper, while the buttons resolve their colors and borders through their own style models.

## Hyperlinks in text

[`HyperlinkButtonComponent`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/hyperlink/HyperlinkButtonComponent.kt) takes a text string, a map from visible phrase to `HyperlinkButtonType`, a size selector, and an `onClick` callback. If the map is empty, the component renders plain text. Otherwise it searches the text for map keys, preferring longer keys first and matching each key as a whole-word expression; each match becomes a clickable, underlined link span, and unmatched text remains ordinary text. The focused/hovered spans use accent styling, and pressed spans use the accent background with on-accent text.

[`HyperlinkButtonType`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/hyperlink/model/HyperlinkButtonType.kt) distinguishes `Action` (a stored `() -> Unit`) from `Url` (a `java.net.URL`). A matched span invokes the component's `onClick` with its corresponding type; it does not invoke an `Action`'s stored lambda or automatically open a `Url`. The consumer receives the type through `onClick` and owns what happens next. The component has no `enabled` parameter.

[`HyperlinkButtonSizeType`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/hyperlink/model/HyperlinkButtonSize.kt) offers `Small` and `Medium`, which use the theme's body small and body medium typography, plus `Custom(textStyle)` for a caller-provided `TextStyle`. Unlike block and icon sizing, this model selects text style only; it does not specify a button target size or padding.
