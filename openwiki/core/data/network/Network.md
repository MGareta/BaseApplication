---
type: concept
title: Networking
description: Explains how ApiResult maps Retrofit responses, how Retrofit services and clients are assembled, and what the current TLS configuration and tests do—and do not—establish.
tags: [networking, retrofit, http, tls, android]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-a56635df0f53aef410e3990b
    resource: repo://core/data/src/main/AndroidManifest.xml
  - id: openwiki-source-d06625245f2b0cc5b22838ed
    resource: repo://core/data/src/main/java/com/core/data/download/api/DownloadApiService.kt
  - id: openwiki-source-dbb674f973430ce943e15269
    resource: repo://core/data/src/main/java/com/core/data/download/di/DownloadNetworkModule.kt
  - id: openwiki-source-c771c94e35282ba1d20794e0
    resource: repo://core/data/src/main/java/com/core/data/network/adapter/NetworkResultCall.kt
  - id: openwiki-source-c8e6bf62e340d1261ad4aa8e
    resource: repo://core/data/src/main/java/com/core/data/network/adapter/NetworkResultCallAdapter.kt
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
  - id: openwiki-source-a45a772d815a882d58ad6ff1
    resource: repo://core/data/src/main/res/xml/network_config.xml
  - id: openwiki-source-eee561e0d5bee780221fa873
    resource: repo://core/data/src/test/java/com/core/data/download/di/DownloadNetworkModuleTest.kt
  - id: openwiki-source-4cf29838e37dd09ed1b0d4d6
    resource: repo://core/data/src/test/java/com/core/data/download/DownloadManagerTest.kt
  - id: openwiki-source-bae6c6101dc3b98055bd055c
    resource: repo://core/data/src/test/java/com/core/data/network/NetworkTest.kt
  - id: openwiki-source-a857b13092a243f1d1148bc2
    resource: repo://core/data/src/test/java/com/core/data/network/SSLPinningTest.kt
  - id: openwiki-source-47a2f9f55aeba50310d737ec
    resource: repo://core/data/src/test/java/com/core/data/network/utils/NetworkService.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Networking

## Result model and Retrofit adaptation

`ApiResult<out T>` is the data layer's result vocabulary:

- `Success(data)` carries a non-null decoded value.
- `Error(httpCode, response)` carries an unsuccessful HTTP status and the optional response-body text.
- `Exception(exception)` carries an exception thrown while processing a response or a transport failure.
- `NoContent` represents a successful response with no body.

`safeApiCall` maps an HTTP response to those cases: successful plus non-null body becomes `Success`; successful plus null body becomes `NoContent`; unsuccessful becomes `Error` with `errorBody()?.string()`; and a thrown `Throwable` becomes `Exception`. This helper does not itself execute a request; it consumes a `Response<T>`-producing lambda. See [ApiResult](../../../../core/data/src/main/java/com/core/data/network/model/ApiResult.kt#L1-L19) and [safeApiCall](../../../../core/data/src/main/java/com/core/data/network/utils/SafeApiCall.kt#L1-L28).

The custom Retrofit call adapter is intentionally narrower than a general result adapter: its factory recognizes `Call<ApiResult<T>>` return types and leaves other shapes unhandled. It supplies `T` as the response type so Retrofit's converter decodes the underlying payload. For asynchronous calls, `NetworkResultCall` converts both HTTP responses and callback transport failures into `ApiResult` values delivered through `Response.success(...)`; callers normally inspect the result body rather than receiving these failures through Retrofit's `onFailure`. `clone`, cancellation, request, timeout, and execution-state queries delegate to the wrapped call, but synchronous `execute()` is explicitly unimplemented and throws `NotImplementedError`.

```mermaid
sequenceDiagram
    participant Client as Service caller
    participant Retrofit as Retrofit adapter
    participant Wrapped as NetworkResultCall
    participant Api as ApiResult mapping
    Client->>Retrofit: enqueue Call of ApiResult
    Retrofit->>Wrapped: adapt payload Call
    Wrapped->>Wrapped: enqueue payload call
    alt HTTP response received
        Wrapped->>Api: map response with safeApiCall
    else callback transport failure
        Wrapped->>Api: create Exception result
    end
    Api-->>Client: successful Retrofit response containing ApiResult
```

This shows the asynchronous `Call<ApiResult<T>>` adapter path. The repository also declares `DownloadApiService.downloadFile` as a suspend method returning `ApiResult<ResponseBody>`, and its repository forwards that suspend result. Those are distinct service signatures: the tests prove adapter selection and enqueue behavior for an ordinary `Call<ApiResult<T>>` fixture, but do not build or invoke the suspend service through Retrofit. See [the adapter factory](../../../../core/data/src/main/java/com/core/data/network/adapter/NetworkResultCallAdapterFactory.kt#L1-L33), [the adapter](../../../../core/data/src/main/java/com/core/data/network/adapter/NetworkResultCallAdapter.kt#L1-L17), [the wrapped call](../../../../core/data/src/main/java/com/core/data/network/adapter/NetworkResultCall.kt#L1-L58), [DownloadApiService](../../../../core/data/src/main/java/com/core/data/download/api/DownloadApiService.kt#L8-L18), and [DownloadRepositoryImpl](../../../../core/data/src/main/java/com/core/data/download/repository/DownloadRepositoryImpl.kt#L8-L18).

`ApiResult` helpers in [Extensions.kt](../../../../core/data/src/main/java/com/core/data/network/utils/Extensions.kt#L1-L79) provide branch callbacks (`onSuccess`, `onNoContent`, `onError`, `onException`) that return the original result, plus `map`, `getOrNull`, `getOrElse`, and `getOrThrow`. `map` transforms only `Success`; it preserves the other three variants and converts a thrown transform exception into `Exception`.

## Retrofit, converters, and client configuration

The singleton network module provides an OkHttp client with a BODY-level logging interceptor and 30-second connect, read, and write timeouts. Its JSON converter uses kotlinx.serialization and accepts unknown keys, uses alternative names, encodes defaults, emits explicit nulls, coerces input values, and allows structured map keys; `prettyPrint` is also enabled. The shared `Retrofit.Builder` installs the custom call-adapter factory and this converter. These defaults are defined in [NetworkModule.kt](../../../../core/data/src/main/java/com/core/data/network/di/NetworkModule.kt#L24-L91), and the tests check the timeouts, logging level, adapter selection, and decoding behavior in [NetworkTest.kt](../../../../core/data/src/test/java/com/core/data/network/NetworkTest.kt#L52-L131).

`RetrofitBuilder` exposes two service-building forms: one takes an `Environment` and uses its `apiUrl`, and the other takes an explicit URL. Both can take extra OkHttp application interceptors. When the list is nonempty, it clones the injected client with `newBuilder()`, appends the provided interceptors, and supplies that client to the Retrofit instance; an empty list leaves the configured client unchanged. [RetrofitFactory](../../../../core/data/src/main/java/com/core/data/network/di/factory/RetrofitFactory.kt#L1-L10) creates the builder. Tests cover URL composition for both overloads and show a custom interceptor running for both ([NetworkTest.kt](../../../../core/data/src/test/java/com/core/data/network/NetworkTest.kt#L133-L205)).

## TLS selection and limits

`NetworkModule` selects TLS behavior using the environment: `Environment.PROD()` calls `enableSSLPinning`; all other environments call `disableSSLPinning`. Despite those method names, the checked-in production trust inputs are empty: `NetworkTrustManager` has an empty certificate map and an empty hostname whitelist. Its secure trust manager therefore initializes a trust store without added certificates, and the production hostname verifier additionally requires the host to be in that empty whitelist. The implementation and tests do **not** establish that a production connection to an actual service can succeed. The current production test verifies rejection of an empty certificate chain and a non-whitelisted hostname only; it is not an end-to-end TLS or connectivity test ([NetworkTrustManager.kt](../../../../core/data/src/main/java/com/core/data/network/ssl/NetworkTrustManager.kt#L14-L70), [SSLPinning.kt](../../../../core/data/src/main/java/com/core/data/network/ssl/SSLPinning.kt#L31-L66), [SSLPinningTest.kt](../../../../core/data/src/test/java/com/core/data/network/SSLPinningTest.kt#L18-L55)).

For non-production environments, `disableSSLPinning` installs a trust manager whose client/server checks are no-ops and a hostname verifier that always returns true. This disables certificate-chain and hostname validation for this OkHttp client and should not be treated as a safe production configuration. The tests verify the permissive hostname verifier and trust-manager behavior, not a live network exchange ([SSLPinning.kt](../../../../core/data/src/main/java/com/core/data/network/ssl/SSLPinning.kt#L12-L29), [NetworkTest.kt](../../../../core/data/src/test/java/com/core/data/network/NetworkTest.kt#L52-L79)).

The data module's [network_config.xml](../../../../core/data/src/main/res/xml/network_config.xml#L1-L19) permits cleartext for `secure.example.com` and `cdn.example.com` and has a debug override trusting user-installed certificates; the listed CA certificate entries are commented out. The [data manifest](../../../../core/data/src/main/AndroidManifest.xml#L1-L27) does not reference this resource with `android:networkSecurityConfig`, so do not infer that it configures the OkHttp TLS behavior described above.

## What the tests verify—and what remains unverified

`NetworkTest` directly checks `safeApiCall` for success, empty success, HTTP error and thrown exception; it also exercises the adapter wrapper's asynchronous callback conversion for success, HTTP error and transport failure. It checks adapter selection for an ordinary `Call<ApiResult<T>>` fixture and verifies that a non-result `Call` is not claimed by the factory ([NetworkService.kt](../../../../core/data/src/test/java/com/core/data/network/utils/NetworkService.kt#L1-L10), [NetworkTest.kt](../../../../core/data/src/test/java/com/core/data/network/NetworkTest.kt#L234-L354)). By contrast, `DownloadApiService` declares a suspend method returning `ApiResult<ResponseBody>`. The download manager tests stub that service as a mock and check manager behavior; they do not construct the service with `RetrofitBuilder` or verify the suspend method's interaction with the custom adapter ([DownloadApiService.kt](../../../../core/data/src/main/java/com/core/data/download/api/DownloadApiService.kt#L8-L18), [DownloadManagerTest.kt](../../../../core/data/src/test/java/com/core/data/download/DownloadManagerTest.kt#L20-L155), [DownloadNetworkModuleTest.kt](../../../../core/data/src/test/java/com/core/data/download/di/DownloadNetworkModuleTest.kt#L1-L21)). Therefore this suite verifies the direct `Call<ApiResult<T>>` adapter path and separate mocked download-manager behavior, but leaves suspend-to-adapter compatibility unverified.

The tests also verify client defaults, JSON decoding with an unknown field, both builder overloads, custom interceptors, non-production permissive TLS behavior, and a narrow production rejection case. They do not make a live request to a service, validate a production certificate/hostname configuration, or establish that production connectivity works.
