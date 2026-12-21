---
type: Repository guide
title: Repository Wiki Instructions
description: Guidance for a source-grounded Android base-application wiki organized by cohesive package components, with focused overviews, practical recipes, and source/test references.
tags: [documentation, repository, code-wiki]
---

# Repository wiki instructions

## 1. Documentation scope

Document only these Android Gradle modules:

- `:core:data` (`core/data/`)
- `:core:presentation` (`core/presentation/`)
- `:core:dependencies` (`core/dependencies/`)
- `:common:navigation` (`common/navigation/`)

Treat this list as a strict allowlist. Ignore `:app`, every other module, all existing or future `:<feature>` modules, and unrelated repository directories. Do not generate pages about excluded modules from references found in root files, tests, or allowed-module call sites. Do not create feature or application overviews. When an allowed module interacts with excluded code, document only the allowed module's own contract and describe the interaction briefly if needed.

## 2. Component folders and output files

Place generated wiki pages under `openwiki/`. Organize them by cohesive component package roots rather than creating a page or directory for every class or nested source package:

- Strip the leading `com` from the Kotlin or Java package and preserve the remaining component path and capitalization.
- Treat a component's package root as the documentation folder. Include related descendant packages (such as `di`, `manager`, `model`, and framework implementations) in that component's overview instead of mirroring each subpackage as a separate wiki directory.
- Create one `<Component>.md` overview in that folder. Name it for the cohesive component, not an individual implementation class.
- Create a companion lowercase `recipe.md` in the same folder when the component has a meaningful consumer workflow. If no valid usage recipe exists, omit it and explain why in the overview.
- Split a large package subtree only when it contains independently useful components; each split must still follow its own package root and overview-plus-recipe pattern.

For example, analyze the whole `core/data/src/main/java/com/core/data/analytics/` subtree, including its `di`, `manager`, `model`, and `frameworks` packages, and document it in:

- `openwiki/core/data/analytics/Analytics.md` — responsibilities, APIs, implementation relationships, and relevant tests.
- `openwiki/core/data/analytics/recipe.md` — practical, source-grounded ways to use analytics APIs.

Likewise, files under `com.core.data.activityResult.*` belong to a component overview at `openwiki/core/data/activityResult/ActivityResult.md`; do not create separate wiki directories for `di`, `manager`, or `utils` unless one becomes an independently useful component. For package-less module configuration, use the module-relative directory and document only that module configuration.

Do not manually create or edit `index.md` files; OpenWiki generates and synchronizes directory indexes.

## 3. Detailed component overviews, links, and front matter

Write all documentation in English. Aim for the maximum useful detail supported by the repository; do not stop at a brief summary. Inspect the component's relevant production files, descendant packages, tests, DI/configuration, and collaborators within the allowed modules. Each `<Component>.md` should explain, where applicable:

- the component's boundaries, responsibilities, and role in its module;
- its public APIs and contracts, plus how important implementation types work together;
- end-to-end data/control flow, state ownership, lifecycle, concurrency, and platform-specific behavior;
- DI bindings, configuration, defaults, and dependencies within the allowed modules;
- error handling, edge cases, invariants, and security-relevant behavior;
- extension points and integration points with other allowed components;
- representative test scenarios, what they verify, and important behavior that tests do not establish.

Cover all materially important behavior found in the relevant source; do not omit details merely to keep a page short. Use subheadings, tables, or ordered flows when they make dense information easier to navigate. Avoid padding, repeated explanations, and line-by-line paraphrases. Ground factual statements in current source and tests, link to the supporting files, and do not invent behavior or APIs. Clearly distinguish verified behavior from anything the repository does not establish.

Every generated page, including each `recipe.md`, must include valid YAML front matter with `type`, `title`, `description`, and `tags`. Keep each description brief and useful as a directory-index caption; use relevant module, component, and layer tags.

Use relative Markdown links for wiki-page links and for source/test references, calculated from the current page. For example, from `openwiki/core/data/analytics/Analytics.md`, link to `recipe.md` and to source/test files using relative paths such as `../../../../core/data/src/main/java/com/core/data/analytics/manager/AnalyticsManagerImpl.kt` and `../../../../core/data/src/test/java/com/core/data/analytics/AnalyticsManagerTest.kt`. Never use root-absolute links such as `/openwiki/...`.

## 4. Detailed companion recipes and usage examples

For each component with a meaningful consumer workflow, put practical examples in its `recipe.md` rather than scattering class-level snippets across many overview pages. Include all useful common workflows the actual API supports, organized into task-oriented sections such as setup/initialization, common operations, result handling, and cleanup/lifecycle where applicable. Explain prerequisites, required DI/configuration, inputs, outputs, failure cases, and important caveats. Link between the overview and recipe using a relative link (for example, `[Usage recipes](recipe.md)`).

Prefer complete or near-runnable Kotlin, Jetpack Compose, or DI-wiring snippets with enough context to apply them. Base every snippet on actual API signatures, allowed-module call sites, or relevant unit tests; do not invent parameters, methods, or callers in excluded application or feature modules. Omit a recipe only when no meaningful consumer workflow exists, and briefly state why in the overview.
