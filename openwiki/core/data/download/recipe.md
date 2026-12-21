---
type: concept
title: Download Recipes
description: Shows how to request a download with optional headers and a fallback extension, reuse an existing file, and handle ApiResult failures. Clarifies which behavior is covered by manager tests versus live Retrofit execution.
tags: [downloads, files, networking, recipes]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-df76723f36e9e09743c74b76
    resource: repo://core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt
  - id: openwiki-source-b2463eff5e764eaff258a8d8
    resource: repo://core/data/src/main/java/com/core/data/download/manager/IDownloadManager.kt
  - id: openwiki-source-5725ddefb1b0a7bf4f53ec4b
    resource: repo://core/data/src/main/java/com/core/data/download/repository/DownloadRepositoryImpl.kt
  - id: openwiki-source-cfc54bb3ef832dbefa95bdef
    resource: repo://core/data/src/main/java/com/core/data/file/manager/IFileManager.kt
  - id: openwiki-source-d361042cd9f6bf36dd832b3f
    resource: repo://core/data/src/main/java/com/core/data/network/utils/Extensions.kt
  - id: openwiki-source-4cf29838e37dd09ed1b0d4d6
    resource: repo://core/data/src/test/java/com/core/data/download/DownloadManagerTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Download Recipes

Use `IDownloadManager.requestDownload` when a caller needs a file returned as `ApiResult<FileData>`. The manager checks for a locally matching file first; if that lookup is not successful, it delegates to the download repository and saves a successful response ([interface](../../../../core/data/src/main/java/com/core/data/download/manager/IDownloadManager.kt#L7-L13), [implementation](../../../../core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt#L13-L41)).

## Request a file with optional headers

Headers default to an empty map. Pass a map when the download requires request headers; the manager forwards the supplied map to the repository. If the URL has a recognizable extension, that extension determines the MIME type used for lookup and saving. When it has no extension, `extension` is used instead and defaults to `pdf` ([interface](../../../../core/data/src/main/java/com/core/data/download/manager/IDownloadManager.kt#L7-L13), [implementation](../../../../core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt#L15-L41)).

```kotlin
val result = downloadManager.requestDownload(
    fileName = "report",
    url = "https://example.com/report",
    extension = "pdf",
    headers = mapOf("Authorization" to "Bearer token"),
)
```

Omit `headers` when no custom headers are needed. The `extension` argument is a fallback only: a nonempty extension parsed from the URL takes precedence, so the argument cannot override the URL extension.

## Reuse an existing file

A successful `findFile` result is returned immediately, without requesting a download. The tests verify this by first saving a PDF, requesting the same name and URL, then checking that the download service was not called ([manager implementation](../../../../core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt#L25-L31), [test](../../../../core/data/src/test/java/com/core/data/download/DownloadManagerTest.kt#L49-L76)).

```kotlin
val result = downloadManager.requestDownload(
    fileName = "report",
    url = "https://example.com/report.pdf",
)
```

The manager uses the URL-derived MIME type for the lookup. Any lookup result other than `ApiResult.Success` follows the download path; it is not returned as the request's result ([implementation](../../../../core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt#L25-L41)).

## Handle success and failure

Treat the result as an `ApiResult`, rather than assuming that a request always produces a file. On success, use the returned `FileData`; otherwise handle the failure according to the caller's needs:

```kotlin
val result = downloadManager.requestDownload(
    fileName = "report",
    url = "https://example.com/report.pdf",
)

if (result is ApiResult.Success) {
    val fileData = result.data
    // Use fileData.
} else {
    // Handle ApiResult.Error, ApiResult.Exception, or ApiResult.NoContent.
}
```

A successful download response is read into bytes and passed to `IFileManager.saveFile`. That file-manager contract accepts the bytes, requested name, and MIME type and returns `ApiResult<FileData>` ([implementation](../../../../core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt#L34-L41), [contract](../../../../core/data/src/main/java/com/core/data/file/manager/IFileManager.kt#L6-L17)). The tests verify that response bytes are persisted and that a mocked `ApiResult.Error` is returned without creating the requested file ([tests](../../../../core/data/src/test/java/com/core/data/download/DownloadManagerTest.kt#L78-L155)).

The repository forwards the URL and header map to `DownloadApiService`. `ApiResult.map` runs the save transform only for `Success`; it preserves `Error` (including its HTTP code and response), `Exception`, and `NoContent`. The result of `saveFile` becomes the request result, while an exception thrown during that transform is returned as `ApiResult.Exception` ([repository](../../../../core/data/src/main/java/com/core/data/download/repository/DownloadRepositoryImpl.kt#L7-L18), [result mapping](../../../../core/data/src/main/java/com/core/data/network/utils/Extensions.kt#L44-L62)).

```mermaid
flowchart TD
    Start[requestDownload] --> Mime[Resolve URL extension or fallback]
    Mime --> Lookup[Check file manager]
    Lookup -->|Success| Existing[Return existing ApiResult]
    Lookup -->|Not Success| Download[Request repository download]
    Download -->|Success| Save[Read bytes and save file]
    Download -->|Not Success| Failure[Return mapped failure]
    Save --> Result[Return save result]
```
Caption: The manager returns a successful local lookup directly; only a non-success lookup reaches the download path.

## What the tests establish

The manager tests cover existing-file reuse, forwarding headers, using the URL extension, applying a supplied extension when the URL has none, saving the returned bytes, and propagating a mocked HTTP error without saving a file ([tests](../../../../core/data/src/test/java/com/core/data/download/DownloadManagerTest.kt#L49-L155)). These tests mock `DownloadApiService`; they verify manager behavior against the mocked result and do not establish live Retrofit or end-to-end network execution.

For broader download architecture and file/network implementation details, see [Downloads](Download.md), [File recipes](../file/recipe.md), and [Network](../network/Network.md).
