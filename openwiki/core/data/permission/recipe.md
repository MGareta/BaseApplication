---
type: usage guide
title: Permission Recipes
description: Check permission state and request one or several permissions through IPermissionManager. Explains Granted, ShowRationale, Denied, and the fallback used when a multi-permission result is null.
tags: [permissions, Android, recipes]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-adb835f40633da33b1530a6d
    resource: repo://core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt
  - id: openwiki-source-9c8dca96896b728201b9fe4a
    resource: repo://core/data/src/main/java/com/core/data/activityResult/utils/Extensions.kt
  - id: openwiki-source-2a11263e7ca1c423a41cc497
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/IPermissionManager.kt
  - id: openwiki-source-8db110b80f75527b319ccef0
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt
  - id: openwiki-source-3f1963a91880a12679e91c65
    resource: repo://core/data/src/main/java/com/core/data/permission/model/PermissionStatus.kt
  - id: openwiki-source-c10a279edf6c018c181c7ea5
    resource: repo://core/data/src/test/java/com/core/data/permission/PermissionManagerTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Permission Recipes

<!-- openwiki: broken internal link [../../../../core/data/permission/Permission.md] file "../../../../core/data/permission/Permission.md" does not exist. Fix the href or restore the target, then delete this comment. -->
<!-- openwiki: broken internal link [../../../../core/data/activityResult/recipe.md] file "../../../../core/data/activityResult/recipe.md" does not exist. Fix the href or restore the target, then delete this comment. -->
Use [IPermissionManager](../../../../core/data/src/main/java/com/core/data/permission/manager/IPermissionManager.kt) to inspect current permission state or launch a permission request. Its `hasPermission` check is synchronous; `requestPermission` and `requestPermissions` are suspend functions. The request APIs report outcomes from [PermissionStatus](../../../../core/data/src/main/java/com/core/data/permission/model/PermissionStatus.kt) rather than booleans. See the [Permission API](../../../../core/data/permission/Permission.md) and [activity-result recipes](../../../../core/data/activityResult/recipe.md) for neighboring context.

## Check and request one permission

Check current state before deciding whether the app needs to request a permission. A check does not launch a system prompt.

```kotlin
val camera = Manifest.permission.CAMERA

if (permissionManager.hasPermission(camera)) {
    // Continue with the feature that needs the permission.
} else {
    when (permissionManager.requestPermission(camera)) {
        PermissionStatus.Granted -> {
            // Continue with the feature.
        }
        PermissionStatus.ShowRationale -> {
            // Explain why the permission is needed; request again only if appropriate.
        }
        PermissionStatus.Denied -> {
            // Do not continue with the permission-dependent feature.
        }
    }
}
```

Call the suspend request from a coroutine or another suspend function. A successful request maps to `Granted`. After an unsuccessful request, the manager checks `shouldShowRequestPermissionRationale` for the current activity: `true` maps to `ShowRationale`; otherwise the result is `Denied`. If there is no current activity to check, the result also falls back to `Denied`.

## Request several permissions

Pass the permissions as varargs. The result is a map keyed by the requested permission strings, with an independent status for each permission; handle each result rather than treating the request as all-or-nothing.

```kotlin
val requested = arrayOf(
    Manifest.permission.CAMERA,
    Manifest.permission.RECORD_AUDIO,
)

val statuses = permissionManager.requestPermissions(*requested)

statuses.forEach { (permission, status) ->
    when (status) {
        PermissionStatus.Granted -> {
            // This permission is available.
        }
        PermissionStatus.ShowRationale -> {
            // Explain why this permission is needed.
        }
        PermissionStatus.Denied -> {
            // This permission is unavailable.
        }
    }
}
```

When the underlying multi-permission request returns a result map, each `true` entry becomes `Granted`. A false or absent entry follows the same rationale check as a single request, becoming `ShowRationale` only when the current activity reports that rationale should be shown; otherwise it becomes `Denied`.

```mermaid
flowchart TD
  request["requestPermissions call"] --> available{"Result map available?"}
  available -->|yes| map["Map each requested permission"]
  map --> granted{"Result entry is true?"}
  granted -->|yes| isGranted["Granted"]
  granted -->|no| rationale{"Current activity says show rationale?"}
  rationale -->|yes| showRationale["ShowRationale"]
  rationale -->|no| denied["Denied"]
  available -->|no null result| current["Check current permission state"]
  current --> currentGranted{"Permission currently granted?"}
  currentGranted -->|yes| fallbackGranted["Granted"]
  currentGranted -->|no| fallbackDenied["Denied"]
```

The diagram shows multi-request mapping, including the null-result fallback.

## If the multi-request result is null

`requestPermissions` still returns a map; callers do not receive the adapter's nullable result. The lower-level [multi-permission helper](../../../../core/data/src/main/java/com/core/data/activityResult/utils/Extensions.kt) preserves that nullable result, and [ActivityResultManagerImpl](../../../../core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt) returns null when there is no current activity from which to calculate a result key. If the lower-level result is null, the permission manager rechecks each requested permission with `hasPermission`: currently granted permissions map to `Granted`, and all others map to `Denied`. This fallback does not produce `ShowRationale` because it does not run the rationale check. Use the returned map as usual, and do not branch on a nullable map result.
