---
type: concept
title: Networking Recipes
description: Patterns for creating Retrofit services from an environment or explicit URL, adding per-service OkHttp interceptors, and handling each ApiResult outcome.
tags: [networking, retrofit, api-results, okhttp, android]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-c771c94e35282ba1d20794e0
    resource: repo://core/data/src/main/java/com/core/data/network/adapter/NetworkResultCall.kt
  - id: openwiki-source-9885a873526370c1bbbdd7f2
    resource: repo://core/data/src/main/java/com/core/data/network/adapter/NetworkResultCallAdapterFactory.kt
  - id: openwiki-source-005fb49b2efec112d26159fc
    resource: repo://core/data/src/main/java/com/core/data/network/di/builder/RetrofitBuilder.kt
  - id: openwiki-source-22b973e23c6123c949a6fc4f
    resource: repo://core/data/src/main/java/com/core/data/network/di/factory/RetrofitFactory.kt
  - id: openwiki-source-e4719247b8217948a22a7745
    resource: repo://core/data/src/main/java/com/core/data/network/di/NetworkModule.kt
  - id: openwiki-source-8bcf26d22c745d267476cff3
    resource: repo://core/data/src/main/java/com/core/data/network/model/ApiResult.kt
  - id: openwiki-source-0abb014cae2532dca1a2ff8c
    resource: repo://core/data/src/main/java/com/core/data/network/ssl/NetworkTrustManager.kt
  - id: openwiki-source-c0328401979ebaee414f1d2c
    resource: repo://core/data/src/main/java/com/core/data/network/ssl/SSLPinning.kt
  - id: openwiki-source-d361042cd9f6bf36dd832b3f
    resource: repo://core/data/src/main/java/com/core/data/network/utils/Extensions.kt
  - id: openwiki-source-110deef337b0f747e5a3edf7
    resource: repo://core/data/src/main/java/com/core/data/network/utils/SafeApiCall.kt
  - id: openwiki-source-bae6c6101dc3b98055bd055c
    resource: repo://core/data/src/test/java/com/core/data/network/NetworkTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Networking Recipes

Use [`RetrofitFactory.create()`](../../../../core/data/src/main/java/com/core/data/network/di/factory/RetrofitFactory.kt#L1-L9) to obtain a `RetrofitBuilder`, then select the service base URL and optional interceptors when building the service. The injected shared Retrofit builder installs the custom result-call adapter and JSON converter; its singleton OkHttp client has BODY-level logging and 30-second connect, read, and write timeouts ([`NetworkModule`](../../../../core/data/src/main/java/com/core/data/network/di/NetworkModule.kt#L24-L91)). A per-service interceptor augments that baseline rather than replacing it.

## Build a service

Choose the environment overload when the endpoint belongs to an app environment; choose the explicit URL overload for a service whose base URL is provided directly. Both overloads take the service interface class and an interceptor list ([`RetrofitBuilder`](../../../../core/data/src/main/java/com/core/data/network/di/builder/RetrofitBuilder.kt#L14-L59)):

```kotlin
val builder = retrofitFactory.create()

val environmentService = builder.build(
    kClass = NetworkApiService::class.java,
    environment = selectedEnvironment,
    interceptors = emptyList()
)

val serviceAtExplicitUrl = builder.build(
    kClass = NetworkApiService::class.java,
    url = explicitBaseUrl,
    interceptors = listOf(customInterceptor)
)
```

When `interceptors` is empty, the service uses the injected OkHttp client as configured. When non-empty, each interceptor is appended to a new client built from that client, and the new client is attached to the service's Retrofit instance. This is the extension point for service-specific request behavior; it preserves the shared client's defaults. The tests exercise both URL overloads and verify that a supplied interceptor runs for each ([`NetworkTest`](../../../../core/data/src/test/java/com/core/data/network/NetworkTest.kt#L133-L205)).

The `Environment` argument selects the API URL only. TLS selection belongs to the singleton OkHttp client, which `NetworkModule` configures from `IEnvironmentManager.environment`; passing an environment to `build` does not independently switch that client's TLS policy ([`NetworkModule`](../../../../core/data/src/main/java/com/core/data/network/di/NetworkModule.kt#L45-L68), [`RetrofitBuilder`](../../../../core/data/src/main/java/com/core/data/network/di/builder/RetrofitBuilder.kt#L14-L30)).

## Handle every `ApiResult` branch

[`ApiResult<T>`](../../../../core/data/src/main/java/com/core/data/network/model/ApiResult.kt#L1-L19) distinguishes four outcomes: `Success(data)` for a successful response with a non-null decoded body, `NoContent` for a successful response without a body, `Error(httpCode, response)` for an unsuccessful HTTP response with its code and optional error-body text, and `Exception(exception)` for a thrown or transport exception. `safeApiCall` performs this mapping: it reads the response body, captures the HTTP error body as text, and converts thrown `Throwable`s to `Exception` ([`safeApiCall`](../../../../core/data/src/main/java/com/core/data/network/utils/SafeApiCall.kt#L6-L28)). Handle each variant where the caller needs distinct UI, logging, or recovery behavior:

```kotlin
when (result) {
    is ApiResult.Success -> consume(result.data)
    is ApiResult.NoContent -> handleEmptySuccess()
    is ApiResult.Error -> handleHttpError(result.httpCode, result.response)
    is ApiResult.Exception -> handleFailure(result.exception)
}
```

The [`onSuccess`, `onNoContent`, `onError`, and `onException` extensions](../../../../core/data/src/main/java/com/core/data/network/utils/Extensions.kt#L9-L43) run callbacks for selected variants and return the original result; callback return values do not replace it. `map` transforms only `Success`, carries the other variants forward unchanged, and converts a thrown transform into `Exception`. By contrast, `getOrNull`, `getOrElse`, and `getOrThrow` extract the success value and route every non-success variant—including `NoContent`—through their fallback behavior. Use them only when intentionally collapsing those distinctions ([`Extensions.kt`](../../../../core/data/src/main/java/com/core/data/network/utils/Extensions.kt#L45-L81)).

## Understand the adapter boundary

The custom Retrofit adapter factory recognizes `Call<ApiResult<T>>` and supplies `T` to Retrofit for response conversion. Its wrapped call maps HTTP responses through `safeApiCall` and maps callback transport failures to `Exception`; both are delivered as a Retrofit-success response whose body is an `ApiResult`. Inspect that body rather than expecting these cases through Retrofit's `onFailure`. The wrapper delegates request metadata, cancellation, timeout, execution state, and cloning to the wrapped call, but synchronous `execute()` throws `NotImplementedError`; do not rely on synchronous execution through this adapter ([adapter factory](../../../../core/data/src/main/java/com/core/data/network/adapter/NetworkResultCallAdapterFactory.kt#L16-L31), [wrapped call](../../../../core/data/src/main/java/com/core/data/network/adapter/NetworkResultCall.kt#L11-L58)). The tests exercise this asynchronous `Call<ApiResult<T>>` path and check that the factory does not claim an ordinary non-result `Call` ([`NetworkTest`](../../../../core/data/src/test/java/com/core/data/network/NetworkTest.kt#L234-L354)). For a different Retrofit signature, verify its adapter behavior separately rather than assuming this path applies.

```mermaid
sequenceDiagram
    participant Caller
    participant Retrofit
    participant WrappedCall
    participant Mapper as ApiResult mapping
    Caller->>Retrofit: enqueue Call<ApiResult<T>>
    Retrofit->>WrappedCall: adapt payload call
    WrappedCall->>WrappedCall: enqueue payload call
    alt HTTP response
        WrappedCall->>Mapper: map response body and status
    else callback transport failure
        WrappedCall->>Mapper: create Exception result
    end
    Mapper-->>Caller: Retrofit response containing ApiResult
```

This sequence shows the asynchronous result-adapter path.

## TLS safety note

Treat the current non-production TLS configuration as an implementation caveat, not as a recipe for credentials or production traffic: its trust manager accepts certificate chains without validation, and its hostname verifier accepts every hostname. Do not use that trust-all configuration for real credentials or production. The source currently selects this mode for every environment other than `Environment.PROD()` ([`NetworkModule`](../../../../core/data/src/main/java/com/core/data/network/di/NetworkModule.kt#L52-L68), [`SSLPinning.kt`](../../../../core/data/src/main/java/com/core/data/network/ssl/SSLPinning.kt#L12-L29)). The production branch uses a separate secure trust manager, but its certificate map and hostname whitelist are currently empty; the overview explains why the tests do not establish successful production connectivity ([`NetworkTrustManager`](../../../../core/data/src/main/java/com/core/data/network/ssl/NetworkTrustManager.kt#L14-L45), [Networking — TLS selection and limits](Network.md#tls-selection-and-limits)).
