---
type: usage recipe
title: Data Utility Recipes
description: Initialize ActivityProvider through the CoreApp contract and access the current FragmentActivity safely across lifecycle callbacks. Explains the lifecycle-aware Flow used by activity-result and permission APIs.
tags: [data, activity-provider, lifecycle, recipe]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-adb835f40633da33b1530a6d
    resource: repo://core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt
  - id: openwiki-source-9c8dca96896b728201b9fe4a
    resource: repo://core/data/src/main/java/com/core/data/activityResult/utils/Extensions.kt
  - id: openwiki-source-8db110b80f75527b319ccef0
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt
  - id: openwiki-source-f657300c43b408062c1260b1
    resource: repo://core/data/src/main/java/com/core/data/utils/ActivityProvider.kt
  - id: openwiki-source-f9a7de034d8728b3e7dd333d
    resource: repo://core/data/src/testFixtures/java/com/core/data/BaseTest.kt
  - id: openwiki-source-7a8a9bf9712d2c5d9bff4f29
    resource: repo://core/presentation/src/main/java/com/core/presentation/CoreApp.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Data Utility Recipes

[`ActivityProvider`](../../../../core/data/src/main/java/com/core/data/utils/ActivityProvider.kt) is the shared bridge from application-level code to the current `FragmentActivity`. The supported application integration is the [`CoreApp` contract](../../../../core/presentation/src/main/java/com/core/presentation/CoreApp.kt): its `onCreate()` calls `ActivityProvider.init(this)`. Ensure the application uses this contract before an API needs the provider; do not initialize it from an individual screen.

## Access the current activity

Use `currentActivity` for a synchronous nullable lookup, or collect `activityFlow` when work should follow an available activity instance:

```kotlin
val activity: FragmentActivity? = ActivityProvider.currentActivity

ActivityProvider.activityFlow.collect { activity ->
    // Use the current FragmentActivity for lifecycle-bound work.
}
```

The provider retains the activity through a `WeakReference`, so it does not itself keep an activity alive. It publishes only `FragmentActivity` instances and updates that reference from `onActivityCreated`, `onActivityStarted`, and `onActivityResumed`. `activityFlow` suppresses repeated references, drops a cleared weak reference, and filters out emitted activities whose lifecycle is below `INITIALIZED`. It is not a lifecycle observer that emits a null value when an activity is destroyed: the destroy callback does nothing, while `currentActivity` rejects the destroyed activity when read. `currentActivity` is a synchronous nullable lookup; it does not wait for an activity to appear.

```mermaid
sequenceDiagram
    participant App as CoreApp
    participant Provider as ActivityProvider
    participant Screen as FragmentActivity
    App->>Provider: init(Application)
    Provider->>App: registerActivityLifecycleCallbacks
    Screen->>Provider: created, started, or resumed
    Provider->>Provider: store WeakReference
    Provider-->>Client: currentActivity or activityFlow
```

This sequence shows initialization and the lifecycle callbacks through which the provider exposes an activity.

## Use the provider with activity-bound APIs

Activity-result work depends on a live activity: [`ActivityResultManagerImpl`](../../../../core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt) first reads `currentActivity` to calculate its launch or restored-result key. If that lookup is `null`, it returns `null`; otherwise it consumes `activityFlow` to register the contract against the emitted activity. A fresh request launches the contract; a matching saved request registers under its restored key without launching again. See [Activity-result recipe](../activityResult/recipe.md) for that API's request and restoration behavior.

Permission APIs share this access path through the activity-result manager: permission requests delegate to `IActivityResultManager`, whose implementation requires `currentActivity` before it waits on `activityFlow` to register and launch the request. [`PermissionManagerImpl`](../../../../core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt) uses `applicationContext` for the permission check; after a denied request, rationale checks use a fresh nullable `currentActivity` lookup. If the activity has already been destroyed, that lookup is `null`, so the rationale check is skipped.

## Tests

The shared [test fixture](../../../../core/data/src/testFixtures/java/com/core/data/BaseTest.kt) initializes `ActivityProvider` in `BaseTest.setup()` using the injected application context cast to `Application`. This is test setup, separate from the production `CoreApp` integration.
