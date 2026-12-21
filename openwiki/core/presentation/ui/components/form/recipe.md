---
type: guide
title: Form Recipes
description: Construct form and field state, compose text, date, amount, select, and multiselect controls, and validate using their supported state APIs. Explains validator ordering, data extraction, and which controls render validation feedback.
tags: [forms, compose, validation, fields]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-cd3c593dba313174b9ce1ccd
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/BaseFieldState.kt
  - id: openwiki-source-99e5f3d3c5400ce76d2ffbf6
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/amount/AmountFieldComponent.kt
  - id: openwiki-source-cb23cbb0434663e36d41293d
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/date/DateFieldComponent.kt
  - id: openwiki-source-0a64486a33b9ffa0df12cfb5
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/DateFieldFieldState.kt
  - id: openwiki-source-a10afd7326203f411a0fdf81
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/text/TextAreaComponent.kt
  - id: openwiki-source-0482c1d1152970385a9c9dd3
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/text/TextFieldComponent.kt
  - id: openwiki-source-c15f627ed525284e76def680
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/TextFieldState.kt
  - id: openwiki-source-9daa537c6c6fb90afe86592b
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/multiselect/checkbox/MultiCheckboxComponent.kt
  - id: openwiki-source-2bf94f7fa07fbea5bf50b7b8
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/multiselect/chip/MultiChipComponent.kt
  - id: openwiki-source-7eeffd085737c909c3e19635
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/multiselect/MultiSelectFieldState.kt
  - id: openwiki-source-a1da564c7b588d71b6eb23d0
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/multiselect/toggle/MultiToggleComponent.kt
  - id: openwiki-source-cc7ac34383fd62b287b50f60
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/checkbox/CheckboxComponent.kt
  - id: openwiki-source-6046c58432e662747761a505
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/chip/ChipComponent.kt
  - id: openwiki-source-35694792a6b1e92a9c39c66f
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/SelectFieldState.kt
  - id: openwiki-source-f94ad8df32f8bfb35af5f259
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/toggle/ToggleComponent.kt
  - id: openwiki-source-81a0e8102d07a6b597052179
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/FormState.kt
  - id: openwiki-source-8f325a7a6a15175bcd8afb11
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/validators/Validators.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Form Recipes

The form API separates field state from Compose controls. A `FormState` owns an ordered list of `BaseFieldState` instances and delegates validation to them; controls read and update their respective states. This makes validation and error state available to the same field that renders the input. See [FormState](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/FormState.kt) and the broader [Form](Form.md) overview.

## Build form state and validate

Construct each field state with an initial value and its applicable validators, then pass the fields to `FormState`. A field's `validate()` returns a Boolean, and the form's `validate()` returns true only when every field validates. Validation is performed over the complete list; do not treat it as a short-circuiting first-error check.

```kotlin
val emailState = TextFieldState(
    initial = null,
    transform = { it.trim() },
    validators = listOf(
        Validators.Required("Enter an email address"),
        Validators.Email("Enter a valid email address")
    )
)

val formState = FormState(
    fields = listOf(emailState)
)

val isValid = formState.validate()
val submittedEmail = emailState.getData()
```

`BaseFieldState` keeps the current `value`, `hasError`, and `errorMessage`. Its `getData()` returns the value as-is when no transform is supplied or the value is null; otherwise it returns the transformed value. Validation operates on the current field value; a transform affects `getData()`, not the value validators inspect. A field's `change()` clears its existing error but does not itself rerun validation. The generic `setError()` and `clearError()` APIs can also explicitly set or reset the field feedback. See [BaseFieldState](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/BaseFieldState.kt).

```mermaid
flowchart TD
    control["Control calls change(value)"] --> reset["Clear field error"]
    reset --> update["Update field value"]
    submit["Call FormState.validate()"] --> fields["Validate each field"]
    fields --> result["Return true only if all fields pass"]
```

This flow shows the field-change and form-validation paths exposed by the state API.

## Connect text and amount inputs

`TextFieldComponent` takes a `TextFieldState`. Its default change handler calls `state.change(value)`; supplying `onValueChange` replaces that handler, so the custom callback must update state if the model should change. The component shows the error message when the field is not focused and has a nonblank value with an error; while focused it avoids displaying the error style. Help and success messages are optional display parameters, not validation rules. [TextFieldComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/text/TextFieldComponent.kt)

For amounts, reuse `TextFieldState` with `AmountFieldComponent`. The component applies numeric keyboard behavior and amount visual formatting, and updates state only for digit-only input; it also rejects input beginning with `0`. Choose the `fractionDigits` and `CurrencyType` for display, and define the state transform when retrieving the normalized amount with `getData()`.

```kotlin
val amountState = TextFieldState(
    initial = null,
    transform = { it.inputToAmount(fractionDigits = 2).toPlainString() },
    validators = listOf(Validators.Required("Enter an amount"))
)

AmountFieldComponent(
    modifier = Modifier,
    state = amountState,
    fractionDigits = 2,
    currencyType = CurrencyType.Custom(value = "USD"),
    placeholder = "Amount",
    enabled = true
)
```

In the amount control, the stored input is a digit string; use the transform to expose the decimal amount representation. Currency is rendered as a suffix, while the visual transformation handles the displayed amount formatting. See the [amount recipes](../amount/recipe.md) for related amount conventions.

## Use date state with the picker

`DateFieldFieldState` stores a nullable `Calendar`, accepts a transform and date validators, and updates through `change()`. The picker component takes this same state and writes the confirmed selection back to it. Its picker bounds are derived from the first `MinDate` and `MaxDate` validators when present; its fallback limits come from the Material date picker's year range. Note that validation is stricter than selection: `MinDate` requires `value.after(limit)` and `MaxDate` requires `value.before(limit)`, but the picker allows dates in the inclusive interval. A date exactly at either configured boundary may be selectable and still fail `validate()`.

```kotlin
val minDate = Calendar.getInstance().apply { add(Calendar.DAY_OF_MONTH, -1) }
val maxDate = Calendar.getInstance().apply { add(Calendar.DAY_OF_MONTH, 30) }

val dateState = DateFieldFieldState(
    initial = null,
    transform = { it },
    validators = listOf(
        Validators.Required("Choose a date"),
        Validators.MinDate(minDate, { "Date is too early" }),
        Validators.MaxDate(maxDate, { "Date is too late" })
    )
)

DateFieldComponent(
    modifier = Modifier,
    state = dateState,
    placeholder = "Date",
    enabled = true
)
```

## Use single-select and multiselect controls

`SelectFieldState` stores one Boolean, so `Required` means that the value must be `true`; it does not mean merely that a Boolean value exists. `CheckboxComponent`, `ChipComponent`, and `ToggleComponent` accept this state. For checkbox and toggle, pass an `onValueChange` callback that calls `state.change(value)`: their no-callback fallback constructs a lambda instead of invoking it, so it leaves the state unchanged. `ChipComponent` does update `state` when its callback is omitted.

```kotlin
val consentState = SelectFieldState(
    initial = false,
    validators = listOf(Validators.Required("Accept to continue"))
)

CheckboxComponent(
    modifier = Modifier,
    state = consentState,
    checkboxStyleType = CheckboxStyleType.Text(
        text = "I agree",
        description = "Required"
    ),
    accessibilityStateSelect = AccessibilityState.Select(
        selected = "Selected",
        notSelected = "Not selected"
    ),
    accessibilityStateClick = AccessibilityState.Click(
        disabledReason = "Unavailable"
    ),
    enabled = true,
    onValueChange = { consentState.change(it) }
)
```

`MultiSelectFieldState<T>` stores a mutable list, starts from a list of selected values, and has no transform. Its item-level `change(value)` toggles membership; `change(list)` replaces the selection. The provided multi-checkbox, multi-chip, and multi-toggle controls specifically take `MultiSelectFieldState<SelectFieldState>` plus a map from each child Boolean state to its style. This lets each option render using the single-select control while the parent list tracks selected options.

```kotlin
val optionA = SelectFieldState(initial = false, validators = emptyList())
val optionB = SelectFieldState(initial = false, validators = emptyList())
val choices = MultiSelectFieldState<SelectFieldState>(
    initial = emptyList(),
    validators = listOf(
        Validators.Required("Choose an option"),
        Validators.MaxSize(2) { "Select no more than two" }
    )
)

MultiCheckboxComponent(
    modifier = Modifier,
    state = choices,
    items = mapOf(
        optionA to CheckboxStyleType.Text("Option A", "First option"),
        optionB to CheckboxStyleType.Text("Option B", "Second option")
    ),
    accessibilityStateSelect = AccessibilityState.Select(
        selected = "Selected",
        notSelected = "Not selected"
    ),
    accessibilityStateClick = AccessibilityState.Click(
        disabledReason = "Selection limit reached"
    ),
    columnCount = 2,
    enabled = true
)

val selectedOptions = choices.getData().orEmpty().map { it.getData() }
```

The multi-checkbox, multi-chip, and multi-toggle composables use the first `MaxSize` validator as an interaction limit, disable further unselected options when that limit is reached, and treat a limit of one as single selection by clearing the previous child selection. `Required` and size rules still run during validation, so interaction limits are not a substitute for calling `validate()`. See [SelectFieldState](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/SelectFieldState.kt) and [MultiSelectFieldState](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/multiselect/MultiSelectFieldState.kt).

## Know what validation supports and displays

Validator classes are not universally applicable. Text fields support required, size and numeric bounds, equality, email/phone/identity patterns, regex, and custom predicates. Date fields support required, min/max date, and custom predicates. Select fields support required and custom predicates; multiselect supports required, min/max list size, and custom predicates. Each state throws for an unsupported validator type rather than silently ignoring it. A validator list may therefore only contain rules supported by its state type. In text state, `Required` checks nonempty content without trimming, size limits use string length, numeric limits require a numeric string, and `Equal` compares exact strings.

For nullable text and date fields, place `Required` before size/value/equality or date-bound rules. Their failed-rule paths build the message using `value!!`; if such a rule sees null before `Required` does, validation can throw rather than return `false`. `Required` first fails cleanly and stops that field's validator loop. See [TextFieldState](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/TextFieldState.kt) and [DateFieldFieldState](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/DateFieldFieldState.kt).

Text and date validation stop at the first failing rule. Select and multiselect evaluate their configured rules and combine the results, so multiple failed validators may update the stored error message in sequence. Field changes clear error state before storing new values. The shared `BaseFieldState` exposes `hasError` and `errorMessage`. [TextFieldComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/text/TextFieldComponent.kt) and [TextAreaComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/text/TextAreaComponent.kt) render these properties when the value is nonblank and the input is not focused, and expose the message through accessibility error semantics. `DateFieldComponent` renders a temporary `TextFieldState` with no validators, not the date state's `errorMessage`; select and multiselect controls likewise do not display their state's error properties. If those controls need visible validation feedback, render it from their own `hasError` and `errorMessage` after validation. See [theme recipes](../../theme/recipe.md) when customizing how the controls appear.
