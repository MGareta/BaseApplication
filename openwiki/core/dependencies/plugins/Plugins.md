---
type: concept
title: Core Gradle Plugins
description: Explains how the `core.data` and `core.presentation` convention plugins configure Android libraries, shared tooling, test fixtures, and their distinct dependency surfaces.
tags: [Gradle, convention plugins, Android, dependencies]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-a89a46a6562e5231bac73204
    resource: repo://core/data/build.gradle.kts
  - id: openwiki-source-e109b62d9d6821d541faa04b
    resource: repo://core/dependencies/build.gradle.kts
  - id: openwiki-source-4a1624a1ef947742c273fc18
    resource: repo://core/dependencies/gradle/libs.versions.toml
  - id: openwiki-source-72c53c8f511c24f8f149440f
    resource: repo://core/dependencies/settings.gradle.kts
  - id: openwiki-source-3118d53a07141851841743f5
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/config/Config.kt
  - id: openwiki-source-ca878af941a44f593f84eec4
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/plugins/CoreDataPlugin.kt
  - id: openwiki-source-b93e89ddcc6bb7ffc877b9e1
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt
  - id: openwiki-source-bbb0f73ef5c40bd97bd940fa
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt
  - id: openwiki-source-cad10bb1596f0f842c7efb0a
    resource: repo://core/presentation/build.gradle.kts
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Core Gradle Plugins

The `core.data` and `core.presentation` convention plugins centralize Android-library configuration and common quality/test tooling, then add dependencies appropriate to each module layer. Presentation also enables Compose and builds on `:core:data`; the two plugins do not expose identical dependency surfaces. Their implementations are in [CoreDataPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CoreDataPlugin.kt#L18-L100) and [CorePresentationPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt#L21-L116).

The dependency build registers the plugin IDs `core.data` and `core.presentation` against those implementation classes. The version catalog exposes aliases for those IDs, and the corresponding module scripts apply `coreLibs.plugins.core.data` and `coreLibs.plugins.core.presentation`; each module then supplies its own namespace. The catalog is named `coreLibs` in the dependency build's settings. [build.gradle.kts](../../../../core/dependencies/build.gradle.kts#L42-L50), [libs.versions.toml](../../../../core/dependencies/gradle/libs.versions.toml#L121-L126), [settings.gradle.kts](../../../../core/dependencies/settings.gradle.kts#L16-L19), [core/data/build.gradle.kts](../../../../core/data/build.gradle.kts#L1-L13), and [core/presentation/build.gradle.kts](../../../../core/presentation/build.gradle.kts#L1-L9)

## Shared Android-library and tooling defaults

Both plugins apply the Android library plugin and configure its `LibraryExtension` with shared helpers. `defaultConfiguration` takes compile SDK, minimum SDK, namespace, Java compatibility and Kotlin JVM toolchain values from `Config`; it also enables Android test fixtures. The current shared values are compile SDK 37, minimum SDK 26, namespace `com.base.application`, and Java/Kotlin JVM 21. The library overload does not set a target SDK. See [Extensions.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt#L46-L67) and [Config.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/config/Config.kt#L9-L22).

The shared build helpers make release variants minified and include the optimized default ProGuard file plus the module's `proguard-rules.pro`; exclude selected license/notice resources from packaging; and configure Android-resource-enabled unit tests with JVM module-opening arguments. Both plugins call these helpers for each Android library. [Extensions.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt#L118-L157), [CoreDataPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CoreDataPlugin.kt#L57-L65), and [CorePresentationPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt#L64-L72)

Both plugins also configure Detekt. It analyzes the project directory, enables autocorrection and parallel execution, and writes an HTML report under the root build directory's `reports/detekt` folder, using a project-path-derived report filename; Checkstyle, SARIF and Markdown reports are disabled. The common helper functions for dependency configurations (`api`, `implementation`, `ksp`, test and fixture configurations, and Detekt plugins) are thin adapters to Gradle's named configurations. [Extensions.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt#L79-L116), [CoreDataPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CoreDataPlugin.kt#L65-L67), [CorePresentationPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt#L73-L75), and [Extensions.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt#L159-L170)

## `core.data`

`CoreDataPlugin` applies the Android-library, Kotlin serialization, KSP, Hilt, Dokka and Detekt plugins, then applies the shared Android and Detekt setup. Its dependency surface is oriented around data and networking: Kotlin metadata is on `ksp`, serialization and Retrofit are exposed with `api`, while DataStore, Hilt Android, Retrofit conversion/logging, and Firebase Crashlytics/Analytics are `implementation` dependencies. The Firebase BOM is added as an implementation platform. Hilt's compiler is configured for main KSP and test KSP. [CoreDataPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CoreDataPlugin.kt#L21-L100)

Data test fixtures expose the `test-unit` version-catalog bundle through `testFixturesApi`; `konsist` is a `testImplementation`, and the Detekt KtLint and Detekt library artifacts are registered as Detekt plugins. The shared `test-unit` bundle contains Coroutines Test, Robolectric, Hilt testing, and MockK. [CoreDataPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CoreDataPlugin.kt#L78-L99) and [libs.versions.toml](../../../../core/dependencies/gradle/libs.versions.toml#L128-L134)

## `core.presentation`

`CorePresentationPlugin` applies the Android-library, Kotlin Compose, Kotlin serialization, KSP, Hilt and Detekt plugins (unlike the data plugin, it does not apply Dokka). It performs the shared Android and Detekt setup and explicitly enables the Android `compose` build feature. [CorePresentationPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt#L24-L77)

Presentation has an `implementation` dependency on `project(":core:data")`. It exposes serialization and its Compose/UI-facing libraries with `api`: Compose Foundation, Preview and Material 3, Lifecycle ViewModel, both Navigation APIs (including Navigation 3), Paging and Browser. The Compose BOM is an implementation platform, Preview's debug artifact is `debugImplementation`, and Kotlin reflection and Hilt Android are `implementation`. Metadata and the Hilt compiler use KSP. [CorePresentationPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt#L78-L109)

Presentation test fixtures expose both the shared `test-unit` bundle and `:core:data` through `testFixturesApi`; Konsist is test-only, and Hilt's compiler is also registered for test KSP. Both core plugins register the same two Detekt plugins. [CorePresentationPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt#L100-L115), [CoreDataPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CoreDataPlugin.kt#L94-L99)
