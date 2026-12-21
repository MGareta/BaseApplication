---
type: concept
title: Compose UI Utilities
description: A guide to the shared Compose helpers for lifecycle-aware work, focus, keyboard visibility, conditional modifiers, numeric conversion, and interaction indications. Use it to understand each helper’s observable behavior and the constraints that matter when applying it.
tags: [compose, ui, lifecycle, accessibility, modifiers, formatting]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-730f75e1ea33225aec34ed87
    resource: repo://core/presentation/src/main/java/com/core/presentation/navigation/model/utils/NavigationGraphBuilderExtensions.kt
  - id: openwiki-source-1b30e3657a0ef2304252b44f
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/amount/AmountComponent.kt
  - id: openwiki-source-0253254addf75e1786030c7e
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/BottomNavBarComponent.kt
  - id: openwiki-source-1d183a442fe2d5e5a1dd52b2
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/model/BottomNavBarStyle.kt
  - id: openwiki-source-99e5f3d3c5400ce76d2ffbf6
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/amount/AmountFieldComponent.kt
  - id: openwiki-source-0482c1d1152970385a9c9dd3
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/text/TextFieldComponent.kt
  - id: openwiki-source-cc7ac34383fd62b287b50f60
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/checkbox/CheckboxComponent.kt
  - id: openwiki-source-f94ad8df32f8bfb35af5f259
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/toggle/ToggleComponent.kt
  - id: openwiki-source-9d3e5ca0878ac37096dc3a1a
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/list/NonLazyGridComponent.kt
  - id: openwiki-source-a019bfad3c4fadf2ce212991
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/stepper/StepperComponent.kt
  - id: openwiki-source-6ca0c45addf0b6ca6953d9b1
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/AccessibilityUtils.kt
  - id: openwiki-source-f5ace90654bb6a8f0a4c9efd
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/BorderIndication.kt
  - id: openwiki-source-3846d483f0f897d13b7ed69f
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/ComposeUtils.kt
  - id: openwiki-source-9c083d2620d164d5dad2dd79
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/Extensions.kt
  - id: openwiki-source-b4168defbb7d852bdf5a54c2
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/KeyboardUtils.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Compose UI Utilities

These utilities fill gaps around Compose lifecycle handling, focus and keyboard state, conditional modifier construction, layout conversion, and indication drawing. They are small reusable contracts rather than UI components; [Stepper](../components/stepper/Stepper.md) demonstrates the focus and conditional-modifier helpers, while [Form](../components/form/Form.md) uses layout and numeric helpers.

## Lifecycle-aware work

`ComposableLifecycle` uses `LifecycleStartEffect` with a supplied `LifecycleOwner` (defaulting to `LocalLifecycleOwner.current`) and optional keys. It invokes `onComposableStarted` when the lifecycle-start effect becomes active, then invokes `onComposableStopped` through `onStopOrDispose` when that effect stops or is disposed. Navigation graph construction uses this pair to forward lifecycle callbacks for screen, dialog, and bottom-sheet entries ([call sites](../../../../../core/presentation/src/main/java/com/core/presentation/navigation/model/utils/NavigationGraphBuilderExtensions.kt#L88-L184)). Use this when a composable needs paired start/stop work bound to its owner's lifecycle rather than just composition entry and exit.

`rememberFlowWithLifecycle` wraps a `Flow` with `flowWithLifecycle` and returns the remembered wrapper. Its default minimum active state is `Lifecycle.State.STARTED`; a caller can request a different state. The remembered value is keyed by the flow and lifecycle, not by `minActiveState`, so changing only that parameter while retaining the same flow and lifecycle does not recreate the wrapper.

```mermaid
flowchart TD
    A["Lifecycle reaches the start threshold"] --> B["LifecycleStartEffect runs"]
    B --> C["onComposableStarted callback"]
    C --> D["Lifecycle stops or effect is disposed"]
    D --> E["onComposableStopped via onStopOrDispose"]
```

This shows the paired callbacks managed by `ComposableLifecycle`; a later lifecycle start can activate the effect again if it remains in composition. ([implementation](../../../../../core/presentation/src/main/java/com/core/presentation/ui/utils/ComposeUtils.kt#L11-L29))

## Accessibility focus and keyboard visibility

`Modifier.accessibilityFocusTarget(key, requester, delayMillis)` installs a `LaunchedEffect` keyed by `key`: on each key change it clears current focus, waits for the requested delay (50 ms by default), and asks the `FocusRequester` for focus. The returned modifier attaches that requester and makes the target focusable. The stepper preview demonstrates the pattern by using `currentStep` as the key, so focus is requested again when the preview step changes. ([focus helper](../../../../../core/presentation/src/main/java/com/core/presentation/ui/utils/AccessibilityUtils.kt#L31-L53), [stepper preview](../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/stepper/StepperComponent.kt#L141-L151))

`isKeyboardOpenAsState()` remembers a Boolean state and observes global layout changes on `LocalView`. It estimates keyboard visibility from the difference between the root-view height and the visible window-frame bottom; a difference greater than 15% of the root height is considered open. The listener is removed when the composable effect is disposed. ([implementation](../../../../../core/presentation/src/main/java/com/core/presentation/ui/utils/KeyboardUtils.kt#L14-L39))

## Conditional and layout modifiers

The `thenOnTrue` / `thenOnFalse` helpers conditionally append a modifier; the Boolean `then` overload chooses one of two modifier-building lambdas. `thenOnNotNull` applies its block only for a present value, and nullable `then` chooses between required non-null and null callbacks. **Caution:** as implemented, `thenOnNull` also applies its block when the value is non-null: the nullable helper falls through to `onNull` when its missing `onNotNull` callback returns null. Do not rely on `thenOnNull` as a null-only branch unless this implementation is corrected. These functions are composable so their modifier-building blocks can call composable APIs. The stepper uses `thenOnFalse` to draw an outline only for unreached steps; the non-lazy grid adds collection-item semantics only for real cells, while checkbox and toggle rows add a border only when their style supplies one. ([implementation](../../../../../core/presentation/src/main/java/com/core/presentation/ui/utils/Extensions.kt#L20-L77), [stepper usage](../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/stepper/StepperComponent.kt#L88-L105), [grid usage](../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/list/NonLazyGridComponent.kt#L60-L70), [checkbox usage](../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/checkbox/CheckboxComponent.kt#L61-L78), [toggle usage](../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/select/toggle/ToggleComponent.kt#L55-L72))

`ignoreHorizontalParentPadding(horizontal)` adjusts measurement constraints by adding twice the requested horizontal distance to the maximum width, then places the measured content at the origin. It is a layout-level escape from the parent’s horizontal measure limit; it does not itself add padding or offset the content. Text-field supporting content uses it to extend beyond the field’s horizontal measure width. The density helpers `Dp.dpToPx()`, `Dp.dpToRoundPx()`, and `Float.pxToDp()` convert using the current composition’s `LocalDensity`. ([implementation](../../../../../core/presentation/src/main/java/com/core/presentation/ui/utils/Extensions.kt#L12-L18), [layout and conversion helpers](../../../../../core/presentation/src/main/java/com/core/presentation/ui/utils/Extensions.kt#L78-L99), [text-field usage](../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/text/TextFieldComponent.kt#L128-L144))

## Numeric conversion and formatting

`String.inputToAmount(fractionDigits)` treats a non-empty input as an integer unscaled amount and constructs `BigDecimal(BigInteger(input), fractionDigits)`; an empty string returns zero. Non-empty input must be accepted by `BigInteger`. The internal `Number?.splitByDecimalSeparator(...)` formats with the selected locale, fixes minimum and maximum fraction digits to the explicit value or the locale currency’s default (falling back to two), and uses `RoundingMode.DOWN` (toward zero). It also accepts a `positivePrefix`, applied to non-null values. The result contains the integer portion and a fractional portion that includes the locale decimal separator; if no separator is present, the second value is `null`. A null number is represented by dashes in both portions, with the fractional dash count based on the configured precision. The amount display component uses the splitter to render its integer and fractional spans; the input conversion appears in the amount-field preview’s state transform. ([implementation](../../../../../core/presentation/src/main/java/com/core/presentation/ui/utils/Extensions.kt#L101-L159), [amount display usage](../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/amount/AmountComponent.kt#L35-L80), [amount input example](../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/form/fields/input/amount/AmountFieldComponent.kt#L105-L119))

## Interaction indication

`BorderIndication` is an `IndicationNodeFactory` that collects press, hover, and focus interactions from its `InteractionSource` and invalidates drawing when those states change. A press draws a translucent black overlay; otherwise hover or focus draws the configured shape border and a lighter black overlay. Press takes precedence if states overlap, while no active interaction draws no extra indication. Its equality and hash code use the border color, stroke width, and shape, which makes these constructor settings the indication’s identity. Bottom-navigation tabs and actions pass this indication to their selectable/clickable modifiers. ([implementation](../../../../../core/presentation/src/main/java/com/core/presentation/ui/utils/BorderIndication.kt#L19-L120), [tab application](../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/BottomNavBarComponent.kt#L183-L200), [action application](../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/bottomnavbar/BottomNavBarComponent.kt#L268-L282))
