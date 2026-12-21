---
type: UI component guide
title: Amount Display
description: Explains how `AmountComponent` formats and styles amount values, appends currency labels, and exposes null amounts to accessibility services. Covers locale-sensitive formatting and the shared currency and size models.
tags: [presentation, amounts, formatting, accessibility]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-1b30e3657a0ef2304252b44f
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/amount/AmountComponent.kt
  - id: openwiki-source-e4611e068e1e972a1631a743
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/amount/model/AmountSize.kt
  - id: openwiki-source-99e5f3d3c5400ce76d2ffbf6
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/amount/AmountFieldComponent.kt
  - id: openwiki-source-b7c51510e29416290307074c
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/amount/model/CurrencyType.kt
  - id: openwiki-source-9c083d2620d164d5dad2dd79
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/Extensions.kt
  - id: openwiki-source-af3f0101eba467e367f76d65
    resource: repo://core/presentation/src/main/res/values/strings.xml
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Amount Display

`AmountComponent` is the Compose renderer for a nullable amount. It formats the number according to a `Locale`, splits the integer and decimal text into separately styled spans, and appends the selected currency label. Its public display-size choices are `AmountSizeType.Small`, `Medium`, `Large`, and `Custom`; the amount-field currency model is `CurrencyType`. See [AmountComponent.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/amount/AmountComponent.kt), [AmountSize.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/amount/model/AmountSize.kt), and [CurrencyType.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/amount/model/CurrencyType.kt).

## Rendering and formatting flow

```mermaid
flowchart TD
    input["Amount, fractionDigits, prefix, and locale"] --> setup["Configure locale formatter"]
    setup --> nullCheck{"Amount is null?"}
    nullCheck -->|Yes| placeholders["Create dash placeholders"]
    nullCheck -->|No| format["Format and split number"]
    placeholders --> spans["Build styled text and append currency"]
    format --> spans
    spans --> output["Compose Text and add null accessibility description"]
```

This flow shows the formatter output and the subsequent text/accessibility assembly in `AmountComponent` and `splitByDecimalSeparator`.

`AmountComponent` defaults `locale` to `Locale.getDefault()` and delegates number formatting to `splitByDecimalSeparator`. The helper creates a locale-specific `NumberFormat`, sets minimum and maximum fraction digits to the explicit `fractionDigits` when supplied, or to the formatter's currency default (falling back to 2) otherwise, and uses `RoundingMode.DOWN`. It formats the number and splits at the locale's decimal separator; the decimal part retains that separator. A non-null `positivePrefix` is applied as the formatter's positive prefix.

For a null amount, the helper returns three dashes for the integer part and a locale decimal separator followed by one dash per configured maximum fraction digit. The component still adds the currency label. This placeholder string is visual output; the component also adds a localized `contentDescription` for a null amount.

## Integer, fraction, and currency styling

`AmountSizeType` selects the integer and decimal `TextStyle` pair. The presets resolve through the current theme's `LocalTypographies`: Small uses `body.small` for the integer and `label.small` for decimals; Medium uses `body.medium` and `label.small`; Large uses `body.large` and `body.small`. `Custom` supplies both styles directly. The resolved pair is remembered using both the size choice and current typographies as keys. See [Theme](../../theme/Theme.md) for the surrounding typography and palette context.

The integer part uses the integer style's line height, platform paragraph style, font family, and font size. Decimal text uses the decimal style's font family and font size. Both spans use the current primary content color from `LocalPalette`. When `fractionDigits` is `null` or `0`, the currency label is appended to the integer span. When it is greater than zero, the decimal span is used; the decimal text is appended only when nonblank, followed by a space and the currency label.

`CurrencyType` controls the label string rather than formatting the number: `Symbol` takes `Currency.symbol`, `Code` takes `Currency.currencyCode`, and `Custom` takes its supplied string. The component appends that label after the amount with a space. Locale-sensitive number formatting and currency-label selection are therefore separate concerns.

## Null accessibility semantics

When `amount` is null, `AmountComponent` sets the Compose `contentDescription` semantic to the localized `R.string.accessibility_amount_empty` value; its default English resource text is “Amount not available” ([`strings.xml`](../../../../../../core/presentation/src/main/res/values/strings.xml#L16)). Non-null amounts do not receive this override from the component. Keep the placeholder display and its accessibility description in sync when changing null-amount behavior.

## Shared amount-field models

`CurrencyType` lives with the amount input field models and is accepted by both `AmountFieldComponent` and `AmountComponent`. The input field resolves it to a suffix next to the editable value, while the display component appends its currency string to the formatted amount. `AmountSizeType`, in contrast, belongs to the display component and selects its integer and decimal styles. For field composition and validation context, see [Form](../form/Form.md); for formatting utilities, see [UI utilities](../../utils/UiUtils.md). The [amount recipe](recipe.md) provides usage context.
