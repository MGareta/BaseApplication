# Core services in a feature data layer

## Use when
A `[data]` task whose `design.md` → *Data API surface* or *Cache policy* names a core service: security (encryption), session, permissions, activity results, files and downloads, notifications. Use a service only when the design asks for it. The feature manager or repository injects the core interface; presentation never calls a core service for data.

## Steps
1. Inject the core interface (`ISecurityManager`, `ISessionManager`, `IPermissionManager`, `IActivityResultManager`, `IDownloadManager`, `IFileManager`, `INotificationsManager`) into the feature manager or repository. Each call returns an `ApiResult` or a plain value; keep the feature manager's public results `ApiResult`.
2. Pick the call from the table, copy the pattern from the snippet, and read the wiki page of the service (*Usage examples*, *Known limitations*) before using an option the snippet does not show.
3. Cache and analytics have their own recipes (`feature-data.md` *Variants*; `openwiki/core-data/analytics.md`).
4. Anything that belongs to the app or to the core is a request, not a feature change: switching environments (`IEnvironmentManager` is set once at app start), reacting to session warnings and timeouts in the activity, and the PROD certificate pinning list. Write a `core-change` request for them.

| Goal | Call |
|---|---|
| Protect local data with a device-bound key | `encryptData(CipherType.AES, data, publicKey = null)` / `decryptData(CipherType.AES, cipherText, null)` |
| Encrypt for a server that holds the private key | `encryptData(CipherType.RSA, data, publicKey = serverX509Base64)` |
| Decrypt with a provided PKCS#8 private key | `decryptData(CipherType.RSA, cipherText, publicKey = privateKeyPkcs8Base64)` (the parameter is named `publicKey`) |
| Start, read, end a session | `startSession(user, token)`, `getCurrentSession()`, `invalidateSession()` |
| Ask for a runtime permission | `requestPermission(Manifest.permission.X)` / `requestPermissions(...)` / `hasPermission` |
| Pick or capture a file | `getContent`, `openMultipleDocuments`, `takePicture`, or `requestResult(contract, input)` |
| Download or save a file | `requestDownload(fileName, url, headers)`, `saveFile(...)`, `findFile(...)` |
| Device notification permission and dismissal | `areDeviceNotificationsEnabled()`, `enableDeviceNotifications()`, `erasedNotificationFromStatusBar(id)` |

## Snippet
```kotlin
// Security: keystore and cipher exceptions are thrown, not wrapped; RSA only fits small payloads (about 190 bytes for 2048-bit OAEP-SHA256)
val token = securityManager.encryptData(CipherType.AES, data = rawToken, publicKey = null).getOrNull() ?: return
val plain = securityManager.decryptData(CipherType.AES, data = token, publicKey = null).getOrNull()

// Session: after the login call succeeds; clear user data on logout
sessionManager.startSession(user = userId, token = accessToken)
val current: String? = sessionManager.getCurrentSession().getOrNull()?.token
sessionManager.invalidateSession()
cacheManager.clearAll()                                    // optional: drop user data

// Permissions: declare the permission in the manifest first
when (permissionManager.requestPermission(Manifest.permission.CAMERA)) {
    PermissionStatus.Granted -> openCamera()
    PermissionStatus.ShowRationale -> showRationale()
    PermissionStatus.Denied -> offerAppSettings()
}

// Activity results: null means no activity was available or the user cancelled; one request at a time
val imageUri: Uri? = activityResultManager.getContent(mimeType = "image/*")
val saved: Boolean = activityResultManager.takePicture(destination = fileUri)

// Downloads: a file with the same base name is returned without downloading again, so version the file name
val result = downloadManager.requestDownload(
    fileName = "terms_v3",
    url = "https://example.com/legal/terms_v3.pdf",
    headers = mapOf("Authorization" to "Bearer $token"),
)
result.onSuccess { file -> openWithViewer(file.uri, file.mimeType) }
fileManager.saveFile(data = bytes, fileName = "export_2026_10", mimeType = "application/pdf")

// Notifications: posting is not provided by core/data, only the permission and the dismissal
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
    notificationsManager.areDeviceNotificationsEnabled().getOrNull() != true
) {
    notificationsManager.enableDeviceNotifications()       // ApiResult<PermissionStatus>
}
notificationsManager.erasedNotificationFromStatusBar(id = "order_42")
```
Session commands (`Warning`, `TimeOut`) are emitted by the core's inactivity timer and collected by `BaseActivity`; do not collect them from the feature (the flow has a single consumer). Call `restartSessionTimeout()` yourself only for activity that is not a touch, such as a successful API call.

## Rules
D-10, VIS-1.

## Reference
`openwiki/core-data/security.md`, `session.md`, `permission.md`, `activity-result.md`, `download.md`, `file.md`, `notifications.md`, `environment.md`.
