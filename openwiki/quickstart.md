---
type: concept
title: Quickstart
description: Routes coding tasks through the allowed core data, core presentation, core dependencies, and common navigation modules, with links for their major domains and the startup, session, build, and navigation handoffs.
tags: [quickstart, architecture, routing, Android, Gradle]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-86e1e2a4368a7f6ef9f63273
    resource: repo://common/navigation/build.gradle.kts
  - id: openwiki-source-a89a46a6562e5231bac73204
    resource: repo://core/data/build.gradle.kts
  - id: openwiki-source-adb835f40633da33b1530a6d
    resource: repo://core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt
  - id: openwiki-source-8db110b80f75527b319ccef0
    resource: repo://core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt
  - id: openwiki-source-56c08b42e976bdf84a8338f8
    resource: repo://core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt
  - id: openwiki-source-f657300c43b408062c1260b1
    resource: repo://core/data/src/main/java/com/core/data/utils/ActivityProvider.kt
  - id: openwiki-source-e109b62d9d6821d541faa04b
    resource: repo://core/dependencies/build.gradle.kts
  - id: openwiki-source-b93e89ddcc6bb7ffc877b9e1
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt
  - id: openwiki-source-cad10bb1596f0f842c7efb0a
    resource: repo://core/presentation/build.gradle.kts
  - id: openwiki-source-a8f6f071ebaabf16a777b580
    resource: repo://core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt
  - id: openwiki-source-7a8a9bf9712d2c5d9bff4f29
    resource: repo://core/presentation/src/main/java/com/core/presentation/CoreApp.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Quickstart

Use this map to choose the smallest relevant entry point. Keep implementation work within `:core:data`, `:core:presentation`, `:core:dependencies`, and `:common:navigation`; follow a domain page for the local API and behavior.

## Choose a starting point

| Task area | Module entry point | Read next |
| --- | --- | --- |
| Convention plugins, shared build settings, or module wiring | `:core:dependencies`, then the target module build | [Core Gradle Plugins](core/dependencies/plugins/Plugins.md), [Build Configuration](core/dependencies/config/Config.md), and the [dependency build](../core/dependencies/build.gradle.kts). The core data and presentation modules apply their core plugin aliases; [`:common:navigation`](../common/navigation/build.gradle.kts) applies `feature.presentation`. |
| Network calls, service results, environment URLs, or downloads | `:core:data` | [Networking](core/data/network/Network.md), [Environment](core/data/environment/Environment.md), and [Downloads](core/data/download/Download.md). Start with Networking for `ApiResult` and Retrofit behavior; consult Environment when choosing a base URL. |
| Caching, credentials, encryption, analytics, or session state | `:core:data` | [Cache](core/data/cache/Cache.md), [Sessions](core/data/session/Session.md), [Security](core/data/security/Security.md), and [Analytics](core/data/analytics/Analytics.md). Pair Sessions with Presentation Base for inactivity or timeout work. |
| Android context, activity results, permissions, files, or notifications | `:core:data`; check `:core:presentation` for startup | [Data Utilities](core/data/utils/Utils.md), [Activity Results](core/data/activityResult/ActivityResult.md), [Permissions](core/data/permission/Permission.md), [Files](core/data/file/File.md), and [Notifications](core/data/notifications/Notifications.md). See [Presentation Runtime](core/presentation/Presentation.md) for ActivityProvider initialization. |
| Presentation startup, UI state, navigation, or Compose UI | `:core:presentation` | [Presentation Runtime](core/presentation/Presentation.md), [Presentation Base](core/presentation/base/Base.md), [Navigation3 Runtime](core/presentation/navigation3/Navigation3.md), [Coroutine and Paging Use Cases](core/presentation/coroutines/Coroutines.md), and [Presentation Theme](core/presentation/ui/theme/Theme.md). Use [Navigation 2 Foundation](core/presentation/navigation/Navigation.md) for that separate navigation API, or the relevant component page for a specific UI component. |
| Common navigation module build configuration | `:common:navigation` | [Common Navigation Module Configuration](common/navigation/module.md). Use the presentation navigation pages for runtime graph and back-stack behavior. |

## Cross-component routes

- **Startup to activity-dependent data APIs:** `CoreApp.onCreate()` initializes `ActivityProvider`, which the activity-result and permission managers use for activity or application context. Start with [Presentation Runtime](core/presentation/Presentation.md), then follow [Activity Results](core/data/activityResult/ActivityResult.md) or [Permissions](core/data/permission/Permission.md). ([`CoreApp.kt`](../core/presentation/src/main/java/com/core/presentation/CoreApp.kt), [`ActivityProvider.kt`](../core/data/src/main/java/com/core/data/utils/ActivityProvider.kt), [`ActivityResultManagerImpl.kt`](../core/data/src/main/java/com/core/data/activityResult/manager/ActivityResultManagerImpl.kt), [`PermissionManagerImpl.kt`](../core/data/src/main/java/com/core/data/permission/manager/PermissionManagerImpl.kt))
- **Session timeout to activity behavior:** `SessionManagerImpl` owns session state and emits timeout commands; `BaseActivity` collects those commands, restarts the timeout after user interaction, and invalidates on the default timeout path. Read [Sessions](core/data/session/Session.md) together with [Presentation Base](core/presentation/base/Base.md). ([`SessionManagerImpl.kt`](../core/data/src/main/java/com/core/data/session/manager/SessionManagerImpl.kt), [`BaseActivity.kt`](../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt))
- **Build conventions to module implementation:** start in `:core:dependencies` when changing shared plugin behavior, and check the target module script for its alias and namespace. The core presentation convention plugin adds `:core:data` as an implementation dependency, so presentation/data boundary changes may require reading both modules. ([`CorePresentationPlugin.kt`](../core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt), [`core/data/build.gradle.kts`](../core/data/build.gradle.kts), [`core/presentation/build.gradle.kts`](../core/presentation/build.gradle.kts))
- **Navigation runtime versus common module configuration:** route graph and back-stack changes through the presentation navigation pages. [`BaseActivity`](../core/presentation/src/main/java/com/core/presentation/base/activity/BaseActivity.kt) renders the graph manager's back stack with Navigation3; the [`:common:navigation` build](../common/navigation/build.gradle.kts) declares its plugin alias, namespace, and empty dependencies block. Treat that build together with its [module note](common/navigation/module.md) as configuration context, not as the Navigation3 runtime contract. ([Navigation3 Runtime](core/presentation/navigation3/Navigation3.md))
