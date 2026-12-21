---
type: concept
title: Button Recipes
description: Practical Compose examples for block, icon-only, and inline hyperlink buttons. Shows supported style and size arguments, click handling, and accessibility details for disabled controls and icon labels.
tags: [presentation, ui-components, buttons, compose, accessibility]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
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
  - id: openwiki-source-cc7ac34383fd62b287b50f60
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/checkbox/CheckboxComponent.kt
  - id: openwiki-source-6ca0c45addf0b6ca6953d9b1
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/AccessibilityUtils.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Button Recipes

Use a block button for a labeled action, an icon button when the action is best represented by a single symbol, and a hyperlink button for clickable phrases within a sentence. All examples below use the component APIs directly; wrap them in the app's normal theme so their semantic sizes and palette-backed styles resolve correctly. For the API overview, see [Buttons](Button.md).

## Labeled block action

Choose `Primary`, `Secondary`, or `Tertiary` for the action's visual hierarchy, and `Small`, `Medium`, or `Large` for the preset size. This example uses a primary, medium action and keeps its enabled state tied to whether the caller can continue:

```kotlin
BlockButtonComponent(
    modifier = Modifier,
    blockButtonStyleType = BlockButtonStyleType.Primary,
    blockButtonSizeType = BlockButtonSizeType.Medium,
    text = "Continue",
    leadingIcon = null,
    trailingIcon = null,
    enabled = canContinue,
    accessibilityState = AccessibilityState.Click(
        disabledReason = "Complete the required fields before continuing"
    ),
    onClick = { continueFlow() }
)
```

Supply a useful disabled reason even when the button is currently enabled, so the state has meaningful text if the condition changes. The visible `text` supplies the label; optional leading and trailing icons are decorative, so they do not need separate descriptions. The component merges descendant semantics and marks a disabled block button with the provided reason. Its click callback is guarded by `enabled`.

## Icon-only action

An icon-only control needs an accessible name that explains its action. This secondary, small example uses an actual drawable resource and passes a concise description to `contentDescription`:

```kotlin
IconButtonComponent(
    modifier = Modifier,
    iconButtonStyleType = IconButtonStyleType.Secondary,
    iconButtonSizeType = IconButtonSizeType.Small,
    icon = android.R.drawable.star_on,
    enabled = canSave,
    accessibilityState = AccessibilityState.Click(
        disabledReason = "Saving is unavailable right now"
    ),
    contentDescription = "Save item",
    onClick = { saveItem() }
)
```

Use a description that names the action or purpose, not just the image (for example, “Save item” rather than “Star”). The component passes `contentDescription` to the icon, merges semantics, and exposes the disabled reason when `enabled` is false. Its callback only runs while enabled.

## Inline links in text

Map each exact visible phrase to a `HyperlinkButtonType`, then handle the returned type in `onClick`. In this example, the caller executes the stored action and decides how to open a URL; `HyperlinkButtonComponent` only reports which link was selected.

```kotlin
HyperlinkButtonComponent(
    modifier = Modifier,
    text = "Read the Privacy policy or Contact support.",
    hyperlinks = mapOf(
        "Privacy policy" to HyperlinkButtonType.Url(
            url = URL("https://example.com/privacy")
        ),
        "Contact support" to HyperlinkButtonType.Action {
            openSupport()
        }
    ),
    hyperlinkButtonSizeType = HyperlinkButtonSizeType.Small,
    onClick = { target ->
        when (target) {
            is HyperlinkButtonType.Action -> target.action()
            is HyperlinkButtonType.Url -> openUrl(target.url)
        }
    }
)
```

The phrases in `hyperlinks` must occur in the displayed `text` to become clickable; matching is case-sensitive and uses word boundaries, and longer keys are checked first when keys overlap. Unmatched text stays ordinary text. The component underlines matched phrases and uses interaction styling for focus, hover, and press. It has no `enabled` argument, so only include links that should be actionable. Use meaningful visible phrases as the link labels.

A production checkbox caller follows the same dispatch pattern: it records link completion before invoking an `Action` or launching a `Url` with `CustomTabsIntent`. Keep that kind of progress tracking and URL-opening policy in the caller; the hyperlink component does not choose either behavior.

```mermaid
sequenceDiagram
    actor User
    participant Component as HyperlinkButtonComponent
    participant Caller as onClick handler
    User->>Component: Select matched phrase
    Component->>Caller: onClick with Action or Url
    alt Action target
        Caller->>Caller: Invoke target.action()
    else Url target
        Caller->>Caller: Hand target.url to app URL handling
    end
```

This shows the click handoff: the component reports the selected link type, while the caller owns the action or URL behavior.

## Related guidance

For style behavior, size customization, and the complete accessibility contract, see [Buttons](Button.md). For theme-backed colors and typography, see [Theme recipes](../../theme/recipe.md).
