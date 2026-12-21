---
type: usage-guide
title: Activity Result Recipes
description: Practical recipes for dispatching AndroidX activity-result contracts, selecting content, capturing media, creating documents, and handling nullable results. Explains ActivityResultManager lifecycle behavior and points permission workflows to IPermissionManager.
tags: [activity-results, content-selection, media-capture, documents, android]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T22:35:29.348Z
sources:
  - id: openwiki-source-d2e6a80001c9a08605ad669c
    resource: repo://core/data/src/main/java/com/core/data/activityResult/di/ActivityResultModule.kt
  - id: openwiki-source-adb835f40633da33b1530a6d
    resource: repo://core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt
  - id: openwiki-source-2ce4006de3445de72287ac73
    resource: repo://core/data/src/main/java/com/core/data/activityResult/manager/IActivityResultManager.kt
  - id: openwiki-source-9c8dca96896b728201b9fe4a
    resource: repo://core/data/src/main/java/com/core/data/activityResult/utils/Extensions.kt
  - id: openwiki-source-2a11263e7ca1c423a41cc497
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/IPermissionManager.kt
  - id: openwiki-source-8db110b80f75527b319ccef0
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt
  - id: openwiki-source-f657300c43b408062c1260b1
    resource: repo://core/data/src/main/java/com/core/data/utils/ActivityProvider.kt
  - id: openwiki-source-abb1f279258670e2248cdcce
    resource: repo://core/data/src/test/java/com/core/data/activityResult/ActivityResultTest.kt
  - id: openwiki-source-f9a7de034d8728b3e7dd333d
    resource: repo://core/data/src/testFixtures/java/com/core/data/BaseTest.kt
  - id: openwiki-source-7a8a9bf9712d2c5d9bff4f29
    resource: repo://core/presentation/src/main/java/com/core/presentation/CoreApp.kt
generated: { by: "claude-code", at: "2026-12-21T22:35:29.348Z" }
---

# Activity Result Recipes

`IActivityResultManager` is the low-level suspending boundary for executing an AndroidX `ActivityResultContract`: `requestResult(contract, input)` returns `O?`. Its convenience extensions select a contract and input, then delegate through this generic operation. Call the API from a coroutine. See the [manager contract](../../../../core/data/src/main/java/com/core/data/activityResult/manager/IActivityResultManager.kt) and [helper extensions](../../../../core/data/src/main/java/com/core/data/activityResult/utils/Extensions.kt).

The activity-result manager dispatches contract results; it is not the permission-management API and does not own permission status or rationale policy. Use [`IPermissionManager`](../../../../core/data/src/main/java/com/core/data/permission/manager/IPermissionManager.kt) and the [permission recipes](../permission/recipe.md) to check and request permissions and handle `PermissionStatus`. `PermissionManagerImpl` builds that workflow on the lower-level activity-result contracts.

```mermaid
sequenceDiagram
    participant Caller
    participant Manager as IActivityResultManager
    participant Activity as Current Activity
    participant Registry as ActivityResultRegistry
    Caller->>Manager: requestResult(contract, input)
    Manager->>Activity: resolve current activity
    alt No current activity
        Manager-->>Caller: null
    else Activity available
        Manager->>Registry: register and launch contract
        Registry-->>Manager: callback result
        Manager-->>Caller: nullable contract result
    end
```

The diagram shows the generic contract boundary; helper extensions provide shorter calls for common contracts.

`ActivityResultManagerImpl` returns `null` immediately if `ActivityProvider.currentActivity` is unavailable. Otherwise it checks restored saved state for a pending contract with the same simple class name: on a match it reuses the saved registry key and skips launching the input again; otherwise it creates a new key and launches through the Activity's `activityResultRegistry`. It waits for the callback, clears the pending/saved-state data, and unregisters the launcher. This describes the implementation's lifecycle handling; it does not mean the unit tests exercise activity recreation or real platform UI. See [ActivityResultManagerImpl](../../../../core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt).

## Dispatch a contract

Use `requestResult` directly when a typed convenience extension does not fit the needed contract. This example launches an activity contract and keeps its nullable result explicit:

```kotlin
val result: ActivityResult? = activityResultManager.requestResult(
    contract = ActivityResultContracts.StartActivityForResult(),
    input = intent
)
```

For the same common contract, the `startActivityForResult(intent)` extension is a shorter wrapper and also returns `ActivityResult?`.

## Select content or documents

Use `getContent(mimeType)` when selecting one item by MIME type, or `getMultipleContents(mimeType)` for a list:

```kotlin
val image: Uri? = activityResultManager.getContent("image/*")
val images: List<Uri> = activityResultManager.getMultipleContents("image/*")
```

For document-oriented access, `openDocument(mimeType)` takes one MIME type string and wraps it in a one-element array for `OpenDocument`; `openMultipleDocuments(mimeTypes)` forwards the caller's array to `OpenMultipleDocuments`. The helpers also offer `openDocumentTree(startingLocation: Uri? = null)` to select a tree, and `pickContact()` to select a contact URI. The single-item results are nullable; both multiple-item helpers turn a null manager result into an empty list.

```kotlin
val document: Uri? = activityResultManager.openDocument("application/pdf")
val documents: List<Uri> = activityResultManager.openMultipleDocuments(
    arrayOf("application/pdf", "text/plain")
)
val folder: Uri? = activityResultManager.openDocumentTree()
val contact: Uri? = activityResultManager.pickContact()
```

## Capture media

Use the preview helper when an in-memory `Bitmap?` is the desired result. For destination-based picture and video capture, pass the destination `Uri`; these helpers return `Boolean` and map a null manager result to `false`.

```kotlin
val preview: Bitmap? = activityResultManager.takePicturePreview()
val pictureSaved: Boolean = activityResultManager.takePicture(destinationUri)
val videoSaved: Boolean = activityResultManager.captureVideo(destinationUri)
```

## Create a document

Pass the suggested file name and MIME type to `createDocument`. Its result is a nullable `Uri`, so handle the case where no URI is returned.

```kotlin
val created: Uri? = activityResultManager.createDocument(
    fileName = "report.pdf",
    mimeType = "application/pdf"
)
```

## Keep nullable contract results explicit

The generic `requestResult` operation returns `O?`, even when a contract’s ordinary result type is not nullable. Helpers apply result shapes appropriate to each contract: `takePicture` and `captureVideo` use `false` for null; `getMultipleContents` and `openMultipleDocuments` use an empty list; methods such as `getContent`, `openDocument`, `createDocument`, and `startActivityForResult` retain nullable results. Choose the helper that matches the needed result shape and make the null case explicit at the call site.

Other available helpers include `startIntentSender(intentSenderRequest)` and `startActivityForResult(intent)`, both returning `ActivityResult?`. The complete helper signatures are documented in the [source extensions](../../../../core/data/src/main/java/com/core/data/activityResult/utils/Extensions.kt).

## Initialize ActivityProvider

`ActivityProvider.init(application)` stores the application context and registers lifecycle callbacks. Initialize it with the `Application` before relying on its context or expecting Activity callbacks; the provider holds weak references to `FragmentActivity` instances. `currentActivity` is nullable, and `activityFlow` emits available `FragmentActivity` instances whose lifecycle is at least `INITIALIZED`. The module's [ActivityResultModule](../../../../core/data/src/main/java/com/core/data/activityResult/di/ActivityResultModule.kt) provides the manager but does not initialize the provider. In this repository, [CoreApp](../../../../core/presentation/src/main/java/com/core/presentation/CoreApp.kt) calls `ActivityProvider.init(this)` from `onCreate()`; a host using a different `Application` must perform equivalent setup.

`ActivityResultTest` uses a mocked `IActivityResultManager` to verify helper contract inputs and result/fallback handling, including low-level permission-contract adapters. The shared [BaseTest](../../../../core/data/src/testFixtures/java/com/core/data/BaseTest.kt) initializes `ActivityProvider`, but these result tests do not invoke the concrete manager; they do not exercise real platform UI or activity recreation. Treat them as helper-level checks, not evidence for those lifecycle scenarios. See [ActivityResultTest](../../../../core/data/src/test/java/com/core/data/activityResult/ActivityResultTest.kt).
