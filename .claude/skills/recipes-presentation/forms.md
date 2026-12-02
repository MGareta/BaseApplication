# Forms

## Use when
Any screen has form fields (`[viewmodel]` and `[view]` tasks). The ownership is split: the viewmodel agent owns the field states, the view agent owns the `FormState` and the validation.

| Piece | Owner | Where |
|---|---|---|
| Field states (`TextFieldState`, date, select…) | viewmodel agent | `val`s of the `<Screen>UiModel` in `model/ui/` (VM-6) |
| `FormState` and validation | view agent | the stateless screen (V-F1) |
| Reading values and calling the manager | viewmodel agent | `handleUiEvents` on `Submit` |

## Steps
**UI model (viewmodel agent)**
1. Every `BaseFieldState` subclass is a `val` of the `<Screen>UiModel`, created by its default value; `UiState` keeps one default-initialised instance per screen. `Validators.Required` goes first in every validator list (V-K5).
2. The ViewModel declares **no** field and **no** `FormState`. On `Submit` it reads values with `viewState.value.<screen>.email.getData()` and calls the manager.
3. `copy` keeps the same field instances, so never recreate a field.
4. Server-side errors may be shown with `field.setError(message)` or a `UiState` message.

**Screen (view agent)**
1. A stateless screen takes its `<Screen>UiModel` as `state` plus `onEvent`; the entry passes `state.<screen>` from the collected `UiState`. Fields come from the UI model; the entry and screen never take them as separate parameters.
2. Build the `FormState` in the screen, wrapped in `remember` and keyed by the fields. Validate on the submit action and emit the event only if valid; do the same for the keyboard `onDone`.
3. Never create a field or a `FormState` in the ViewModel or entry.
4. Always pass `onValueChange` to `CheckboxComponent` and `ToggleComponent`, and show date-field errors with separate UI (V-K1, V-K2).

## Snippet
```kotlin
// model/ui/OrderFormUiModel.kt (viewmodel agent)
val email: TextFieldState = TextFieldState(
    initial = "",
    transform = Transform { it.trim().lowercase() },
    validators = listOf(Validators.Required("…"), …),   // Validators.Required first
)

// view/OrderFormScreen.kt (view agent)
val form = remember(state.email, state.password) { FormState<BaseFieldState<*>>(listOf(state.email, state.password)) }
// onClick = { if (form.validate()) onEvent(Event.Submit) }
```

**Wiring the fields in the screen** (the screen reads fields from `state`; `FormState` is built in the screen):
```kotlin
TextFieldComponent(Modifier.fillMaxWidth(), state = state.name, placeholder = "Name", enabled = true)
TextFieldComponent(
    Modifier.fillMaxWidth(), state = state.email, placeholder = "Email", enabled = true,
    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email, imeAction = ImeAction.Done),
)
DateFieldComponent(Modifier.fillMaxWidth(), state = state.birthDate, placeholder = "Birth date", enabled = true)
CheckboxComponent(
    modifier = Modifier, state = state.terms,
    checkboxStyleType = CheckboxStyleType.Text("I accept the terms", "Required to continue"),
    accessibilityStateSelect = AccessibilityState.Select("Accepted", "Not accepted"),
    accessibilityStateClick = AccessibilityState.Click(""),
    enabled = true,
    onValueChange = { state.terms.change(it) },        // REQUIRED: the default handler is broken (V-K1)
)
BlockButtonComponent(
    Modifier.fillMaxWidth(), BlockButtonStyleType.Primary, BlockButtonSizeType.Large, "Create account", null, null,
    enabled = !state.isLoading, accessibilityState = AccessibilityState.Click("Wait"),
    onClick = { if (form.validate()) onEvent(Event.Submit) },
)
```
Errors on empty fields and on date fields are not shown by the components, so surface a summary message in `UiState` (V-K2).

The field components and their parameters are in `openwiki/core-presentation/form-fields.md` (*Usage examples*). Their known limitations are rubric rules V-K1 to V-K5.

## Rules
VM-6, V-F1, V-K1, V-K2, V-K3, V-K5.

## Reference
`openwiki/core-presentation/forms.md`, `form-fields.md`.
