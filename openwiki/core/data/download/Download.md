---
type: concept
title: Downloads
description: Traces how a download request is resolved to an existing local file or fetched through Retrofit and persisted. Covers MIME selection, request headers, failure handling, and dependency injection.
tags: [downloads, networking, files, dependency-injection]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-d06625245f2b0cc5b22838ed
    resource: repo://core/data/src/main/java/com/core/data/download/api/DownloadApiService.kt
  - id: openwiki-source-c53a342624f2a0a2a506fb0f
    resource: repo://core/data/src/main/java/com/core/data/download/di/DownloadModule.kt
  - id: openwiki-source-dbb674f973430ce943e15269
    resource: repo://core/data/src/main/java/com/core/data/download/di/DownloadNetworkModule.kt
  - id: openwiki-source-df76723f36e9e09743c74b76
    resource: repo://core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt
  - id: openwiki-source-b2463eff5e764eaff258a8d8
    resource: repo://core/data/src/main/java/com/core/data/download/manager/IDownloadManager.kt
  - id: openwiki-source-5725ddefb1b0a7bf4f53ec4b
    resource: repo://core/data/src/main/java/com/core/data/download/repository/DownloadRepositoryImpl.kt
  - id: openwiki-source-02945db8cf3075d0b5f28f29
    resource: repo://core/data/src/main/java/com/core/data/download/repository/IDownloadRepository.kt
  - id: openwiki-source-bbaebea14c4b6d62af4a2d72
    resource: repo://core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt
  - id: openwiki-source-c771c94e35282ba1d20794e0
    resource: repo://core/data/src/main/java/com/core/data/network/adapter/NetworkResultCall.kt
  - id: openwiki-source-e4719247b8217948a22a7745
    resource: repo://core/data/src/main/java/com/core/data/network/di/NetworkModule.kt
  - id: openwiki-source-d361042cd9f6bf36dd832b3f
    resource: repo://core/data/src/main/java/com/core/data/network/utils/Extensions.kt
  - id: openwiki-source-110deef337b0f747e5a3edf7
    resource: repo://core/data/src/main/java/com/core/data/network/utils/SafeApiCall.kt
  - id: openwiki-source-4cf29838e37dd09ed1b0d4d6
    resource: repo://core/data/src/test/java/com/core/data/download/DownloadManagerTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Downloads

`IDownloadManager.requestDownload` coordinates file reuse and network transfer. It first derives a MIME type and asks the file manager for a matching local file; only when that lookup is not successful does it call the repository, read the response body into bytes, and ask the file manager to save them. The manager exposes the result as `ApiResult<FileData>` ([manager implementation](../../../../core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt), [manager interface](../../../../core/data/src/main/java/com/core/data/download/manager/IDownloadManager.kt)).

```mermaid
sequenceDiagram
    participant Caller
    participant Manager as Download Manager
    participant Files as File Manager
    participant Repo as Download Repository
    participant API as Retrofit API
    Caller->>Manager: requestDownload(name, url, extension, headers)
    Manager->>Manager: Resolve extension and MIME type
    Manager->>Files: findFile(name, MIME type)
    alt Lookup returns Success
        Files-->>Manager: Existing FileData
        Manager-->>Caller: Existing result
    else Lookup is not Success
        Manager->>Repo: downloadFile(url, headers)
        Repo->>API: downloadFile(url, headers)
        API-->>Repo: ApiResult of ResponseBody
        Repo-->>Manager: ApiResult of ResponseBody
        Manager->>Manager: Read body bytes and save file
        Manager-->>Caller: Mapped result
    end
```
Caption: The manager checks for a reusable local file before delegating the request and persistence work.

## MIME type and local-file reuse

The manager parses the URL and obtains its extension through `MimeTypeMap.getFileExtensionFromUrl`. If the URL yields no extension, it uses the caller-provided extension, which defaults to `pdf`. It resolves that extension to a MIME type; an unrecognized extension becomes the empty string for both the file lookup and save operation. A successful `findFile` result is returned immediately, so no download request is made in that case. Any lookup result other than `ApiResult.Success` falls through to the download path ([manager implementation](../../../../core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt#L13-L31), [manager interface](../../../../core/data/src/main/java/com/core/data/download/manager/IDownloadManager.kt#L7-L13)).

## Request and persistence path

The repository is a pass-through boundary: it forwards the caller’s URL and header map to `DownloadApiService.downloadFile`, matching the [repository contract](../../../../core/data/src/main/java/com/core/data/download/repository/IDownloadRepository.kt#L6-L12). The Retrofit method has `@GET`, `@Url`, `@HeaderMap`, and `@Streaming` annotations and returns `ApiResult<ResponseBody>`; it has no fixed endpoint path. The manager does not rewrite the headers. On a successful response, it reads `byteStream().readBytes()` and passes the resulting byte array, requested file name, and resolved MIME type to `IFileManager.saveFile`, so the response is fully materialized in memory before persistence ([repository](../../../../core/data/src/main/java/com/core/data/download/repository/DownloadRepositoryImpl.kt#L7-L18), [API service](../../../../core/data/src/main/java/com/core/data/download/api/DownloadApiService.kt#L9-L18), [manager implementation](../../../../core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt#L34-L41)).

`FileManagerImpl` chooses `filesDir/documents` for `application/pdf` and `filesDir` for other MIME types. Lookup returns the first listed file whose base name matches the requested name, regardless of its extension; no match produces `ApiResult.NoContent`. Saving obtains an extension from the MIME type and writes `<fileName>.<extension>`, or writes a bare `<fileName>` if the MIME type has no known extension. Lookup requests read permission and saving requests write permission when the respective permission is absent. On Android 13 or later, a non-`Granted` permission-request result is coerced to `Granted`; otherwise a final `Denied` returns `ApiResult.Exception`. Failure to create the output directory also returns `Exception`. The manager treats every lookup result other than `Success` as a cache miss, so even a lookup permission exception proceeds to the network request. The save path’s result is returned from the successful network mapping ([file manager lookup](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L19-L61), [file persistence and permission handling](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L67-L137), [manager implementation](../../../../core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt#L28-L41)).

## Results and failures

The shared Retrofit result adapter maps successful HTTP responses with a body to `Success`, successful responses without a body to `NoContent`, non-2xx responses to `Error` with the HTTP code and error body, and transport failures to `Exception` ([safe API mapping](../../../../core/data/src/main/java/com/core/data/network/utils/SafeApiCall.kt#L6-L28), [network call adapter](../../../../core/data/src/main/java/com/core/data/network/adapter/NetworkResultCall.kt#L18-L42), [Retrofit setup](../../../../core/data/src/main/java/com/core/data/network/di/NetworkModule.kt#L81-L92)). The manager’s `ApiResult.map` runs the save operation only for `Success`; it preserves `Error`, `Exception`, and `NoContent`, and converts a thrown exception during the success transform into `Exception` ([result mapping](../../../../core/data/src/main/java/com/core/data/network/utils/Extensions.kt#L44-L62)). Thus an HTTP or transport failure is not saved, while a file-save failure becomes the download result. The manager test covers reuse without a request, saving response bytes with the URL-derived extension and forwarded headers, using the supplied extension when the URL has none, and propagating an HTTP error without creating a file ([tests](../../../../core/data/src/test/java/com/core/data/download/DownloadManagerTest.kt#L40-L155)).

## Dependency injection

The API service is a singleton built with `environmentManager.environment.apiUrl` and an empty list of download-specific interceptors. The shared `Retrofit.Builder` already receives the shared OkHttp client, network-result call adapter, and converter factory. The download manager and repository are also singleton bindings: the manager receives `IDownloadRepository` and `IFileManager`, while the repository receives `DownloadApiService` ([network DI](../../../../core/data/src/main/java/com/core/data/download/di/DownloadNetworkModule.kt#L14-L27), [shared Retrofit builder](../../../../core/data/src/main/java/com/core/data/network/di/NetworkModule.kt#L81-L92), [download DI](../../../../core/data/src/main/java/com/core/data/download/di/DownloadModule.kt#L15-L35)). For related persistence and network behavior, see [File](../file/File.md), [Network](../network/Network.md), and [Environment](../environment/Environment.md).
