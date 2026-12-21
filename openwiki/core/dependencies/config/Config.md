---
type: concept
title: Build Configuration
description: Shared Android and JVM defaults consumed by the core Gradle convention plugins. Covers SDK and application metadata, how application and library configurations apply the values, and the separate Java/Kotlin settings of the plugin build itself.
tags: [Gradle, Android, JVM, build configuration]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-e109b62d9d6821d541faa04b
    resource: repo://core/dependencies/build.gradle.kts
  - id: openwiki-source-3118d53a07141851841743f5
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/config/Config.kt
  - id: openwiki-source-70c325d0b96991339484dc46
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/config/model/AndroidConfig.kt
  - id: openwiki-source-7cf851cd5678b8e23ff3b347
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/config/model/JvmConfig.kt
  - id: openwiki-source-6e98d638297776b5f81f559d
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/plugins/AppPlugin.kt
  - id: openwiki-source-ca878af941a44f593f84eec4
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/plugins/CoreDataPlugin.kt
  - id: openwiki-source-b93e89ddcc6bb7ffc877b9e1
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt
  - id: openwiki-source-ebbe359b8fc397d0e2f617b5
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/plugins/FeatureDataPlugin.kt
  - id: openwiki-source-1f78a6fb10e2b39879415b1c
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/plugins/FeaturePresentationPlugin.kt
  - id: openwiki-source-bbb0f73ef5c40bd97bd940fa
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Build Configuration

`com.core.dependencies.config.Config` is the shared source of Android and JVM defaults. Its `android` value groups SDK levels and application metadata in `AndroidConfig`; `jvm` pairs a Java version with a Kotlin JVM target in `JvmConfig`. The convention plugins apply these values through shared extension helpers, while the plugin-build script has separate compiler settings of its own.

## Android defaults

The shared Android configuration defines:

| Setting | Default |
| --- | --- |
| Minimum SDK | `26` |
| Target SDK | `37` |
| Compile SDK | `37` |
| Application ID | `com.base.application` |
| Version code | `1` |
| Version name | `1.0` |
| Namespace | `com.base.application` |

Application ID and namespace are separate configuration fields, even though their defaults currently match. ([Config.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/config/Config.kt#L9-L17), [AndroidConfig.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/config/model/AndroidConfig.kt#L3-L10))

### How Android plugins apply them

The shared `ApplicationExtension` helper sets compile SDK, minimum SDK, target SDK, and namespace from `Config.android`. The `LibraryExtension` helper sets compile SDK, minimum SDK, and namespace; it does not set target SDK. Both overloads set Java source and target compatibility from `Config.jvm.javaVersion` and configure the Kotlin JVM toolchain from `Config.jvm.kotlinJvm.target`. ([Extensions.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt#L23-L47), [Extensions.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt#L52-L76))

`AppPlugin` uses the application helper and then assigns `applicationId`, `versionCode`, and `versionName` from the shared Android values. The core and feature data/presentation plugins use the library helper, so the common configuration logic is shared while application-only metadata is configured by the app plugin. ([AppPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/AppPlugin.kt#L40-L50), [CoreDataPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CoreDataPlugin.kt#L58-L63), [CorePresentationPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt#L64-L70), [FeatureDataPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/FeatureDataPlugin.kt#L43-L49), [FeaturePresentationPlugin.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/FeaturePresentationPlugin.kt#L44-L50))

## Java and Kotlin targets

The shared JVM defaults are Java `VERSION_21` and Kotlin `JVM_21`. The Android helpers use the Java value for both `sourceCompatibility` and `targetCompatibility`, and derive the Kotlin JVM toolchain number from the Kotlin target. ([Config.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/config/Config.kt#L18-L22), [JvmConfig.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/config/model/JvmConfig.kt#L5-L8), [Extensions.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt#L36-L45), [Extensions.kt](../../../../core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt#L64-L73))

The convention-plugin project itself separately sets Java source and target compatibility to version 21 and Kotlin's language version to `KOTLIN_2_4`. That language-version setting applies to compiling the plugin build; it is distinct from the shared Kotlin JVM target used by configured Android projects. ([build.gradle.kts](../../../../core/dependencies/build.gradle.kts#L8-L20))
