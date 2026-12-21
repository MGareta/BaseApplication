---
type: Permission management
title: Permissions
description: Explains how the permission manager checks existing grants, requests one or many Android permissions, and maps outcomes to rationale-aware statuses. Covers its ActivityResult dependency and singleton Hilt binding.
tags: [permissions, Android, ActivityResult, dependency injection]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-adb835f40633da33b1530a6d
    resource: repo://core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt
  - id: openwiki-source-9c8dca96896b728201b9fe4a
    resource: repo://core/data/src/main/java/com/core/data/activityResult/utils/Extensions.kt
  - id: openwiki-source-fea607045c25ba629c669a29
    resource: repo://core/data/src/main/java/com/core/data/permission/di/PermissionModule.kt
  - id: openwiki-source-2a11263e7ca1c423a41cc497
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/IPermissionManager.kt
  - id: openwiki-source-8db110b80f75527b319ccef0
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt
  - id: openwiki-source-3f1963a91880a12679e91c65
    resource: repo://core/data/src/main/java/com/core/data/permission/model/PermissionStatus.kt
  - id: openwiki-source-f657300c43b408062c1260b1
    resource: repo://core/data/src/main/java/com/core/data/utils/ActivityProvider.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Permissions

`IPermissionManager` separates a synchronous grant check from suspendable single- and multi-permission requests. `PermissionManagerImpl` performs the check against Android's current permission state and delegates prompting to `IActivityResultManager`; request outcomes use the three values in `PermissionStatus`. See the [permission manager contract](../../../../core/data/src/main/java/com/core/data/permission/manager/IPermissionManager.kt#L5-L18), [implementation](../../../../core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt#L13-L79), and [status model](../../../../core/data/src/main/java/com/core/data/permission/model/PermissionStatus.kt#L1-L9).

## Grant checks and statuses

`hasPermission(permission)` calls `ActivityCompat.checkSelfPermission` with `ActivityProvider.applicationContext` and returns `true` only for `PERMISSION_GRANTED`. It does not launch a permission request.

The manager represents request outcomes as:

- `Granted`: the request result says the permission was granted.
- `ShowRationale`: the permission was not granted and the current Activity reports that a rationale should be shown.
- `Denied`: the permission was not granted and no rationale is indicated. This includes the case where there is no current Activity to query.

The rationale decision uses `ActivityProvider.currentActivity` and `shouldShowRequestPermissionRationale`. A missing current Activity therefore does not produce `ShowRationale`.

## Single and multiple requests

`requestPermission(permission)` delegates to the single-permission ActivityResult contract. A `true` result maps to `Granted`; otherwise the manager checks for a rationale and returns `ShowRationale` or `Denied`. The ActivityResult extension converts a null single result to `false`, so that case follows the non-granted path.

`requestPermissions(vararg permissions)` returns a map with one status for each input permission. For a non-null ActivityResult map, each `true` entry becomes `Granted`; all other entries follow the same rationale check as a single request. If the multiple-request result is null, the manager instead rechecks each permission with `hasPermission` and maps only to `Granted` or `Denied`—it does not attempt rationale checks in this fallback.

```mermaid
flowchart TD
    Caller[Caller] --> Single[Single permission request]
    Caller --> Multiple[Multiple permission request]
    Single --> SingleContract[ActivityResult single request]
    SingleContract --> SingleGranted{"Result is true?"}
    SingleGranted -- Yes --> Granted[Granted]
    SingleGranted -- No --> SingleRationale{"Current Activity shows rationale?"}
    SingleRationale -- Yes --> ShowRationale[ShowRationale]
    SingleRationale -- No --> Denied[Denied]
    Multiple --> MultiContract[ActivityResult multiple request]
    MultiContract --> HasMap{"Result map is available?"}
    HasMap -- Yes --> PerPermission["Map each input: true means Granted, otherwise check rationale"]
    PerPermission --> MultiRationale{"Current Activity shows rationale?"}
    MultiRationale -- Yes --> ShowRationale
    MultiRationale -- No --> Denied
    HasMap -- No --> Recheck[Recheck each current grant]
    Recheck --> GrantOrDeny[Map each input to Granted or Denied]
```

This diagram summarizes the two request paths and the null-result fallback.

## ActivityResult and dependency injection

The permission manager depends on `IActivityResultManager` and uses its `RequestPermission` and `RequestMultiplePermissions` contracts through the request extensions in [ActivityResult utilities](../../../../core/data/src/main/java/com/core/data/activityResult/utils/Extensions.kt#L10-L21). The concrete [ActivityResult manager](../../../../core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt#L22-L49) registers a launcher in the current Activity's registry and suspends for its callback. It returns `null` without launching if `ActivityProvider.currentActivity` is absent at call time. Consequently, a request made without a current Activity becomes `Denied` for the single-request API, while the multiple-request API rechecks current grants and returns `Granted` or `Denied`. See [ActivityResult](../activityResult/ActivityResult.md) for the broader subsystem context.

`PermissionModule` provides `IPermissionManager` as a `@Singleton` in Hilt's `SingletonComponent`, constructing `PermissionManagerImpl` with the injected `IActivityResultManager`. The binding is defined in [PermissionModule](../../../../core/data/src/main/java/com/core/data/permission/di/PermissionModule.kt#L11-L22).

## Verification

`PermissionManagerTest` exercises granted and denied direct checks, granted and denied single requests, rationale mapping, per-permission mapping for a multiple request, and the null multiple-result fallback. These tests are useful examples of the observable contract, including the distinction between the single- and multiple-request null handling: [PermissionManagerTest](../../../../core/data/src/test/java/com/core/data/permission/PermissionManagerTest.kt#L40-L251).
