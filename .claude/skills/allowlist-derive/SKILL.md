---
name: allowlist-derive
description: Regenerate docs/orchestrator/config/allowlist.yaml from the current openwiki pages after the wiki changes. Use when eval-mechanical preflight reports PRE-AL (stale allowlist) or after core modules or the version catalog change.
---

# allowlist-derive

The allowlist encodes "only technology documented in the wiki" as checkable import prefixes, base types, annotations and forbidden symbols
(`docs/orchestrator/reference/proposal.md` §7.1). Regenerate it whenever `openwiki/.last-update.json` is newer than its `source_wiki_update` stamp.

## Method

1. Read `openwiki/core-dependencies/dependency-visibility.md` → *Compile-time visibility (main source set)*. For the **feature data** and **feature presentation** columns, collect
   every visible library. Map each library to its Kotlin package roots (for example Retrofit → `retrofit2.`, OkHttp → `okhttp3.`, Navigation3 → `androidx.navigation3.`).
2. Read `openwiki/core-dependencies/version-catalog.md` to confirm coordinates and catch new or removed libraries.
3. Read the *Package map* of `openwiki/core-data/overview.md` and `openwiki/core-presentation/overview.md` and the *Type reference* sections of each page. Collect public base
   types and annotations features are expected to use into `base_types` and `annotations`.
4. Collect forbidden items from every *Gotchas* section: legacy navigation, commented-out components, known-bug APIs. Add them to `forbidden_imports` or `forbidden_symbols` with the rubric rule ID.
5. Keep the file's existing structure and key names; `scripts/orchestrator/gates/eval-mechanical.py` parses this simple YAML subset (top-level section → key → list of strings, or `- pattern:` / `rule:` pairs).
6. Set `source_wiki_update` to the date in `openwiki/.last-update.json` (`updatedAt`, first 10 characters) and list the pages used under `sources`.
7. Show the human a diff of `docs/orchestrator/config/allowlist.yaml` and get approval before committing. Never widen the allowlist to make a failing feature pass: that's a scope change (proposal §3.6).
8. Keep the feature layering entries of the `presentation` section (`com.<feature>.data.manager.`/`.model.` allowed; `com.<feature>.data.api.`/`.model.dto.`/`.di.` forbidden, rule L-1). They come from `docs/orchestrator/reference/proposal.md` §4, not from the wiki, so they're never derived or widened. The same applies to the shared-destination entries from the presentation *Structure* in `recipes-presentation`: `com.common.navigation.destination.` in `presentation.imports_allowed` and the whole `common_navigation` section (rule CN-1). Keep them when regenerating.
9. Sanity-check it with a known valid feature change: `python3 -I scripts/orchestrator/gates/eval-mechanical.py --change <change-id> --feature <feature> --gate G2` must parse without errors. Findings are specific to that change and feature; they are not requirements for future features.
