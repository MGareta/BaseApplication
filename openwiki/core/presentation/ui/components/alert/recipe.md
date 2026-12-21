---
type: UI recipe
title: Alert Recipes
description: Practical Compose recipes for the top-trigger, inline-message, and modal alert families, using the supported palette styles, optional slots, and caller-managed dismissal.
tags: [alerts, Compose, presentation, recipes]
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
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Alert Recipes

`AlertComponent` combines a presentation family with a semantic color style. Choose a family for placement and dismissal behavior, then choose a style independently. The component requires a `title`; `text` and `content` are optional. See [Alerts](Alert.md) for the component overview and [AlertComponent.kt](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L47-L84) for its shared signature and family dispatch.

## Choose a style

`AlertStyleType` supports these palette-backed variants:

| Style | Background token | Foreground token | Border token |
| --- | --- | --- | --- |
| `AlertStyleType.Warning` | `warningLow` | `warning` | `error` |
| `AlertStyleType.Info` | `infoLow` | `info` | `error` |
| `AlertStyleType.Success` | `successLow` | `success` | `error` |
| `AlertStyleType.Error` | `errorLow` | `error` | `error` |

The background and foreground use the matching semantic palette family; the border currently uses `borderPalette.error` for all four styles. Style and family are separate inputs, so any of these styles can be paired with any alert family. ([Style mapping](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/model/AlertStyle.kt#L10-L56), [family dispatch](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L47-L84))

## Top-trigger notice

Use `TopTrigger` for a dialog aligned at the top. Its `onDismiss` callback is invoked for dialog dismissal and for the built-in close control. Keep the alert in composition only while the caller's state says it should be shown:

```kotlin
@Composable
fun SaveNotice(onOpenSettings: () -> Unit) {
    var visible by remember { mutableStateOf(true) }

    if (visible) {
        AlertComponent(
            modifier = Modifier,
            alertStyleType = AlertStyleType.Success,
            alertFamilyType = AlertFamilyType.TopTrigger(
                onDismiss = { visible = false }
            ),
            title = "Changes saved",
            text = "Your preferences are up to date.",
            content = {
                TextButton(onClick = onOpenSettings) {
                    Text("Review settings")
                }
            }
        )
    }
}
```

The optional `content` slot is a caller-provided composable, suitable for an action; the alert does not define that action's behavior. For a notice without supporting copy or an action, pass `text = null` and `content = null`.

## Inline message

`Message` renders in place rather than as a dialog. Its optional `trailingComponent` is caller-owned; it can provide a dismiss control, but the family itself has no `onDismiss` callback. This example uses a Material button in that slot and lets the caller remove the alert:

```kotlin
@Composable
fun InlineError(onDismiss: () -> Unit) {
    AlertComponent(
        modifier = Modifier,
        alertStyleType = AlertStyleType.Error,
        alertFamilyType = AlertFamilyType.Message(
            trailingComponent = {
                TextButton(onClick = onDismiss) {
                    Text("Dismiss")
                }
            }
        ),
        title = "Could not save",
        text = null,
        content = {
            Text("Check the value and try again.")
        }
    )
}
```

`trailingComponent` is placed after the title/text and `content` column. If no trailing control is needed, set it to `null`; `content` may also be `null`. ([Message model](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/model/AlertFamily.kt#L7-L19), [slot placement](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L208-L306))

## Bottom modal

Use `Modal` for a dialog aligned at the bottom. Its callback is shared by the dialog's dismissal request and built-in close control. The caller still owns visibility and any action behavior in `content`:

```kotlin
@Composable
fun DeletePrompt(onDelete: () -> Unit) {
    var visible by remember { mutableStateOf(true) }

    if (visible) {
        AlertComponent(
            modifier = Modifier,
            alertStyleType = AlertStyleType.Warning,
            alertFamilyType = AlertFamilyType.Modal(
                onDismiss = { visible = false }
            ),
            title = "Delete this item?",
            text = "This action cannot be undone.",
            content = {
                Row {
                    TextButton(onClick = { visible = false }) {
                        Text("Cancel")
                    }
                    Button(
                        onClick = {
                            onDelete()
                            visible = false
                        }
                    ) {
                        Text("Delete")
                    }
                }
            }
        )
    }
}
```

If the delete operation is asynchronous, only set `visible` to `false` at the point your application considers dismissal appropriate. The alert invokes the supplied callback; it does not change caller state itself. ([Modal renderer](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/alert/AlertComponent.kt#L308-L437))

The examples use Compose `remember`, `mutableStateOf`, `Modifier`, `Text`, `Row`, and Material buttons; import the corresponding Compose APIs in the file that contains them. For project button variants and sizing, see [Button Recipes](../button/recipe.md).
