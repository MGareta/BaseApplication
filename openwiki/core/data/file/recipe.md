---
type: concept
title: File Recipes
description: Source-grounded recipes for finding and saving app-private files through IFileManager. Explains permission outcomes, FileData results, and safe handling of FileProvider content URIs.
tags: [files, file-provider, permissions, storage]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-a56635df0f53aef410e3990b
    resource: repo://core/data/src/main/AndroidManifest.xml
  - id: openwiki-source-bbaebea14c4b6d62af4a2d72
    resource: repo://core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt
  - id: openwiki-source-9eca034554da091a8a3b499c
    resource: repo://core/data/src/main/java/com/core/data/file/model/FileData.kt
  - id: openwiki-source-8bcf26d22c745d267476cff3
    resource: repo://core/data/src/main/java/com/core/data/network/model/ApiResult.kt
  - id: openwiki-source-8db110b80f75527b319ccef0
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt
  - id: openwiki-source-9d1811ac3b83ccd28b767d1b
    resource: repo://core/data/src/main/res/xml/provider_paths.xml
  - id: openwiki-source-74bcea028b2eebbf463087ad
    resource: repo://core/data/src/test/java/com/core/data/file/FileManagerTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# File Recipes

`IFileManager` offers two suspend operations: `findFile(fileName, mimeType)` and `saveFile(data, fileName, mimeType)`. Both return `ApiResult<FileData>`; use the result variant rather than assuming a file was found or written. The sealed result type also defines `Error`, but `FileManagerImpl` does not construct that variant for these operations. The manager stores files below the app's `filesDir`, using `documents/` for the exact MIME type `application/pdf` and the root for other MIME types. ([interface](../../../../core/data/src/main/java/com/core/data/file/manager/IFileManager.kt#L7-L17), [result type](../../../../core/data/src/main/java/com/core/data/network/model/ApiResult.kt#L3-L19), [implementation](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L19-L137))

## Find a saved file

Pass the original name without its extension and the MIME type used to categorize the file. The manager checks READ_EXTERNAL_STORAGE permission, searches the matching directory for the first entry whose name without extension equals `fileName`, and returns `ApiResult.Success(FileData)` when found. A missing match is `ApiResult.NoContent`; a denied permission is `ApiResult.Exception(IllegalStateException("Permission denied"))`. If a request is needed, any non-`Granted` result is treated as granted on Android 13 and later. On earlier versions, only `Denied` is rejected; `ShowRationale` proceeds because the file manager checks specifically for `Denied`. The manifest declares READ_EXTERNAL_STORAGE only up to API 32. ([findFile](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L19-L58), [permission result mapping](../../../../core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt#L24-L48), [manifest](../../../../core/data/src/main/AndroidManifest.xml#L5-L12), [lookup test](../../../../core/data/src/test/java/com/core/data/file/FileManagerTest.kt#L49-L89))

```kotlin
when (val result = fileManager.findFile(fileName, "application/pdf")) {
    is ApiResult.Success -> {
        val fileData = result.data
        // Use fileData.uri as a content URI; fileData.mimeType is the requested MIME type.
    }
    is ApiResult.NoContent -> {
        // No matching file is present.
    }
    is ApiResult.Exception -> {
        // Handle the permission exception.
    }
    is ApiResult.Error -> {
        // ApiResult defines this variant; FileManagerImpl does not currently return it.
    }
}
```

## Save bytes

Call `saveFile` with the payload bytes, a name without the extension, and the MIME type. For PDFs, the manager creates `filesDir/documents/`; for other MIME types it writes in `filesDir`. It checks or requests WRITE_EXTERNAL_STORAGE, with the same Android 13+ non-granted-result fallback and earlier-version `Denied`-only rejection described above. A denied permission returns `ApiResult.Exception` with `IllegalStateException("Permission denied")`; failure to create the target directory returns an exception with `"Failed to create directory"`. The extension comes from `MimeTypeMap`; if no extension is available, the file is written with the given name unchanged. Successful writes return `FileData`. The output-stream copy has no surrounding catch, so an I/O failure there is not converted into an `ApiResult.Exception` by this method. ([saveFile](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L60-L137), [save test](../../../../core/data/src/test/java/com/core/data/file/FileManagerTest.kt#L34-L69))

```kotlin
when (val result = fileManager.saveFile(bytes, fileName, "application/pdf")) {
    is ApiResult.Success -> {
        val fileData = result.data
        // Keep fileData.uri for later opening or sharing.
    }
    is ApiResult.NoContent -> Unit // saveFile does not report this outcome in the current implementation.
    is ApiResult.Exception -> {
        // Handle permission or directory-creation exceptions.
    }
    is ApiResult.Error -> {
        // ApiResult defines this variant; FileManagerImpl does not currently return it.
    }
}
```

A successful `FileData` contains the caller-supplied `fileName`, a `Uri`, and the MIME type. The implementation obtains the URI through `FileProvider.getUriForFile` using the app package name as authority; the test verifies the returned URI has the `content` scheme. Treat `uri` as an opaque content URI, not a filesystem path. The provider is registered with the application ID as authority, is not exported, and explicitly permits URI grants. Its `files-path` root covers the app's files directory and descendants. For cross-app opening, keep the returned URI and MIME type together and grant read access in the outgoing intent, for example with `Intent.FLAG_GRANT_READ_URI_PERMISSION`; do not construct or expose a raw file path. ([FileData](../../../../core/data/src/main/java/com/core/data/file/model/FileData.kt#L1-L9), [URI construction](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L45-L56), [provider registration](../../../../core/data/src/main/AndroidManifest.xml#L15-L24), [provider paths](../../../../core/data/src/main/res/xml/provider_paths.xml#L1-L6), [URI test](../../../../core/data/src/test/java/com/core/data/file/FileManagerTest.kt#L61-L69))

```mermaid
flowchart TD
    Caller["Call findFile or saveFile"] --> Check["Check or request matching storage permission"]
    Check --> Result{Permission result}
    Result -->|"Denied below Android 13"| Denied["Return ApiResult.Exception"]
    Result -->|"ShowRationale below Android 13"| Proceed["Continue"]
    Result -->|"Granted"| Proceed
    Result -->|"Any non-Granted result on Android 13 or later"| Modern["Treat as granted"]
    Modern --> Proceed
    Proceed --> Operation{Operation}
    Operation -->|Find| Search["Search MIME-selected directory by filename stem"]
    Search --> Found{Match?}
    Found -->|Yes| Success["Return FileData with content URI"]
    Found -->|No| Missing["Return ApiResult.NoContent"]
    Operation -->|Save| Write["Write bytes with MIME-derived extension"]
    Write --> Saved["Return FileData with content URI"]
```

The diagram summarizes the permission and result branches in `FileManagerImpl`; save also has a directory-creation exception path described above. ([implementation](../../../../core/data/src/main/java/com/core/data/file/manager/FileManagerImpl.kt#L25-L137))
