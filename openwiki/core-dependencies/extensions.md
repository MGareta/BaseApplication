---
type: build reference
title: Build helper extensions
description: Reference for every function in com.core.dependencies.utils/Extensions.kt. Covers the coreLibs catalog accessor, both defaultConfiguration overloads, configureDetekt, configureBuildTypes, configurePackaging, configureTests, and the DependencyHandler configuration shortcuts, with the exact values they set, their side effects and which convention plugins call them.
tags: [core-dependencies, gradle, kotlin-dsl, android-gradle-plugin, extensions]
sources:
  - id: openwiki-source-4a1624a1ef947742c273fc18
    resource: repo://core/dependencies/gradle/libs.versions.toml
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
  - id: openwiki-source-b68c69ba290f0fee793ec69b
    resource: repo://gradle.properties
generated: { by: "claude-code", at: "2026-11-26T08:15:51.057Z" }
verified:
  - by: openwiki/0.7.2
    at: 2026-11-26T08:15:51.057Z
---

# Build helper extensions (`com.core.dependencies.utils/Extensions.kt`)

## File layout

```
core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt
```

## Functions

### `val Project.coreLibs: VersionCatalog`
`extensions.getByType<VersionCatalogsExtension>().named("coreLibs")`. It gives typed-string access to the catalog inside plugin code:
`coreLibs.findPlugin("android-library").get().get().pluginId`, `coreLibs.findLibrary("google-hilt-android").get()`, `coreLibs.findBundle("test-unit").get()`.
It works because the root `settings.gradle.kts` creates the `coreLibs` catalog for the main build. Lookups are by **alias with dashes** (as written in the TOML), and a
missing alias throws `NoSuchElementException` from `Optional.get()` at configuration time.

### `fun Project.defaultConfiguration(extension: ApplicationExtension)` (`@Suppress("UnstableApiUsage")`)
On the given `ApplicationExtension`:
- `compileSdk { version = release(Config.android.compileSdkVersion) }` → 37
- `defaultConfig { minSdk = 26; targetSdk = 37; namespace = "com.base.application" }`
- `compileOptions { sourceCompatibility = targetCompatibility = JavaVersion.VERSION_21 }`
- `testFixtures { enable = true }`
- `kotlinExtension.jvmToolchain(21)` (from `Config.jvm.kotlinJvm.target.toInt()`)

Called by `AppPlugin`.

### `fun Project.defaultConfiguration(extension: LibraryExtension)` (`@Suppress("UnstableApiUsage")`)
The same as above **without `targetSdk`**. Called by `CoreDataPlugin`, `CorePresentationPlugin`, `FeatureDataPlugin` and `FeaturePresentationPlugin`.
Note: it sets `namespace` inside `defaultConfig { }`. Modules override it with `android { namespace = ... }` (`core/data`, `core/presentation`). Others keep `com.base.application`.

### `fun Project.configureDetekt()`
Creates `<root>/build/reports/detekt` (non-recursive `mkdir`, at configuration time), computes `reportFileName` (path without leading `:`, `:` → `_`), and configures
`DetektExtension` (`autoCorrect = true`, `parallel = true`, `source.setFrom(projectDir)`) and every `Detekt` task's reports (HTML on at
`<root>/build/reports/detekt/<name>.html`; checkstyle, SARIF and markdown off). Called by **all** five plugins. Details: [code-quality](code-quality.md).

### `fun CommonExtension.configureBuildTypes()`
```kotlin
buildTypes { getByName("release") { isMinifyEnabled = true; proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro") } }
```
Called by all five plugins. Each module's own `proguard-rules.pro` is used (they currently contain only the commented template). `consumer-rules.pro` isn't referenced
by any plugin (`consumerProguardFiles` is never set), so library consumer rules are **not** shipped even if the file is filled in.

### `fun CommonExtension.configurePackaging()`
`packaging.resources.excludes += "/META-INF/{AL2.0,LGPL2.1}", "META-INF/LICENSE.md", "META-INF/LICENSE-notice.md"`. These avoid duplicate-file conflicts (for example from
MockK and JUnit 5 artifacts). Called by all five plugins.

### `fun CommonExtension.configureTests()`
`testOptions.unitTests { isIncludeAndroidResources = true; all { it.jvmArgs(--add-opens java.base/java.lang, java.base/java.util, java.base/java.io, java.base/java.net, java.base/java.security, java.base/java.text, java.base/jdk.internal.access, java.desktop/java.awt.font, jdk.compiler/com.sun.tools.javac.api =ALL-UNNAMED) } }`.
These are needed for Robolectric and MockK reflection on JDK 21 and for loading merged resources in JVM tests. **Only `CoreDataPlugin` calls it.**

### `DependencyHandler` shortcuts
Each calls `add(configurationName, dependencyNotation)` and returns `Dependency?`:

| Function | Configuration added |
|---|---|
| `ksp(dependencyNotation: Any)` | `ksp` |
| `kspTest(dependencyNotation: Any)` | `kspTest` |
| `implementation(dependencyNotation: Any)` | `implementation` |
| `api(dependencyNotation: Any)` | `api` |
| `testImplementation(dependencyNotation: Any)` | `testImplementation` |
| `testFixturesApi(dependencyNotation: Any)` | `testFixturesApi` |
| `debugApi(dependencyNotation: Any)` | **`debugImplementation`** (the name is misleading: it doesn't add `debugApi`) |
| `detektPlugins(dependencyNotation: Any)` | `detektPlugins` |

They exist because Gradle's generated type-safe accessors (`implementation(...)`, `ksp(...)`) are only available in build scripts and precompiled script plugins,
not in class-based `Plugin<Project>` implementations like these.

## Who calls what

| Function | app | core.data | core.presentation | feature.data | feature.presentation |
|---|---|---|---|---|---|
| `defaultConfiguration` | Application | Library | Library | Library | Library |
| `configureBuildTypes` | ✔ | ✔ | ✔ | ✔ | ✔ |
| `configurePackaging` | ✔ | ✔ | ✔ | ✔ | ✔ |
| `configureTests` | ✘ | ✔ | ✘ | ✘ | ✘ |
| `configureDetekt` | ✔ | ✔ | ✔ | ✔ | ✔ |
| `api` | | ✔ | ✔ | ✔ | |
| `testFixturesApi` / `kspTest` | | ✔ / ✔ | ✔ / ✔ | | |
| `testImplementation` | | | | ✔ | ✔ |
| `debugApi` | | | ✔ | | |

## Data flow (inside a plugin)

```mermaid
sequenceDiagram
    participant P as Convention plugin
    participant C as coreLibs
    participant E as Android extension
    participant D as dependencies
    P->>C: findPlugin / findLibrary / findBundle
    P->>P: pluginManager.apply(ids)
    P->>E: defaultConfiguration + configureBuildTypes + configurePackaging (+ configureTests)
    P->>P: configureDetekt()
    P->>D: api / implementation / ksp / test* / detektPlugins
```

## Usage examples

**What a feature module's tests get.** A module that applies `feature.data` or `feature.presentation` needs no test setup of its own. The plugin calls `configureTests()` (Android resources on, plus the `--add-opens` JVM arguments the Robolectric unit tests need), adds the matching core test fixtures as `testImplementation`, and runs Hilt's compiler on test sources with `kspTest`:

```kotlin
// inside FeatureDataPlugin.apply; FeaturePresentationPlugin is the same with ":core:presentation"
configureTests()
dependencies {
    testImplementation(dependencyNotation = testFixtures(notation = project(projectPath = ":core:data")))
    kspTest(dependencyNotation = hiltCompilerDependency)
}
```

The fixtures come from the core plugins: `core.data` and `core.presentation` publish `testFixturesApi(testUnitBundle)` and run `kspTest`, and `core.presentation` also exposes the `:core:data` fixtures with `testFixturesApi(project(":core:data"))`. Kotlin sources in test fixtures need `android.experimental.enableTestFixturesKotlinSupport=true` in `gradle.properties`.

**Adding Compose UI test artifacts (not configured today).** The catalog has no `ui-test-junit4` or `ui-test-manifest` entry and no plugin adds them. To add them, declare the two artifacts in `libs.versions.toml` (BoM-managed, so without a version), then add them from the presentation plugins with the existing helpers, where `debugApi` adds a `debugImplementation` dependency:

```kotlin
dependencies {
    testImplementation(dependencyNotation = uiTestJunit4)   // androidx.compose.ui:ui-test-junit4
    debugApi(dependencyNotation = uiTestManifest)           // androidx.compose.ui:ui-test-manifest
}
```

**Instrumented tests (not configured today).** `Extensions.kt` has no `androidTestImplementation` helper and no module sets a `testInstrumentationRunner`, so instrumented tests would need both added first.

## Extension guide

- **New shared configuration:** add an extension on `CommonExtension` (applies to app and library) or `Project`, then call it from the plugins that need it.
- **New configuration shortcut:** `fun DependencyHandler.androidTestImplementation(dependencyNotation: Any): Dependency? = add("androidTestImplementation", dependencyNotation)`.
  Keep the function name equal to the configuration name (unlike `debugApi`).
- **Ship consumer rules:** in `defaultConfiguration(LibraryExtension)`, add `defaultConfig { consumerProguardFiles("consumer-rules.pro") }`.

## Related pages

- [Config](config.md)
- [Code quality](code-quality.md)
- [Plugins: app](plugin-app.md)
- [core.data](plugin-core-data.md)
- [core.presentation](plugin-core-presentation.md)
- [feature.data](plugin-feature-data.md)
- [feature.presentation](plugin-feature-presentation.md)
