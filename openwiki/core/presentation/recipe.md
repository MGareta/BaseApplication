---
type: initialization recipe
title: Presentation Bootstrap Recipes
description: Use CoreApp as the Android Application base class to initialize ActivityProvider for activity-result and permission workflows. Explains the initialization order and the FragmentActivity state those workflows rely on.
tags: [presentation, initialization, activity-provider, permissions]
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
  - id: openwiki-source-7a8a9bf9712d2c5d9bff4f29
    resource: repo://core/presentation/src/main/java/com/core/presentation/CoreApp.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Presentation Bootstrap Recipes

## Use CoreApp as the Application base class

When using Core's activity-result or permission workflows, make `CoreApp` the base class in the application's `Application` inheritance chain. `CoreApp` is an open `Application` subclass; its `onCreate()` calls `super.onCreate()` first and then calls `ActivityProvider.init(this)`. This is the initialization contract: the provider is set up as part of the base class's normal application creation, without a separate workflow-specific bootstrap call. See [CoreApp.kt](../../../core/presentation/src/main/java/com/core/presentation/CoreApp.kt#L5-L12).

`ActivityProvider.init` stores the supplied `Application` as its application context and registers itself for activity lifecycle callbacks. The provider tracks `FragmentActivity` instances, publishing them when they are created, started, or resumed; it exposes the current eligible activity both as `currentActivity` and through `activityFlow`. Ordinary `Activity` instances are ignored, and a destroyed `FragmentActivity` is not exposed as current because the provider checks its lifecycle state. See [ActivityProvider.kt](../../../core/data/src/main/java/com/core/data/utils/ActivityProvider.kt#L13-L39), [ActivityProvider lifecycle callbacks](../../../core/data/src/main/java/com/core/data/utils/ActivityProvider.kt#L41-L62), and [ActivityProviderTest.kt](../../../core/data/src/test/java/com/core/data/activityProvider/ActivityProviderTest.kt#L21-L52).

```mermaid
sequenceDiagram
    participant App as CoreApp
    participant Provider as ActivityProvider
    participant Consumer as Activity or permission workflow
    App->>App: super.onCreate()
    App->>Provider: init(application)
    Provider->>Provider: store application context
    Provider->>Provider: register activity lifecycle callbacks
    Consumer->>Provider: read currentActivity or activityFlow
```

This sequence shows initialization before later workflows obtain the provider's application context or current activity.

## Why the base-class contract matters

The activity-result manager reads `ActivityProvider.currentActivity` to set up a result request and observes `activityFlow` for the activity on which it registers the launcher. If no current activity is available when it starts, `requestResult` returns `null`. See [ActivityResultManagerImpl.kt](../../../core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt#L20-L43).

The permission manager uses `ActivityProvider.applicationContext` to check existing permission state, and delegates requests through the activity-result manager; it consults `currentActivity` when checking whether to show a rationale. See [PermissionManagerImpl.kt](../../../core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt#L19-L39) and [PermissionManagerImpl requestPermissions](../../../core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt#L41-L77).

Therefore, applications using these workflows should preserve `CoreApp` in their `Application` base-class chain so its `onCreate()` initialization runs. This page documents only that public `CoreApp` contract; it does not prescribe application-module startup wiring or manifest configuration.
