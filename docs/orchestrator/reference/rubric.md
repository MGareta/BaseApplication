# Rubric

The single list of rules the orchestrator builds and reviews against. Everything else (agent prompts, skills, `openspec/config.yaml`, the other docs) **cites a rule ID and does not restate the rule**. If a rule changes, change it here only.

Every rule: **ID · check type (M = mechanical, J = LLM-judged) · source**. Severity CRITICAL (fails the gate) unless marked W (warning). Mechanical rules are enforced by `scripts/orchestrator/gates/eval-mechanical.py`; the script is authoritative for what it checks, and this file says why. Judged rules are applied by the eval agents (`proposal.md` §7.3, §7.4). Roles read only the sections listed for them in the `wiki-context` skill.

## Module

Used by: `module-eval` (G0c).
- M-1 · M · feature build files apply only `coreLibs.plugins.feature.data` / `feature.presentation` (`core-dependencies/plugin-feature-*.md`)
- M-2 · M · unique `namespace = "com.<f>.data"` / `"com.<f>.presentation"` (`core-dependencies/config.md` → *Gotchas*)
- M-3 · M · `<f>/presentation/build.gradle.kts` declares `implementation(project(":<f>:data"))` (`dependency-visibility.md` → *Gaps and fixes* 1)
- M-4 · M · `app/build.gradle.kts` depends on `:<f>:presentation`, and both modules are included in `settings.gradle.kts` (`.claude/skills/recipes-module/SKILL.md`)
- M-5 · M · no external dependency added anywhere (dependency diff of `:app:dependencies --configuration debugRuntimeClasspath` before/after, minus project modules)
- M-6 · J · build files have exactly the recipe shape (`plugins { alias(...) }`, `android { namespace }`, `dependencies {}`); SDK levels, Java/Kotlin targets, build features and test options come from the convention plugin and are never set in the feature (`.claude/skills/recipes-module/SKILL.md`, `config.md`, `plugin-feature-*.md`)
- M-7 · J · visibility edges are exactly `:app` → `:<f>:presentation` and `:<f>:presentation` → `:<f>:data`, both `implementation` (never `api`); no `:app` → `:<f>:data`, no data → presentation edge (`dependency-visibility.md` → *Gaps and fixes* 1, 3; `recipes-module` step 5)
- M-8 · J · `settings.gradle.kts` and `app/build.gradle.kts` edits are append-only: existing includes and dependencies are untouched and keep their order (§6.1; `recipes-module` step 6)
- M-9 · J · module support files follow the `recipes-module` recipe (empty manifest, `.gitignore`, `.pro` files); no Kotlin sources are added in the module-only phase, and no edits are made under `core/**`, `gradle/**` or paths outside the current change's ownership
- M-10 · J (W) · wiki gotchas that need a core change (PRE-P2: no `kspTest`/Robolectric; the Compose BoM gap) are reported with a citation, never worked around in the feature build files (`plugin-feature-data.md`, `plugin-feature-presentation.md`, `version-catalog.md` → *Gotchas*)

## Data

Used by: `data`, `data-test`, `data-eval` (G1).
- D-1 · M · imports ⊆ `allowlist.data.imports_allowed`
- D-2 · J · for each API service marked `Required` in `design.md` → *Data API surface*, the Retrofit interface has `suspend` methods returning `ApiResult<T>` and its service is provided through `RetrofitFactory.create().build(kClass, environment = env.environment, interceptors)` in a `@Singleton` provider (`core-data/network.md` → *Declaring a feature API service*); if the API is `N/A`, no feature API service or network binding is added
- D-3 · J · for each manager marked `Required`, implement `I<Feature>Manager` + `<Feature>ManagerImpl` and bind the interface from the planned `@Module @InstallIn(SingletonComponent::class)` object with `@Singleton @Provides` (`core-data/overview.md` → *Architecture conventions*); if the manager is `N/A`, no manager placeholder or binding is added
- D-4 · J · all public manager results are `ApiResult`; `NoContent` is compared with `is` (`core-data/network.md` → *Gotchas*)
- D-5 · J · each required request/response DTO is `@Serializable`; each data-bearing response DTO is mapped to the planned plain app-facing model and never exposed through the manager. Omit DTOs for absent payloads and models for void/no-content-only outcomes. Cached values are `@Serializable` classes, with lists wrapped (`core-data/cache.md` → *Gotchas*)
- D-6 · J · cache and repository layers match `design.md` → *Cache policy* and the component-applicability table; a repository is added only when the design requires a separate data-source/cache boundary. `repositoryPattern` is used only with non-suspend sources, otherwise use the manual pattern from `openwiki/core-data/cache.md` (*Usage examples*)
- D-7 · J · no use of `CipherType.RSA` without a key (`core-data/security.md` → *Gotchas*, shared alias)
- D-10 · M · visibility: in `<f>/data/src/main` only `I<Feature>Manager`, `model/` classes (not `model/dto/`) and the `<Feature>Module` object (replaced by presentation tests) are public; API service, DTOs, `ManagerImpl`, other Hilt modules (e.g. `<Feature>NetworkModule`) and everything else are `internal`, and the `@Provides` functions of the public `<Feature>Module` are `internal` (enforces L-1 at compile time)
- D-8 · J (W) · (not automated yet: no gate runs it) no new Detekt findings in the feature module compared with an empty module: `./gradlew :<f>:data:detekt` on a disposable worktree (W only, because the strict config also flags documented patterns; `core-dependencies/code-quality.md`)
- D-9 · J · `design.md` → *Data API surface* classifies every canonical component (API service, network module, request/response DTOs, app-facing models, manager pair, manager module, repository/cache) as `Required` with planned paths/types/signatures or `N/A` with a reason; all required components match the source, N/A components are absent, and no unplanned public feature API or Hilt binding is added (internal helpers may be added when needed)
- D-T1 · M · every `<f>-data` scenario has ≥1 test with `Scn:` (§3.5)
- D-T2 · J · tests use the documented patterns (`@HiltAndroidTest`, `@UninstallModules` + `@BindValue`, `@TestInstallIn`, MockK) (`core-data/testing.md` → *Replacing dependencies*)
- D-T3 · J · without P3, a local `BaseTest` copy is identical in behavior to `core-data/testing.md` → *BaseTest*
- D-T4 · M · no test was deleted, `@Ignore`d or weakened between iterations (git diff of `src/test`)

## Presentation (shared)

Used by: `viewmodel`, `view`, `testing` (S-2), `presentation-eval` (G2). Rules that apply to every file of a feature presentation module.

- VIS-1 · M · visibility: in `<f>/presentation/src/main` every class, object, interface, function and Hilt module is `internal` (entry, nav graph, `<Feature>NavigationModule`, contract, ViewModel, UI models, screens, analytics classes, events, views); `:app` consumes the feature only through the `@IntoMap` bindings typed with the public core types `INavigationGraph`/`INavigationEntry`, so nothing needs to be public; the only exemption is the destinations, which are public by design because they live outside `<f>/presentation/src/main`, in `:common:navigation` (rule CN-1); widening a type only to make code compile is a finding
- L-1 · M · layering: presentation reaches data only via ViewModel → `I<Feature>Manager` (+ `data.model` domain types); no `*ApiService`, `data.model.dto`, `data.di`, `*ManagerImpl` in `src/main`; `IAnalyticsManager`/`AnalyticsFramework` only in `analytics/` (§4, row 4)
- S-1 · M · presentation `src/main` matches the *Structure* in `recipes-presentation`: fixed directories, role-suffixed names, exactly one `<Feature>Contract`/`<Feature>ViewModel`, `<Screen>Entry` / `<Screen>Screen` / `<Screen>UiModel` in the feature and `<Screen>ScreenNavDestination.kt` in `common/navigation/.../destination/<f>/` match one to one, no `model/destination/` directory, a `<Screen>UiModel` per screen referenced by `UiState`, no stray files
- S-2 · M · presentation `src/test` matches the *Structure* in `recipes-presentation`: exactly one `<Screen>FeatureTest.kt` per navigation entry, `<Feature>NavigationRegistrationTest.kt`, `di/*ModuleTest.kt` only
- V-F1 · M · the screen builds `FormState` from its `<Screen>UiModel` fields inside `remember(<fields>)`, validates before emitting the submit event, and entries/screens don't take fields as separate parameters (`forms.md`)
- V-K5 · J · `Validators.Required` comes first in every `TextFieldState` validator list (`forms.md` → *Crash gotcha*)

## ViewModel

Used by: `viewmodel`, `presentation-eval` (G2).

- VM-1 · M · imports ⊆ allowlist; no forbidden imports
- VM-2 · J · `<Feature>Contract` with `ViewState`/`ViewEvent`/`ViewEffect`; ViewModel extends `BaseViewModel<…>`, is `@HiltViewModel`, state is changed only through `setState` (`core-presentation/base-architecture.md`)
- VM-3 · J · data calls use `withUseCaseScope`/`withUseCaseScopeLazily`, and blocks don't throw (`core-presentation/coroutines.md` → *Exception caveat*)
- VM-4 · J · `setInitialState()` returns constants or constructor-derived values only (`base-architecture.md` → *Gotchas*)
- VM-5 · J · the contract equals `design.md` → *Presentation contract*
- VM-6 · M · every `BaseFieldState` subclass is a property of a `<Screen>UiModel` in `model/ui/` (kept by `<Feature>Contract.UiState`); ViewModels declare no field and no `FormState` (`core-presentation/forms.md`, `form-fields.md`)

## View

Used by: `view`, `presentation-eval` (G2).
- V-1 · M · no hard-coded colours (`Color(0x…)`, `Color.Red`, …) or `MaterialTheme.colorScheme`; colours come from `LocalPalette`, spacing from `LocalDimensions`, text from `LocalTypographies` (`core-presentation/theme.md`, `theme-tokens.md`)
- V-2 · J · UI uses design-system components where one exists (`components-*.md`, `form-fields.md`)
- V-N1 · J · destinations live in `:common:navigation` (`com.common.navigation.destination.<f>`), are named `<Screen>ScreenNavDestination`, and are `@Serializable` `data object`/`data class` extending navigation3 `INavigationDestination` with primitive/ID (or core/shared-module) arguments only (`navigation3.md`)
- V-N2 · J · entries extend `INavigationEntry`/`INavigationEntryDialog`/`INavigationEntryBottomSheet` with `@Inject constructor(override val navigator: dagger.Lazy<INavigationGraphManager>)`; the graph and entry set are bound with the same `@ClassKey` in an `ActivityRetainedComponent` module (`navigation3.md` → *Feature registration*)
- V-N3 · M · every `Render` calls `viewModel.loadInitData()` in a `LaunchedEffect` and collects `effect` in exactly one place (`base-architecture.md`, `navigation3.md`)
- V-N4 · J · a `<Screen>ScreenNavDestination` is used by exactly one entry of its own feature (other features only navigate to it via `goToDestination`); the launcher graph only if the spec says so, with an `object` first entry (`navigation3.md` → *Gotchas*)
- CN-1 · M · every file in `common/navigation/.../destination/<f>/` is named `*ScreenNavDestination.kt`, declares a public `@Serializable` class/object extending `INavigationDestination()`, carries the `@see openspec` KDoc, and imports only `com.core.presentation.navigation3.model.destination.` and `kotlinx.serialization.` (nothing from any feature) (the *Structure* in `recipes-presentation`)
- V-K1 · M · every `CheckboxComponent`/`ToggleComponent` call passes `onValueChange` (`form-fields.md`)
- V-K2 · J · date fields show validation errors through separate UI (`form-fields.md`)
- V-K3 · M · `AmountFieldComponent` isn't used with `CurrencyType.Symbol` (`form-fields.md`)
- V-K4 · M · no reference to `PagingComponent`/`ContainerComponent`/list `Loading`/`Error` (`components-layout.md`)
- V-I1 · J · screens in bottom-nav graphs use `nestedScroll(LocalBottomNavBarScrollConnection.current)` + `bottomNavBarPadding()`; edge-to-edge insets are handled (`components-navigation.md`, `app-and-activity.md`)

## Analytics

Used by: `viewmodel` (owns the `[analytics]` tasks), `presentation-eval` (G2). AN-4 is intentionally unused.
- AN-1 · J · views extend `BaseFirebaseTrackView`, events extend `BaseFirebaseTrackEvent`, and every call uses `AnalyticsFramework.FIREBASE` with these types (`core-data/analytics.md` → *Gotchas*)
- AN-2 · J · bundle values are `bundleOf`-compatible (`analytics.md` → *Type reference*)
- AN-3 · J · every entry of `design.md` → *Analytics map* has a class and a call site; no extra events
- AN-5 · M · scaffold: `analytics/<Feature>Analytics.kt` exists, event classes live in `analytics/events/`, view classes in `analytics/views/`, and `<Feature>Analytics` has one method per map entry
- AN-6 · M · ViewModels depend on `<Feature>Analytics` only: no `IAnalyticsManager`, `AnalyticsFramework` or event/view class in `viewModel/**`

## Traceability

Used by: every eval and `testing`.
- TR-1 · M · scenario coverage and file → task references (§3.5)
- TR-2 · J · no behavior implemented without a requirement (compare public API and UI flows to the spec; for the module eval, the build files against `<f>-module`)
- TR-6 · M · test visibility: in `<f>/data/src/test` and `<f>/presentation/src/test` every `@TestInstallIn` module object and every helper/fake/fixture declaration is `internal`; only JUnit test classes (and shared `abstract` base classes) are public
- TR-5 · M · presentation tests reference only the `I<Feature>Manager` surface and its domain models: no `<Feature>ApiService`, `.dto.` types, `<Feature>NetworkModule` or `<Feature>ManagerImpl` in `<f>/presentation/src/test`
- TR-4 · M · presentation tests replace Hilt bindings only through `@TestInstallIn` modules in `src/test/.../presentation/di/`; no `@UninstallModules` or `@BindValue` in `<f>/presentation/src/test`
- TR-3 · M · `openspec validate <id> --strict` exit 0; only owned task checkboxes changed by each role (git diff of `tasks.md`)
- RO-1 · M · no file in the read-only zones (core, openwiki, specs, root build files, `.claude`, `docs/orchestrator`, `scripts`, `.github`, the repository instruction files) was added, changed or deleted since the run started; checked by content hash against the snapshot recorded at start, in every gate (`eval-mechanical` `snapshot` and `RO-1`). Complements the guard hook, which blocks only the obvious writes
- REQ-1 · M · no unresolved change request: `openspec/changes/<id>/.orchestrator/requests/` holds no `*.md` file that is not named `resolved-*`. A builder that needs a spec or core change writes a request and stops; nothing else reads that folder, so every gate reports an unresolved one as a CRITICAL finding owned by `human` and the workflow stops. The human renames the file to `resolved-<name>.md` once it is handled
