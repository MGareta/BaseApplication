---
name: recipes-data
description: Hand-written recipes for building and testing the data layer of a feature module in an orchestrated feature run - the Retrofit API service, DTOs, app-facing models, the I<Feature>Manager and its Hilt modules, optional cache and repository, and the scenario-mapped data tests. Use in the data and data-test agents and the data eval agent; read the topic file that matches the task at hand before writing code.
---

# recipes-data

How to do each data-layer task in this repository. The wiki says what the code *is*, `docs/orchestrator/reference/rubric.md` says what is *allowed*, these recipes say *how to do one task here*. Each topic file has the same sections: **Use when**, **Steps**, **Snippet**, **Rules** (rule IDs only) and **Reference**. Examples use a hypothetical `orders` feature; the names are illustrative, not defaults.

## Structure
A feature data module has these paths, and **every one of them is optional**: the approved `design.md` → *Data API surface* applicability table decides which exist. Implement every component marked `Required` at its planned path, do not create one marked `N/A`, and never add empty or placeholder files. If the design omits a needed component or marks a required one `N/A`, stop and request a spec change. Another feature's layout is never a baseline. Owned by the data agent unless noted.

```
<f>/data/src/main/java/com/<f>/data/
├── api/<Feature>ApiService.kt            # only if a backend API is needed: Retrofit interface, suspend methods returning ApiResult<T>
├── di/
│   ├── <Feature>NetworkModule.kt         # only with an API service: provides it through RetrofitFactory
│   └── <Feature>Module.kt                # only with a manager: binds I<Feature>Manager (the one public Hilt module)
├── manager/
│   ├── I<Feature>Manager.kt              # only if the feature exposes a data operation to presentation or the app
│   └── <Feature>ManagerImpl.kt
├── model/
│   ├── <Feature><Resource>.kt            # only if data crosses the data-layer boundary: plain app-facing model
│   └── dto/<Operation>(Request|Response)Dto.kt   # one @Serializable DTO per non-empty body; never exposed by a manager
└── repository/                           # only if the design needs a separate data-source or cache boundary
<f>/data/src/test/java/com/<f>/data/      # data-test agent; the testing agent may add fake/**
```

Visibility is part of the structure (D-10): only `manager/I<Feature>Manager`, the `model/` classes (not `model/dto/`) and the `<Feature>Module` object are public; everything else is `internal`.

## Topics
Read the topic file for your task in full before writing data code. The topic files sit next to this `SKILL.md` (in the same directory as the base directory shown when the skill loads).

| Topic file | Read it when | Agents |
|---|---|---|
| `feature-data.md` | writing the API service, DTOs, models, manager, Hilt modules, and any use of a core service | data |
| `services.md` | the design names a core service: security, session, permissions, activity results, files and downloads, notifications | data |
| `testing.md` | writing or fixing data tests | data-test, testing (for shared fakes) |

## Conventions for every file you write
- Every new file's KDoc contains `@see openspec <change-id> task <n.m>` (TR-1). Public classes also need KDoc for Detekt.
- Imports only as allowed by `docs/orchestrator/config/allowlist.yaml` for the layer (`data`; tests add `tests`). No DataStore, Firebase or presentation imports in `src/main`; no MockWebServer, Truth or Mockito in tests.
- Visibility: `internal` whenever possible (D-10 in `src/main`, TR-6 in tests).
- Cite rule IDs from `docs/orchestrator/reference/rubric.md`; do not restate rules.
