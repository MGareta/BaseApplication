---
type: usage recipe
title: Stepper Recipes
description: Define ordered enum steps, render content for the current step, and move through the flow with controlled state. Apply the provided accessibility focus modifier to direct focus to the stepper when the current step changes.
tags: [stepper, compose, accessibility, ui-components]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-a019bfad3c4fadf2ce212991
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/stepper/StepperComponent.kt
  - id: openwiki-source-6ca0c45addf0b6ca6953d9b1
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/utils/AccessibilityUtils.kt
  - id: openwiki-source-af3f0101eba467e367f76d65
    resource: repo://core/presentation/src/main/res/values/strings.xml
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Stepper Recipes

[`StepperComponent`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/stepper/StepperComponent.kt) is a controlled progress display: the caller owns the current enum value and supplies content for it. Keep the step list in the intended order, update the current value from your navigation controls, and render the matching screen in the content lambda.

## Define steps and render the current step

```kotlin
private enum class CheckoutStep {
    DETAILS,
    DELIVERY,
    REVIEW
}

@Composable
fun CheckoutFlow() {
    val steps = CheckoutStep.entries
    var currentStep by remember { mutableStateOf(CheckoutStep.DETAILS) }

    StepperComponent(
        modifier = Modifier,
        steps = steps,
        currentStep = currentStep
    ) { step ->
        when (step) {
            CheckoutStep.DETAILS -> DetailsScreen()
            CheckoutStep.DELIVERY -> DeliveryScreen()
            CheckoutStep.REVIEW -> ReviewScreen()
        }
    }
}
```

Pass every step in sequence and ensure `currentStep` is present in that list. The component derives the active position with `steps.indexOf(currentStep)`, so the supplied list—not the enum ordinal—determines the progress display. Segments through the current position are accented, the current segment is taller, and later segments are unfilled. If the current value is missing from `steps`, its index is `-1`: the description reports position `0`, no segment is reached, but the content lambda still receives that current value. The lambda does not choose or advance the next step for you.

Change the state in your own navigation action. For example, a next action can advance to the following entry only when one exists; the final-step policy (such as finishing or submitting) belongs to the flow:

```kotlin
val nextIndex = steps.indexOf(currentStep) + 1
if (nextIndex < steps.size) {
    currentStep = steps[nextIndex]
}
```

```mermaid
flowchart TD
    inputs["Caller supplies ordered steps and currentStep"] --> position["Stepper finds current position"]
    position --> render["Render progress and content for currentStep"]
    render -->|navigation action| decision{"Another step exists?"}
    decision -->|yes| update["Caller updates currentStep"]
    update --> inputs
    decision -->|no| finish["Caller chooses final-step behavior"]
```
This flow shows that step advancement and final-step handling remain with the caller.

## Move accessibility focus when a step changes

If the flow should move focus to the stepper after a step transition, create and remember a `FocusRequester`, then add `accessibilityFocusTarget` to the stepper modifier with the changing step as its key:

```kotlin
val focusRequester = remember { FocusRequester() }

StepperComponent(
    modifier = Modifier.accessibilityFocusTarget(
        key = currentStep,
        requester = focusRequester
    ),
    steps = steps,
    currentStep = currentStep
) { step ->
    // Render the content for step.
}
```

[`accessibilityFocusTarget`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/utils/AccessibilityUtils.kt) makes the modifier focusable and associates the requester with it. Its effect runs on composition and whenever `key` changes: it clears existing focus, waits for `delayMillis` (50 ms by default), and requests focus. Use a changing key such as `currentStep` so a transition triggers the effect; the requester is for this focus behavior, not for step navigation.

## Built-in accessibility semantics

The stepper container is marked as a traversal group and receives a localized content description containing the current step’s one-based position and the total number of supplied steps. The default English string is “Step %1$d of %2$d, progress bar” ([string resource](../../../../../../core/presentation/src/main/res/values/strings.xml#L15)). Keep the enum list and current value synchronized so the spoken position reflects the visible flow. The component does not add navigation controls or step names to that description; provide meaningful labels and accessible behavior in the surrounding step content and controls.
