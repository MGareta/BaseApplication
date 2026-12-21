---
type: concept
title: Environment
description: Documents the mutable environment selection contract, built-in API URL defaults, and how dependency-injected network clients consume the selected value.
tags: [environment, configuration, networking, dependency-injection]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-dbb674f973430ce943e15269
    resource: repo://core/data/src/main/java/com/core/data/download/di/DownloadNetworkModule.kt
  - id: openwiki-source-7d15d67a6934f60fea090e5f
    resource: repo://core/data/src/main/java/com/core/data/environment/di/EnvironmentModule.kt
  - id: openwiki-source-8fdf5bd82cf0ff298a0bf1ae
    resource: repo://core/data/src/main/java/com/core/data/environment/manager/EnvironmentManagerImpl.kt
  - id: openwiki-source-519442025093886523a51706
    resource: repo://core/data/src/main/java/com/core/data/environment/manager/IEnvironmentManager.kt
  - id: openwiki-source-edd791a3a01905fa3e002a81
    resource: repo://core/data/src/main/java/com/core/data/environment/model/Environment.kt
  - id: openwiki-source-005fb49b2efec112d26159fc
    resource: repo://core/data/src/main/java/com/core/data/network/di/builder/RetrofitBuilder.kt
  - id: openwiki-source-e4719247b8217948a22a7745
    resource: repo://core/data/src/main/java/com/core/data/network/di/NetworkModule.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Environment

`Environment` is the app's selected backend configuration. The sealed model has `DEV`, `UAT`, and `PROD` variants, each with a constructor-overridable `apiUrl`. Their defaults are `http://dev.api.example.com`, `http://uat.api.example.com`, and `http://api.example.com`, respectively. The injected `IEnvironmentManager` exposes the selection as a mutable property, and its implementation starts with `Environment.DEV()`. See the [environment model](../../../../core/data/src/main/java/com/core/data/environment/model/Environment.kt), [manager contract](../../../../core/data/src/main/java/com/core/data/environment/manager/IEnvironmentManager.kt), and [implementation](../../../../core/data/src/main/java/com/core/data/environment/manager/EnvironmentManagerImpl.kt).

## Ownership and lifetime

Hilt installs the [environment module](../../../../core/data/src/main/java/com/core/data/environment/di/EnvironmentModule.kt) in `SingletonComponent` and provides one `IEnvironmentManager` as a singleton. This makes the manager the shared in-process selection point for its injected consumers; assigning another `Environment` changes the value they read. The manager contract does not prescribe persistence or a user-facing selection mechanism.

## Network consumption

The [shared network module](../../../../core/data/src/main/java/com/core/data/network/di/NetworkModule.kt) provides a singleton `OkHttpClient` and chooses SSL pinning when that client is constructed. Pinning is enabled only when the selected value equals `Environment.PROD()`; other values disable it. Since the variants are data classes whose `apiUrl` participates in value equality, a `PROD` instance with an overridden `apiUrl` does not equal the default `Environment.PROD()` and follows the non-production branch. The client is a singleton, so changing the manager after its construction does not recreate the client or rerun pinning setup.

`RetrofitBuilder` supports either an `Environment` argument, whose `apiUrl` becomes Retrofit's base URL, or an explicit `url` argument. The [download service provider](../../../../core/data/src/main/java/com/core/data/download/di/DownloadNetworkModule.kt) reads the manager's current `apiUrl` and supplies it through the explicit-URL overload. The resulting `DownloadApiService` is a singleton: its base URL is selected when that service is constructed, not looked up on every request. The builder uses the shared network client; custom interceptors, when provided, are applied through a derived client.

```mermaid
flowchart TD
    M["Singleton IEnvironmentManager"] -->|"current Environment"| O["NetworkModule OkHttpClient provider"]
    O -->|"PROD enables pinning, otherwise disabled"| C["Singleton OkHttpClient"]
    M -->|"environment.apiUrl"| D["Download service provider"]
    D -->|"create builder"| F["RetrofitFactory"]
    F -->|"RetrofitBuilder"| B["RetrofitBuilder"]
    D -->|"selected URL"| B
    B -->|"baseUrl(url)"| S["Singleton DownloadApiService"]
    C -->|"shared client"| S
```

The diagram shows that the manager is read during network-object construction; already-created singleton clients and services do not dynamically follow later changes to the mutable property. The [Retrofit builder](../../../../core/data/src/main/java/com/core/data/network/di/builder/RetrofitBuilder.kt) also allows callers to supply a URL directly instead of using an `Environment` value.

## Verification

[EnvironmentManagerTest](../../../../core/data/src/test/java/com/core/data/environment/EnvironmentManagerTest.kt) verifies that the injected manager defaults to DEV and that DEV, UAT, and PROD can each be assigned and read back. For details on the download API and shared networking setup, see [Download](../download/Download.md) and [Network](../network/Network.md).
