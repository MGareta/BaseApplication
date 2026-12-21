---
type: concept
title: Activity Results
description: Explains how the activity-result manager launches AndroidX contracts through the current activity, recovers pending results through saved state, and exposes typed convenience wrappers.
tags: [activity results, Android, saved state, dependency injection]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-d2e6a80001c9a08605ad669c
    resource: repo://core/data/src/main/java/com/core/data/activityResult/di/ActivityResultModule.kt
  - id: openwiki-source-adb835f40633da33b1530a6d
    resource: repo://core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt
  - id: openwiki-source-2ce4006de3445de72287ac73
    resource: repo://core/data/src/main/java/com/core/data/activityResult/manager/IActivityResultManager.kt
  - id: openwiki-source-9c8dca96896b728201b9fe4a
    resource: repo://core/data/src/main/java/com/core/data/activityResult/utils/Extensions.kt
  - id: openwiki-source-f657300c43b408062c1260b1
    resource: repo://core/data/src/main/java/com/core/data/utils/ActivityProvider.kt
  - id: openwiki-source-abb1f279258670e2248cdcce
    resource: repo://core/data/src/test/java/com/core/data/activityResult/ActivityResultTest.kt
  - id: openwiki-source-f9a7de034d8728b3e7dd333d
    resource: repo://core/data/src/testFixtures/java/com/core/data/BaseTest.kt
  - id: openwiki-source-7a8a9bf9712d2c5d9bff4f29
    resource: repo://core/presentation/src/main/java/com/core/presentation/CoreApp.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Activity Results

<!-- openwiki: broken internal link [../../../../core/data/utils/ActivityProvider.kt] file "../../../../core/data/utils/ActivityProvider.kt" does not exist. Fix the href or restore the target, then delete this comment. -->
The data layer centralizes AndroidX Activity Result API calls behind `IActivityResultManager`. Callers can request a typed contract result directly or use the suspend extension functions for common permission, media, document, contact, and activity-launch flows. The manager depends on [`ActivityProvider`](../../../../core/data/utils/ActivityProvider.kt), so an initialized application and a live `FragmentActivity` are prerequisites for launching a contract. See also [Permissions](../permission/Permission.md) and [Data utilities](../utils/Utils.md).

## Request and recovery flow

`requestResult(contract, input)` returns the contract's output as `O?`. It first reads `ActivityProvider.currentActivity`; if there is no eligible activity at that moment, it returns `null`. Otherwise, it calculates a registry key and whether this request is already in flight from restored state. It then observes `ActivityProvider.activityFlow`, prepares saved-state registration for a new launch, registers the contract with the current activity's `activityResultRegistry`, and launches only when this is not a recovered request. On callback it clears the saved-state data and resumes the suspended caller; the launcher is unregistered in `finally`.

```mermaid
sequenceDiagram
    participant Caller
    participant Manager as ActivityResultManager
    participant Provider as ActivityProvider
    participant Activity as Current FragmentActivity
    participant Registry as ActivityResultRegistry
    Caller->>Manager: requestResult(contract, input)
    Manager->>Provider: Read currentActivity
    alt No eligible activity
        Manager-->>Caller: null
    else Activity available
        Manager->>Activity: Calculate key from restored state
        Manager->>Provider: Observe activityFlow
        Provider-->>Manager: Current eligible activity
        Manager->>Activity: Prepare saved-state provider if new launch
        Manager->>Registry: Register key and contract
        opt Request is not recovered
            Manager->>Registry: Launch input
        end
        Registry-->>Manager: Contract output
        Manager->>Activity: Clear saved state
        Manager-->>Caller: Output
        Manager->>Registry: Unregister launcher
    end
```

This sequence shows the normal launch path and the restored-request path, which waits for the registry result without launching again. The implementation is in [`ActivityResultManagerImpl`](../../../../core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt); the public generic API is [`IActivityResultManager`](../../../../core/data/src/main/java/com/core/data/activityResult/manager/IActivityResultManager.kt).

### Saved-state behavior

The manager uses the saved-state registry key `activityresult_saved_state` and stores a pending contract's Java simple class name plus the last generated key index. When a later request has a matching contract simple name in restored state, it reuses the saved `result_<index>` key and treats the operation as already launched. Otherwise it allocates a new `result_<index>` key from an atomic incrementing counter. For a new request, the manager registers a saved-state provider before launch; when the callback arrives, it unregisters that provider and consumes the restored bundle. If saved-state provider registration encounters an `IllegalArgumentException`, it clears the prior provider/restored data and retries registration. These details are implemented in [`ActivityResultManagerImpl`](../../../../core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt#L13-L111).

The recovery match is based on the contract class's **simple name**, not on the input value or a separately persisted request identifier. A missing current activity at the start of `requestResult` yields `null` rather than waiting for an activity to appear. Once it has a starting activity, the manager follows `activityFlow`, whose emissions are distinct by activity identity and filtered to activities at least in the `INITIALIZED` lifecycle state. Because the manager uses `mapLatest`, a replacement activity cancels the prior suspended registration; its `finally` block unregisters that launcher, and the next activity is registered with the same key. After the first launch, the shared local `isLaunched` flag prevents relaunch on that activity-flow replacement.

## ActivityProvider and initialization

[`ActivityProvider`](../../../../core/data/src/main/java/com/core/data/utils/ActivityProvider.kt) keeps the application context and the latest eligible `FragmentActivity` through a `WeakReference`. Its lifecycle callbacks update that reference on activity creation, start, and resume; its flow drops collected references and activities below `Lifecycle.State.INITIALIZED`. Consequently, result requests are tied to the current activity's registry and are not implemented with an application-level registry.

The provider must be initialized with the `Application` through `ActivityProvider.init(application)`, which stores the application context and registers lifecycle callbacks; the result manager reads the provider but does not initialize it itself. The presentation module's [`CoreApp`](../../../../core/presentation/src/main/java/com/core/presentation/CoreApp.kt) calls `ActivityProvider.init(this)` in `onCreate()`. Host applications using a different `Application` class must perform equivalent initialization. The shared test fixture also initializes the provider from the injected application context. See the [Presentation module](../../presentation/Presentation.md) for related application context.

## Hilt binding

`ActivityResultModule` provides `IActivityResultManager` from the singleton Hilt component and marks the binding `@Singleton`; the provider method constructs `ActivityResultManagerImpl`. Inject the interface rather than constructing the implementation when using the normal dependency-injection path. See [`ActivityResultModule`](../../../../core/data/src/main/java/com/core/data/activityResult/di/ActivityResultModule.kt).

## Typed convenience wrappers

The suspend extensions in [`Extensions.kt`](../../../../core/data/src/main/java/com/core/data/activityResult/utils/Extensions.kt) select AndroidX `ActivityResultContracts`, convert arguments into contract inputs, and expose result-oriented Kotlin signatures:

| Wrapper | Contract input | Result and null handling |
| --- | --- | --- |
| `requestPermission(permission)` | Permission string | `Boolean`; `null` becomes `false` |
| `requestPermissions(vararg permission)` | Array of permission strings | Nullable `Map<String, Boolean>`; no fallback |
| `takePicturePreview()` | `null` | Nullable `Bitmap` |
| `takePicture(destination)` / `captureVideo(destination)` | Destination `Uri` | `Boolean`; `null` becomes `false` |
| `pickContact()` | `null` | Nullable contact `Uri` |
| `getContent(mimeType)` | MIME type | Nullable `Uri` |
| `getMultipleContents(mimeType)` | MIME type | `List<Uri>`; `null` becomes an empty list |
| `openDocument(mimeType)` | One-element MIME-type array | Nullable `Uri` |
| `openMultipleDocuments(mimeTypes)` | MIME-type array | `List<Uri>`; `null` becomes an empty list |
| `openDocumentTree(startingLocation)` | Optional starting `Uri` (default `null`) | Nullable `Uri` |
| `createDocument(fileName, mimeType)` | File name; MIME type configures the contract | Nullable `Uri` |
| `startIntentSender(intentSenderRequest)` | `IntentSenderRequest` | Nullable `ActivityResult` |
| `startActivityForResult(intent)` | `Intent` | Nullable `ActivityResult` |

Use the generic manager when a contract is not covered by these convenience methods. The helpers do not change AndroidX contract semantics beyond the listed null fallbacks.

## Tests

[`ActivityResultTest`](../../../../core/data/src/test/java/com/core/data/activityResult/ActivityResultTest.kt) verifies that each helper chooses the expected contract and forwards its input, and checks documented fallbacks such as `false` for null permission/capture results and an empty list for null multi-selection results. These tests mock `IActivityResultManager`, so they test wrapper mapping rather than the implementation's registry launch, lifecycle switching, or saved-state recovery. The shared [`BaseTest`](../../../../core/data/src/testFixtures/java/com/core/data/BaseTest.kt) uses Robolectric with Hilt's test application, initializes `ActivityProvider` from the injected application context, and runs coroutine tests with an unconfined test dispatcher.
