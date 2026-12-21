---
type: system concept
title: Sessions
description: Explains how session state and cached credentials are managed, how timeout commands are emitted and consumed, and how presentation activity interactions extend the timeout.
tags: [sessions, authentication, timeout, cache, presentation]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-43766b083219a759fdfc7cc8
    resource: repo://core/data/src/main/java/com/core/data/cache/scopes/memory/CacheMemoryScope.kt
  - id: openwiki-source-18cc41ac67eeca6a221490bb
    resource: repo://core/data/src/main/java/com/core/data/session/di/SessionModule.kt
  - id: openwiki-source-56c08b42e976bdf84a8338f8
    resource: repo://core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt
  - id: openwiki-source-cc2e8359b4b7ce5da1570332
    resource: repo://core/data/src/main/java/com/core/data/session/model/SessionData.kt
  - id: openwiki-source-96e649b3e8d794f0bd618089
    resource: repo://core/data/src/main/java/com/core/data/session/utils/Constants.kt
  - id: openwiki-source-a8f6f071ebaabf16a777b580
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Sessions

`ISessionManager` coordinates a small in-memory session lifecycle: an `Active` or `Inactive` flag, cached `SessionData` containing a user and token, and a countdown timer that sends warning and timeout commands. Hilt provides the manager as a singleton. The flag is not derived from the cache: starting or invalidating a session updates both separately. ([manager contract](../../../../core/data/src/main/java/com/core/data/session/manager/ISessionManager.kt#L10-L23), [manager implementation](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt#L21-L95), [dependency binding](../../../../core/data/src/main/java/com/core/data/session/di/SessionModule.kt#L12-L23), [session models](../../../../core/data/src/main/java/com/core/data/session/model/SessionState.kt#L1-L7))

## Session lifecycle and timeout

Starting a session starts the countdown, sets the state to `Active`, and writes the user and token as `SessionData` to `MEMORY_CACHE` with an `ImmortalCacheConfig`. Invalidating cancels the countdown, sets the state to `Inactive`, and deletes the session key from that cache. The key is generated once from a UUID when `Constants` is initialized. `getCurrentSession()` reads that key and returns the cache manager's `ApiResult<SessionData>`; it does not inspect or change `sessionState`. ([start, invalidate, and read operations](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt#L42-L95), [credential model](../../../../core/data/src/main/java/com/core/data/session/model/SessionData.kt#L1-L10), [session key](../../../../core/data/src/main/java/com/core/data/session/utils/Constants.kt#L1-L7), [cache interface](../../../../core/data/src/main/java/com/core/data/cache/manager/ICacheManager.kt#L10-L31))

`ImmortalCacheConfig` means the memory entry has infinite TTL, not guaranteed retention: `CacheMemoryScope` stores entries in a bounded Android `LruCache`, so an entry can be evicted. A missing entry reads as `ApiResult.NoContent`; session state is not restored from the cache. This is a memory cache, not a durable credential store. ([memory cache and expiry policy](../../../../core/data/src/main/java/com/core/data/cache/scopes/memory/CacheMemoryScope.kt#L27-L57), [missing-entry read](../../../../core/data/src/main/java/com/core/data/cache/scopes/memory/CacheMemoryScope.kt#L71-L82), [session state and cache lookup](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt#L42-L95))

The timer has a five-second timeout and a three-second tick interval. On a tick at or below the warning interval it tries to send `Warning`; when the timer finishes it tries to send `TimeOut`. Restarting the timeout is a no-op while inactive; while active it cancels and starts the same timer again. These timer callbacks enqueue commands, rather than directly changing the session state or deleting cached credentials. ([timer and command handling](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt#L15-L41), [restart behavior](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt#L69-L83), [command types](../../../../core/data/src/main/java/com/core/data/session/model/SessionCommand.kt#L1-L7))

```mermaid
sequenceDiagram
    participant Caller as Session caller
    participant UI as BaseActivity
    participant Manager as SessionManager
    participant Timer as CountDownTimer
    participant Cache as CacheManager
    participant Cmd as Command Flow
    Caller->>Manager: startSession with user and token
    Manager->>Timer: start countdown
    Manager->>Cache: cache credentials in memory
    opt active user interaction
        UI->>Manager: restartSessionTimeout
        Manager->>Timer: cancel then start
    end
    Timer-->>Cmd: Warning on eligible tick
    Timer-->>Cmd: TimeOut on finish
    Cmd-->>UI: flow collection dispatches command
    alt Warning
        UI->>UI: call onSessionWarning
    else TimeOut
        UI->>Manager: default onSessionTimeout invalidates
        Manager->>Timer: cancel
        Manager->>Cache: delete session data
    end
```
This sequence connects timeout callbacks to activity handlers without conflating commands with the manager's separate `Active`/`Inactive` state.

## Command delivery and activity behavior

Commands are sent with `trySend` into a `Channel.CONFLATED` and exposed as a `Flow` via `receiveAsFlow()`. Conflation means a newer command can replace one still pending in the channel, so this is not a durable event log. The base activity collects the flow from Compose, applies `distinctUntilChanged()` and `collectLatest`, and dispatches `Warning` to the abstract `onSessionWarning()` callback and `TimeOut` to `onSessionTimeout()`. Its `distinctUntilChanged()` also suppresses consecutive identical commands at this collector. The default timeout handler launches session invalidation; subclasses may override it. ([channel and timer commands](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt#L21-L41), [activity collector and handlers](../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt#L55-L76), [default timeout handler](../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt#L178-L187))

`BaseActivity.onUserInteraction()` launches `restartSessionTimeout()`, connecting activity-level interaction to the manager's inactivity timeout. As a result, interactions extend an active session's timer but do not activate an inactive session. ([activity interaction hook](../../../../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt#L170-L176), [active-only restart](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt#L69-L83))

## Verified behavior

The tests verify that invalidation leaves the manager inactive with no cached session, start activates it and makes the credential pair readable, and invalidation removes that data. They also collect and assert `Warning` then `TimeOut`, and verify that restarting while inactive is a no-op while restarting an active timer delays the next warning. Timer assertions use the main-looper test clock. ([session manager tests](../../../../core/data/src/test/java/com/core/data/session/SessionManagerTest.kt#L25-L181))
