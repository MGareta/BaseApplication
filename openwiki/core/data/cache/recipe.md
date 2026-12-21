---
type: concept guide
title: Cache Recipes
description: Practical guidance for reading, writing, invalidating, and bypassing cache entries through ICacheManager. Explains cache scopes, expiry configurations, and the repositoryPattern helper for ApiResult sources.
tags: [cache, data, repositories, Kotlin]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-50913bc69e09a08bf83108a3
    resource: repo://core/data/src/main/java/com/core/data/cache/di/CacheModule.kt
  - id: openwiki-source-b83e2a5dc79eab87da019d88
    resource: repo://core/data/src/main/java/com/core/data/cache/manager/CacheManagerImpl.kt
  - id: openwiki-source-393323f9ce9df35d899650dd
    resource: repo://core/data/src/main/java/com/core/data/cache/manager/ICacheManager.kt
  - id: openwiki-source-c673ad3ef416544d0cf813e2
    resource: repo://core/data/src/main/java/com/core/data/cache/model/CacheEntry.kt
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
  - id: openwiki-source-e59fc8fd9d5e42d7694d2dad
    resource: repo://core/data/src/test/java/com/core/data/cache/CacheManagerTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Cache Recipes

[`ICacheManager`](../../../../core/data/src/main/java/com/core/data/cache/manager/ICacheManager.kt) provides key-based cache operations in either `MEMORY_CACHE` or `DISK_CACHE`. Select the scope at each operation; the interface does not define fallback between scopes. See [Cache](Cache.md) for broader context.

## Read and write an entry

Write an arbitrary non-null value with `cacheData`, a scope, and an `ICacheConfig`. Read it back with the same scope and key, supplying its runtime class; the result is an `ApiResult<T>`. An absent entry is reported as `ApiResult.NoContent` in [the cache tests](../../../../core/data/src/test/java/com/core/data/cache/CacheManagerTest.kt), while a cached value is returned as `ApiResult.Success`.

```kotlin
val config = ImmortalCacheConfig(key = "profile:$userId")

cacheManager.cacheData(
    scope = CacheScope.MEMORY_CACHE,
    config = config,
    data = profile
)

val result = cacheManager.getData(
    scope = CacheScope.MEMORY_CACHE,
    key = config.key,
    kClass = Profile::class
)
```

Keep the key, scope, and expected type aligned between writes and reads. Both scopes serialize values and decode them using the supplied `KClass`, so a key should consistently represent the same data type.

The [scope enum](../../../../core/data/src/main/java/com/core/data/cache/model/CacheScope.kt) has different storage behavior per value: `MEMORY_CACHE` uses an in-process `LruCache`, while `DISK_CACHE` uses Preferences DataStore. The [disk scope](../../../../core/data/src/main/java/com/core/data/cache/scopes/disk/CacheDiskScope.kt) encrypts the key, cache entry, and cached value through `ISecurityManager` with `CipherType.AES`; see [Security](../security/Security.md). The names identify separate stores, not an automatic fallback chain.

## Choose an expiry configuration

[`ImmortalCacheConfig`](../../../../core/data/src/main/java/com/core/data/cache/model/config/ImmortalCacheConfig.kt) with a key creates an entry without a finite TTL. [`TimeToLiveCacheConfig`](../../../../core/data/src/main/java/com/core/data/cache/model/config/TimeToLiveCacheConfig.kt) supplies a key and `kotlin.time.Duration`; its duration is internal to the cache module. Both configurations default `bypassCache` to `false`.

```kotlin
val permanent = ImmortalCacheConfig(key = "lookup:$id")
val shortLived = TimeToLiveCacheConfig(
    key = "summary:$id",
    duration = 30.seconds
)
```

Expired TTL entries are not returned by `getData` (the test verifies this with a negative duration). Use a duration appropriate to the data; this API does not expose a TTL refresh or inspect operation.

## Invalidate entries or scopes

Delete a particular key in one scope, or pass `scope = null` to delete that key across scopes. Use `deleteScope` to clear one entire scope and `clearAll` to clear both memory and disk scopes.

```kotlin
cacheManager.deleteData(CacheScope.MEMORY_CACHE, key = "profile:$userId")
cacheManager.deleteData(scope = null, key = "profile:$userId")
cacheManager.deleteScope(CacheScope.MEMORY_CACHE)
cacheManager.clearAll()
```

These operations are distinct: a scoped key deletion leaves the same key in the other scope intact, and clearing one scope leaves the other intact.

## Use `repositoryPattern` with an `ApiResult` source

[`repositoryPattern`](../../../../core/data/src/main/java/com/core/data/cache/utils/Extensions.kt) first tries the configured scope and key unless `bypassCache` is true. A cache hit is returned as `ApiResult.Success` without invoking the source. If `getData` returns a non-success result, `getOrNull()` yields no value and the helper invokes the source. Successful source data is cached; any other source result is returned unchanged without caching. With bypass enabled, the helper skips the read and calls the source directly; successful source results are still cached under the supplied scope and config. This describes returned `ApiResult` values; exceptions thrown during cache access or source execution are not caught by this helper. The cache tests verify that a second call uses a cached value without another source invocation, and that bypass calls the source again.

```kotlin
val result: ApiResult<Profile> = cacheManager.repositoryPattern(
    scope = CacheScope.DISK_CACHE,
    config = TimeToLiveCacheConfig(
        key = "profile:$userId",
        duration = 5.minutes
    ),
    source = { profileRepository.fetch(userId) }
)
```

Set `bypassCache = true` when a call must not use a cached value. This is a read bypass, not a no-store option: a successful source result is still written to the cache. To call the source without this helper’s cache behavior, invoke the source directly.

```mermaid
flowchart TD
    Start[repositoryPattern] --> Bypass{bypassCache?}
    Bypass -->|yes| Source[Call source]
    Bypass -->|no| Read[Read configured scope and key]
    Read --> Hit{Cache result has data?}
    Hit -->|yes| ReturnHit[Return cached Success]
    Hit -->|no| Source
    Source --> Successful{Source Success?}
    Successful -->|yes| Write[Cache source data]
    Successful -->|no| ReturnSource[Return source result]
    Write --> ReturnSuccess[Return source Success]
```

The diagram shows the helper’s read-through behavior: bypass skips the read, while successful source results are cached in either path.

## Related guidance

- [Cache](Cache.md)
- [Security](../security/Security.md)
- [Session recipes](../session/recipe.md)
