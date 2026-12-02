# Analytics

## Use when
The change has `[analytics]` tasks (the viewmodel agent writes them), or you review them (the presentation eval agent). `design.md` → *Analytics map* and the `<feature>-analytics` spec are binding: every entry exactly once, nothing extra. The view agent never touches analytics.

## Steps
1. Write the scaffold first (AN-5). `<Feature>` is the PascalCase feature name:
   ```
   analytics/
   ├── <Feature>Analytics.kt     # the only analytics type a ViewModel knows
   ├── events/<Name>Event.kt     # one file per event
   └── views/<Name>View.kt       # one file per screen view
   ```
   Packages are `com.<feature>.presentation.analytics`, `.analytics.events` and `.analytics.views`.
2. `<Feature>Analytics` is a plain injectable **class**, not an `object`: it needs the Hilt-provided `IAnalyticsManager`, and presentation tests replace that binding with a `@TestInstallIn` module under `src/test/.../di/`. No Hilt module is needed.
   - Exactly one `track<Name>` function per *Analytics map* entry, in the map's order. It takes plain values (String, Int, enums…), never event or view instances, and returns `Unit`.
   - It is the only place that touches `IAnalyticsManager`, `AnalyticsFramework` and the event and view classes.
   - No logic beyond building the event or view and calling the manager (no state, no branching), so the ViewModel stays a one-line call per hook.
3. Views (`analytics/views/`): extend `BaseFirebaseTrackView(data = mapOf("screen_name" to "<screen>"))`. Firebase constants are not visible to features, so use the literal key `"screen_name"`.
4. Events (`analytics/events/`): extend `BaseFirebaseTrackEvent(key = "<event_key>", data = mapOf("<param>" to value))`. Values must be `bundleOf`-compatible (String, Int, Long, Double, Boolean).
5. Always pair `AnalyticsFramework.FIREBASE` with `BaseFirebaseTrack*` types, inside `<Feature>Analytics` only. Never call `analyticsManager.initialize()`: that is app-level and out of scope.
6. Hooks (AN-6): inject `private val analytics: <Feature>Analytics` into the ViewModel and call `analytics.track<Name>(…)` at each hook of the *Analytics map*, for example inside `onSuccess` of `loadInitData` or in a `handleUiEvents` branch. A ViewModel never injects `IAnalyticsManager` and never imports `AnalyticsFramework` or an event or view class.
7. Testing: presentation tests use the real ViewModel and the real `<Feature>Analytics`, which forwards to a mocked `IAnalyticsManager` provided by a `@TestInstallIn` module; assert the calls on that mock (see `testing.md`).

## Snippet
The names are illustrative.
```kotlin
internal class OrdersAnalytics @Inject constructor(
    private val analyticsManager: IAnalyticsManager,
) {
    fun trackOrdersView() = analyticsManager.trackView(framework = AnalyticsFramework.FIREBASE, view = OrdersView())
    fun trackOrderPlaced() = analyticsManager.trackEvent(framework = AnalyticsFramework.FIREBASE, event = OrderPlacedEvent())
    fun trackOrderFailed(reason: String) = analyticsManager.trackEvent(framework = AnalyticsFramework.FIREBASE, event = OrderFailedEvent(reason))
}
```

## Rules
AN-1…AN-3, AN-5, AN-6, VIS-1.

## Reference
`openwiki/core-data/analytics.md`, `core-presentation/base-architecture.md`.
