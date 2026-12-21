---
type: runtime entry point
title: Presentation Runtime
description: Documents CoreApp's application startup hook and how it initializes ActivityProvider to expose application context and lifecycle-tracked FragmentActivity references.
tags: [presentation, startup, Android, runtime]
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
  - id: openwiki-source-b93e89ddcc6bb7ffc877b9e1
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt
  - id: openwiki-source-cad10bb1596f0f842c7efb0a
    resource: repo://core/presentation/build.gradle.kts
  - id: openwiki-source-1da62a4b824a6af250353583
    resource: repo://core/presentation/src/main/AndroidManifest.xml
  - id: openwiki-source-7a8a9bf9712d2c5d9bff4f29
    resource: repo://core/presentation/src/main/java/com/core/presentation/CoreApp.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Presentation Runtime

<!-- openwiki: broken internal link [../../../core/data/utils/Utils.md] file "../../../core/data/utils/Utils.md" does not exist. Fix the href or restore the target, then delete this comment. -->
[`CoreApp.kt`](../../../core/presentation/src/main/java/com/core/presentation/CoreApp.kt#L4-L12) defines the presentation module's Android `Application` subclass. Its `onCreate()` first calls `super.onCreate()` and then calls `ActivityProvider.init(this)`. This is the module's root runtime responsibility: install the process-wide [activity provider](../../../core/data/utils/Utils.md) during application startup.

```mermaid
sequenceDiagram
    participant App as Application
    participant Core as CoreApp
    participant Provider as ActivityProvider
    participant Client as Provider client
    App->>Core: onCreate()
    Core->>Core: super.onCreate()
    Core->>Provider: init(this)
    Provider->>Provider: store application context
    Provider->>App: register activity lifecycle callbacks
    App->>Provider: FragmentActivity lifecycle callback
    Provider->>Provider: store weak activity reference
    Client->>Provider: read currentActivity or activityFlow
```

This sequence shows the startup registration and the later path by which FragmentActivity lifecycle events update the provider's activity reference.

## What initialization provides

[`ActivityProvider.kt`](../../../core/data/src/main/java/com/core/data/utils/ActivityProvider.kt#L15-L49) implements the initialization and tracking. `ActivityProvider.init(application)` stores the passed `Application` as its application context and registers the provider as an `Application.ActivityLifecycleCallbacks` listener. The context property is backed by a `lateinit` field assigned during initialization. On activity creation, start, or resume, the provider replaces its weak reference when the activity is a `FragmentActivity`; ordinary `Activity` instances do not become the provided current activity.

The provider exposes two views of that reference:

- `currentActivity` reads the referenced `FragmentActivity` synchronously, returning `null` if there is no live reference or its lifecycle is below `INITIALIZED`.
- `activityFlow` derives a `Flow<FragmentActivity>` from the internal state flow. It suppresses consecutive references to the same activity, drops collected weak references, and filters out activities whose lifecycle is below `INITIALIZED`.

Pause, stop, saved-instance-state, and destroy callbacks do not change the stored reference. The lifecycle-state checks determine whether a referenced activity is currently eligible; they are not a callback-based clearing mechanism.

These APIs are consumed by data-layer operations: the [activity-result manager](../../../core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt#L20-L55) checks `currentActivity` before a request and then uses `activityFlow` to register a result launcher, while the [permission manager](../../../core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt#L15-L78) uses `applicationContext` for permission checks and consults `currentActivity` for rationale decisions. This makes provider setup an application-level dependency of those operations, not per-screen initialization.

## Module boundary

`CoreApp` delegates context and activity tracking to `ActivityProvider` in the data module; it does not implement tracking itself. The presentation module's [build script](../../../core/presentation/build.gradle.kts#L1-L9) applies the `core.presentation` convention plugin and leaves its local `dependencies` block empty. That plugin [configures an Android library and adds `project(":core:data")` as an implementation dependency](../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt#L52-L83), providing the module dependency used by `CoreApp`.

The [presentation manifest](../../../core/presentation/src/main/AndroidManifest.xml#L1-L4) contains no application declaration. It therefore does not select `CoreApp` as an app's `Application` class; app-level selection is outside the startup hook documented here.
