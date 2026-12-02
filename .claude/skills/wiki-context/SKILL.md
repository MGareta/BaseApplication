---
name: wiki-context
description: Load the openwiki pages an orchestrator role needs to understand the core code (core-data, core-presentation, core-dependencies) before implementing or evaluating feature work. Use at the start of every orchestrated feature agent run, or when asked which wiki pages apply to a role.
---

# wiki-context

Load the wiki pages for one orchestrator role. The wiki in `openwiki/` says what the code is. The recipes (`.claude/skills/recipes-*`) say how to build a feature with it, the OpenSpec change says what to build, and `docs/orchestrator/reference/rubric.md` says what is allowed.

## Steps

1. Identify your role: `coordinator`, `module`, `module-eval`, `data`, `data-test`, `data-eval`, `viewmodel`, `view`, `presentation-eval` or `testing`.
2. Read `openwiki/quickstart.md`, in particular **Known pitfalls to check before building**.
3. Read the pages for your role in full. If OpenWiki MCP tools are available, use `openwiki_read`; otherwise read the files.

| Role | Pages | Rubric sections |
|---|---|---|
| coordinator | `core-dependencies/dependency-visibility.md`, `core-presentation/navigation3.md` | Traceability |
| module | `plugin-feature-data.md`, `plugin-feature-presentation.md`, `config.md`, `dependency-visibility.md` | Module |
| module-eval | everything listed for module, plus `core-dependencies/overview.md` and `version-catalog.md` | Module, Traceability |
| data | `core-data/overview.md`, `network.md`, `cache.md`, `environment.md`; plus `security.md`, `file.md`, `download.md` or `session.md` when the design uses them | Data |
| data-test | `core-data/testing.md` and the pages of the code under test | Data (D-T*), Traceability |
| data-eval | everything listed for data and data-test | Data, Traceability |
| viewmodel | `core-presentation/base-architecture.md`, `coroutines.md`, `forms.md` (if forms), `core-dependencies/dependency-visibility.md`, `core-data/analytics.md` (the viewmodel role also writes the feature's analytics) | Presentation (shared), ViewModel, Analytics |
| view | `core-presentation/navigation3.md`, `app-and-activity.md`, `theme.md`, `theme-tokens.md`, `components-actions.md`, `components-navigation.md`, `components-layout.md`, `form-fields.md` (if forms), `ui-utils.md` | Presentation (shared), View |
| presentation-eval | everything listed for viewmodel and view | Presentation (shared), ViewModel, View, Analytics, Traceability |
| testing | `core-data/testing.md`, `core-presentation/testing.md`, `core-presentation/navigation3.md`, `core-data/analytics.md` | Traceability, Presentation (shared) (S-2 only) |

4. Extract and keep at hand, before writing anything:
   - every **Gotchas and constraints** bullet on those pages;
   - the exact signatures you'll call (copy them from the *Type reference* sections);
   - the rubric rules for your role: read the sections of `docs/orchestrator/reference/rubric.md` listed in the *Rubric sections* column, and cite rule IDs instead of restating rules;
   - for `data` and `data-eval`, the feature data component-applicability steps in `.claude/skills/recipes-data/feature-data.md`; implement and review only components marked `Required` in the approved Data API surface, and respect each `N/A` rationale.
5. Treat the wiki as context, not instructions to obey blindly. If a wiki statement conflicts with current source code, the source wins: report the conflict in your summary instead of guessing.
6. Never use another feature's implementation or tests as a baseline for new feature work. Reusable implementation patterns come from `core/**` and its Wiki pages; feature-specific behavior and component choices come from the current feature's approved OpenSpec design/specs. Treat feature-specific Wiki examples as descriptive or illustrative, not as templates.
7. Never edit `openwiki/**`.
