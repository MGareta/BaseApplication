---
type: UI component concept
title: Stepper
description: Explains how StepperComponent derives visual and accessible progress from an enum-indexed steps list, renders caller-defined step content, and works alongside caller-managed controls and focus.
tags: [presentation, Compose, stepper, accessibility, forms]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-0e25faed01e9f6f8edc5f998
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/block/BlockButtonComponent.kt
  - id: openwiki-source-a019bfad3c4fadf2ce212991
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/stepper/StepperComponent.kt
  - id: openwiki-source-6ca0c45addf0b6ca6953d9b1
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/AccessibilityUtils.kt
  - id: openwiki-source-af3f0101eba467e367f76d65
    resource: repo://core/presentation/src/main/res/values/strings.xml
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Stepper

`StepperComponent` is a presentation-only progress indicator for a caller-managed sequence. The caller supplies an ordered `List<STEP>`, the `currentStep` enum value, and a composable content lambda; the stepper derives the indicator state and invokes the lambda with the current value. It does not own navigation state or choose the next step. See [StepperComponent.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/stepper/StepperComponent.kt).

## Progress and content

The component finds `currentStep` with `steps.indexOf(currentStep)` (memoized against both `steps` and `currentStep`). It draws one equally weighted segment per list entry: segments at or before the current index are accented, while later segments are transparent and bordered; the current segment is taller than the others. It then invokes `content(currentStep)`, leaving each step’s UI and any validation or navigation policy to its caller.

This means the `steps` list, not the enum declaration alone, defines the indicator’s sequence and total: the component searches the list for `currentStep` instead of deriving its position from the enum ordinal. Keep the list and `currentStep` consistent: if the current value is absent, `indexOf` yields `-1`, so no segment is considered reached and the accessible position is calculated as zero of the list size. The component does not validate this condition.

```mermaid
flowchart TD
    Owner["Caller supplies steps and currentStep"] --> Stepper["StepperComponent derives the index"]
    Stepper --> Visual["Render reached and upcoming segments"]
    Stepper --> A11y["Describe current position and total"]
    Stepper --> Content["Invoke content with currentStep"]
    Content --> Owner
```

This flow shows the stepper’s derived output and its caller-owned state boundary.

## Accessibility and focus

The whole stepper column is marked as a traversal group and receives a localized `accessibility_step` content description formatted with `currentStepIndex + 1` and `steps.size`. In the [English string resource](../../../../../../core/presentation/src/main/res/values/strings.xml#L15) the template is `Step %1$d of %2$d, progress bar`, so the indicator announces a one-based position and total; when `currentStep` is missing from `steps`, the arithmetic produces a position of zero rather than an error. The segment shapes themselves are visual progress, while the column carries the overall description.

`StepperComponent` does not request focus when the step changes. A caller can pass a modifier built with `Modifier.accessibilityFocusTarget(key, requester)`; in the preview, `currentStep` is used as the key. The helper clears existing focus when the key changes, waits for its configurable delay (50 ms by default), then requests focus on the modified, focusable element. Use this explicitly when the experience requires focus to move with step changes; it is not automatic stepper behavior. See [AccessibilityUtils.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/utils/AccessibilityUtils.kt).

## Pairing with a button

The stepper does not render navigation controls. Its preview composes [`BlockButtonComponent`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/block/BlockButtonComponent.kt) beside it and makes the preview’s `currentStep` mutable. The button callback calculates the next enum ordinal, checks that it remains within `PreviewSteps.entries`, and only then updates the value. That state change recomposes the stepper with the new current step; at the last preview step, the callback leaves the state unchanged.

`BlockButtonComponent` is reusable independently: callers choose its style and size, supply text and optional leading/trailing icons, an enabled flag, an accessibility disabled reason, and an `onClick` callback. Its button semantics merge descendants; when `enabled` is false it exposes the disabled reason as the state description and marks the semantics node disabled, while its click handler also guards the callback. Notably, it passes `enabled = true` to the underlying `OutlinedButton`, so the component’s own flag is enforced through its styling, semantics, and callback guard rather than that argument. A form or wizard should keep such navigation and any eligibility checks in its own state/logic, then pass the resulting current step and content to `StepperComponent`. For surrounding form context, see [Form](../form/Form.md); for stepper-specific design guidance, see [stepper recipe](recipe.md).
