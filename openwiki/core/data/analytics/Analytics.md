---
type: concept
title: Analytics
description: Explains the analytics manager, its framework extension boundary, Firebase integration, Hilt registration, initialization results, and verified tracking delegation.
tags: [analytics, firebase, dependency-injection, events]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-fc2a3562824a94dfc6e25cda
    resource: repo://core/data/src/main/java/com/core/data/analytics/di/AnalyticsFrameworkKey.kt
  - id: openwiki-source-4d8d59bcf1c781e261e8da5e
    resource: repo://core/data/src/main/java/com/core/data/analytics/di/AnalyticsFrameworkModule.kt
  - id: openwiki-source-2ff8d6a01920099c89a5b306
    resource: repo://core/data/src/main/java/com/core/data/analytics/di/AnalyticsModule.kt
  - id: openwiki-source-944d6e3bb0aacad730561695
    resource: repo://core/data/src/main/java/com/core/data/analytics/frameworks/firebase/FirebaseAnalyticsFramework.kt
  - id: openwiki-source-382008b5bb769c2b3ffe96de
    resource: repo://core/data/src/main/java/com/core/data/analytics/frameworks/firebase/model/BaseFirebaseTrackEvent.kt
  - id: openwiki-source-55df95070b0d4fbfaf124d6a
    resource: repo://core/data/src/main/java/com/core/data/analytics/frameworks/firebase/model/BaseFirebaseTrackView.kt
  - id: openwiki-source-ff7c1007e05f9ed49fd89812
    resource: repo://core/data/src/main/java/com/core/data/analytics/frameworks/IAnalyticsFramework.kt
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
  - id: openwiki-source-200f9172ebd35dc76cbe30fa
    resource: repo://core/data/src/test/java/com/core/data/analytics/AnalyticsManagerTest.kt
  - id: openwiki-source-ca352994d2ef5b7d33bfbfd9
    resource: repo://core/data/src/test/java/com/core/data/analytics/di/AnalyticsFrameworkModuleTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Analytics

The analytics layer separates application-facing tracking from provider SDK calls. [`IAnalyticsManager`](../../../../core/data/src/main/java/com/core/data/analytics/manager/IAnalyticsManager.kt) accepts a framework key and a common view or event model; an [`IAnalyticsFramework`](../../../../core/data/src/main/java/com/core/data/analytics/frameworks/IAnalyticsFramework.kt) adapter owns provider initialization and tracking. The shared [`BaseAnalyticsView`](../../../../core/data/src/main/java/com/core/data/analytics/model/BaseAnalyticsView.kt) and [`BaseAnalyticsEvent`](../../../../core/data/src/main/java/com/core/data/analytics/model/BaseAnalyticsEvent.kt) are marker interfaces, so the common boundary itself does not impose provider payload fields.

## Framework boundary and Hilt wiring

The framework interface is generic over view and event model types. The manager uses the common base types, while the production Firebase adapter uses Firebase-specific model bases. [`AnalyticsFrameworkModule`](../../../../core/data/src/main/java/com/core/data/analytics/di/AnalyticsFrameworkModule.kt) contributes the Firebase adapter to a Hilt map under `AnalyticsFramework.FIREBASE` and marks it as a singleton. This provider uses an unchecked cast from Firebase-specific generics to the manager-facing base types, so additional frameworks and model changes must keep the registered adapter compatible with the shared types. [`AnalyticsModule`](../../../../core/data/src/main/java/com/core/data/analytics/di/AnalyticsModule.kt) injects that map into a singleton `AnalyticsManagerImpl` exposed as `IAnalyticsManager`. The [`AnalyticsFramework` enum](../../../../core/data/src/main/java/com/core/data/analytics/model/AnalyticsFramework.kt) currently defines only `FIREBASE`.

## Initialization and tracking flow

`AnalyticsManagerImpl.initialize()` starts each registered framework's `initialize()` in an `async` task inside `coroutineScope` and waits for all results with `awaitAll`. It returns the first result whose type is `ApiResult.Exception`; if no such result exists, it returns `ApiResult.Success(Unit)`. Because it only tests for `Exception`, returned `ApiResult.Error` or `ApiResult.NoContent` values are not surfaced as initialization failures. [`ApiResult`](../../../../core/data/src/main/java/com/core/data/network/model/ApiResult.kt) defines these result variants. The manager does not catch exceptions thrown directly by an adapter, so those are not converted to `ApiResult.Exception` at this boundary.

```mermaid
sequenceDiagram
    participant Client
    participant Manager as AnalyticsManagerImpl
    participant Registry as Framework map
    participant Adapter as Selected framework
    Client->>Manager: initialize()
    Manager->>Registry: enumerate registered frameworks
    par initialize each registered adapter
        Manager->>Adapter: initialize()
    end
    Adapter-->>Manager: ApiResult
    Manager-->>Client: first Exception or Success
    Client->>Manager: trackView or trackEvent with key and model
    Manager->>Registry: lookup by key
    Registry-->>Manager: adapter or missing
    Manager->>Adapter: forward model when present
```

This sequence shows initialization across registered adapters and the separate keyed tracking path.

For tracking, the manager looks up the requested framework and forwards the same view or event object when an adapter is present. The map lookup uses a safe-call, so a missing key results in no tracking call. The Firebase-key tests verify delegation for both views and events.

## Firebase models and SDK behavior

Firebase's [`BaseFirebaseTrackView`](../../../../core/data/src/main/java/com/core/data/analytics/frameworks/firebase/model/BaseFirebaseTrackView.kt) carries `data: Map<String, *>`; [`BaseFirebaseTrackEvent`](../../../../core/data/src/main/java/com/core/data/analytics/frameworks/firebase/model/BaseFirebaseTrackEvent.kt) carries both `key: String` and `data: Map<String, *>`. In [`FirebaseAnalyticsFramework`](../../../../core/data/src/main/java/com/core/data/analytics/frameworks/firebase/FirebaseAnalyticsFramework.kt), view tracking logs Firebase's `SCREEN_VIEW` event with the view data converted to a `Bundle`, while event tracking logs the event's key with its data converted to a `Bundle`.

Firebase initialization sets Crashlytics collection enabled and returns `ApiResult.Success(Unit)`. If that operation throws an `Exception`, the adapter catches it and returns `ApiResult.Exception`; this adapter-level conversion is distinct from the manager's handling of result values.

## What the tests establish

[`AnalyticsFrameworkModuleTest`](../../../../core/data/src/test/java/com/core/data/analytics/di/AnalyticsFrameworkModuleTest.kt) replaces the production framework module in `SingletonComponent` with a relaxed mock for the Firebase map key. [`AnalyticsManagerTest`](../../../../core/data/src/test/java/com/core/data/analytics/AnalyticsManagerTest.kt) verifies that successful initialization returns success, a returned framework `ApiResult.Exception` is returned, and the manager calls the selected framework once for a view or event. These tests establish manager-level delegation and result handling; the relaxed mock does not verify Firebase SDK logging behavior.
