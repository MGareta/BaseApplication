---
type: concept
title: Data Utilities
description: ActivityProvider supplies application context and weakly tracked FragmentActivity instances to data-layer features. This page explains initialization, lifecycle filtering, flow behavior, and the supported caller patterns.
tags: [android, activity-lifecycle, application-context, data-layer]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-adb835f40633da33b1530a6d
    resource: repo://core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt
  - id: openwiki-source-8db110b80f75527b319ccef0
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt
  - id: openwiki-source-f657300c43b408062c1260b1
    resource: repo://core/data/src/main/java/com/core/data/utils/ActivityProvider.kt
  - id: openwiki-source-d46c6517713720582371074b
    resource: repo://core/data/src/test/java/com/core/data/activityProvider/ActivityProviderTest.kt
  - id: openwiki-source-f9a7de034d8728b3e7dd333d
    resource: repo://core/data/src/testFixtures/java/com/core/data/BaseTest.kt
  - id: openwiki-source-7a8a9bf9712d2c5d9bff4f29
    resource: repo://core/presentation/src/main/java/com/core/presentation/CoreApp.kt
  - id: openwiki-source-7e3d591f8636cbc331831be8
    resource: repo://core/presentation/src/testFixtures/java/com/core/presentation/BaseTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# ActivityProvider

`ActivityProvider` is the shared boundary between data-layer code and the Android application/activity lifecycle. It exposes the initialized application context, a nullable synchronous `currentActivity`, and an `activityFlow` of eligible `FragmentActivity` instances. The provider keeps the activity through a `WeakReference`; it does not own or extend an activity's lifetime. See [ActivityProvider.kt](../../../../core/data/src/main/java/com/core/data/utils/ActivityProvider.kt#L14-L35).

## Initialize it before use

Call `ActivityProvider.init(application)` during application startup. `init` stores the supplied `Application` as the provider's `Context` and registers the provider as an `Application.ActivityLifecycleCallbacks` listener. The backing application context is `lateinit`, so code that reads `applicationContext` before initialization will fail; without registration, the provider also will not receive lifecycle callbacks. [CoreApp](../../../../core/presentation/src/main/java/com/core/presentation/CoreApp.kt#L6-L11) calls `init(this)` from `onCreate`. The data and presentation test fixtures likewise call it during test setup after dependency injection: [data BaseTest](../../../../core/data/src/testFixtures/java/com/core/data/BaseTest.kt#L44-L55) and [presentation BaseTest](../../../../core/presentation/src/testFixtures/java/com/core/presentation/BaseTest.kt#L44-L55).

## Activity tracking and lifecycle semantics

On `onActivityCreated`, `onActivityStarted`, and `onActivityResumed`, the provider replaces its state with a weak reference only when the callback's `Activity` is a `FragmentActivity`. It does nothing on pause, stop, save-instance-state, or destroy. Consequently, the stored reference represents the latest eligible activity reported by those callbacks; it is not a foreground/resumed-only signal. See the callback implementations in [ActivityProvider.kt](../../../../core/data/src/main/java/com/core/data/utils/ActivityProvider.kt#L36-L89).

```mermaid
flowchart TD
    app["CoreApp.onCreate or test setup"] --> init["ActivityProvider.init(application)"]
    init --> setup["Store application context and register callbacks"]
    callback["Created, started, or resumed callback"] --> check{"Is it a FragmentActivity?"}
    check -->|yes| weak["Replace state with WeakReference"]
    check -->|no| ignore["Ignore activity"]
    weak --> getter["currentActivity checks lifecycle state"]
    weak --> flow["activityFlow deduplicates and filters"]
    inactive["Paused, stopped, saved, or destroyed"] --> unchanged["No provider update"]
```

The diagram shows initialization and how lifecycle callbacks feed the getter and flow; inactive callbacks do not clear the stored reference.

`currentActivity` dereferences the stored value and returns it only while its lifecycle is at least `INITIALIZED`. `activityFlow` applies the same lifecycle threshold to emitted values, removes cleared weak references, and suppresses consecutive values that point to the same activity. Because pause/stop/destroy callbacks do not update the state, destruction does not itself produce a null value or a lifecycle-change emission for an already-running flow collector. A later getter call still rejects a destroyed activity. The provider tests verify that it exposes a `FragmentActivity`, returns null after that activity is destroyed, and ignores a plain `Activity` ([ActivityProviderTest.kt](../../../../core/data/src/test/java/com/core/data/activityProvider/ActivityProviderTest.kt#L18-L53)).

## Supported data-layer use

The activity-result manager uses `currentActivity` at request entry to calculate its saved-state key and returns `null` if there is no eligible activity at that point. It then uses `activityFlow` to register the result launcher against an activity and launch the request. This means callers must handle the nullable result path and should use the manager rather than retaining an activity themselves. See [ActivityResultManagerImpl.kt](../../../../core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt#L20-L55) and [Activity Result](../activityResult/ActivityResult.md).

The permission manager uses `applicationContext` for `checkSelfPermission`, which does not require an activity. Permission prompts are delegated to the activity-result manager; `currentActivity` is consulted afterward to determine whether to show a rationale. If no rationale is available, the manager reports denial. For a multi-permission request whose delegated result is null, it falls back to checking the current permission grants with the application context. See [PermissionManagerImpl.kt](../../../../core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt#L15-L78) and [Permission](../permission/Permission.md).

In practice, use the application context for application-scoped checks, and use the activity-result/permission managers for UI-mediated work. Read `currentActivity` only as a nullable, momentary reference; use `activityFlow` when a suspending operation needs an eligible activity. For the application-level integration, see [Presentation](../../presentation/Presentation.md).
