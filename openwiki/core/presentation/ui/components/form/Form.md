---
type: concept
title: Forms and Fields
description: Explains how FormState coordinates validation across Compose field states, how fields own values and errors, and how input, select, and multiselect components connect to their models.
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
  - id: openwiki-source-692dff9251780df5b686c4e8
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/date/RangeDateFieldComponent.kt
  - id: openwiki-source-0a64486a33b9ffa0df12cfb5
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/DateFieldFieldState.kt
  - id: openwiki-source-7a33cb26134743217a9f363b
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/otp/OtpFieldComponent.kt
  - id: openwiki-source-65f1b00d129b74596417d21d
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/password/PasswordFieldComponent.kt
  - id: openwiki-source-7d24b6c628e4702eebdff40d
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/RangeDateFieldFieldState.kt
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
  - id: openwiki-source-ae426fac9cc3aaed81933276
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/utils/Transform.kt
  - id: openwiki-source-8f325a7a6a15175bcd8afb11
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/validators/Validators.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Forms and Fields

Form fields use state objects as the model boundary between validation and Compose UI. A `FormState` holds field-state objects and aggregates their validation results; each field state owns its current value, validators, and error state. Components read and update those states, while `getData()` exposes a field's transformed value when a transform is configured.

## State ownership and validation flow

`FormState<T>` is initialized with a list of `BaseFieldState` instances. Calling `validate()` calls `validate()` on every listed field and returns true only when every result is true. It does not define a separate form-level value model or validation rules; values and errors remain on each field.

```mermaid
sequenceDiagram
    participant Caller
    participant Form as FormState
    participant Field as FieldState
    participant Rules as Validators
    Caller->>Form: validate()
    Form->>Field: validate() for each field
    Field->>Rules: evaluate configured validators
    Rules-->>Field: result and possible error
    Field-->>Form: field result
    Form-->>Caller: all field results
```

This shows validation aggregation: a field records its own failure, then the form combines field results.

`BaseFieldState<T>` stores the initial value, an optional `Transform<T>`, the configured `Validators<T>`, and Compose-observable `hasError` and `errorMessage` properties. Subclasses supply the mutable `value`, `change`, and `validate` operations. `setError()` sets both error properties; `clearError()` resets both. The base `getData()` returns `value` unchanged if it is null or has no transform, and otherwise returns `transform.transform(value)`. `Transform<T>` maps a `T` to a `T`, so it can normalize a value but does not change the field's data type. `FormState` has no aggregate `getData()` method: consumers read transformed values from individual field states.

A field's `change()` generally clears its existing error before setting the new value. Validation failure sets an error message. The validators are evaluated in list order, but the concrete states differ in whether they stop at the first failed validator: text and date states return immediately on a failed rule, whereas select and multiselect states collect rule results and then combine them. An unsupported validator for a given field type throws an exception rather than being ignored.

## Validator families

`Validators<T>` defines reusable rule types, but each field state supports only a subset. Choose rules according to the field's value type:

| Field state | Supported validators |
| --- | --- |
| `TextFieldState` | `Required`, `MinSize`, `MaxSize`, `MinValue`, `MaxValue`, `Equal`, `Email`, `Phone`, `Dni`, `Nie`, `Passport`, `Regex`, and `Custom` |
| `DateFieldFieldState` and `RangeDateFieldFieldState` | `Required`, `MinDate`, `MaxDate`, and `Custom` |
| `SelectFieldState` | `Required` and `Custom` |
| `MultiSelectFieldState` | `Required`, `MinSize`, `MaxSize`, and `Custom` |

Text value bounds operate on string length for `MinSize`/`MaxSize`, and numeric bounds require a numeric string for `MinValue`/`MaxValue`. A date's `MinDate` and `MaxDate` checks are strict (`after` and `before`); range-date validation compares the lower endpoint strictly after `MinDate` and the upper endpoint strictly before `MaxDate`. The date pickers use an inclusive selectable interval, so a boundary date can be selectable in the UI but fail validation when it equals the configured limit. A select's `Required` rule means its Boolean value must be true. For multiselect, `Required` means the selected list is nonempty, and size rules apply to the number of selected items.

`Custom` supplies a predicate and message for field-specific rules. The validators' declared types are broader than any one field's supported set, so a rule available in `Validators` is not automatically valid for every state class.

## Input fields

`TextFieldState` models a nullable `String`, while `DateFieldFieldState` models a nullable `Calendar` and `RangeDateFieldFieldState` models a nullable `Range<Calendar>`. These states take an initial value, transform, and typed validator list. Their `change()` operations clear errors before updating the state, and their inherited `getData()` applies the transform when the current value is non-null.

`TextFieldComponent` is bound directly to a `TextFieldState`: its displayed text comes from `state.value` (using an empty string when null). Without a custom `onValueChange`, edits call `state.change()`; supplying `onValueChange` replaces that default update path, so the caller is then responsible for synchronizing the model. For a nonblank value with an error, the component exposes accessibility error semantics; visual error styling and error supporting text are shown only when the field is not focused. Help and success messages are display options, not validators.

Other input renderers mostly reuse the same string model: amount, password, and OTP components accept `TextFieldState`. The password renderer delegates to `TextFieldComponent` with password-specific display and keyboard settings; OTP renders its own segmented input and requires a `MaxSize` validator to determine the length limit. Date and range-date components instead accept `DateFieldFieldState` or `RangeDateFieldFieldState`. Both render a read-only `TextFieldComponent` backed by a temporary display-only `TextFieldState`, then write a confirmed picker selection into the caller-owned date state with `change()`. The single-date component displays the formatted date in that temporary state; the range component displays formatted endpoints as prefix/suffix around a separator. Validation and transformed data therefore belong to the date state, not the display wrapper. See [DateFieldComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/date/DateFieldComponent.kt), [RangeDateFieldComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/date/RangeDateFieldComponent.kt), [AmountFieldComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/amount/AmountFieldComponent.kt), [PasswordFieldComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/password/PasswordFieldComponent.kt), and [OtpFieldComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/otp/OtpFieldComponent.kt).

## Select and multiselect models

`SelectFieldState` represents a single Boolean selection with no transform. Checkbox, chip, and toggle renderers all accept this state. The checkbox reads its selected state from `state.getData()`. Its optional `onValueChange` callback is invoked when supplied, but when omitted the component's Elvis fallback creates a lambda without invoking it; ordinary toggles therefore do not call `state.change()` through that path. `ToggleComponent` has the same fallback behavior. Pass a handler that updates `SelectFieldState` so the model stays in sync. By contrast, `ChipComponent` calls `state.change()` when no callback is supplied. The hyperlink-checkbox variant separately sets the state to true after its links have all been clicked. See [CheckboxComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/checkbox/CheckboxComponent.kt), [ChipComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/chip/ChipComponent.kt), and [ToggleComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/toggle/ToggleComponent.kt).

`MultiSelectFieldState<T>` owns a mutable list of selected `T` values and has no transform. `change(item)` toggles membership, while `change(list)` replaces the contents of the current list. The checkbox, chip, and toggle multiselect renderers use `MultiSelectFieldState<SelectFieldState>`: each option is a child Boolean state paired with a presentation style, while the parent list tracks selected children. The components update both sides on selection and apply the first `MaxSize` validator as the UI limit; a limit of one is handled as single selection. See [MultiCheckboxComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/multiselect/checkbox/MultiCheckboxComponent.kt), [MultiChipComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/multiselect/chip/MultiChipComponent.kt), and [MultiToggleComponent](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/multiselect/toggle/MultiToggleComponent.kt).

For data extraction, a multiselect over `SelectFieldState` first returns the selected child states from the parent `getData()`. Map those child states through their own `getData()` when the consumer needs Boolean values rather than state objects.

## Related component docs

- [Amount component](../amount/Amount.md) for amount-related UI and model details.
