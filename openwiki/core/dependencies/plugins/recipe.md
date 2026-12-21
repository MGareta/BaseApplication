---
type: concept
title: Core Plugin Recipes
description: Shows how Android library modules apply the core.data and core.presentation convention plugins. Explains what each convention supplies and which local Android settings remain module-owned.
tags: [Gradle, Android, convention plugins, core modules]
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

# Core Plugin Recipes

Core Android library modules apply one of the two convention plugins through the version-catalog aliases. The convention standardizes shared Android and tooling setup and provides a layer-specific baseline of dependencies; module scripts still supply their module-specific Android values.

## Apply the appropriate convention

For a data library, apply `core.data`:

```kotlin
plugins {
    alias(coreLibs.plugins.core.data)
}
```

For a presentation library, apply `core.presentation`:

```kotlin
plugins {
    alias(coreLibs.plugins.core.presentation)
}
```

These are the only core plugin IDs covered here. The catalog aliases `core.data` and `core.presentation` as project convention plugins with version `unspecified`; the dependency build registers those IDs to `CoreDataPlugin` and `CorePresentationPlugin` ([version catalog](../../../../core/dependencies/gradle/libs.versions.toml#L123-L124), [plugin registrations](../../../../core/dependencies/build.gradle.kts#L42-L52)).

## Keep module-specific Android settings local

The shared library configuration assigns a default namespace, but each module should set its own namespace in its `android {}` block. The data module also declares its instrumentation test runner there, while the presentation module sets its namespace:

```kotlin
android {
    namespace = "com.core.data"

    defaultConfig {
        testInstrumentationRunner = "com.core.data.DefaultTestRunner"
    }
}
```

```kotlin
android {
    namespace = "com.core.presentation"
}
```

The convention’s `defaultConfiguration` supplies common compile/min SDK, Java compatibility, Kotlin toolchain and test-fixture defaults, including a fallback namespace. The module-level `namespace` assignment provides the module-specific value; the data module’s instrumentation runner is likewise explicitly local. The library helper does not set `targetSdk` ([shared library defaults](../../../../core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt#L46-L68), [shared values](../../../../core/dependencies/src/main/java/com/core/dependencies/config/Config.kt#L8-L22), [data module](../../../../core/data/build.gradle.kts#L1-L13), [presentation module](../../../../core/presentation/build.gradle.kts#L1-L9)).

## What the conventions provide

Both plugins apply the Android library, Kotlin serialization, KSP, and Hilt plugins, configure shared Android build types, packaging and tests, configure Detekt, and add common serialization, Hilt, test-fixture, test, and Detekt dependencies. A data module additionally gets Dokka and defaults for data-oriented libraries such as DataStore, Retrofit, and Firebase. A presentation module instead enables Compose and supplies Compose, lifecycle, navigation, paging, browser, and Kotlin reflection dependencies; it also adds `:core:data` as an implementation and test-fixture dependency ([data convention](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CoreDataPlugin.kt#L15-L99), [presentation convention](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt#L15-L115)).

Use the convention as a baseline rather than repeating those dependencies in a module’s `dependencies {}` block. Add module-specific dependencies and configuration there when needed. Most convention-managed library dependencies are looked up in the shared catalog; presentation additionally declares `kotlin("reflect")` and the `:core:data` project dependency directly. Common compile/min SDK and JVM defaults are centralized in `Config` ([catalog](../../../../core/dependencies/gradle/libs.versions.toml#L1-L108), [presentation dependencies](../../../../core/dependencies/src/main/java/com/core/dependencies/plugins/CorePresentationPlugin.kt#L78-L109), [shared config](../../../../core/dependencies/src/main/java/com/core/dependencies/config/Config.kt#L8-L22)).
