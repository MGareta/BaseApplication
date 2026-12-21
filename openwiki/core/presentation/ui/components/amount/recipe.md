---
type: UI recipe
title: Amount Recipes
description: Shows how to render nullable monetary values with AmountComponent, including size presets, locale-aware formatting, currency labels, fraction precision, and positive prefixes.
tags: [presentation, amounts, formatting, compose]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-1b30e3657a0ef2304252b44f
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/amount/AmountComponent.kt
  - id: openwiki-source-e4611e068e1e972a1631a743
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/amount/model/AmountSize.kt
  - id: openwiki-source-b7c51510e29416290307074c
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/amount/model/CurrencyType.kt
  - id: openwiki-source-9c083d2620d164d5dad2dd79
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/Extensions.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Amount Recipes

`AmountComponent` renders a nullable `android.icu.math.BigDecimal` with a selected text size and currency label. The examples below use `Locale` and `Currency` from Android ICU/Java APIs; call the composable from a Compose context.

## Render a localized amount

```kotlin
import android.icu.math.BigDecimal
import android.icu.util.Currency
import androidx.compose.ui.Modifier
import com.core.presentation.ui.components.amount.AmountComponent
import com.core.presentation.ui.components.amount.model.AmountSizeType
import com.core.presentation.ui.components.form.fields.input.amount.model.CurrencyType
import java.util.Locale

AmountComponent(
    modifier = Modifier,
    amountSizeType = AmountSizeType.Medium,
    amount = BigDecimal("1234.5"),
    fractionDigits = 2,
    positivePrefix = null,
    currencyType = CurrencyType.Code(
        value = Currency.getInstance(Locale.US)
    ),
    locale = Locale.US
)
```

This produces locale-formatted number text with two fraction digits and appends the currency code after a space (for this example, `1,234.50 USD`). The number locale and currency label are separate: `locale` controls numeric formatting, while `currencyType` supplies the text appended to it. If `locale` is omitted, the component uses `Locale.getDefault()`.

## Choose a size

Set `amountSizeType` to one of the built-in presets or provide both styles yourself:

| Choice | Integer style | Fraction style |
| --- | --- | --- |
| `AmountSizeType.Small` | `body.small` | `label.small` |
| `AmountSizeType.Medium` | `body.medium` | `label.small` |
| `AmountSizeType.Large` | `body.large` | `body.small` |
| `AmountSizeType.Custom(integerStyle, decimalStyle)` | Supplied `TextStyle` | Supplied `TextStyle` |

The fractional part is styled separately from the integer part. See [Amount Display](Amount.md) for how the component assembles the displayed text and applies the theme color.

## Set precision and add a positive prefix

```kotlin
AmountComponent(
    modifier = Modifier,
    amountSizeType = AmountSizeType.Large,
    amount = BigDecimal("1250.5"),
    fractionDigits = 2,
    positivePrefix = "+",
    currencyType = CurrencyType.Code(
        value = Currency.getInstance(Locale.GERMANY)
    ),
    locale = Locale.GERMANY
)
```

With these values, the number is formatted as `+1.250,50` and the component appends ` EUR`. A supplied `fractionDigits` sets both the formatter's minimum and maximum number of fraction digits, so it displays a fixed number of digits; the formatter uses `RoundingMode.DOWN`. A `positivePrefix` is the formatter's prefix for positive values. When `fractionDigits` is `null`, the formatter uses its currency's default fraction digits, falling back to 2 if unavailable. Use `0` to omit the fraction entirely.

## Render a nullable amount

Pass `null` when the amount is unavailable:

```kotlin
AmountComponent(
    modifier = Modifier,
    amountSizeType = AmountSizeType.Medium,
    amount = null,
    fractionDigits = 2,
    positivePrefix = null,
    currencyType = CurrencyType.Code(
        value = Currency.getInstance(Locale.GERMANY)
    ),
    locale = Locale.GERMANY
)
```

At two fraction digits and with the German locale, the visible placeholder is `---,-- EUR`. When `fractionDigits` is `null` or `0`, the component instead shows the integer placeholder and currency label without a fractional part. A null value also receives a localized accessibility `contentDescription` from the component.

## Select the currency label

`CurrencyType` offers three label sources:

- `CurrencyType.Symbol(currency)` uses `Currency.symbol`.
- `CurrencyType.Code(currency)` uses `Currency.currencyCode`.
- `CurrencyType.Custom("...")` uses the supplied string.

All three are appended after the formatted amount with a space; they do not choose the number's locale or fraction precision. For the API and rendering details, see [Amount Display](Amount.md), [AmountComponent.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/amount/AmountComponent.kt), [AmountSize.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/amount/model/AmountSize.kt), and [CurrencyType.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/amount/model/CurrencyType.kt).
