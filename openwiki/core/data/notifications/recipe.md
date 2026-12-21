---
type: how-to
title: Notification Recipes
description: Shows how to request Android notification permission safely, query the notification permission contract across Android versions, and dismiss an active notification by tag.
tags: [Android, notifications, permissions, Kotlin]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-a56635df0f53aef410e3990b
    resource: repo://core/data/src/main/AndroidManifest.xml
  - id: openwiki-source-dbc1b1c3368eb79771c2ae51
    resource: repo://core/data/src/main/java/com/core/data/notifications/manager/NotificationsManagerImpl.kt
  - id: openwiki-source-8db110b80f75527b319ccef0
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt
  - id: openwiki-source-3f1963a91880a12679e91c65
    resource: repo://core/data/src/main/java/com/core/data/permission/model/PermissionStatus.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Notification Recipes

`INotificationsManager` provides a request, an enabled-state query, and a status-bar notification dismissal operation. The data module declares `android.permission.POST_NOTIFICATIONS` in its [manifest](../../../../core/data/src/main/AndroidManifest.xml#L10-L10).

## Request notification permission

`enableDeviceNotifications()` delegates a request for `POST_NOTIFICATIONS` to the permission manager and returns its `PermissionStatus` inside `ApiResult.Success`. The method is annotated `@RequiresApi(Build.VERSION_CODES.TIRAMISU)`: call it only after confirming Android 13 (API 33) or later. Do not treat this method as platform-safe below API 33.

```kotlin
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
    val result = notificationsManager.enableDeviceNotifications()
    // Handle the returned ApiResult<PermissionStatus>.
}
```

The permission must be declared in the manifest, as shown above. `ApiResult.Success` wraps the permission outcome; it does not mean the user necessarily granted permission. `PermissionStatus` can be `Granted`, `Denied`, or `ShowRationale` ([model](../../../../core/data/src/main/java/com/core/data/permission/model/PermissionStatus.kt#L1-L8)).

## Query the device-notification permission contract

`areDeviceNotificationsEnabled()` can be called across Android versions. On API 33 and later it asks the permission manager whether `POST_NOTIFICATIONS` is granted; below API 33 it returns `true` without querying that manager. Both paths return `ApiResult.Success<Boolean>`. Thus, the pre-33 result is this library's compatibility default, not a check of the device's broader notification settings.

```kotlin
val result = notificationsManager.areDeviceNotificationsEnabled()
```

The request and query paths are summarized below. The request call is shown behind an API 33 guard because its implementation is annotated `@RequiresApi(TIRAMISU)`.

```mermaid
sequenceDiagram
    actor Caller
    participant Notifier as NotificationsManager
    participant Permission as PermissionManager
    Caller->>Caller: Guard request with Android 13 check
    opt API 33 or later
        Caller->>Notifier: enableDeviceNotifications()
        Notifier->>Permission: requestPermission POST_NOTIFICATIONS
        Permission-->>Notifier: PermissionStatus
        Notifier-->>Caller: ApiResult.Success
    end
    Caller->>Notifier: areDeviceNotificationsEnabled()
    alt API 33 or later
        Notifier->>Permission: hasPermission POST_NOTIFICATIONS
        Permission-->>Notifier: Boolean
    else Before API 33
        Notifier->>Notifier: Use true without permission lookup
    end
    Notifier-->>Caller: ApiResult.Success Boolean
```

This sequence shows permission delegation and the API-level branch for the enabled-state query.

## Dismiss an active notification by tag

Pass the notification's tag as the `id` argument to `erasedNotificationFromStatusBar()`. Despite the parameter name, the implementation compares it with each active notification's `tag`; after finding the first match, it cancels that entry using the tag and the matched notification's numeric ID. If no active notification has that tag, the method does nothing.

```kotlin
notificationsManager.erasedNotificationFromStatusBar(id = notificationTag)
```

```mermaid
sequenceDiagram
    actor Caller
    participant Notifier as NotificationsManager
    participant System as AndroidNotificationManager
    participant Compat as NotificationManagerCompat
    Caller->>Notifier: erasedNotificationFromStatusBar(tag)
    Notifier->>System: Read activeNotifications
    System-->>Notifier: Active notifications
    Notifier->>Notifier: Find first entry with matching tag
    alt Matching tag exists
        Notifier->>Compat: cancel(tag, matched numeric ID)
    else No matching tag
        Notifier->>Notifier: Do nothing
    end
```

This sequence shows that dismissal targets an active notification by tag and is a no-op when no tag matches.

The implementation is in [NotificationsManagerImpl](../../../../core/data/src/main/java/com/core/data/notifications/manager/NotificationsManagerImpl.kt#L18-L58), with the API contract in [INotificationsManager](../../../../core/data/src/main/java/com/core/data/notifications/manager/INotificationsManager.kt#L5-L13). The [manager tests](../../../../core/data/src/test/java/com/core/data/notifications/NotificationsManagerTest.kt#L38-L144) cover permission forwarding, the API 33 permission check, the pre-33 `true` default, and dismissal of a notification with the matching tag.
