---
type: concept
title: Files
description: Explains how the data layer finds and writes app-internal files, chooses MIME-based paths and extensions, requests legacy storage permissions, and exposes files through FileProvider URIs.
tags: [files, storage, file-provider, permissions]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-a56635df0f53aef410e3990b
    resource: repo://core/data/src/main/AndroidManifest.xml
  - id: openwiki-source-df76723f36e9e09743c74b76
    resource: repo://core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt
  - id: openwiki-source-b2463eff5e764eaff258a8d8
    resource: repo://core/data/src/main/java/com/core/data/download/manager/IDownloadManager.kt
  - id: openwiki-source-6f6b64d1a60f81f60fea9ff7
    resource: repo://core/data/src/main/java/com/core/data/file/di/FileModule.kt
  - id: openwiki-source-bbaebea14c4b6d62af4a2d72
    resource: repo://core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt
  - id: openwiki-source-9eca034554da091a8a3b499c
    resource: repo://core/data/src/main/java/com/core/data/file/model/FileData.kt
  - id: openwiki-source-8db110b80f75527b319ccef0
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt
  - id: openwiki-source-9d1811ac3b83ccd28b767d1b
    resource: repo://core/data/src/main/res/xml/provider_paths.xml
  - id: openwiki-source-74bcea028b2eebbf463087ad
    resource: repo://core/data/src/test/java/com/core/data/file/FileManagerTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Files

`IFileManager` provides two operations: `findFile(fileName, mimeType)` reuses a stored file, while `saveFile(data, fileName, mimeType)` writes bytes and returns a `FileData` value containing the logical name, URI, and MIME type ([interface](../../../../core/data/src/main/java/com/core/data/file/manager/IFileManager.kt), [model](../../../../core/data/src/main/java/com/core/data/file/model/FileData.kt)). The singleton implementation is injected with the application context and permission manager ([binding](../../../../core/data/src/main/java/com/core/data/file/di/FileModule.kt)).

Both operations use `context.filesDir`, which is app-internal storage; this implementation does not place files in public or shared external storage. The exact MIME type `application/pdf` selects the `documents` subdirectory (`filesDir/documents`); all other MIME types use `filesDir` itself. On save, the MIME type is mapped to an extension through `MimeTypeMap`; if no extension is known, the file is written without one. On lookup, the implementation searches only the MIME-selected directory and matches the first file whose base name (without extension) equals `fileName` ([manager implementation](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L34-L61), [save implementation](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L82-L137)).

```mermaid
flowchart TD
    Start["findFile or saveFile"] --> Check["Check relevant external-storage permission"]
    Check --> Needed{"Permission already granted?"}
    Needed -->|"Yes"| Work["Continue with internal filesDir storage"]
    Needed -->|"No"| Request["Request READ or WRITE external-storage permission"]
    Request --> Version{"Request not granted on Android 13 or later?"}
    Version -->|"Yes"| Work
    Version -->|"No"| Denied{"Final status denied?"}
    Denied -->|"Yes"| Failure["Return ApiResult.Exception"]
    Denied -->|"No"| Work
    Work --> Kind{"Operation?"}
    Kind -->|"findFile"| Search["Search selected directory by base name"]
    Search --> Found{"A matching file exists?"}
    Found -->|"No"| Empty["Return ApiResult.NoContent"]
    Found -->|"Yes"| Uri["Return FileData with FileProvider URI"]
    Kind -->|"saveFile"| Write["Create selected directory if needed and write bytes"]
    Write --> Saved["Return FileData with FileProvider URI"]
```
Caption: Both operations pass through the same version-sensitive permission pattern before lookup or persistence; a successful operation exposes the internal file through a provider URI.

## Permission behavior and Android configuration

The file manager checks `READ_EXTERNAL_STORAGE` before lookup and `WRITE_EXTERNAL_STORAGE` before saving, requesting the corresponding permission if `hasPermission` is false. `PermissionManagerImpl` delegates that request to `IActivityResultManager.requestPermission`; see [Activity Results](../activityResult/ActivityResult.md) for the activity-result lifecycle. On Android 13 (`TIRAMISU`) or later, any non-`Granted` request result is coerced to `Granted` for these operations. Below Android 13, only a final status equal to `Denied` produces `ApiResult.Exception(IllegalStateException("Permission denied"))`; `ShowRationale` is not rejected and the operation continues. `PermissionManagerImpl` returns `ShowRationale` when the platform says a rationale should be shown, and otherwise returns `Denied` for an unsuccessful request ([lookup branch](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L19-L34), [save branch](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L67-L86), [permission result mapping and delegation](../../../../core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt#L24-L48)).

The library manifest declares both legacy external-storage permissions with `maxSdkVersion="32"` and sets `requestLegacyExternalStorage="true"` on its application declaration. These are legacy compatibility declarations; the actual file paths in the implementation remain under `filesDir`. The manifest also registers a `FileProvider` whose authority is `${applicationId}`, with `exported="false"` and `grantUriPermissions="true"`. Its path configuration exposes the `files` root through `<files-path name="files" path="/" />`, covering the files returned by this manager ([manifest](../../../../core/data/src/main/AndroidManifest.xml#L4-L24), [provider paths](../../../../core/data/src/main/res/xml/provider_paths.xml#L1-L6)).

## Lookup, writes, and returned URIs

`findFile` returns `ApiResult.NoContent` when there is no matching file and returns `ApiResult.Success(FileData(...))` when one is found. `saveFile` creates its selected output directory if absent; if `mkdir()` fails it returns an exception. Otherwise it copies the supplied bytes into the chosen output file, then returns a `FileData` with the original logical `fileName`, requested MIME type, and `FileProvider.getUriForFile(...)` URI. Known MIME extensions are appended to the physical filename; the logical name in `FileData` remains unchanged ([lookup and result construction](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L34-L61), [directory creation, extension, write, and result](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L82-L137)).

`DownloadManagerImpl.requestDownload` connects this storage contract to downloads. It derives an extension from the URL, falling back to the caller's extension (default `pdf`), resolves a MIME type, and first calls `findFile`. Only `ApiResult.Success` is reused; every other lookup result is treated as a cache miss, after which the manager calls the repository with the URL and headers. The response body's bytes are then passed to `saveFile` with the requested logical name and resolved MIME type (or an empty MIME string when unresolved) ([download contract](../../../../core/data/src/main/java/com/core/data/download/manager/IDownloadManager.kt#L7-L14), [download implementation](../../../../core/data/src/main/java/com/core/data/download/manager/DownloadManagerImpl.kt#L18-L51)).

The tests exercise PDF save and lookup: saved bytes appear at `context.filesDir/documents/<name>.pdf`, lookup returns the matching logical name and MIME type with a `content` URI scheme, and a missing file yields `NoContent` ([tests](../../../../core/data/src/test/java/com/core/data/file/FileManagerTest.kt#L35-L89)). See [Downloads](../download/Download.md) for the broader request and network flow.
