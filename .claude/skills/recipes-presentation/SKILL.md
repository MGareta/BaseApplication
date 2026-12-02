---
name: recipes-presentation
description: Hand-written recipes for building and testing a feature presentation module in an orchestrated feature run - the ViewModel and contract, screens and UI, Navigation3 entries and destinations, forms, analytics and presentation tests. Use in the viewmodel, view and testing agents and the presentation eval agent; read the topic file that matches the task at hand before writing code.
---

# recipes-presentation

How to do each presentation task in this repository. The wiki says what the code *is*, `docs/orchestrator/reference/rubric.md` says what is *allowed*, these recipes say *how to do one task here*. Each topic file has the same sections: **Use when**, **Steps**, **Snippet**, **Rules** (rule IDs only) and **Reference**. Examples use a hypothetical `orders` feature; the names are illustrative, not defaults.

## Structure
Every feature presentation module has exactly this layout. `<f>` is the feature, `<Screen>` a screen name (for a single-screen feature `<Screen>` equals `<Feature>`). The comments name the agent that owns each path. Enforced by S-1 and S-2.

```
<f>/presentation/src/main/java/com/<f>/presentation/
├── analytics/                          # viewmodel agent
│   ├── <Feature>Analytics.kt
│   ├── events/<Name>Event.kt
│   └── views/<Name>View.kt
├── di/<Feature>NavigationModule.kt     # view agent
├── model/
│   └── ui/<Screen>UiModel.kt           # viewmodel agent: one data class per screen (+ optional item models and mappers)
├── navigation/                         # view agent
│   ├── <Feature>NavGraph.kt
│   └── <Screen>Entry.kt                # one per destination
├── view/                               # view agent
│   ├── <Screen>Screen.kt               # one per entry, always in the root of view/
│   └── components/                     # optional: custom or complex composables
└── viewModel/                          # viewmodel agent
    ├── <Feature>Contract.kt            # exactly one per feature
    └── <Feature>ViewModel.kt           # exactly one per feature
common/navigation/src/main/java/com/common/navigation/destination/<f>/
└── <Screen>ScreenNavDestination.kt     # view agent: one per entry, in the shared module, nowhere else
<f>/presentation/src/test/java/com/<f>/presentation/   # testing agent
├── <Screen>FeatureTest.kt              # exactly one per screen: that screen's presentation and analytics scenarios
├── <Feature>NavigationRegistrationTest.kt
└── di/<ReplacedModule>Test.kt          # @TestInstallIn modules only (TR-4, TR-5)
```

- Directory names are fixed (`viewModel` is camelCase). `view/components/` is the only optional directory. No `.kt` file sits at the package root or in a directory not listed, and there is no `model/destination/` in the feature.
- File names carry their role suffix: `*Contract`, `*ViewModel`, `*Screen`, `*UiModel`, `*Entry`, `*NavGraph`, `*ScreenNavDestination`, `*Event`, `*View`, `*FeatureTest`, `*ModuleTest`.
- One Contract and one ViewModel per feature, always, however many screens it has. Every entry uses that ViewModel.
- One screen = one destination = one entry = one `<Screen>UiModel`: `<Screen>Entry`, `<Screen>Screen`, `<Screen>UiModel` and `<Screen>ScreenNavDestination` share the `<Screen>` name, so their counts are equal.
- Destinations are public `@Serializable` classes in the shared module `:common:navigation`, package `com.common.navigation.destination.<f>`. Everything else in the feature stays `internal` (VIS-1, CN-1).
- `<Feature>Contract.UiState` has one `<Screen>UiModel` property per screen; one `Event` and one `Effect` hierarchy serves all screens.
- Tests: exactly one `<Screen>FeatureTest.kt` per screen, the mandatory registration test, and `di/` test modules; no other test directory (no `fake/`, no fixtures).

## Topics
Read the file for your task in full before writing any code. The topic files sit next to this `SKILL.md` (in the same directory as the base directory shown when the skill loads).

| Topic file | Read it when | Agents |
|---|---|---|
| `viewmodel.md` | writing the contract, the ViewModel, UI models and mappers | viewmodel |
| `navigation.md` | writing destinations, entries, the graph or the navigation module | view, testing |
| `screen-ui.md` | writing stateless screens and any theme or component use | view |
| `forms.md` | any screen has form fields | viewmodel, view |
| `analytics.md` | the change has `[analytics]` tasks, or you review them | viewmodel, presentation eval |
| `testing.md` | writing or fixing presentation tests | testing |

## Conventions for every file you write
- Every new file's KDoc contains `@see openspec <change-id> task <n.m>` (TR-1).
- Imports only as allowed by `docs/orchestrator/config/allowlist.yaml` for the layer (`presentation`; tests add `data` and `tests`).
- Visibility: `internal` whenever possible (VIS-1); the only public declarations are the destinations in `:common:navigation` (CN-1).
- Cite rule IDs from `docs/orchestrator/reference/rubric.md`; do not restate rules.
