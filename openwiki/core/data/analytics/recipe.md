---
type: developer recipe
title: Analytics Recipes
description: Initialize analytics through the manager and track views or events using models shaped for the selected analytics framework. Shows the Firebase model contracts and the manager-to-framework dispatch path.
tags: [analytics, instrumentation, recipes, firebase]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-4d8d59bcf1c781e261e8da5e
    resource: repo://core/data/src/main/java/com/core/data/analytics/di/AnalyticsFrameworkModule.kt
  - id: openwiki-source-944d6e3bb0aacad730561695
    resource: repo://core/data/src/main/java/com/core/data/analytics/frameworks/firebase/FirebaseAnalyticsFramework.kt
  - id: openwiki-source-382008b5bb769c2b3ffe96de
    resource: repo://core/data/src/main/java/com/core/data/analytics/frameworks/firebase/model/BaseFirebaseTrackEvent.kt
  - id: openwiki-source-55df95070b0d4fbfaf124d6a
    resource: repo://core/data/src/main/java/com/core/data/analytics/frameworks/firebase/model/BaseFirebaseTrackView.kt
  - id: openwiki-source-1af57dd801ea7b79c9ea9b0d
    resource: repo://core/data/src/main/java/com/core/data/analytics/manager/AnalyticsManagerImpl.kt
  - id: openwiki-source-3fefab5b62338b215fb92cdb
    resource: repo://core/data/src/main/java/com/core/data/analytics/manager/IAnalyticsManager.kt
  - id: openwiki-source-1e4ffe6f318ad6ab530ba183
    resource: repo://core/data/src/main/java/com/core/data/analytics/model/AnalyticsFramework.kt
  - id: openwiki-source-591ac7c59c3a30c35be5c10d
    resource: repo://core/data/src/main/java/com/core/data/analytics/model/BaseAnalyticsEvent.kt
  - id: openwiki-source-fd796c95b1dd6aef8a51ad46
    resource: repo://core/data/src/main/java/com/core/data/analytics/model/BaseAnalyticsView.kt
  - id: openwiki-source-8bcf26d22c745d267476cff3
    resource: repo://core/data/src/main/java/com/core/data/network/model/ApiResult.kt
  - id: openwiki-source-d909fd1ea68eeada33b8c133
    resource: repo://core/data/src/test/java/com/core/data/analytics/model/FirebaseAnalyticsEventTest.kt
  - id: openwiki-source-501bb65047e2f058298d9a0a
    resource: repo://core/data/src/test/java/com/core/data/analytics/model/FirebaseAnalyticsViewTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Analytics Recipes

[`IAnalyticsManager`](../../../../core/data/src/main/java/com/core/data/analytics/manager/IAnalyticsManager.kt) is the app-facing entry point for initialization, view tracking, and event tracking. Initialization is a suspend function that returns `ApiResult<Unit>`; tracking calls take both an `AnalyticsFramework` selection and a model implementing the corresponding base contract. See [Analytics](Analytics.md) for broader context.

## Initialize analytics

Call `initialize()` from a coroutine when the application configures analytics. `AnalyticsManagerImpl` starts initialization for every framework registered in its injected map concurrently and waits for all results. It returns an `ApiResult.Exception` if any returned result has that type; otherwise it returns `ApiResult.Success(Unit)`. Thus, other returned variants such as `ApiResult.Error` or `ApiResult.NoContent` do not make manager initialization fail. Exceptions thrown directly by an adapter are not caught by the manager. The caller decides how to handle the result.

```kotlin
suspend fun initializeAnalytics(manager: IAnalyticsManager) {
    val result = manager.initialize()
    // Handle ApiResult<Unit> according to the application's policy.
}
```

With the current Firebase adapter, initialization enables Crashlytics collection and returns success unless that operation throws an `Exception`, in which case the adapter returns `ApiResult.Exception`. See [IAnalyticsManager](../../../../core/data/src/main/java/com/core/data/analytics/manager/IAnalyticsManager.kt), [AnalyticsManagerImpl](../../../../core/data/src/main/java/com/core/data/analytics/manager/AnalyticsManagerImpl.kt), [FirebaseAnalyticsFramework](../../../../core/data/src/main/java/com/core/data/analytics/frameworks/firebase/FirebaseAnalyticsFramework.kt), and [AnalyticsManagerTest](../../../../core/data/src/test/java/com/core/data/analytics/AnalyticsManagerTest.kt).

## Define framework-specific models

[`BaseAnalyticsView`](../../../../core/data/src/main/java/com/core/data/analytics/model/BaseAnalyticsView.kt) and [`BaseAnalyticsEvent`](../../../../core/data/src/main/java/com/core/data/analytics/model/BaseAnalyticsEvent.kt) are marker interfaces, so the common boundary itself does not impose payload fields. Firebase models extend [`BaseFirebaseTrackView`](../../../../core/data/src/main/java/com/core/data/analytics/frameworks/firebase/model/BaseFirebaseTrackView.kt), which carries a `data` map, or [`BaseFirebaseTrackEvent`](../../../../core/data/src/main/java/com/core/data/analytics/frameworks/firebase/model/BaseFirebaseTrackEvent.kt), which carries a `key` and a `data` map. Put the backend-specific payload in these model subclasses rather than passing untyped values to the manager.

```kotlin
import com.core.data.analytics.frameworks.firebase.model.BaseFirebaseTrackEvent
import com.core.data.analytics.frameworks.firebase.model.BaseFirebaseTrackView
import com.google.firebase.analytics.FirebaseAnalytics

data class CheckoutView(val name: String) : BaseFirebaseTrackView(
    data = mapOf(FirebaseAnalytics.Param.SCREEN_NAME to name)
)

data class CartAddedEvent(val productId: String) : BaseFirebaseTrackEvent(
    key = "cart_added",
    data = mapOf("product_id" to productId)
)
```

The [`FirebaseAnalyticsViewTest`](../../../../core/data/src/test/java/com/core/data/analytics/model/FirebaseAnalyticsViewTest.kt) supplies its screen name through `FirebaseAnalytics.Param.SCREEN_NAME`; [`FirebaseAnalyticsEventTest`](../../../../core/data/src/test/java/com/core/data/analytics/model/FirebaseAnalyticsEventTest.kt) supplies its event name as the event key and an empty data map. These tests demonstrate the contract shapes, not a requirement that every event use an empty payload or every view use the same screen parameter.

## Track a view or event

Pass the Firebase-specific model with `AnalyticsFramework.FIREBASE`. [`AnalyticsFramework`](../../../../core/data/src/main/java/com/core/data/analytics/model/AnalyticsFramework.kt) currently contains only `FIREBASE`, and the dependency-injection map binds that key to `FirebaseAnalyticsFramework`. The manager delegates a tracking call only when the requested enum has a registered framework; an absent map entry is a no-op.

```kotlin
manager.trackView(
    framework = AnalyticsFramework.FIREBASE,
    view = CheckoutView(name = "Checkout")
)

manager.trackEvent(
    framework = AnalyticsFramework.FIREBASE,
    event = CartAddedEvent(productId = "sku-42")
)
```

At the Firebase adapter, views are logged as `FirebaseAnalytics.Event.SCREEN_VIEW` with the view's `data` map converted to a `Bundle`; events use the model's `key` as the event name and similarly forward `data`. Tracking is synchronous at the manager API boundary (the calls are not declared `suspend`), and the interface does not expose a delivery result. See [FirebaseAnalyticsFramework](../../../../core/data/src/main/java/com/core/data/analytics/frameworks/firebase/FirebaseAnalyticsFramework.kt), [AnalyticsFrameworkModule](../../../../core/data/src/main/java/com/core/data/analytics/di/AnalyticsFrameworkModule.kt), and [IAnalyticsFramework](../../../../core/data/src/main/java/com/core/data/analytics/frameworks/IAnalyticsFramework.kt).

```mermaid
sequenceDiagram
    participant App as Application
    participant Manager as Analytics manager
    participant Framework as Registered framework
    App->>Manager: initialize
    par initialize every registered framework
        Manager->>Framework: initialize
        Framework-->>Manager: ApiResult
    end
    Manager-->>App: ApiResult
    App->>Manager: trackView or trackEvent
    Manager->>Framework: delegate when enum key is registered
```

The diagram shows concurrent initialization of the registered frameworks and enum-keyed tracking delegation; a missing tracking mapping has no delegate call.

For broader package context, see [Analytics](Analytics.md).
