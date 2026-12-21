---
type: developer guide
title: Environment Recipes
description: Select a supported Environment and pass it to RetrofitBuilder so its apiUrl becomes the Retrofit base URL. The active build variant should not be treated as an automatic environment selector.
tags: [environment, retrofit, networking]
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
  - id: openwiki-source-22b973e23c6123c949a6fc4f
    resource: repo://core/data/src/main/java/com/core/data/network/di/factory/RetrofitFactory.kt
  - id: openwiki-source-e4719247b8217948a22a7745
    resource: repo://core/data/src/main/java/com/core/data/network/di/NetworkModule.kt
  - id: openwiki-source-73232596a29cfa93256603a1
    resource: repo://core/data/src/test/java/com/core/data/environment/EnvironmentManagerTest.kt
  - id: openwiki-source-bae6c6101dc3b98055bd055c
    resource: repo://core/data/src/test/java/com/core/data/network/NetworkTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Environment Recipes

`Environment` provides `DEV`, `UAT`, and `PROD` values, with defaults of `http://dev.api.example.com`, `http://uat.api.example.com`, and `http://api.example.com`. Each environment accepts an `apiUrl` override; see [Environment.kt](../../../../core/data/src/main/java/com/core/data/environment/model/Environment.kt#L4-L24).

`IEnvironmentManager.environment` is mutable. `EnvironmentModule` provides `EnvironmentManagerImpl` as a singleton, and the implementation initializes the property to `Environment.DEV()`. Tests verify that default and assigning each supported environment; see [IEnvironmentManager.kt](../../../../core/data/src/main/java/com/core/data/environment/manager/IEnvironmentManager.kt#L3-L8), [EnvironmentManagerImpl.kt](../../../../core/data/src/main/java/com/core/data/environment/manager/EnvironmentManagerImpl.kt#L3-L8), [EnvironmentModule.kt](../../../../core/data/src/main/java/com/core/data/environment/di/EnvironmentModule.kt#L10-L18), and [EnvironmentManagerTest.kt](../../../../core/data/src/test/java/com/core/data/environment/EnvironmentManagerTest.kt#L18-L42). Set the property explicitly; the inspected manager implementation does not choose an environment from a build variant.

## Build a service for the selected environment

Choose the environment explicitly, then pass that value to the environment overload of `RetrofitBuilder.build`. The builder reads `environment.apiUrl` and sets it as the Retrofit base URL. For example:

```kotlin
environmentManager.environment = Environment.UAT()

val api = retrofitFactory.create().build(
    kClass = NetworkApiService::class.java,
    environment = environmentManager.environment,
    interceptors = emptyList()
)
```

The Retrofit factory creates the builder, and the builder constructs a service from either an `Environment` or an explicit `url`; it uses the selected value as the Retrofit base URL. The networking tests verify both URL routes ([RetrofitFactory.kt](../../../../core/data/src/main/java/com/core/data/network/di/factory/RetrofitFactory.kt#L6-L10), [RetrofitBuilder.kt](../../../../core/data/src/main/java/com/core/data/network/di/builder/RetrofitBuilder.kt#L14-L45), [NetworkTest.kt](../../../../core/data/src/test/java/com/core/data/network/NetworkTest.kt#L135-L160)). If the URL is not one of the supported environments, use the `url` overload. The download module uses that overload with `environmentManager.environment.apiUrl`, illustrating how an existing service receives the selected manager URL ([DownloadNetworkModule.kt](../../../../core/data/src/main/java/com/core/data/download/di/DownloadNetworkModule.kt#L14-L26)).

Both overloads accept interceptors. When the list is non-empty, the builder adds them to a new OkHttp client based on the injected client for that Retrofit; tests exercise the custom interceptor on both overloads ([RetrofitBuilder.kt](../../../../core/data/src/main/java/com/core/data/network/di/builder/RetrofitBuilder.kt#L47-L60), [NetworkTest.kt](../../../../core/data/src/test/java/com/core/data/network/NetworkTest.kt#L163-L207)).

## Network-client timing and SSL pinning

Set the environment before network client creation. `NetworkModule` provides a singleton `OkHttpClient` and chooses SSL pinning by comparing the manager's current value to `Environment.PROD()`; later changing the mutable property does not itself recreate this already-provided client. The network test checks the non-production configuration ([NetworkModule.kt](../../../../core/data/src/main/java/com/core/data/network/di/NetworkModule.kt#L44-L60), [NetworkTest.kt](../../../../core/data/src/test/java/com/core/data/network/NetworkTest.kt#L73-L80)).

`PROD` is a data class whose constructor includes `apiUrl`, while the pinning check compares against the default `Environment.PROD()`. A custom `Environment.PROD(apiUrl = ...)` therefore does not match that check and follows the non-production SSL path; account for this before overriding the production URL ([Environment.kt](../../../../core/data/src/main/java/com/core/data/environment/model/Environment.kt#L19-L24), [NetworkModule.kt](../../../../core/data/src/main/java/com/core/data/network/di/NetworkModule.kt#L53-L57)).

```mermaid
sequenceDiagram
    participant Caller
    participant Manager as IEnvironmentManager
    participant Factory as RetrofitFactory
    participant Builder as RetrofitBuilder
    participant Env as Environment
    participant Retrofit
    Caller->>Manager: assign selected environment
    Caller->>Factory: create()
    Factory-->>Caller: RetrofitBuilder
    Caller->>Builder: build(kClass, environment, interceptors)
    Builder->>Env: read apiUrl
    Builder->>Retrofit: baseUrl(apiUrl) then create service
```

This sequence shows the explicit environment-to-Retrofit construction path; it does not imply that changing a build variant changes the manager’s environment.
