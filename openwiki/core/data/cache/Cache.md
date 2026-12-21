---
type: concept
title: Cache
description: Explains how the data layer dispatches cache operations to in-memory and encrypted disk scopes, applies TTL or immortal retention, and wraps repository calls with cache-first behavior. Also describes serialization and the scope boundaries exposed to callers.
tags: [cache, persistence, serialization, data-layer]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-50913bc69e09a08bf83108a3
    resource: repo://core/data/src/main/java/com/core/data/cache/di/CacheModule.kt
  - id: openwiki-source-b83e2a5dc79eab87da019d88
    resource: repo://core/data/src/main/java/com/core/data/cache/manager/CacheManagerImpl.kt
  - id: openwiki-source-c673ad3ef416544d0cf813e2
    resource: repo://core/data/src/main/java/com/core/data/cache/model/CacheEntry.kt
  - id: openwiki-source-b75c84af52e9d2116fe8aa58
    resource: repo://core/data/src/main/java/com/core/data/cache/model/CacheScope.kt
  - id: openwiki-source-24d346903c5c5b3a430308d1
    resource: repo://core/data/src/main/java/com/core/data/cache/model/config/ICacheConfig.kt
  - id: openwiki-source-bae8dc8f1aae40878c493957
    resource: repo://core/data/src/main/java/com/core/data/cache/model/config/ImmortalCacheConfig.kt
  - id: openwiki-source-c0e38d0462ee7916e3ccc259
    resource: repo://core/data/src/main/java/com/core/data/cache/model/config/TimeToLiveCacheConfig.kt
  - id: openwiki-source-fd34417357ef8c2de79703f7
    resource: repo://core/data/src/main/java/com/core/data/cache/scopes/disk/CacheDiskScope.kt
  - id: openwiki-source-43766b083219a759fdfc7cc8
    resource: repo://core/data/src/main/java/com/core/data/cache/scopes/memory/CacheMemoryScope.kt
  - id: openwiki-source-e57ef671796a94c298aabe48
    resource: repo://core/data/src/main/java/com/core/data/cache/utils/Extensions.kt
  - id: openwiki-source-d361042cd9f6bf36dd832b3f
    resource: repo://core/data/src/main/java/com/core/data/network/utils/Extensions.kt
  - id: openwiki-source-56c08b42e976bdf84a8338f8
    resource: repo://core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt
  - id: openwiki-source-e59fc8fd9d5e42d7694d2dad
    resource: repo://core/data/src/test/java/com/core/data/cache/CacheManagerTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Cache

The data layer exposes one `ICacheManager` over the two `CacheScope` values, `MEMORY_CACHE` and `DISK_CACHE`, each bound to an `ICacheScope` implementation. The manager routes operations to the selected scope, while the repository helper adds cache-first lookup around a source call. Both backends serialize values to JSON and apply the configured expiration duration; the disk backend encrypts the stored key and payload through `ISecurityManager`.

## Scopes and manager

`CacheManagerImpl` receives a map from `CacheScope` to `ICacheScope`. `cacheData` writes to the selected scope; `getData` returns an `ApiResult.Exception` if that scope is not registered, while writes and targeted deletes silently do nothing for an unregistered scope. `deleteData` can also target every scope, and `deleteScope` or `clearAll` clear one or all backends. `CacheModule` binds both implementations in the singleton Hilt component and provides a singleton manager and shared `Json` configuration ([CacheManagerImpl](../../../../core/data/src/main/java/com/core/data/cache/manager/CacheManagerImpl.kt), [CacheModule](../../../../core/data/src/main/java/com/core/data/cache/di/CacheModule.kt), [CacheScope](../../../../core/data/src/main/java/com/core/data/cache/model/CacheScope.kt)).

| Scope | Storage and behavior |
| --- | --- |
| `MEMORY_CACHE` | Uses Android `LruCache<String, CacheEntry>`. Its configured capacity is derived as `ActivityManager.memoryClass * 1024 * 1024 / 8`; writes replace any existing key. |
| `DISK_CACHE` | Uses Preferences DataStore named `cache`. The key, serialized `CacheEntry`, and serialized value are encrypted with AES via `ISecurityManager`; lookup finds a stored key by decrypting candidate preference keys. |

Each scope implements the same `putData`, `getData`, `deleteData`, and `clearAll` contract. The memory backend stores serialized value text with expiration metadata in its `CacheEntry`. The disk backend encrypts the serialized value, then encrypts the enclosing entry and key before writing to DataStore. It decrypts and deserializes those layers when retrieving a value ([ICacheScope](../../../../core/data/src/main/java/com/core/data/cache/scopes/ICacheScope.kt), [CacheMemoryScope](../../../../core/data/src/main/java/com/core/data/cache/scopes/memory/CacheMemoryScope.kt), [CacheDiskScope](../../../../core/data/src/main/java/com/core/data/cache/scopes/disk/CacheDiskScope.kt)).

## Configuration, expiry, and serialization

`ICacheConfig` supplies a key and `bypassCache` flag. `ImmortalCacheConfig` defaults `bypassCache` to `false` and represents an entry with infinite duration. `TimeToLiveCacheConfig` also defaults the flag to `false` and carries a `Duration`. Both scopes map these known configurations to their duration; an unknown implementation of `ICacheConfig` falls back to infinite duration ([ICacheConfig](../../../../core/data/src/main/java/com/core/data/cache/model/config/ICacheConfig.kt), [ImmortalCacheConfig](../../../../core/data/src/main/java/com/core/data/cache/model/config/ImmortalCacheConfig.kt), [TimeToLiveCacheConfig](../../../../core/data/src/main/java/com/core/data/cache/model/config/TimeToLiveCacheConfig.kt)).

Each `CacheEntry` records its creation timestamp. On reads, both scopes return `ApiResult.NoContent` for a missing or expired entry; expiry is calculated by comparing the timestamp plus duration with the current time, and infinite entries never expire. The read paths do not explicitly remove expired entries, leaving cleanup to overwrite, explicit deletion/clear, or (in memory) LRU eviction. A live value is decoded using the requested `KClass` serializer. Serialization at write time uses `DynamicLookupSerializer`; the shared `Json` instance is configured to tolerate unknown keys and coerce input values, among other settings ([CacheEntry](../../../../core/data/src/main/java/com/core/data/cache/model/CacheEntry.kt), [Extensions](../../../../core/data/src/main/java/com/core/data/cache/utils/Extensions.kt), [CacheModule](../../../../core/data/src/main/java/com/core/data/cache/di/CacheModule.kt)).

## Repository helper

`ICacheManager.repositoryPattern` first tries the selected scope unless `config.bypassCache` is true. It unwraps the read with `getOrNull()`, so any non-`Success` cache result is treated as a miss. If a value exists, the helper returns it as `ApiResult.Success` without invoking the source. Otherwise it calls the source and stores the result only when the source succeeds, returning the original source result. A bypass therefore skips cache reads but does not prevent a successful source result from being written back ([cache helper](../../../../core/data/src/main/java/com/core/data/cache/utils/Extensions.kt), [ApiResult helpers](../../../../core/data/src/main/java/com/core/data/network/utils/Extensions.kt)).

```mermaid
flowchart TD
    Start["repositoryPattern called"] --> Bypass{"bypassCache enabled?"}
    Bypass -- "Yes" --> Source["Run source"]
    Bypass -- "No" --> Read["Read requested scope"]
    Read --> Hit{"Usable cached value?"}
    Hit -- "Yes" --> Cached["Return cached value"]
    Hit -- "No" --> Source
    Source --> Success{"Source succeeded?"}
    Success -- "Yes" --> Store["Cache source value"]
    Store --> Result["Return source result"]
    Success -- "No" --> Result
```

This flow shows the helper’s cache-read decision and its success-only write-through behavior ([cache helper](../../../../core/data/src/main/java/com/core/data/cache/utils/Extensions.kt)).

## Session integration

`SessionManagerImpl` uses `MEMORY_CACHE` for the current session. Starting a session starts its countdown, marks the session active, and stores the user and token in `SessionData` under `Constants.SESSION_CACHE_KEY` with `ImmortalCacheConfig`. `getCurrentSession` reads that key; invalidation cancels the countdown, marks the session inactive, and deletes the entry. `restartSessionTimeout` has no effect while the session is inactive ([SessionManagerImpl](../../../../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt)).

`CacheManagerTest` exercises reads and writes in both scopes, scoped and cross-scope deletion, scoped and global clearing, expired TTL misses, and repository cache hits plus bypass behavior ([CacheManagerTest](../../../../core/data/src/test/java/com/core/data/cache/CacheManagerTest.kt)).
