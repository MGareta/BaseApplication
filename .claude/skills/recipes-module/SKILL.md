---
name: recipes-module
description: Hand-written recipe for creating and wiring the :<feature>:data and :<feature>:presentation Gradle modules of a feature in an orchestrated feature run - build files, manifests, settings and app wiring. Use in the module agent when implementing [module] tasks and in the module eval agent when reviewing them.
---

# recipes-module

How to create a feature's two Gradle modules in this repository. The wiki says what the build *is* (`openwiki/core-dependencies`), `docs/orchestrator/reference/rubric.md` says what is *allowed*, this recipe says *how to do the task here*. The example uses a hypothetical `orders` feature; the names are illustrative, not defaults. Do not copy another feature's module layout.

## Use when
A `[module]` task (Phase 0). The `<feature>-module` spec is binding.

## Steps
1. Create `<feature>/data/build.gradle.kts` and `<feature>/presentation/build.gradle.kts` from the skeleton below. The namespace is the only `android {}` setting; SDK levels, Java and Kotlin targets and test options come from the convention plugins.
2. Do not declare `:common:navigation` (the shared module that holds every feature destination): `FeaturePresentationPlugin` already adds it to every presentation module. The view agent writes the feature's destinations in it.
3. In each module create:
   - `src/main/AndroidManifest.xml` containing an empty `<manifest xmlns:android="http://schemas.android.com/apk/res/android" />`;
   - a `.gitignore` with `/build`;
   - empty `consumer-rules.pro` and `proguard-rules.pro`.
4. Append to `settings.gradle.kts`: `include(":<feature>:data")` and `include(":<feature>:presentation")`, after the existing includes.
5. Append to the `dependencies` block of `app/build.gradle.kts`: `implementation(project(":<feature>:presentation"))`.
6. Edits to `settings.gradle.kts` and `app/build.gradle.kts` are append-only: never reorder or remove existing includes or dependencies. Use `implementation`, never `api`, for both project edges.
7. If a wiki gotcha needs a core or plugin change (for example PRE-P2), report it instead of working around it in the feature build files.

## Snippet
```kotlin
// orders/data/build.gradle.kts
plugins { alias(coreLibs.plugins.feature.data) }
android { namespace = "com.orders.data" }
dependencies {}

// orders/presentation/build.gradle.kts
plugins { alias(coreLibs.plugins.feature.presentation) }
android { namespace = "com.orders.presentation" }
dependencies { implementation(project(":orders:data")) }
```

## Rules
M-1…M-10, TR-2.

## Reference
`openwiki/core-dependencies/plugin-feature-data.md`, `plugin-feature-presentation.md`, `config.md`, `dependency-visibility.md`.
