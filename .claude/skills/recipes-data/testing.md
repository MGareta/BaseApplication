# Data tests

## Use when
A `[data-test]` task, or shared data fakes written by the testing agent. Base tests on the shared `core` test fixtures and this feature's OpenSpec scenarios. The current feature's approved design and scenarios determine the collaborators and assertions.

## Steps
1. One or more tests per scenario of the `<feature>-data` capability. Name each test after the scenario and add KDoc `Scn: <feature>-data/<Scenario title>`.
2. **When prerequisite P2 is in place** (feature plugins call `configureTests()` and `kspTest(hilt-compiler)`): follow the BaseTest pattern (Robolectric, `HiltTestApplication`, `HiltAndroidRule`, `UnconfinedTestDispatcher`, `test { }`).
   - If `BaseTest` is not shared via test fixtures, copy it into `<feature>/data/src/test/java/com/<feature>/data/BaseTest.kt`, unchanged in behavior.
   - Replace module-provided API services with a test-source `@TestInstallIn` module (for example a fake API service replacing `<Feature>NetworkModule`), and inject the service into the Hilt test with `@Inject lateinit var`. Write `@Inject internal lateinit var` when the type is `internal`, such as the API service; a test module replacing an internal data module is itself an `internal object`.
   - If the approved Data API surface marks the API as `N/A`, do not add an API fake or replacement module; test the applicable manager behavior with the designed collaborators.
   - Use `@BindValue` for other per-test collaborators when a replacement module is not appropriate.
3. **When P2 is missing** (the coordinator tells you; `eval-mechanical --gate preflight` reports PRE-P2): use the "construct the impl directly" pattern. Instantiate `<Feature>ManagerImpl` with MockK fakes and real pure-Kotlin collaborators, and use `kotlinx.coroutines.test.runTest`. No `@HiltAndroidTest`, no Robolectric.
4. How the shared `BaseTest` fixture works is in `openwiki/core-data/testing.md`; feature data tests inherit it and do not copy it.
5. **Visibility (TR-6).** Every `@TestInstallIn` module is an `internal object` (even when it only touches public types), and any helper, fake or fixture you add in test sources is `internal`. Exceptions: the JUnit test class itself stays public, as do `abstract` base classes shared through test fixtures and test methods; use `internal` only on members whose type is `internal`.

## Snippet
```kotlin
@Module
@TestInstallIn(components = [SingletonComponent::class], replaces = [OrdersNetworkModule::class])
internal object OrdersNetworkModuleTest { /* provides a fake OrdersApiService */ }

// in the test class
@Inject internal lateinit var api: OrdersApiService
```

## Rules
D-T1…D-T4, TR-1, TR-6.

## Reference
`openwiki/core-data/testing.md` (→ *Replacing dependencies* for the P2-missing pattern).
