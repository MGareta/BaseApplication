---
type: UI component
title: Alerts
description: AlertComponent provides palette-driven warning, info, success, and error styles across top-trigger, inline-message, and modal families. This page explains each family’s composition slots, dismissal contract, accessibility structure, and button dependencies.
tags: [alerts, Compose, presentation, accessibility]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-119b18e790c339454c1153f0
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt
  - id: openwiki-source-0c0f85883d2b308c05590a1e
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/alert/model/AlertFamily.kt
  - id: openwiki-source-ad4d9eb1e1326d344b968267
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/alert/model/AlertStyle.kt
  - id: openwiki-source-0e25faed01e9f6f8edc5f998
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/block/BlockButtonComponent.kt
  - id: openwiki-source-b7996f28f1c33990f7cc5598
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/button/icon/IconButtonComponent.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Alerts

`AlertComponent` is a shared Compose entry point for three presentation families and four semantic styles. Callers provide a title, optional text, and optional composable content; the selected family determines whether the alert is an inline message or a dialog, and which dismissal behavior it owns. See [AlertComponent.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L47-L84) and the [family model](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/model/AlertFamily.kt#L7-L19).

## Families and presentation

```mermaid
flowchart TD
    A[AlertComponent] --> B{AlertFamilyType}
    B --> C[TopTrigger]
    B --> D[Message]
    B --> E[Modal]
    C --> F[Dialog at top]
    D --> G[Inline alert row]
    E --> H[Dialog at bottom]
```

This diagram shows how the family selector chooses the alert presentation.

- **TopTrigger** renders a dialog aligned to the top of the window. It takes an `onDismiss` callback ([renderer](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L88-L206)).
- **Message** renders directly as a bordered alert row. Its optional `trailingComponent` is a caller-provided composable, not an alert-owned dismissal callback ([renderer](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L208-L306)).
- **Modal** renders a dialog aligned to the bottom of the window and takes an `onDismiss` callback ([renderer](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L308-L437)).

Both dialog families route `Dialog`'s `onDismissRequest` to the supplied callback and include a close `IconButtonComponent` that invokes the same callback. The inline message family has no built-in close or dismissal contract: supply a trailing component if the message needs a control. The callback does not remove the alert itself; the caller controls whether and when `AlertComponent` remains in composition.

## Style models

`AlertStyleType` supports `Warning`, `Info`, `Success`, and `Error`. The resolver reads `LocalPalette` and remembers the result by both style type and palette, so a palette change refreshes the style. Each style maps to its corresponding low-emphasis background and semantic content color; the semantic color is used for the title and leading icon, while optional body text uses the palette's primary content color. One implementation detail worth preserving during changes: all four variants currently use `borderPalette.error` as their border color, including Warning, Info, and Success.

See [AlertStyle.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/model/AlertStyle.kt#L10-L56) and [Theme](../../theme/Theme.md) for the palette context. Alert appearance and family are selected independently: the family controls presentation and the style controls colors.

## Composition slots and buttons

The shared `content` slot is nullable and is invoked in all three families: below the heading (and optional text) in a top-trigger or message, and in the body of a modal. `text` is also nullable; `title` is required. The message family additionally takes `trailingComponent`, placed after the text/content column. The alert treats both slots as caller-provided composables rather than defining a built-in action API ([slot declaration and dispatch](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L47-L84), [slot placement](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L164-L190), [message placement](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L262-L306), [modal placement](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L405-L430)).

The component uses `IconButtonComponent` internally for the top-trigger and modal close controls. Both are tertiary-style, enabled buttons with the accessible name `Close`; the top-trigger uses the small size and the modal uses the medium size. The alert supplies the close callback and label, while the shared icon-button component owns its standard button semantics and click handling ([IconButtonComponent.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/icon/IconButtonComponent.kt#L29-L83)). The message’s trailing slot is caller-owned. `BlockButtonComponent` is not wired into the alert implementation: previews demonstrate it as caller-provided content, and its `enabled`, `accessibilityState`, and `onClick` remain properties of the button invocation rather than the alert ([alert previews](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L439-L547), [BlockButtonComponent.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/button/block/BlockButtonComponent.kt#L36-L96)). Place such an action inside `content` when appropriate.

See [Button](../button/Button.md) for button behavior and styles. The [alert recipe](recipe.md) can provide usage guidance where applicable.

## Accessibility notes

The root content of each family is marked as a traversal group, and the text/content column is grouped for traversal in the top-trigger, message, and modal body. In the top-trigger and message, the title and optional text are placed in a merged-descendant semantics group. The leading icons are decorative (`contentDescription = null`). The dialog close buttons expose `Close`; the modal also sets the close button's traversal index to `1F` ([top-trigger semantics](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L120-L201), [message semantics](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L233-L300), [modal semantics](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L340-L425)).

The component groups traversal but does not set an alert role or live-region property in its semantics. If an alert requires announcement timing or specialized semantics, verify that requirement at the call site rather than assuming it is supplied here.

## Related guidance

- [Alert recipe](recipe.md)
- [Bottom sheets](../bottomsheet/BottomSheet.md)
- [Buttons](../button/Button.md)
- [Theme and palette](../../theme/Theme.md)
