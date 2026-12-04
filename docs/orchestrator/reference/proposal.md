# Proposal: OpenSpec-driven multi-agent feature orchestrator

| | |
|---|---|
| Repository | `BaseApplication` (`:app`, `:core:data`, `:core:presentation`, `core/dependencies`, and feature modules) |
| Status | Implemented orchestrator; this document is the design and operating reference |
| OpenSpec version pinned | **2.3.0**, installed CLI verified locally on 2026-12-04; the preflight gate requires this exact version |
| Wiki baseline | `openwiki/` as generated on 2026-10-26 (`quickstart.md`, `core-data/*`, `core-presentation/*`, `core-dependencies/*`) |

---

## 0. Implementation status (OpenSpec 2.3.0 integration, validated 2026-12-04)

This section supersedes conflicting details in the rest of the document and in the appendix drafts.

**Verified in this repository**
- OpenSpec **2.3.0** is installed. `openspec config list` reports profile `custom` with the `propose`, `explore`, `apply`, `update`, `sync` and `archive` workflows. OpenSpec skills live under `.agents/skills/`; `.claude/skills/` contains symlinks to them. The old `.claude/commands/opsx/` command files have been removed.
- The current project profile includes `openspec-propose`, `openspec-explore`, `openspec-apply-change`, `openspec-update-change`, `openspec-sync-specs` and `openspec-archive-change`, plus the `openspec` router skill. Optional workflows such as `openspec-verify-change`, `openspec-new-change`, `openspec-continue-change`, `openspec-ff-change`, `openspec-bulk-archive-change` and `openspec-onboard` are not installed. This orchestrator uses its mechanical gates and evaluator agents; it does not depend on an OpenSpec verify skill.
- `openspec update --dry-run --json` reports no pending generated-file changes. The installed CLI exposes the `new change`, `status`, `instructions`, `validate` and `show` commands used by the orchestrator. Archiving is delegated to the `openspec-archive-change` skill under the explicit-choice protocol in §3.2.

**Implemented files**

| File | Purpose |
|---|---|
| `openspec/config.yaml` | Project context, artifact rules, apply/archive guidance (§3.4) |
| `docs/orchestrator/config/allowlist.yaml` | Allowlist v1 (§7.1) |
| `.openwikiignore` | The wiki is scoped to the core (allow-list ignore file) and regenerated manually with the `openwiki` command |
| `docs/orchestrator/config/recipes-deps.yaml`, `scripts/orchestrator/maintenance/stamp-recipes.py` | The source files each hand-written recipe depends on, with their content hash at review time. The lint reports a recipe whose dependency changed (`STALE-REC`, shown by preflight as `PRE-RECIPE`), and the git hook prints a reminder when a commit touches one. After reviewing the recipe, `stamp-recipes.py` records the new hashes |
| `scripts/orchestrator/maintenance/lint-kit.py` | Kit consistency lint, run by `preflight` (finding `PRE-LINT`, CRITICAL on any ERROR). Checks that every rule ID cited resolves in `rubric.md`, `skills:` names and recipe links resolve, recipes have their five sections, core symbols named in recipes still exist, and warns on duplicated code blocks, long lines and restated rule text. `--strict` fails on warnings |
| `scripts/orchestrator/gates/eval-mechanical.py` | Mechanical gate checks `preflight`, `G0a`, `G0c`, `G1`, `G2`, `G3` (§7.3); standard-library Python; dry-run against a known module fixture reports exactly its known issues |
| `scripts/orchestrator/guard/guard-paths.sh` + `scripts/orchestrator/guard/guard.py` | PreToolUse guard (§10.4), active only while `.claude/orchestrator-active` exists. The shell wrapper fails closed; `guard.py` holds the read-only zones, the per-role ownership map and the Bash rules, and is the single source of the zones for RO-1. Tests: `python3 -I scripts/tests/test_guard.py` |
| `scripts/orchestrator/runner/run.py` | Unattended launcher: `claude -p` in `dontAsk` mode with a run-scoped permission profile (deny rules generated from the guard's zones, an allow list), `--max-budget-usd` (default 20) and the saved JSON result per stage (`.orchestrator/run-result-<stage>.json`: cost, tokens per model, turns, permission denials) that `scripts/benchmark/collect.py` aggregates |
| `.claude/agents/feature-*.md` (10) | Role definitions . Phase 0 is a module team: `feature-module` builds, `feature-module-eval` reviews |
| `.claude/skills/{wiki-context,eval-mechanical,allowlist-derive,recipes-presentation,recipes-data,recipes-module}/SKILL.md` | Shared routines and recipes (§10.3) |
| `.claude/workflows/openspec-feature.js` | Orchestration . Stages `plan` → human creates `.orchestrator/plan-approved` → `implement` → human creates `.orchestrator/archive-approved` → `archive` |

**Design adjustments made while implementing**
- **Role leases:** hook input carries `agent_type` inside a subagent (verified), so `guard.py` enforces per-role ownership at write time (§6.1): each builder edits only its own paths plus `tasks.md` and requests, each evaluator writes only its verdict files and gets a read-only Bash allowlist. The eval agents still check ownership after the fact (TR-3). Besides the ownership map the hook enforces the global read-only zones, the archive approval and destructive git, and it parses Bash for the obvious writes (path tricks, symlinks and `cd` targets are resolved). The read-only zones are therefore also verified by a deterministic gate: the start of a run records a content hash of every file in them (`eval-mechanical --gate snapshot`) and every gate re-checks it (RO-1), so a `cp`, `rm` or script that bypasses the hook still fails the run.
- **Phase 0 is a team** (module agent + module eval), like the data team. The module agent builds and wires the modules; the read-only module eval runs the
  mechanical G0c checks (M-1…M-5) and then the judged rules M-6…M-10 against `openwiki/core-dependencies`. Its findings go back to the module agent for up to 3 rounds;
  a finding owned by `coordinator` (the spec asks for something the wiki forbids) stops the run.
- **Approvals** are marker files: `openspec/changes/<id>/.orchestrator/plan-approved` and `.orchestrator/archive-approved`.
- **Prerequisites P1 to P3 are satisfied** in the current core (`preflight` reports no `PRE-P1` or `PRE-P2`). `preflight` still checks them, and `allowMissingPrerequisites` must stay `false` (its default), so that a regression of any of them stops the run instead of being waved through. P4 to P6 are still open.
  If one of them ever regressed and the flag were set, the agents fall back to the patterns in the recipes: the data and testing agents construct the implementation directly (MockK and `runTest`, no Hilt or Robolectric), ViewModels stay `@HiltViewModel` but fail at runtime when opened through Navigation3 until P1 is restored, and the Hilt registration test is skipped and reported.

**How to run**
```text
Workflow openspec-feature  args: {"feature": "<feature>", "stage": "plan", "request": "<feature request>"}
# review: openspec show add-<feature>-feature ; then: touch openspec/changes/add-<feature>-feature/.orchestrator/plan-approved
Workflow openspec-feature  args: {"feature": "<feature>", "stage": "implement", "baseRef": "<git sha before implement>"}
# review the feature; then: touch openspec/changes/add-<feature>-feature/.orchestrator/archive-approved
Workflow openspec-feature  args: {"feature": "<feature>", "stage": "archive"}
# if paused, rerun with the requested archiveChoices; for specs="sync", write exactly "sync" to .orchestrator/archive-sync-approved first
```

---

## 1. Executive summary

A developer describes a feature (for example, a list and detail flow backed by the feature's API). A **coordinator** turns that request into an
**OpenSpec change** (`openspec/changes/add-<feature>-feature/`) containing a proposal, capability spec deltas (requirements and WHEN/THEN scenarios), a design
with the inter-team contracts, and a `tasks.md` partitioned per agent. After `openspec validate --strict` and **human approval of the plan**, the coordinator
drives four phases of specialized agents. Each agent implements only its own tagged tasks, guided by `openspec instructions apply --change <id> --json`,
and every file, test and finding is traceable to a requirement/scenario and a wiki section:

| Phase | Team | Output |
|---|---|---|
| 0 | Module team (module agent → module eval) | `:<feature>:data` + `:<feature>:presentation` Gradle modules, wired into `settings.gradle.kts` and `:app`, reviewed against `openwiki/core-dependencies` |
| 1 | Data team (data → data test → data eval) | Retrofit API, DTOs/models, `I<Feature>Manager`/`<Feature>ManagerImpl`, Hilt modules, scenario-mapped unit tests |
| 2 | Presentation team (ViewModel + analytics ∥ view → presentation eval) | Contract, ViewModel, UI models, screens, Navigation3 destinations/entries/graph, Hilt navigation module, analytics views/events and tracking |
| 3 | Testing team | Feature-level integration ("end-to-end") tests on the JVM, then human-approved `openspec-archive-change` |

Two rules make "build as the recipes prescribe, on the core as the wiki describes it" enforceable rather than aspirational: (1) **read-only zones** (`core/**`, `core/dependencies/**`, `openwiki/**`,
`openspec/specs/**`) guarded by Claude Code hooks and verified by a content-hash gate (RO-1); the sole exception is the archive skill's human-authorized sync to paths represented by the active change's delta specs. (2) **eval agents** combine mechanical checks (build, `openspec validate --strict`, an import/dependency
**allowlist** derived from the wiki, Detekt) with an LLM-judged rubric in which every rule cites a recipe step or a wiki page.

**Before the first run**, three human-approved prerequisites are required (§2). The most important is a small core fix so Navigation3 can create Hilt ViewModels.
Without it, no feature ViewModel can receive its manager or `IAnalyticsManager`.

**Recommended implementation:** a Claude Code **Workflow script** for the deterministic phase/gate orchestration, project **subagent definitions** for each role, a
handful of **skills** (wiki loading, eval checks), and **PreToolUse hooks** for the guardrails (§10).

---

## 2. Prerequisites

### 2.1 OpenSpec installation (requires human approval)

| Step | Command / result |
|---|---|
| Install CLI | Install the team's approved OpenSpec distribution at **2.3.0**. Preflight requires the exact `openspec --version` output `2.3.0`; run a pilot before changing this pin. |
| Initialize/update | `openspec init --tools claude --profile custom --scope project`, then `openspec update`. The current profile is `custom`; do not enable optional workflows unless the project adopts them. |
| Generated files (verified in this repository) | `openspec/specs/`, `openspec/changes/`, `openspec/config.yaml` (including `skillsScope: project`); OpenSpec skills under `.agents/skills/`; `.claude/skills/` symlinks for Claude Code discovery. This update no longer provides the old `.claude/commands/opsx/<id>.md` slash-command layout. |
| Telemetry | Optional opt-out: `openspec config set telemetry.enabled false` or `OPENSPEC_TELEMETRY=0`. |
| `AGENTS.md` | Keep this repository-owned file and its OpenWiki retrieval guidance intact. The OpenSpec 2.3.0 update in this working tree did not modify it. |
| Verify after update | Confirm `openspec --version` is exactly `2.3.0`, inspect `openspec config list`, and confirm `.agents/skills/` plus `.claude/skills/` symlinks. The current profile installs the six project workflows listed in §0; it does not install optional `verify`, `new-change`, `continue-change`, `ff-change`, `bulk-archive-change` or `onboard` skills. |

### 2.2 Build and core prerequisites (ranked; each requires human approval)

**Status:** P1, P2 and P3 are done (verified by `preflight`). P4, P5 and P6 are open.

These are the only changes this design asks for outside a feature module. Agents never make them on their own (§4, read-only zones).

| # | Change | Why | Where | Blocking? |
|---|---|---|---|---|
| **P1** | Make Navigation3 entries create ViewModels with a Hilt factory: have `NavigationGraphViewModelStoreOwner` also implement `HasDefaultViewModelProviderFactory`, returning `HiltViewModelFactory(activity, activity.defaultViewModelProviderFactory)` (or use `hiltViewModel(viewModelStoreOwner = …)` in `NavigationGraphFactoryImpl.register`). | Today `register()` calls `viewModel(modelClass)` under an owner with no factory, so `@HiltViewModel` classes with constructor parameters can't be created (`openwiki/core-presentation/navigation3.md` → *Gotchas*; `base-architecture.md` → *Gotchas*). Every feature ViewModel needs its manager and `IAnalyticsManager`. | `core/presentation/.../navigation3/model/entry/decorators/viewModel/*`, `factory/NavigationGraphFactoryImpl.kt` | **Yes** (Phase 2 can't pass without it) |
| **P2** | In `FeatureDataPlugin` and `FeaturePresentationPlugin`: call `configureTests()` and add `kspTest(hilt-compiler)`. | Feature unit tests need Robolectric resources/`--add-opens` and Hilt test codegen (`openwiki/core-dependencies/dependency-visibility.md` → *Unit-test visibility*, *Gaps and fixes* 4–5). | `core/dependencies/.../plugins/Feature*Plugin.kt` | **Yes** (Phases 1 and 3) |
| **P3** | Share `BaseTest`: move `core/data/src/test/.../BaseTest.kt` to `core/data/src/testFixtures/...` (Kotlin test fixtures are already enabled via `android.experimental.enableTestFixturesKotlinSupport`). | Feature modules receive `testFixtures(project(":core:data"))` but get no shared base class (`core-dependencies/plugin-feature-data.md` → *Gotchas*). | `core/data` | No. Without it, test agents copy the documented `BaseTest` pattern into each module (allowed, see rubric D-T3). |
| P4 | Add Compose UI test artifacts (`ui-test-junit4`, `ui-test-manifest`) to the catalog and `FeaturePresentationPlugin`. | Enables tier-2 screen tests (`core-presentation/testing.md`, `core-dependencies/extensions.md`). | `core/dependencies` | No (tier 2 is optional) |
| P5 | Fix core bugs that features may hit: Checkbox/Toggle default `onValueChange`, date-field error display, `CurrencyType.Symbol` in `AmountFieldComponent`. | Removes the need for view-agent workarounds (`core-presentation/form-fields.md`). | `core/presentation` | No (workaround rules V-K1…K5 exist) |
| P6 | Wire bottom-nav `onTabSelected` and implement `MainActivity` session hooks. | App-level gaps (`core-presentation/app-and-activity.md`). | `core/presentation`, `app` | No (features that need them are blocked at planning, §3.5) |

After approving P1–P3, regenerate the wiki (the OpenWiki workflow) so agents read the updated facts, and re-derive the allowlist (§7.1).

---

## 3. Architecture

### 3.1 Roles

- **Coordinator** (one per run): owns the OpenSpec change. It authors planning artifacts, runs every gate, hands out task "leases", routes failures, asks the human for approvals,
  and archives. It writes **no** Kotlin.
- **Team agents**: implement only tasks tagged with their role in `tasks.md` and check them off.
- **Eval agents**: read-only reviewers. They write verdict files, never code.
- **Human**: approves the plan (G0), any spec scope change, prerequisites, and the archive (G4).

### 3.2 OpenSpec lifecycle mapping

**Change granularity: one OpenSpec change per feature** (`add-<feature>-feature`, kebab-case as required by `openspec new change`), with **four capabilities**:
`<feature>-module`, `<feature>-data`, `<feature>-presentation`, `<feature>-analytics`.
Justification: one proposal/approval per feature; cross-team contracts live in a single `design.md`; `tasks.md` gives one progress view; the `openspec-archive-change` skill assesses and syncs all capability deltas in one archive flow. One-change-per-team was rejected because it splits the contract, needs four approvals and four archives, and OpenSpec has no
cross-change dependency mechanism. Team scoping is achieved with **task sections + role tags** instead.

```
openspec/
├── config.yaml                                  # project context + rules (§3.4)
├── specs/                                       # truth after archive: <feature>-module/, <feature>-data/, ...
└── changes/
    └── add-<feature>-feature/
        ├── .openspec.yaml                       # schema: spec-driven, x-feature: <feature>, x-run-id: ...
        ├── proposal.md
        ├── design.md                            # includes the handoff contracts (§6)
        ├── tasks.md                             # sections 0–4, role tags (§3.3)
        ├── specs/
        │   ├── <feature>-module/spec.md
        │   ├── <feature>-data/spec.md
        │   ├── <feature>-presentation/spec.md
        │   └── <feature>-analytics/spec.md
        └── .orchestrator/                       # run state (not an OpenSpec artifact)
            ├── leases.json
            ├── verdicts/{module-eval,data-eval,presentation-eval,testing}-<n>.json
            └── handoff/data-api-surface.json
```
`x-` keys in `.openspec.yaml` are explicitly ignored by OpenSpec and keep `validate --strict` green (`docs/cli.md` → *Keep your own metadata*).
The `.orchestrator/` folder sits inside the change folder so it's archived with it. If the installed version rejects unknown folders under a change, move it
to `docs/orchestrator/runs/<change-id>/` (to be verified in the pilot).

**Stage mapping:**

| Stage | Trigger | Who | Gate |
|---|---|---|---|
| Explore (optional) | Invoke the `openspec-explore` skill | Human + coordinator | none |
| Scaffold | `openspec new change add-<feature>-feature --description "<one line>" --json` | Coordinator | none |
| Plan artifacts | `openspec status --change <id> --json` → for each `ready` artifact: `openspec instructions <artifact> --change <id> --json`, then write it. The current workflow delegates planning to `feature-coordinator`. | Coordinator | — |
| Validate plan | `openspec validate <id> --strict --json` (exit 0 required) | Coordinator | **G0a** |
| Approve plan | Human reviews `openspec show <id>` / `openspec view` | Human | **G0b** (no code before this) |
| Implement | Per agent: `openspec instructions apply --change <id> --json`, then implement its own tagged tasks and check them off in `tasks.md` | Phase agents | G1…G3 per phase |
| Revise plan | Invoke the `openspec-update-change` skill or edit artifacts, then re-validate | Coordinator only | Human approval if scope changes (§3.6) |
| Verify | Project mechanical gates plus role-evaluator reviews; this profile has no OpenSpec verify skill | Eval agents / testing team | G1, G2, G3 |
| Archive | Invoke `openspec-archive-change` through `openspec-feature` only after `.orchestrator/archive-approved`; pause for its explicit warning and sync choices | Coordinator, after human OK | **G4** |
| Lint archives (CI, optional) | `openspec validate --archived` (fails if an archived change has unchecked tasks) | CI | — |

**Archive integration (selected: migrate to the OpenSpec skill).** The `openspec-feature` workflow invokes `openspec-archive-change` only after `.orchestrator/archive-approved` exists. That marker authorizes entering the archive workflow; it does not answer the skill's separate questions about incomplete artifacts/tasks or whether to sync delta specs. The workflow pauses and returns those choices to the human, then resumes only with explicit `archiveChoices` (`confirm`/`cancel` for warnings; `sync`/`archive-without-sync`/`cancel` when delta specs need a decision). A `specs: "sync"` response additionally requires a human-created `.orchestrator/archive-sync-approved` file containing exactly `sync`; if changing the choice to `archive-without-sync`, the human must remove that file. The coordinator cannot create or change either marker. The skill performs its own sync assessment, post-sync verification and archive move. The guard allows only the coordinator's matching delta-spec targets and canonical archive move after the relevant human approvals, while blocking unrelated writes.

### 3.3 Phases, sequencing and gates

```mermaid
flowchart TD
    REQ[Feature request] --> C0[Coordinator: openspec new change + planning artifacts]
    C0 --> G0a{G0a validate --strict}
    G0a -->|fail| C0
    G0a -->|ok| G0b{G0b human approves plan}
    G0b -->|changes| C0
    G0b -->|approved| M[Phase 0: module agent]
    M --> ME[module eval agent]
    ME -->|findings| M
    ME --> G0c{G0c module gate}
    G0c --> D1[Phase 1: data agent]
    D1 --> D2[data test agent]
    D2 -->|failing test| D1
    D2 --> DE[data eval agent]
    DE -->|findings| D1
    DE --> G1{G1 data gate}
    G1 --> P1[ViewModel + analytics agent]
    G1 --> P2[view agent]
    P1 --> PE[presentation eval agent]
    P2 --> PE
    PE -->|findings| P1
    PE -->|findings| P2
    PE --> G2{G2 presentation gate}
    G2 --> T[Phase 3: testing team]
    T -->|defect| D1
    T -->|defect| P1
    T --> G3{G3 all tests + mechanical/evaluator gates}
    G3 --> G4{G4 human approves archive}
    G4 --> ARC[openspec-archive-change skill]
```

| Gate | Entry | Exit (all required) |
|---|---|---|
| G0a | Planning artifacts written | `openspec validate <id> --strict` exit 0; `openspec status --change <id> --json` → `isPlanningComplete: true`; every task has a role tag and a `Req:` reference (§3.5) |
| G0b | G0a | Human approval recorded in `.orchestrator/leases.json` (`"planApprovedBy"`) |
| G0c | Section 0 tasks checked | `./gradlew :<feature>:data:assembleDebug :<feature>:presentation:assembleDebug :app:assembleDebug` succeeds; mechanical M-1…M-5 pass; module-eval verdict `PASS` (judged M-6…M-10 against `openwiki/core-dependencies`) |
| G1 | Section 1 tasks checked | `:<feature>:data:testDebugUnitTest` green; every `<feature>-data` scenario has ≥1 test; data-eval verdict `PASS` |
| G2 | Section 2 tasks checked | `:<feature>:presentation:compileDebugKotlin` + `:app:assembleDebug` green; mechanical S-1/VIS-1/CN-1 pass; presentation-eval verdict `PASS` |
| G3 | Section 3 tasks checked | all feature unit/integration tests green; mechanical G3 checks and evaluator verdicts pass; `openspec validate <id> --strict` still green |
| G4 | G3 | Human creates `archive-approved`; the archive skill collects any additional warning/sync choices and performs the sync/move |

**Parallelism:** Phases are sequential. Inside Phase 2, the ViewModel agent and the view agent run **in parallel** because the contract (state/event/effect types and
UI models) is fixed in `design.md` §"Presentation contract" during planning and they own disjoint files (§5). Analytics belongs to the ViewModel agent, which writes the analytics scaffold and the tracking calls in the ViewModel it owns, so no
edit lease is needed. The data test agent starts after the data agent's first pass (it needs the real interfaces), then the two loop.

### 3.4 Project context (`openspec/config.yaml`)

`context` is injected into every artifact and every apply/archive instruction; `rules` apply per artifact; `operations.apply.guidance` is advisory
(`docs/customization.md`). Draft:

```yaml
schema: spec-driven
context: |
  Android app, Kotlin 2.4, Jetpack Compose, Hilt, Navigation3, single-activity (BaseActivity).
  What the core code is: openwiki/ (read openwiki/quickstart.md first, then the pages listed in tasks). How to build a feature with it: the recipes in .claude/skills/recipes-*.
  Data layer: openwiki/core-data/*.md. Presentation: openwiki/core-presentation/*.md. Build: openwiki/core-dependencies/*.md.
  Feature layout: :<feature>:data (plugin feature.data, namespace com.<feature>.data) and
  :<feature>:presentation (plugin feature.presentation, namespace com.<feature>.presentation).
  Only technology documented in the wiki and already exposed by the convention plugins may be used. No new Gradle dependencies.
  Read-only: core/**, core/dependencies/**, openwiki/**, openspec/specs/**.
  Results: ApiResult (data) and UiResult (presentation). Navigation: com.core.presentation.navigation3 only (never ...navigation legacy).
  Known core limitations and mandatory workarounds: docs/orchestrator/reference/proposal.md §4 constraint table.
rules:
  proposal:
    - Include a "Platform dependencies" section (permissions, activity results, session, bottom-nav tab, forms, paging) and mark each as supported or blocked.
    - Include "Out of scope" and the analytics views/events list.
  specs:
    - One observable behavior per requirement with SHALL/MUST; WHEN/THEN scenarios that a JVM test can assert.
    - Capabilities are exactly <feature>-module, <feature>-data, <feature>-presentation, <feature>-analytics.
  design:
    - Contain the sections "Data API surface", "Presentation contract", "Navigation", "Analytics map", "Cache policy", "Test plan", each in the template format.
  tasks:
    - Every task starts with a role tag [module|data|data-test|viewmodel|view|analytics|testing] and ends with "Req':' <capability>/<requirement>" (and "Scn':' <scenario>" for tests).
    - Sections: 0 Module, 1 Data, 2 Presentation, 3 Testing. Never mix roles in one task.
operations:
  apply:
    guidance:
      - Implement only tasks carrying your role tag; leave other tasks unchecked.
      - Before writing code, read the wiki pages referenced by the task; cite them in your summary.
      - If a task is impossible without leaving your owned paths or adding a dependency, stop and report a SPEC-CHANGE request.
  archive:
    guidance:
      - Use openspec-archive-change only after the human-created archive-approved marker exists.
      - Do not infer warning confirmations or spec-sync choices from that marker; pause for explicit archiveChoices.
      - If archiveChoices.specs is sync, require the human-created archive-sync-approved marker containing exactly sync before syncing.
```

**Keeping it in sync:** the context points to wiki **paths**, not copied facts, so a regenerated wiki is picked up automatically. The allowlist (§7.1) is the only
derived artifact. Regenerate it whenever `openwiki/.last-update.json` changes (a pre-run check in the Workflow compares its timestamp with `allowlist.yaml`'s
`source_wiki_update`).

### 3.5 Traceability

- **Task → requirement:** each task line ends with `Req: <capability>/<Requirement title>` (titles are unique within a capability). Test tasks also carry
  `Scn: <Scenario title>`.
- **Code → task:** each new file's KDoc header contains `@see openspec add-<feature>-feature task <n.m>`. KDoc on public classes is already required by Detekt
  (`core-dependencies/code-quality.md`, `UndocumentedPublicClass`), so this costs nothing extra.
- **Test → scenario:** test function names follow the scenario (`` `WHEN filter applied THEN list shows only matching items` ``), plus a KDoc line `Scn: <capability>/<scenario>`.
- **Mechanical check (TR-1):** a script lists every scenario (`openspec show <id> --json --deltas-only`) and fails the gate if a scenario of the phase's capability has no
  test referencing it, or if any new `.kt` file lacks a task reference.
- **Platform dependencies:** if the request needs permissions, activity results, session UI or a working bottom-nav tab, the coordinator marks the requirement
  `BLOCKED by P6/core` in `proposal.md` and the human decides at G0b (descope, or approve a core prerequisite first).

### 3.6 Spec changes during implementation

1. Any agent that finds the spec wrong, ambiguous or unimplementable within its constraints **stops** and writes `.orchestrator/requests/spec-change-<n>.md` (or `core-change-<n>.md` for a core change). Nothing in the workflow reads that folder, so every gate checks it deterministically (REQ-1): an unresolved request stops the run and returns it to a human, who renames it to `resolved-<name>.md` once handled
   (task id, requirement, problem, evidence, proposed delta).
2. The coordinator evaluates it. For a **clarification without scope change** (for example a field name), it updates `design.md`/spec delta via the `openspec-update-change` skill or a direct edit,
   runs `openspec validate <id> --strict`, and notes it in the run log. For a **scope change** (new/removed requirement or behavior), it does not decide: a subagent cannot ask the user, so it records its recommendation in `.orchestrator/decisions.md` and stops, and the human decides (re-approval of G0b).
3. Affected unchecked tasks are rewritten. Already-checked tasks that are invalidated are **unchecked** with a note, and their owner re-runs.
4. No agent may "fix" a spec by implementing something different and noting it afterwards. The eval rubric treats untraceable behavior as a FAIL (rule TR-2).

---

## 4. Constraints and how they are handled

| # | Constraint (wiki source) | Owner | Handling |
|---|---|---|---|
| 1 | Feature presentation can't see core/data types (`core-dependencies/dependency-visibility.md`) | Module agent | `:<feature>:presentation` gets `implementation(project(":<feature>:data"))`. Rubric M-3. |
| 2 | Default namespace `com.base.application` (`core-dependencies/config.md`) | Module agent | `android { namespace = "com.<feature>.data" }` / `"com.<feature>.presentation"`. Rubric M-2. |
| 3 | Hilt/Navigation3 reachability (`core-dependencies/plugin-app.md`) | Module agent | `app/build.gradle.kts`: `implementation(project(":<feature>:presentation"))` (data comes transitively at runtime). Rubric M-4. |
| 4 | Analytics lives in `:core:data` (`core-data/analytics.md`) | ViewModel agent (`[analytics]` tasks); checked by **presentation eval** | Scaffold in `com.<feature>.presentation.analytics`: `<Feature>Analytics` (injectable class wrapping `IAnalyticsManager`, one `track<Name>` method per map entry), `events/<Name>Event` (extends `BaseFirebaseTrackEvent`) and `views/<Name>View` (extends `BaseFirebaseTrackView`); visible through the data dependency. The ViewModel injects only `<Feature>Analytics` and calls its `track*` methods; only `<Feature>Analytics` calls `analyticsManager.trackView/trackEvent(AnalyticsFramework.FIREBASE, …)`. Governed by `core-data/analytics.md` (types, FIREBASE pairing rule) + `core-presentation/base-architecture.md` (where calls go). `initialize()` isn't the feature's job (app-level, flagged). |
| 4b | Layering presentation → data | Everyone; checked by **presentation eval** | The ViewModel is the only presentation type that calls the data layer, and only through `I<Feature>Manager`; the API service, DTOs and `ManagerImpl` stay behind it. The one exception is `<Feature>Analytics` → `IAnalyticsManager`. Rubric L-1 (allowlist `presentation`). |
| 5 | Navigation3 ViewModel factory; `loadInitData()` not called (`core-presentation/navigation3.md`) | Human (P1); ViewModel and view agents | P1 is **blocking**. After P1: ViewModels are `@HiltViewModel` with `@Inject constructor(...)`. The **view agent** calls `LaunchedEffect(Unit) { viewModel.loadInitData() }` in every `Render`. Rubric V-N3. ViewModels must not read subclass properties in `setInitialState()` (rubric VM-4). |
| 6 | Known component bugs (`core-presentation/form-fields.md`, `components-layout.md`, `forms.md`) | View agent; checked by presentation eval | Rules V-K1…K5 ([`rubric.md`](rubric.md)): explicit `onValueChange` for Checkbox/Toggle; date fields need a separate error text from state; no `CurrencyType.Symbol` in `AmountFieldComponent`; no `PagingComponent`/`ContainerComponent` (commented out); `Validators.Required` first. |
| 7 | Test infrastructure gaps (`core-dependencies/dependency-visibility.md`, `core-presentation/testing.md`) | Human (P2–P4); testing team | "End-to-end" is defined as **JVM feature-integration tests** (§4.1). Device/UI E2E is out of scope until P4 plus an instrumented setup exist. |
| 8 | App-level limitations: session hooks `TODO()`, `BaseActivity` not a `FragmentActivity` (no permissions or activity results), bottom-nav tabs not wired (`core-presentation/app-and-activity.md`, `core-data/permission.md`) | Coordinator at planning | Flagged in `proposal.md` → *Platform dependencies*. Requirements that depend on them are `BLOCKED` (human decides at G0b). A feature graph may implement `INavigationGraphBottomNavBar` only with a note that tab taps are inert until P6. |
| 9 | Read-only zones | All; enforced by hooks | `core/**`, `core/dependencies/**`, `openwiki/**`, `openspec/specs/**` blocked for Edit/Write. The module agent may additionally touch `settings.gradle.kts` and `app/build.gradle.kts`. Escalation: write `.orchestrator/requests/core-change-<n>.md`; the coordinator pauses and asks the human. |

### 4.1 What "end-to-end" means in this repo

There's no instrumented-test infrastructure and no Compose UI test artifacts. A true on-device E2E isn't possible without new dependencies. The testing team delivers:

- **Tier 1 (mandatory): feature-integration tests** in `:<feature>:presentation/src/test`, `@HiltAndroidTest` + Robolectric (requires P2), wiring the **real** ViewModel → a **mocked `I<Feature>Manager`** provided by a `@TestInstallIn` module replacing the feature's manager Hilt module (`<Feature>Module`) in `src/test/.../presentation/di/` (pattern of `DownloadNetworkModuleTest`, `core-data/testing.md`). Presentation tests depend only on the manager surface of `data-api-surface.json`; the API service, DTOs, `<Feature>ManagerImpl` and cache are covered by the data tests. The tests assert
  `viewState` transitions, effects, `INavigationGraphManager.backStack` changes, and `IAnalyticsManager` calls (a `mockk(relaxed = true)` provided by a `@TestInstallIn` module replacing `AnalyticsModule`; presentation tests never use `@UninstallModules`/`@BindValue`). They also include a **registration test**: the
  feature graph and its entries are present in `INavigationGraphFactory.navigationGraphsWithDestinations`.
- **Tier 2 (only if P4 is approved):** Robolectric Compose UI tests of the screens inside `Theme { }`, driving them through the entry `Render`.
- **Out of scope:** network against a real backend, device tests, screenshot tests. `MockWebServer` isn't in the catalog, so it isn't allowed.

---

## 5. Agent roster

Common to all implementation agents: they load `openwiki/quickstart.md` plus the pages listed for their role in the `wiki-context` skill (§10.3), run
`openspec instructions apply --change <id> --json` to get the context/guidance and their tasks, implement only tasks with their tag, check them off, and finish with
a summary listing tasks done, files, recipe and wiki citations and open issues. Forbidden for all: edits outside owned paths, new Gradle dependencies, editing `openspec/specs/**`,
deleting or skipping tests, checking tasks they don't own, and touching other features.

| Agent | Purpose | OpenSpec interaction | Done when |
| --- | --- | --- | --- |
| **Coordinator** | Plan, gate, route, archive | `new change`, `status`, `instructions <artifact>`, `validate --strict`, `openspec-update-change` skill when needed, `openspec-archive-change` with explicit user-choice pauses | G4 archived, or run escalated |
| **Module (0.1)** | Create and wire modules | `instructions apply`; checks off `[module]` tasks; owns fixes for module-eval findings | G0c |
| **Module eval (0.2)** | Strict `core-dependencies` wiki compliance of Phase 0 | `show --json --deltas-only`; mechanical G0c + judged review | verdict written |
| **Data (1.1)** | API, DTOs, models, manager, repository, DI | `[data]` tasks; owns fixes for failing tests and data-eval findings | its tasks checked; data module compiles; zero open findings assigned to it |
| **Data test (1.2)** | Scenario-mapped unit tests | `[data-test]` tasks | every `<feature>-data` scenario covered; failures reported with attribution |
| **Data eval (1.3)** | Strict wiki compliance of Phase 1 | mechanical G1 checks plus rubric review of owned changes | verdict written |
| **ViewModel (2.1)** | Contract, ViewModel, UI models/mappers, analytics views/events and tracking calls | `[viewmodel]` and `[analytics]` tasks | compiles against the data API surface; contract matches `design.md`; every *Analytics map* entry exists and is called once |
| **View (2.2)** | Screens, destinations, entries, graph, Hilt navigation module | `[view]` tasks | compiles; registration matches `design.md` → *Navigation* |
| **Presentation eval (2.4)** | Strict wiki compliance of Phase 2 (incl. analytics) | mechanical G2 checks plus rubric review of owned changes | verdict written |
| **Testing team (3)** | Feature-integration tests + final verify | `[testing]` tasks; runs feature tests and the G3 mechanical gate | G3 |

Not repeated here, because each has one home: **wiki pages** per role in the `wiki-context` skill, **owned paths and outputs** in §6.1 and §6.2, **rules** in [`rubric.md`](rubric.md), **tools and model** in each agent's frontmatter.

The testing team is **one agent** in v1. Splitting it (integration vs. UI) only pays off once P4 enables tier 2.

---

## 6. File ownership map and handoff artifacts

### 6.1 Ownership (`<f>` = feature, base = `<f>/<module>/src/main/java/com/<f>/<module>/`)

| Path | Owner | Others |
|---|---|---|
| `settings.gradle.kts`, `app/build.gradle.kts` | module | append-only, Phase 0 only |
| `<f>/data/build.gradle.kts`, `<f>/presentation/build.gradle.kts`, manifests, `.pro`, `.gitignore` | module | module eval reads only |
| `data/api/**`, `data/model/**`, `data/manager/**`, `data/repository/**`, `data/di/**` | data | — |
| `<f>/data/src/test/**` | data-test | testing may add `fake/**` |
| `presentation/viewModel/**`, `presentation/model/ui/**`, `presentation/analytics/**` | viewmodel (also owns the `[analytics]` tasks) | none |
| `presentation/view/**`, `presentation/navigation/**`, `presentation/di/**` | view | — |
| `common/navigation/src/main/java/com/common/navigation/destination/<f>/**` (the feature's `<Screen>ScreenNavDestination.kt` files, see the presentation *Structure*) | view | no other agent edits this folder; the `:common:navigation` build files are base infrastructure, read-only for feature runs |
| `presentation/analytics/**` (`<Feature>Analytics.kt`, `events/`, `views/`) | analytics | — |
| `<f>/presentation/src/test/**` | testing | — |
| `openspec/changes/<id>/**` (except `tasks.md` checkboxes) | coordinator | agents tick only their own checkboxes |
| `.orchestrator/verdicts/**` | eval agents | — |

### 6.1.1 Canonical structure (rubrics S-1, S-2, D-10)

The canonical trees, the naming rules and the test layout live in one place each, in the index of the recipe skill the agents preload: `.claude/skills/recipes-presentation/SKILL.md` → *Structure* (fixed presentation layout, enforced by `eval-mechanical` as S-1 and S-2) and `.claude/skills/recipes-data/SKILL.md` → *Structure* (data layout, where every component is optional and `design.md` → *Data API surface* decides which exist). They are not repeated here, so there is nothing to keep in sync. `eval-mechanical` and the `lint-kit` check STRUCT-1 keep the presentation tree and the enforced directories consistent.

- **Design decision: why destinations are centralised.** Features stay decoupled (feature A reaches feature B by a destination, never by depending on B's presentation module) and `core` stays generic (it holds the `INavigationDestination` base, not any feature's screens). Trade-offs: every screen is reachable by every feature; each new screen edits two modules (the feature and `:common:navigation`, the latter only in its `destination/<f>/` folder); and `:common:navigation` must stay pure (destinations only, no feature dependency, no logic), enforced by CN-1.

Reusable structure follows the relevant `core/**` contracts and the recipes. A feature's data layout is never copied from another feature.
`.orchestrator/leases.json` records which role currently holds which path globs. The PreToolUse hook (§10.4) enforces it.

### 6.2 Handoff artifacts

All handoffs live in `design.md` (an OpenSpec artifact, versioned with the change) except the generated API surface:

| From → To | Artifact | Content |
|---|---|---|
| Coordinator → all | `design.md` → *Data API surface* (planned) | A component-applicability table: each API service, network module, request/response DTO, app-facing model, manager pair, manager module, and repository/cache is `Required` with planned paths/types/signatures or `N/A` with a reason; also record the exact interface methods, model fields and Hilt bindings presentation may inject. |
| Data → Presentation | `.orchestrator/handoff/data-api-surface.json` (generated after G1 from the real code by the data eval agent) | actual public types; the presentation eval diffs it against the planned surface |
| Coordinator → ViewModel ∥ View | `design.md` → *Presentation contract* | `UiState` (including form field states)/`Event`/`Effect` types, UI model fields, which events each screen emits |
| Coordinator → View | `design.md` → *Navigation* | destinations (object/data class + args), entry type (screen/dialog/bottom sheet), graph (launcher? bottom-nav?), effect → navigation mapping |
| Coordinator → Analytics | `design.md` → *Analytics map* | view/event class names, Firebase keys/params, the ViewModel hook (which event/state transition triggers it) |
| Coordinator → Testing | `design.md` → *Test plan* | scenario → test class mapping, fakes, Hilt replacements |
| Eval → owners | `verdicts/*.json` | §7.4 |

`data-api-surface.json` schema:
```json
{
  "feature": "<feature>",
  "managers": [{"interface": "com.<feature>.data.manager.I<Feature>Manager",
                "methods": [{"name": "<operation>", "suspend": true, "params": [{"name": "<parameter>", "type": "<Type>"}],
                             "returns": "ApiResult<<Model>>"}]}],
  "models": [{"type": "com.<feature>.data.model.<Model>", "fields": [{"name": "<field>", "type": "<Type>"}]}],
  "hiltBindings": [{"type": "I<Feature>Manager", "component": "SingletonComponent", "scope": "Singleton", "module": "com.<feature>.data.di.<Feature>Module"}]
}
```

---

## 7. Eval design

### 7.1 Allowlist (`docs/orchestrator/config/allowlist.yaml`)

**Derivation (repeatable):** (1) read `openwiki/core-dependencies/dependency-visibility.md` (*Compile-time visibility*) and `version-catalog.md` → the libraries visible per module type;
(2) map each library to its Kotlin package roots; (3) read the "Type reference"/"Usage" sections of `core-data/*` and `core-presentation/*` → permitted base classes,
annotations and APIs; (4) add the "forbidden" list from the *Gotchas* sections; (5) stamp `source_wiki_update` from `openwiki/.last-update.json`. The derivation is a
skill (`allowlist-derive`) run by the coordinator when the stamp is stale; a human reviews the diff.

Draft (v1):
```yaml
source_wiki_update: "2026-10-26"
data:                         # :<feature>:data main
  imports_allowed: [ "com.core.data.", "com.<feature>.data.", "javax.inject.", "dagger.", "kotlinx.serialization.",
                     "kotlinx.coroutines.", "retrofit2.", "okhttp3.", "kotlin.", "java.", "android." ]
  base_types: [ IAnalyticsManager, ICacheManager, ISecurityManager, IEnvironmentManager, RetrofitFactory, ApiResult,
                ImmortalCacheConfig, TimeToLiveCacheConfig, CacheScope ]
  annotations: [ "@Module", "@InstallIn(SingletonComponent::class)", "@Provides", "@Singleton", "@Inject", "@Serializable",
                 "@GET", "@POST", "@PUT", "@DELETE", "@Path", "@Query", "@Body", "@Header", "@HeaderMap", "@Url" ]
presentation:                 # :<feature>:presentation main
  imports_allowed: [ "com.core.presentation.", "com.common.navigation.destination.", "com.core.data.analytics.", "com.core.data.network.model.ApiResult",
                     "com.core.data.network.utils.", "com.<feature>.presentation.", "com.<feature>.data.",
                     "androidx.compose.foundation.", "androidx.compose.runtime.", "androidx.compose.ui.",
                     "androidx.compose.material3.", "androidx.lifecycle.", "androidx.navigation3.", "androidx.hilt.",
                     "dagger.", "javax.inject.", "kotlinx.serialization.", "kotlinx.coroutines.", "kotlin.", "java." ]
  forbidden_imports: [ "com.core.presentation.navigation.", "androidx.navigation.compose.", "androidx.navigation.ui.",
                       "com.core.presentation.ui.components.container.", "com.core.presentation.ui.components.list.PagingComponent" ]
  base_types: [ BaseViewModel, IBaseContract, UiResult, INavigationDestination, INavigationEntry, INavigationEntryDialog,
                INavigationEntryBottomSheet, INavigationGraph, INavigationGraphLauncher, INavigationGraphBottomNavBar,
                INavigationGraphManager, BaseFirebaseTrackView, BaseFirebaseTrackEvent ]
  hilt_components: [ "SingletonComponent", "ActivityRetainedComponent" ]
tests:
  imports_allowed: [ "org.junit.", "io.mockk.", "org.robolectric.", "dagger.hilt.android.testing.", "kotlinx.coroutines.test.",
                     "androidx.test." ]   # androidx.test only if transitively present; verify in pilot
  forbidden: [ "okhttp3.mockwebserver.", "com.google.truth." ]
gradle:
  feature_build_file_may_contain: [ "plugins { alias(coreLibs.plugins.feature.data|feature.presentation) }",
                                    "android { namespace = ... }", "implementation(project(\":<feature>:data\"))" ]
  no_new_external_dependencies: true
```

### 7.2 Rubric

The rubric is in [`rubric.md`](rubric.md) (rule IDs M-*, D-*, D-T*, VM-*, VIS-1, L-1, S-*, V-*, V-N*, V-K*, V-F1, V-I1, CN-1, AN-*, TR-*). It is the only place a rule is defined; agents and skills cite the ID.

### 7.3 Mechanical vs. judged

| Mechanical (script/skill `eval-mechanical`, deterministic, runs first) | Judged (eval agent) |
|---|---|
| Gradle assemble/compile/test, module build-file checks (M-1…M-4), shared-destination folder check (CN-1), `openspec validate --strict --json`, `openspec status --json`, import scan vs. allowlist, forbidden-symbol grep (V-1, V-K1, V-K3, V-K4), visibility scan (VIS-1, TR-6; D-10 for data main), dependency diff (M-5), scenario coverage (TR-1), diff-shape checks (D-T4, TR-3), Detekt delta (W) | architecture conformance (D-2…D-7, VM-2…VM-5, V-2, V-N1/N2/N4, V-K2/K5, AN-1/AN-2, TR-2), using the wiki section cited by each rule and the requirement/test traceability evidence |

The judged pass only runs if the mechanical pass has no CRITICAL findings, which saves tokens.

### 7.4 Verdict format and routing

```json
{
  "gate": "G1", "iteration": 2, "verdict": "FAIL",
  "findings": [{
    "rule": "D-2", "severity": "CRITICAL",
    "wiki": "openwiki/core-data/network.md#declaring-a-feature-api-service",
    "requirement": "<feature>-data/<Requirement title>",
    "location": "<feature>/data/src/main/java/com/<feature>/data/di/<Feature>NetworkModule.kt:18",
    "evidence": "Retrofit.Builder() created directly instead of RetrofitFactory",
    "owner": "data", "fix_hint": "Inject RetrofitFactory + IEnvironmentManager and call create().build(...)"
  }]
}
```
The coordinator routes each finding to `owner`. **Max iterations:** 3 eval rounds per gate. After that, it escalates to the human with all verdicts.

---

## 8. Fix loops and termination

| Loop | Rule | Limit | Escalation |
|---|---|---|---|
| Data test failure | The test agent reports `{test, scenario, failure, attribution}`. Attribution is **code** (default) → the data agent fixes production code until that test passes; **test** (the test contradicts the spec/wiki) → only if the **data eval** agent rules so, then the test agent fixes the test; **spec** → §3.6 | 3 fix attempts per failing test, 8 per phase | Human with the failure log and diffs |
| Eval failure (any phase) | Findings routed to the owner; owner fixes; eval re-runs only failed rules + TR-* | 3 rounds per gate | Human |
| Compile failure | The owner of the file in the error fixes it; a cross-owner error (contract mismatch) goes back to the coordinator, which fixes `design.md` and re-dispatches | 3 per phase | Human |
| Testing-team defect | Attributed to the data or presentation owner by the failing layer; the owner fixes; the testing team re-runs | 3 per defect | Human |
| Spec change request | §3.6 | — | Human if scope changes |

**Progress preservation:** checked boxes in `tasks.md` are the durable state; `openspec-apply-change` resumes from them when invoked. Each gate passing creates a git commit (`chore(openspec): <id> G1 passed`)
on a feature branch `feature/<id>`, so a failed later phase never loses earlier work. On escalation, the run stops with the change active (not archived) and the latest verdicts in `.orchestrator/`.

---

## 9. Verification commands

```bash
# Planning (G0a)
openspec validate add-<f>-feature --strict --json        # exit 0 required
openspec status --change add-<f>-feature --json           # isPlanningComplete: true
openspec show add-<f>-feature --json --deltas-only       # scenario list for TR-1

# Agent context
openspec instructions apply --change add-<f>-feature --json

# Module (G0c, run by the module eval)
python3 -I scripts/orchestrator/gates/eval-mechanical.py --change add-<f>-feature --feature <f> --gate G0c --gradle   # M-1…M-5 + assemble
git diff --name-status <base-ref>                                                              # full-change ownership review
git diff <base-ref> -- settings.gradle.kts app/build.gradle.kts <f>/ core/ gradle/             # input to judged M-6…M-10
./gradlew :<f>:data:assembleDebug :<f>:presentation:assembleDebug :app:assembleDebug
./gradlew :app:dependencies --configuration debugRuntimeClasspath > .orchestrator/deps-after.txt   # diff with deps-before.txt (M-5)

# Data (G1)
./gradlew :<f>:data:compileDebugKotlin :<f>:data:testDebugUnitTest
git worktree add /tmp/detekt-<id> HEAD && (cd /tmp/detekt-<id> && ./gradlew :<f>:data:detekt); git worktree remove --force /tmp/detekt-<id>   # Detekt autoCorrect REWRITES files: run it in a throwaway worktree of the committed gate state and keep only the report

# Presentation (G2)
./gradlew :<f>:presentation:compileDebugKotlin :app:assembleDebug

# Testing (G3)
./gradlew :<f>:data:testDebugUnitTest :<f>:presentation:testDebugUnitTest
python3 -I scripts/orchestrator/gates/eval-mechanical.py --change add-<f>-feature --feature <f> --gate G3 --gradle  # plus PASS from the role evaluator

# Archive (G4, after human approval)
# Invoke openspec-archive-change through openspec-feature with explicit archiveChoices
openspec validate --archived       # optional CI lint
```
Detekt note: `configureDetekt` sets `autoCorrect = true` (`core-dependencies/code-quality.md`), so run it in a disposable worktree. Its findings are warnings here because the
existing code base already violates several strict rules.

---

## 10. Implementation mapping to Claude Code

### 10.1 Recommendation: Workflow script + subagents

| Option | Pros | Cons |
|---|---|---|
| **A. Workflow script (recommended)** drives phases deterministically; each step is an `agent()` call with a role subagent; gates are code | deterministic order, retries and limits in code; resumable; parallel ViewModel ∥ view via `parallel()`; per-agent context stays small | needs a human pause for G0b/G4 (run in two segments: plan → approval → implement) |
| B. Coordinator subagent orchestrating via the Agent tool | flexible and conversational | non-deterministic gate enforcement; context grows with every phase; harder to resume |

Cost/runtime estimate per feature (pilot sizing, to be measured): ~11–15 agent invocations on the happy path (coordinator plan, module, module-eval, data, data-test, data-eval,
ViewModel (with analytics) ∥ view, presentation-eval, testing, verify), plus fix loops. Use high-reasoning models for planning and evaluation, and faster models for well-scoped code tasks.
OpenSpec itself recommends high-reasoning models for planning and implementation.

### 10.2 Subagents (`.claude/agents/*.md`)

One file per role. The file's frontmatter (`model`, `tools`) and body are authoritative; this document doesn't repeat them. Planning, evaluation and judgment roles use a high-reasoning model, scoped code-writing roles a faster one. Eval agents have no Write/Edit access to source.

### 10.3 Skills (`.claude/skills/` for project skills; `.agents/skills/` for OpenSpec-generated skills)

| Skill | Purpose |
|---|---|
| `wiki-context` | Given a role, loads `openwiki/quickstart.md` + the role's page list (in the skill) with `openwiki_read`/Read, and returns the "Gotchas" sections first |
| `allowlist-derive` | Regenerates `docs/orchestrator/config/allowlist.yaml` (§7.1) and stamps `source_wiki_update` |
| `eval-mechanical` | Runs the mechanical checks of §7.3 for a gate and emits partial verdict JSON |
| `recipes-presentation` | Hand-written orchestrator procedure for the presentation layer (layout, ownership, what each design section requires; how a core API is called lives in the wiki's *Usage examples*, where it is regenerated with the source): an index plus topic files (`viewmodel`, `navigation`, `screen-ui`, `forms`, `analytics`, `testing`), each with Use when / Steps / Snippet / Rules / Reference. Preloaded by the viewmodel, view, testing and presentation eval agents through the `skills:` frontmatter field; the agent reads the topic file for its task |
| `recipes-data` | Same format for the data layer: `feature-data` (API service, DTOs, models, manager, Hilt modules, and when a core service may be used) and `testing`. Preloaded by the data, data-test and data eval agents |
| `recipes-module` | Same format for the module scaffold: build files, manifests, settings and app wiring (a single `SKILL.md`, no topic files). Preloaded by the module and module eval agents |
| OpenSpec-generated skills | Current profile: `openspec` router plus `openspec-propose`, `openspec-explore`, `openspec-apply-change`, `openspec-update-change`, `openspec-sync-specs` and `openspec-archive-change`, stored in `.agents/skills/` and linked from `.claude/skills/`. The feature workflow delegates archiving to `openspec-archive-change` and mediates its explicit user choices as described in §3.2 |

### 10.4 Hooks (`.claude/settings.json`)

- **PreToolUse `Edit|Write|MultiEdit|NotebookEdit|Bash`** → `scripts/orchestrator/guard/guard-paths.sh` (wrapper) → `scripts/orchestrator/guard/guard.py`: denies the read-only zones (`core/`, `openwiki/`, `openspec/specs/`, `gradle/`, the kit, root build files, repository instruction files) and, per `agent_type`, any path outside the role's ownership globs. Verified: hook input carries `agent_type` inside subagents; the `ORCH_ROLE` fallback is not needed. Any error blocks (fail closed).
- **Bash/file rules** (same hook) → route archiving through the archive skill; allow its exact active-change-to-canonical-archive move only after `archive-approved`; allow main-spec edits only for delta targets when both human markers exist and the sync marker contains `sync`; keep approval markers human-owned; deny `git push` and `./gradlew detekt` outside a worktree.
- **PostToolUse `Write`** → warns if a new `.kt` file has no `@see openspec … task` reference (TR-1 early feedback).

### 10.5 Worktrees

One git worktree per feature run (`feature/<id>` branch) isolates runs from each other and from the developer's working tree (which currently contains unrelated local edits).
Within a run, agents share the worktree: ownership is disjoint (§6.1), so parallel ViewModel ∥ view needs no per-agent worktrees. Detekt runs in a throwaway worktree (§9).

---

## 11. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Wiki drift (code changes, wiki stale) | Allowlist stamp check before each run; the OpenWiki daily workflow; agents verify cited APIs with Grep before using them (prompt rule) |
| Spec drift during implementation | §3.6 protocol; TR-2; G3 requirement traceability and evaluator review |
| Hallucinated APIs | Compile gates per phase; import allowlist; `data-api-surface.json` diff; eval citations required |
| Flaky tests (Robolectric, timing) | `UnconfinedTestDispatcher`/`runTest` pattern from `BaseTest`; one automatic re-run before a failure counts; flaky tests flagged W, not fixed by weakening |
| OpenSpec version changes (command names, file layout) | Pin exactly 2.3.0; preflight rejects other versions. Run `openspec update` only with a pilot re-run and deliberate validation of command output, skill paths and archive-skill prompts/choices (§3.2) |
| Core prerequisites not approved | P1/P2 are blocking: the workflow refuses to start Phase 1/2 when a pre-flight check fails (`grep HasDefaultViewModelProviderFactory` in the decorator; `configureTests()` in the feature plugins) |
| Token cost | Mechanical checks before judged ones; per-role wiki page lists; resumable workflow; Haiku-class models could later run the mechanical-summary steps |
| Agents editing outside ownership | Hooks + leases; TR-3 diff check |

---

## 12. Rollout plan

1. **Approve and land P1–P3**, install OpenSpec, write `openspec/config.yaml`, the subagents, skills and hooks (one PR).
2. **Pilot feature:** select a small feature from an approved request, avoiding known gaps (such as forms, paging or bottom-nav) where practical. Derive its components and scenarios from its own approved OpenSpec design; Appendix C is an artifact-format illustration, not a required pilot scope or architecture.
3. **Metrics** (per run; collected by `scripts/benchmark/collect.py` into `scripts/benchmark/results.jsonl`, comparable only within the same fixture; the pipeline records no tokens or wall time, so those two stay unmeasured): gate pass rate on first try; iterations per loop; eval findings by rule ID and category; spec-change requests (count and scope); tokens and wall time per phase; human interventions.
4. **Iterate:** after the pilot, tighten rules that produced false positives, add mechanical checks for frequent judged findings, and consider a **custom OpenSpec schema** (`openspec schema fork spec-driven`) with a dedicated `contracts` artifact if `design.md` gets overloaded.
5. **Second feature** with a form (exercising V-K rules) and the expanded P4 tier 2 if approved.

---

## 13. Ambiguities in the requested team definition and decisions taken

| Item | Ambiguity / conflict | Decision |
|---|---|---|
| Numbering | The data eval agent was numbered "2.3" | Renumbered **1.3** |
| Module agent scope | Who edits `settings.gradle.kts` / `app/build.gradle.kts` | Module agent, append-only, Phase 0 only |
| Module team | Phase 0 was a single agent checked only mechanically | Module team: the module agent builds, the module eval (0.2) enforces `openwiki/core-dependencies` (M-6…M-10) before Phase 1 starts |
| Analytics placement | Requested in presentation, but the APIs live in `:core:data` | Classes and calls live in `:<f>:presentation`; governed by `core-data/analytics.md`; checked by the presentation eval |
| Analytics vs. ViewModel ownership | Both need the ViewModel file | The ViewModel agent owns both the ViewModel and the analytics files, so no lease is needed |
| "DI" for the view agent | Ambiguous between ViewModel DI and navigation DI | View agent owns the Hilt **navigation** module; ViewModel injection is via `@HiltViewModel` (needs P1) |
| Fix ownership | "Data agent must fix to make the test pass" could encourage gaming tests | The data agent fixes production code; a test changes only on an eval ruling; deleting or weakening tests is forbidden (D-T4) |
| "Strictly the wiki" | The wiki documents bugs and workarounds too | Rules follow wiki *recommendations*; documented bugs become explicit rules (V-K*) |
| End-to-end | No device/UI test infrastructure | JVM feature-integration tests (§4.1); UI tier only after P4 |
| Test team size | "Team" vs. single responsibility | One agent in v1 |
| Presentation testing | Not assigned to a presentation agent | ViewModel unit tests are part of the testing team's tier 1 (feature-integration through the ViewModel) |
| Core changes | Requests implicitly need P1/P2 | Human-approved prerequisites; agents never edit core |
| OpenSpec command/skill set | "Triggered through OpenSpec commands" | OpenSpec 2.3.0 project skills are invoked by skill name; the custom workflow uses CLI commands (`new change`, `status`, `instructions`, `validate`) plus mechanical/evaluator gates and `openspec-archive-change` for archiving. No `/opsx:*` commands or OpenSpec verify skill are assumed |

---

## Appendix A and B: removed

The draft agent definitions and the draft workflow were superseded copies of the real files and drifted from them. Read the real ones instead:
agents in `.claude/agents/feature-*.md`, orchestration in `.claude/workflows/openspec-feature.js`.

## Appendix C: OpenSpec templates and a filled-in example

> The built-in `spec-driven` templates of the installed version are the base (`openspec templates --json` shows their paths; the docs show two proposal styles,
> *Intent/Scope/Approach* and *Why/What Changes/Impact*). The sections below are additions required by `config.yaml` rules.

### C.1 `proposal.md` template
```markdown
# Proposal: Add <Feature> feature
## Why
## What Changes
- New modules :<feature>:data, :<feature>:presentation
- Capabilities: <feature>-module, <feature>-data, <feature>-presentation, <feature>-analytics
## Impact
- settings.gradle.kts, app/build.gradle.kts (append-only)
## Platform dependencies
| Need | Status |
|---|---|
| Runtime permissions | not needed / BLOCKED (BaseActivity not FragmentActivity) |
| Activity results | not needed / BLOCKED |
| Session UI | not needed / BLOCKED (MainActivity TODO) |
| Bottom-nav tab | no / yes (taps inert until P6) |
| Forms | no / yes (V-K rules apply) |
| Paging | no / yes (withUseCaseScopePaging + collectAsLazyPagingItems; PagingComponent unavailable) |
## Out of scope
## Analytics
| Type | Class | Firebase key | Params |
```

### C.2 `tasks.md` template
```markdown
## 0. Module
- [ ] 0.1 [module] Create :<f>:data with feature.data plugin and namespace com.<f>.data — Req: <f>-module/Feature modules
## 1. Data
- [ ] 1.1 [data] ... — Req: <f>-data/<Requirement>
- [ ] 1.2 [data-test] ... — Req: <f>-data/<Requirement> Scn: <Scenario>
## 2. Presentation
- [ ] 2.1 [viewmodel] ... — Req: <f>-presentation/<Requirement>
- [ ] 2.2 [view] ... — Req: <f>-presentation/<Requirement>
- [ ] 2.3 [analytics] ... — Req: <f>-analytics/<Requirement>
## 3. Testing
- [ ] 3.1 [testing] ... — Req: <f>-presentation/<Requirement> Scn: <Scenario>
```

### C.3 Spec delta template
```markdown
## Purpose
<One sentence for a brand-new capability.>
## ADDED Requirements
### Requirement: <Title>
The system SHALL <one observable behavior>.
#### Scenario: <Title>
- **WHEN** <trigger>
- **THEN** <observable outcome>
```

### C.4 Filled-in example: `add-orders-feature`

> This fictional Orders scenario demonstrates artifact format only. Its APIs, requirements, component choices, module layout, tests and task breakdown are not defaults or a template for future features. For each change, derive feature-specific behavior and files from that feature's request and approved OpenSpec design; use `core/**` and the relevant core Wiki pages for reusable contracts.

**proposal.md**
```markdown
# Proposal: Add Orders feature
## Why
Users need to see their orders, open an order's details and filter the list by status.
## What Changes
- New modules :orders:data (com.orders.data) and :orders:presentation (com.orders.presentation)
- Capabilities: orders-module, orders-data, orders-presentation, orders-analytics
## Impact
settings.gradle.kts and app/build.gradle.kts gain the new modules. No core changes (P1, P2 already landed).
## Platform dependencies
| Need | Status |
|---|---|
| Permissions / activity results / session UI | not needed |
| Bottom-nav tab | no |
| Forms | no |
| Paging | no (≤ 100 orders per request) |
## Out of scope
Creating or cancelling orders; offline mode beyond the in-memory cache; push notifications.
## Analytics
| Type | Class | Firebase key | Params |
|---|---|---|---|
| View | OrdersListView | screen_view | screen_name=orders_list |
| View | OrderDetailView | screen_view | screen_name=order_detail |
| Event | OrderSelectedEvent | order_selected | order_id |
| Event | OrdersFilterAppliedEvent | orders_filter_applied | status |
```

**specs/orders-module/spec.md**
```markdown
## Purpose
Package the Orders feature as independent data and presentation modules.
## ADDED Requirements
### Requirement: Feature modules
The build SHALL contain :orders:data using the feature.data plugin and :orders:presentation using the feature.presentation plugin, each with its own namespace.
#### Scenario: Debug build
- **WHEN** `./gradlew :app:assembleDebug` runs
- **THEN** both modules compile and :app depends on :orders:presentation, which depends on :orders:data
```

**specs/orders-data/spec.md**
```markdown
## Purpose
Fetch and cache orders from the backend.
## ADDED Requirements
### Requirement: Fetch order list
The system SHALL fetch orders from `GET orders?status={status}` and return them as `ApiResult<List<Order>>`.
#### Scenario: Successful fetch
- **WHEN** the API returns 200 with two orders
- **THEN** the manager returns Success with two orders mapped from the DTOs
#### Scenario: HTTP error
- **WHEN** the API returns 500 with body "boom"
- **THEN** the manager returns Error(500, "boom")
#### Scenario: Empty response
- **WHEN** the API returns 204
- **THEN** the manager returns NoContent
### Requirement: Cache order list
The system SHALL cache the unfiltered order list in MEMORY_CACHE for 5 minutes.
#### Scenario: Cached second call
- **WHEN** the list is requested twice within 5 minutes without forceRefresh
- **THEN** the API is called once
#### Scenario: Forced refresh
- **WHEN** the list is requested with forceRefresh = true
- **THEN** the API is called again and the cache is updated
### Requirement: Fetch order detail
The system SHALL fetch one order from `GET orders/{id}` and return `ApiResult<OrderDetail>`.
#### Scenario: Detail found
- **WHEN** the API returns 200 for id "42"
- **THEN** the manager returns Success with the order 42 detail
```

**specs/orders-presentation/spec.md**
```markdown
## Purpose
Show orders, their details, and a status filter.
## ADDED Requirements
### Requirement: Orders list screen
The app SHALL show a list of orders with id, date, total and status, loading on open.
#### Scenario: List loads
- **WHEN** the list screen opens and the manager returns two orders
- **THEN** the state contains two order UI models and isLoading is false
#### Scenario: Load error
- **WHEN** the manager returns Error
- **THEN** the state exposes an error message and a retry event reloads
### Requirement: Order detail navigation
The app SHALL open the detail screen when an order is tapped.
#### Scenario: Tap order
- **WHEN** the user taps order "42"
- **THEN** OrderDetailScreenNavDestination("42") is pushed on the back stack
### Requirement: Status filter
The app SHALL offer a bottom-sheet filter by status that refreshes the list.
#### Scenario: Apply filter
- **WHEN** the user selects status DELIVERED and applies
- **THEN** the sheet closes and the list shows only DELIVERED orders
```

**specs/orders-analytics/spec.md**
```markdown
## Purpose
Measure usage of the Orders feature.
## ADDED Requirements
### Requirement: Screen views
The app SHALL track a screen view for the orders list and the order detail when each screen loads.
#### Scenario: List view tracked
- **WHEN** the list screen loads
- **THEN** IAnalyticsManager.trackView(FIREBASE, OrdersListView) is called once
### Requirement: Order events
The app SHALL track order_selected with order_id when an order is tapped, and orders_filter_applied with status when a filter is applied.
#### Scenario: Order selected tracked
- **WHEN** the user taps order "42"
- **THEN** trackEvent(FIREBASE, OrderSelectedEvent("42")) is called
```

**design.md (excerpt)**
```markdown
## Data API surface
| Component | Status | Planned files/types or rationale |
|---|---|---|
| API service | Required | `api/OrdersApiService.kt`; `getOrders(status)` and `getOrder(id)` return `ApiResult` |
| Network module | Required | `di/OrdersNetworkModule.kt`; singleton RetrofitFactory binding for `OrdersApiService` |
| Request DTOs | N/A | Both operations are GET requests with query/path parameters and no request body |
| Response DTOs | Required | `model/dto/OrderDto.kt`, `OrdersDto.kt`, `OrderDetailDto.kt` (`@Serializable`) |
| App-facing models | Required | `model/Order.kt`, `OrderDetail.kt`, `OrderItem.kt`, `OrderStatus.kt`; manager returns these, not DTOs |
| Manager pair | Required | `manager/IOrdersManager.kt` with `getOrders`/`getOrder`; `manager/OrdersManagerImpl.kt` |
| Manager Hilt module | Required | `di/OrdersModule.kt`; singleton `IOrdersManager` binding constructed from the API and cache manager |
| Separate repository | N/A | The manager owns the specified API/cache flow; no additional repository boundary is needed |
| Cache | Required | See *Cache policy* below |

Only `Required` components are created. Every `N/A` entry includes its reason so the data agent and evaluator can distinguish deliberate omissions from missing work.
## Cache policy
getOrders(null): MEMORY_CACHE, TimeToLiveCacheConfig(key = "orders_all", duration = 5.minutes, bypassCache = forceRefresh); filtered calls are not cached; detail not cached.
Manual pattern (recipes-data cache topic), because the source is a suspend Retrofit call.
## Presentation contract
OrdersContract.UiState(ordersList: OrdersListUiModel, orderDetail: OrderDetailUiModel, ordersFilter: OrdersFilterUiModel)  (one OrdersViewModel for the feature)
OrdersListUiModel(isLoading, orders: List<OrderUi>, error: String?, selectedStatus: OrderStatus?); OrderDetailUiModel(isLoading, detail: OrderDetailUi?, error: String?); OrdersFilterUiModel(selectedStatus: OrderStatus?)
Event: Retry, OrderClicked(id), FilterClicked, FilterApplied(status), LoadDetail(id)
Effect: OpenDetail(id), OpenFilter
## Navigation
graph OrdersNavGraph : INavigationGraph (not launcher, not bottom-nav)
Destinations (shared module, common/navigation/src/main/java/com/common/navigation/destination/orders/, package com.common.navigation.destination.orders, public):
OrdersListScreenNavDestination (data object) → OrdersListEntry : INavigationEntry<OrdersListScreenNavDestination, OrdersViewModel>
OrderDetailScreenNavDestination(orderId: String) → OrderDetailEntry : INavigationEntry<OrderDetailScreenNavDestination, OrdersViewModel>
OrdersFilterScreenNavDestination (data object) → OrdersFilterEntry : INavigationEntryBottomSheet<OrdersFilterScreenNavDestination, OrdersViewModel>
Entry point for other features: goToDestination(OrdersListScreenNavDestination)  // import com.common.navigation.destination.orders.OrdersListScreenNavDestination
## Analytics map
OrdersAnalytics (analytics/OrdersAnalytics.kt): trackOrdersListView(), trackOrderDetailView(), trackOrderSelected(id), trackOrdersFilterApplied(status)
OrdersViewModel.loadInitData success → trackOrdersListView() (views/OrdersListView); OrderClicked → trackOrderSelected(id) (events/OrderSelectedEvent); FilterApplied → trackOrdersFilterApplied(status) (events/OrdersFilterAppliedEvent)
OrdersViewModel on LoadDetail success → trackOrderDetailView() (views/OrderDetailView)
## Test plan
Data: OrdersManagerTest (fake OrdersApiService via @TestInstallIn replacing OrdersNetworkModule; identity ISecurityManager not needed for MEMORY_CACHE)
Integration: OrdersListFeatureTest, OrderDetailFeatureTest, OrdersFilterFeatureTest, one per screen (real OrdersViewModel; mocked IOrdersManager via @TestInstallIn replacing OrdersModule; @TestInstallIn IAnalyticsManager mock; assert backStack via INavigationGraphManager)
```

**tasks.md (excerpt)**
```markdown
## 0. Module
- [ ] 0.1 [module] Create :orders:data (feature.data, namespace com.orders.data) — Req: orders-module/Feature modules
- [ ] 0.2 [module] Create :orders:presentation (feature.presentation, namespace com.orders.presentation, depends on :orders:data; the feature.presentation plugin provides the :common:navigation dependency) — Req: orders-module/Feature modules
- [ ] 0.3 [module] Include both modules in settings.gradle.kts and add :orders:presentation to :app — Req: orders-module/Feature modules
## 1. Data
- [ ] 1.1 [data] OrdersApiService + DTOs — Req: orders-data/Fetch order list
- [ ] 1.2 [data] IOrdersManager/OrdersManagerImpl with cache policy — Req: orders-data/Cache order list
- [ ] 1.3 [data] getOrder detail — Req: orders-data/Fetch order detail
- [ ] 1.4 [data] OrdersNetworkModule + OrdersModule — Req: orders-data/Fetch order list
- [ ] 1.5 [data-test] Successful/HTTP error/empty fetch — Req: orders-data/Fetch order list Scn: Successful fetch, HTTP error, Empty response
- [ ] 1.6 [data-test] Cached second call / forced refresh — Req: orders-data/Cache order list Scn: Cached second call, Forced refresh
- [ ] 1.7 [data-test] Detail found — Req: orders-data/Fetch order detail Scn: Detail found
## 2. Presentation
- [ ] 2.1 [viewmodel] OrdersContract + OrdersViewModel + OrdersListUiModel/OrderDetailUiModel/OrdersFilterUiModel + OrderUi mapper — Req: orders-presentation/Orders list screen, Order detail navigation
- [ ] 2.3 [view] Destinations (in :common:navigation, destination/orders/), entries (list, detail, filter sheet), OrdersNavGraph, OrdersNavigationModule — Req: orders-presentation/Order detail navigation
- [ ] 2.4 [view] OrdersListScreen, OrderDetailScreen, OrdersFilterScreen — Req: orders-presentation/Orders list screen, Status filter
- [ ] 2.5 [analytics] Views/events + tracking calls — Req: orders-analytics/Screen views, Order events
## 3. Testing
- [ ] 3.1 [testing] OrdersListFeatureTest list/error/retry — Req: orders-presentation/Orders list screen Scn: List loads, Load error
- [ ] 3.2 [testing] OrderDetailFeatureTest navigation to detail + OrdersNavigationRegistrationTest — Req: orders-presentation/Order detail navigation Scn: Tap order
- [ ] 3.3 [testing] OrdersFilterFeatureTest filter flow — Req: orders-presentation/Status filter Scn: Apply filter
- [ ] 3.4 [testing] Analytics calls — Req: orders-analytics/Screen views, Order events Scn: List view tracked, Order selected tracked
```

## Appendix D: Allowlist

See §7.1 and the current source file `docs/orchestrator/config/allowlist.yaml`.

## Appendix E: Eval rubric

See [`rubric.md`](rubric.md) (rule IDs M-*, D-*, D-T*, VM-*, V-*, V-N*, V-K*, V-I1, AN-*, TR-*).

## Sources

- OpenSpec v2.3.0 installed CLI: `openspec --help`, `openspec new change --help`, `openspec status --help`, `openspec instructions --help`, `openspec archive --help`, `openspec config list`, and `openspec update --dry-run --json`; generated project skill layout verified in `.agents/skills/` and `.claude/skills/`.
  The CLI archive warning and this repository's approval-marker workflow are documented in §3.2; re-check them on any version upgrade.
- Repository wiki: `openwiki/quickstart.md`; `openwiki/core-data/{overview,network,cache,analytics,security,testing,recipes,permission,activity-result}.md`;
  `openwiki/core-presentation/{overview,app-and-activity,base-architecture,coroutines,navigation3,theme,theme-tokens,components-*,forms,form-fields,testing,recipes}.md`;
  `openwiki/core-dependencies/{overview,config,dependency-visibility,plugin-feature-data,plugin-feature-presentation,plugin-app,version-catalog,code-quality,recipes}.md`.
- Reusable implementation guidance comes from `core/**` and the relevant core Wiki pages; no feature module is a reference implementation.
