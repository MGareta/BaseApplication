# Presentation tests

## Use when
A `[testing]` task for the presentation module. `design.md` → *Test plan* is binding. These are JVM feature-integration tests: the **real** ViewModel (and the real `<Feature>Analytics`) with a **mocked `I<Feature>Manager`** at the boundary. The presentation layer only knows the manager surface listed in `.orchestrator/handoff/data-api-surface.json`; the data layer (API service, DTOs, cache) is covered by the data tests. Device, UI and network tests are out of scope.

## Steps
1. **Layout (S-2).** Follow the test layout in the *Structure* of the index. Each screen test holds that screen's `<feature>-presentation` and `<feature>-analytics` scenarios and drives the single ViewModel through that screen's events and `<Screen>UiModel` state.
2. One or more tests per scenario, named after the scenario, with KDoc `Scn: <capability>/<Scenario>`. Collect `effect` in exactly one place per test. Compare `UiResult.Loading` and `NoContent` with `is`.
3. **With prerequisite P2** (feature plugins configure Robolectric and kspTest): `@HiltAndroidTest` with Robolectric, following the BaseTest pattern.
   - Every Hilt replacement is a `@TestInstallIn` module under `.../presentation/di/` (TR-4), one file per replaced module, named `<ReplacedModule>Test`. The module provides a plain `mockk()` (`relaxed = true` where unstubbed calls must be ignored). Never use `@UninstallModules` or `@BindValue`.
   - Replace the manager Hilt module (`<Feature>Module`, the one providing `I<Feature>Manager`) with `<Feature>ModuleTest` providing `mockk<I<Feature>Manager>()`, and `AnalyticsModule` with a relaxed `IAnalyticsManager` (`AnalyticsModuleTest`). Never replace or reference `<Feature>NetworkModule`, the API service, DTOs or `<Feature>ManagerImpl` (TR-5); no `ICacheManager` or `ISecurityManager` fakes are needed.
   - In the test class, obtain the mocks with `@Inject lateinit var <feature>Manager: I<Feature>Manager` and `@Inject lateinit var analyticsManager: IAnalyticsManager`. Stub the manager with `coEvery { <feature>Manager.<call>(…) } returns ApiResult.Success(<domain model>)` (or `Error` / `Exception`) and verify with `verify`. Hilt creates a new singleton per test, so stubs do not leak between tests.
   - Assert `viewState`, `effect` emissions and `INavigationGraphManager.backStack` after navigation. Import destinations from `com.common.navigation.destination.<feature>`; never recreate them in test sources.
   - Include a registration test: the feature graph and its entries are present in `INavigationGraphFactory.navigationGraphsWithDestinations`.
4. **Without P2** (preflight PRE-P2): construct the graph by hand. MockK `I<Feature>Manager`, then the real ViewModel (never `<Feature>ManagerImpl`, the API service or DTOs). Use `Dispatchers.setMain(UnconfinedTestDispatcher())` and `runTest`. Assert state, effects and `IAnalyticsManager` calls. Skip the Hilt registration test and report it as not covered.
5. Visibility (TR-6): every `@TestInstallIn` module is an `internal object`, and any helper or fixture is `internal`; only the JUnit test classes stay public.

## Snippet
```kotlin
@Module
@TestInstallIn(components = [SingletonComponent::class], replaces = [AnalyticsModule::class])
internal object AnalyticsModuleTest {
    @Provides
    @Singleton
    fun providesAnalyticsManager(): IAnalyticsManager = mockk(relaxed = true)
}
```

## Rules
S-2, TR-4, TR-5, TR-6, TR-1, TR-2.

## Reference
`openwiki/core-data/testing.md`, `core-presentation/testing.md`, `core-presentation/navigation3.md`, `core-data/analytics.md`.
