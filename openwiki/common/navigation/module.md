---
type: module-configuration
title: Common Navigation Module Configuration
description: Records the Common Navigation module’s declared Gradle plugin alias, Android namespace, and empty manifest and source surface. It does not infer a navigation API from external modules or callers.
tags: [Android, Gradle, Navigation]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-86e1e2a4368a7f6ef9f63273
    resource: repo://common/navigation/build.gradle.kts
  - id: openwiki-source-3f1375332314e41178b9c95a
    resource: repo://common/navigation/src/main/AndroidManifest.xml
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Common Navigation Module Configuration

This page documents only this module’s build and manifest configuration. Its inspected source tree contains no source files or navigation declarations, so this module’s configuration does not establish a navigation API.

## Build configuration

[`build.gradle.kts`](../../../common/navigation/build.gradle.kts) applies the `coreLibs.plugins.feature.presentation` plugin alias and sets the Android namespace to `com.common.navigation`. Its `dependencies` block is empty.

## Manifest and source surface

[`AndroidManifest.xml`](../../../common/navigation/src/main/AndroidManifest.xml) contains an empty `<manifest>` element. The inspected `src` tree has no source files; therefore it contributes no navigation declarations.
