---
type: usage guide
title: Session Recipes
description: Practical recipes for starting, reading, renewing, observing, and invalidating sessions. Explains timer command delivery, activity callbacks, and how to keep cleanup running through caller cancellation.
tags: [sessions, lifecycle, Kotlin, coroutines]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-8bcf26d22c745d267476cff3
    resource: repo://core/data/src/main/java/com/core/data/network/model/ApiResult.kt
  - id: openwiki-source-ccd30048ab20dbfa613aead8
    resource: repo://core/data/src/main/java/com/core/data/session/manager/ISessionManager.kt
  - id: openwiki-source-56c08b42e976bdf84a8338f8
    resource: repo://core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt
  - id: openwiki-source-954377d2ab89b1e00b9e3622
    resource: repo://core/data/src/test/java/com/core/data/session/SessionManagerTest.kt
  - id: openwiki-source-a8f6f071ebaabf16a777b580
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Session Recipes

`ISessionManager` exposes suspend operations for session lifecycle and a `commands` flow for timer notifications. Use the result of `getCurrentSession()` rather than assuming data exists, and put invalidation in `finally`. Because invalidation is suspending, run it inside `NonCancellable` when cleanup must proceed despite caller cancellation.

## Lifecycle at a glance

```mermaid
stateDiagram-v2
    [*] --> Inactive
    Inactive --> Active: startSession
    Active --> Active: restartSessionTimeout
    Active --> Inactive: invalidateSession
    Active --> Active: timer emits Warning
    Active --> Active: timer emits TimeOut
    Active --> Inactive: default activity timeout handler
```

*Session state transitions and the default activity response to timer notifications.*

Timer commands are notifications, not manager state transitions by themselves. In the current implementation, emitting `TimeOut` does not deactivate the session; the default `BaseActivity.onSessionTimeout()` response does so by calling `invalidateSession()` ([manager implementation](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt), [BaseActivity](../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt)).

## Start a session and read it

Start with a user and token, then branch on the result when reading the current session:

```kotlin
sessionManager.startSession(user = user, token = token)

when (val result = sessionManager.getCurrentSession()) {
    is ApiResult.Success -> useSession(result.data)
    is ApiResult.NoContent -> handleNoSession()
    is ApiResult.Error -> handleError(result.httpCode, result.response)
    is ApiResult.Exception -> handleException(result.exception)
}
```

A successful start sets the state to `Active` and stores `SessionData(user, token)` in memory cache. With no cached session, the state is `Inactive` and `getCurrentSession()` returns `ApiResult.NoContent`; after invalidation, the cached session is removed and a read again returns `NoContent`. These outcomes are covered by the manager tests ([manager implementation](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt), [manager tests](../../../../core/data/src/test/java/com/core/data/session/SessionManagerTest.kt)).

## Renew the timeout after activity

Call `restartSessionTimeout()` when user activity should extend the session. The operation does nothing while the state is `Inactive`; while active it cancels and restarts the timer. `BaseActivity.onUserInteraction()` launches this call in the activity lifecycle scope, so subclasses using that base class get interaction-driven renewal ([manager implementation](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt), [BaseActivity](../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt)).

The current timer is five seconds long and emits its warning at the three-second tick; timeout follows at five seconds if the timer is not restarted. Renewal resets those intervals from the renewal call. The API has no duration argument, so do not treat these implementation constants as per-call configuration. The tests verify the warning/timeout order and the reset behavior ([manager implementation](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt), [manager API](../../../../core/data/src/main/java/com/core/data/session/manager/ISessionManager.kt), [manager tests](../../../../core/data/src/test/java/com/core/data/session/SessionManagerTest.kt)).

## Observe warning and timeout commands

Create the collector before `startSession` and keep it active across the countdown. The manager exposes a `receiveAsFlow()` over a conflated channel, which keeps only the latest pending command. If the consumer is absent or not receiving promptly, a pending `Warning` can be replaced by `TimeOut`; this is not a replayable event history:

```kotlin
val observed = mutableListOf<SessionCommand>()
val collector = launch(start = CoroutineStart.UNDISPATCHED) {
    sessionManager.commands
        .take(2)
        .toList(destination = observed)
}

try {
    sessionManager.startSession(user = user, token = token)
    collector.join() // waits until Warning and TimeOut have been received
} finally {
    collector.cancel()
    withContext(NonCancellable) {
        sessionManager.invalidateSession()
    }
}
```

In production, `BaseActivity` collects commands and dispatches `Warning` to the abstract `onSessionWarning()` callback and `TimeOut` to `onSessionTimeout()`. Its default timeout handler invalidates the session; an override that replaces this handler should preserve that cleanup. Warning handling is left to the concrete activity ([manager implementation](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt), [BaseActivity](../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt)).

## Invalidate with guaranteed cleanup

Include startup inside the `try` block as well as the work that uses the session. Run the suspending cleanup in `NonCancellable` if it must execute even when the caller is cancelled:

```kotlin
try {
    sessionManager.startSession(user = user, token = token)
    performSessionWork()
} finally {
    withContext(NonCancellable) {
        sessionManager.invalidateSession()
    }
}
```

Invalidation cancels the timer, sets the manager state to `Inactive`, and deletes the session data from memory cache. Use this pattern to cancel command collectors and attempt invalidation on every exit path; the tests also use `finally` to cancel collection and invalidate the session ([manager implementation](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt), [manager tests](../../../../core/data/src/test/java/com/core/data/session/SessionManagerTest.kt)).
