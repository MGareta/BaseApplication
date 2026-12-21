---
type: Android notification permission flow
title: Notifications
description: Explains how notification permission is requested and checked across Android versions, and how an active notification is dismissed by its tag.
tags: [Android, notifications, permissions]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-a56635df0f53aef410e3990b
    resource: repo://core/data/src/main/AndroidManifest.xml
  - id: openwiki-source-88057a5a73564d986040902f
    resource: repo://core/data/src/main/java/com/core/data/notifications/di/NotificationsModule.kt
  - id: openwiki-source-dbc1b1c3368eb79771c2ae51
    resource: repo://core/data/src/main/java/com/core/data/notifications/manager/NotificationsManagerImpl.kt
  - id: openwiki-source-8db110b80f75527b319ccef0
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt
  - id: openwiki-source-a27913dd056707ae98e83b40
    resource: repo://core/data/src/test/java/com/core/data/notifications/NotificationsManagerTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Notifications

`INotificationsManager` exposes device notification enablement, enabled-state checks, and dismissal of a notification from the status bar. The data module declares `android.permission.POST_NOTIFICATIONS`; on Android 13 (API 33) and later, notification enablement is permission-gated.

## Permission behavior

`NotificationsManagerImpl.enableDeviceNotifications()` requests `POST_NOTIFICATIONS` through `IPermissionManager.requestPermission()` and returns the resulting `PermissionStatus` inside `ApiResult.Success`. The method is annotated `@RequiresApi(Build.VERSION_CODES.TIRAMISU)`, so callers should use it only on Android 13 and later. The permission is declared in [the data module manifest](../../../../core/data/src/main/AndroidManifest.xml#L10-L10).

The concrete permission manager checks existing permission state with `ActivityCompat.checkSelfPermission()` using the application context. For a request, it delegates to `IActivityResultManager`; a granted result becomes `PermissionStatus.Granted`. Otherwise, it returns `ShowRationale` only when the current activity reports that a rationale should be shown, and `Denied` in other cases. These statuses are passed through by the notifications manager.

For `areDeviceNotificationsEnabled()`, Android 13+ checks `POST_NOTIFICATIONS` through `IPermissionManager.hasPermission()`. On earlier Android versions the method returns `true` without querying the permission manager. Both branches return `ApiResult.Success` containing the Boolean result.

```mermaid
flowchart TD
    Start[Notification enabled-state check] --> Version{Android 13 or later?}
    Version -->|Yes| Check[Check POST_NOTIFICATIONS permission]
    Version -->|No| Assume[Use enabled state true]
    Check --> Result[Return ApiResult.Success with Boolean]
    Assume --> Result
```

This diagram shows the version-dependent enabled-state check; enablement itself requests the runtime permission on Android 13+.

The permission manager owns the permission operations, while the notifications manager owns the Android-version branch and result wrapping. The Hilt module provides `INotificationsManager` as a singleton, supplying the application context and `IPermissionManager` to `NotificationsManagerImpl`.

## Dismissal by active notification tag

`erasedNotificationFromStatusBar(id)` searches the system's active notifications for the first entry whose `tag` equals `id`. When a match exists, it cancels that notification using the tag and the matched notification's numeric ID. If there is no matching active tag, it does nothing. Despite the method's `erased` spelling, it removes an active status-bar notification; it does not erase stored notification data.

Tests exercise permission forwarding and returned status, enabled/disabled permission results on Android 13, the pre-13 `true` default without a permission check, and removal of a notification with the matching tag. See [the notifications manager implementation](../../../../core/data/src/main/java/com/core/data/notifications/manager/NotificationsManagerImpl.kt#L18-L58), [its interface](../../../../core/data/src/main/java/com/core/data/notifications/manager/INotificationsManager.kt#L5-L13), [the permission manager interface](../../../../core/data/src/main/java/com/core/data/permission/manager/IPermissionManager.kt#L5-L15), [permission handling implementation](../../../../core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt#L20-L51), [Hilt wiring](../../../../core/data/src/main/java/com/core/data/notifications/di/NotificationsModule.kt#L13-L26), and [manager tests](../../../../core/data/src/test/java/com/core/data/notifications/NotificationsManagerTest.kt#L38-L144).
