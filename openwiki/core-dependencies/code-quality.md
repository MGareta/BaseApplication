---
type: build reference
title: "Code quality: Detekt and automation"
description: How static analysis is set up. Covers the Detekt plugin applied by every convention plugin, configureDetekt (autoCorrect, parallel, sources, HTML report paths), config/detekt/detekt.yml (rule sets and the strict settings that most often fail new code), the ktlint and libraries rule plugins and which modules get them, and how to run Detekt.
tags: [core-dependencies, detekt, ktlint, static-analysis]
sources:
  - id: openwiki-source-f8e5a98e0bda8dab4136fe2b
    resource: repo://config/detekt/detekt.yml
  - id: openwiki-source-4a1624a1ef947742c273fc18
    resource: repo://core/dependencies/gradle/libs.versions.toml
  - id: openwiki-source-6e98d638297776b5f81f559d
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/plugins/AppPlugin.kt
  - id: openwiki-source-ca878af941a44f593f84eec4
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/plugins/CoreDataPlugin.kt
  - id: openwiki-source-ebbe359b8fc397d0e2f617b5
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/plugins/FeatureDataPlugin.kt
  - id: openwiki-source-bbb0f73ef5c40bd97bd940fa
    resource: repo://core/dependencies/src/main/java/com/core/dependencies/utils/Extensions.kt
generated: { by: "claude-code", at: "2026-11-25T16:13:15.899Z" }
verified:
  - by: openwiki/0.7.2
    at: 2026-11-25T16:13:15.899Z
---

# Code quality: Detekt and automation

## File layout

```
config/detekt/detekt.yml                                  # Detekt configuration (1221 lines, full rule listing)
core/dependencies/src/main/java/com/core/dependencies/
└── utils/Extensions.kt                                   # Project.configureDetekt(), DependencyHandler.detektPlugins()
```

## Detekt wiring

- **Plugin:** `dev.detekt` (catalog alias `detekt`, version `2.0.0-alpha.6`, an **alpha** of Detekt 2). It's declared `apply false` in the root `build.gradle.kts` and applied by
  **all five** convention plugins (`app`, `core.data`, `core.presentation`, `feature.data`, `feature.presentation`). The included build compiles against
  `detekt-gradle` (`compileOnly(coreLibs.detekt.gradle)`) to use `DetektExtension`/`Detekt` types.
- **`Project.configureDetekt()`** (called by every plugin after the Android config):
  1. Computes `rootProject/build/reports/detekt` and calls `mkdir()` on it **at configuration time**. This is non-recursive, so it does nothing if `build/reports` doesn't exist yet.
  2. `reportFileName` = project path without the leading `:` with `:` replaced by `_` (`:core:data` gives `core_data`, `:app` gives `app`, `:orders:presentation` gives `orders_presentation`).
  3. `DetektExtension`: `autoCorrect = true`, `parallel = true`, `source.setFrom(projectDir)` (the **whole module directory**).
  4. For every `Detekt` task: the HTML report goes to `<root>/build/reports/detekt/<reportFileName>.html`. Checkstyle, SARIF and Markdown reports are disabled.
  - It doesn't set `config`, `baseline`, `buildUponDefaultConfig` or `ignoreFailures`. The config file is therefore picked up by the Detekt Gradle plugin's
    default location (`config/detekt/detekt.yml` at the root project), and any finding fails the task. Verify this against the Detekt 2 alpha you're using.
- **Rule plugins** (`detektPlugins` configuration):

  | Convention plugin | `detekt-ktlint` (`dev.detekt:detekt-rules-ktlint-wrapper`) | `detekt-library` (`dev.detekt:detekt-rules-libraries`) |
  |---|---|---|
  | `app` | ✔ | ✘ |
  | `core.data`, `core.presentation`, `feature.data`, `feature.presentation` | ✔ | ✔ |

## `config/detekt/detekt.yml` summary

It's a full generated config listing every rule set. Top-level sections: `config` (`validation: true`, `warningsAsErrors: false`), `processors`, `console-reports`
(excludes `ProjectStatisticsReport`, `ComplexityReport`, `NotificationReport`, `IssuesReport`, `FileBasedIssuesReport`), `comments`, `complexity`, `coroutines`, `empty-blocks`,
`exceptions`, `naming`, `performance`, `potential-bugs`, `style`, `ktlint`, `libraries`. There are about 308 `active: true` and 33 `active: false` entries.

Settings that new code most often hits:

| Rule | Setting |
|---|---|
| `comments.UndocumentedPublicClass` / `UndocumentedPublicFunction` / `UndocumentedPublicProperty` | **active** (tests excluded): public API needs KDoc |
| `comments.CommentOverPrivateFunction` | active |
| `complexity.LongMethod` | 60 lines |
| `complexity.LongParameterList` | 5 function / 6 constructor parameters (composables with many parameters will trip this) |
| `complexity.TooManyFunctions` | 11 per file / per class |
| `complexity.CyclomaticComplexMethod` | 14 |
| `complexity.ComplexCondition` | 3 conditions |
| `style.ReturnCount` | **max 0** (single expression or no explicit returns) |
| `style.ThrowsCount` | **max 0** |
| `style.MagicNumber` | active, ignores `-1, 0, 1, 2`, constants, named arguments, `*.kts` |
| `style.MaxLineLength` | 100 |
| `style.MaxChainedCallsOnSameLine` | 1 |
| `style.WildcardImport` | active (except `java.util.*`) |
| `style.ForbiddenComment` | `FIXME:` and similar markers |
| `naming.FunctionNaming` | `[a-z][a-zA-Z0-9]*`, no `@Composable` exception configured in this file, so PascalCase composables may be reported unless Detekt 2 exempts them by default |
| `naming.TopLevelPropertyNaming` | constants `[A-Z][_A-Z0-9]*` |
| `exceptions.TooGenericExceptionCaught`, `SwallowedException` | active |
| `ktlint` | active, `code_style: intellij_idea`, `autoCorrect: true` on rules |
| `libraries.ForbiddenPublicDataClass`, `LibraryCodeMustSpecifyReturnType`, `LibraryEntitiesShouldNotBePublic` | active (in modules with the libraries plugin) |

## Running

```bash
./gradlew detekt                       # all modules (source-based task)
./gradlew :core:data:detekt            # one module
open build/reports/detekt/core_data.html
```
Because `autoCorrect = true`, running Detekt **rewrites sources** (ktlint formatting). Commit or stash first. The existing code base has many findings (for example the
strict `ReturnCount`/`ThrowsCount` and the libraries rules), so treat Detekt as advisory unless a baseline is added. Detekt isn't wired into `check` by the convention plugins
beyond the Detekt plugin's own defaults.

There's no CI workflow for building, testing or Detekt in the repository.

## Extension guide

- **Point Detekt at the config explicitly / add a baseline:** inside `configureDetekt`, set `config.setFrom(rootProject.file("config/detekt/detekt.yml"))`,
  `buildUponDefaultConfig.set(true)` (then trim `detekt.yml` to overrides) and `baseline.set(file("detekt-baseline.xml"))`, and generate it with `./gradlew detektBaseline`.
- **Exempt composables from naming:** add `ignoreAnnotated: ['Composable']` to `FunctionNaming` (and consider it for `LongParameterList`).
- **New rule plugin:** add a catalog library and `detektPlugins(...)` in the relevant convention plugins.

## Related pages

- [Build helper extensions](extensions.md)
- [Overview](overview.md)
- [Version catalog](version-catalog.md)
