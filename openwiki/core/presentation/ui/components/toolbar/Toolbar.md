---
type: UI component
title: Toolbars
description: ToolbarComponent composes fixed or expanding/collapsing toolbar content with a selectable nested-scroll policy. This page explains the toolbar families, shared offset state, scroll behavior differences, and the caller-owned layout boundary.
tags: [presentation, toolbar, scrolling, compose]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-f0e3fba77bb3251222d6a8cb
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/base/IToolbarScrollBehavior.kt
  - id: openwiki-source-aadd970b9b3ad7c84f3093b3
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarEnterAlwaysScrollBehavior.kt
  - id: openwiki-source-7889a6341ab6baacbedb6788
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarExitUntilCollapsedScrollBehavior.kt
  - id: openwiki-source-bbb945172428844e18f77f09
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarPinnedScrollBehavior.kt
  - id: openwiki-source-1339a6dbdee2e427e5c31056
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/utils/Utils.kt
  - id: openwiki-source-85760c3bcecebc4e22863df8
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/model/ToolbarFamily.kt
  - id: openwiki-source-aeab395696be887d732325d5
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/state/ToolbarComponentState.kt
  - id: openwiki-source-9b13cf9eedf504aa59a8b752
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/state/utils/Utils.kt
  - id: openwiki-source-eb85d7580b615eea5425ab90
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt
  - id: openwiki-source-55d0dcf874e3c3880b388961
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt
  - id: openwiki-source-c42a9cf0d5d09701692a32e8
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/theme/Theme.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Toolbars

`ToolbarComponent` is a composable shell for toolbar content and scroll behavior. The caller chooses a [toolbar family](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/model/ToolbarFamily.kt#L8-L16) and an [implementation of `IToolbarScrollBehavior`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/base/IToolbarScrollBehavior.kt#L10-L20). The component does not define a title, navigation icon, or action-button slot: content is supplied as composable lambdas, so callers own the toolbar row structure and arrange any actions inside that content.

## Families and content layout

`ToolbarFamilyType.Default` accepts one content lambda. The component measures its height and translates/clips that content as its offset changes. `ToolbarFamilyType.Animate` accepts separate expanded and collapsed lambdas; the component measures both, overlays the two content regions, and clips the expanded region as it collapses. Both families share the same state and scroll-behavior interface, but the animated family tracks both measured heights while the default family has no separate collapsed content. See the [family definitions](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/model/ToolbarFamily.kt#L8-L16) and [component dispatch and layout](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L52-L71) [for the animated family](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L73-L112) [and default family](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L312-L371).

Because there are no dedicated action slots, compose navigation, title, and action controls in the supplied content. For a changing toolbar, provide the appropriate controls in each of the expanded and collapsed lambdas. The component clips the expanded region during collapse and switches accessibility semantics between the two representations according to the collapsed fraction ([animated layout and semantic visibility](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L117-L193) [and expanded layout](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L241-L315)).

## Scroll policies

Create a behavior with one of the composable factories in [`behavior/utils/Utils.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/utils/Utils.kt#L17-L49). All three accept a `canScroll` predicate and state; the two collapsing policies also accept snap and fling animation specs, with spring snapping and spline decay defaults.

| Behavior | Scroll response |
| --- | --- |
| `enterAlwaysScrollBehavior` | Applies available vertical pre-scroll to the toolbar offset, so the bar can respond immediately in either direction. Post-scroll also tracks content movement and updates the offset. |
| `exitUntilCollapsedScrollBehavior` | Applies upward pre-scroll to the toolbar; post-scroll handles further upward movement and restores the bar from available downward movement. |
| `pinnedScrollBehavior` | Does not move the toolbar height. It tracks content offset for overlap effects and provides no snap or fling animation spec. |

These policies are implemented as nested-scroll connections. Each `canScroll` predicate gates its scroll-event updates; enter-always and exit-until-collapsed also settle after a fling, while pinned behavior only updates content-offset tracking ([enter-always](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarEnterAlwaysScrollBehavior.kt#L18-L79), [exit-until-collapsed](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarExitUntilCollapsedScrollBehavior.kt#L18-L95), [pinned](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarPinnedScrollBehavior.kt#L15-L43)).

<!-- openwiki: mermaid parse failed and this diagram was converted to a text fence so it does not break rendering. Fix the diagram source and restore the mermaid fence. Parser error: Heuristic: a semicolon inside a label breaks rendering; rephrase the label. -->
```text
flowchart TD
    Caller["Choose toolbar family and behavior"] --> Toolbar["ToolbarComponent measures and lays out content"]
    Caller --> Scrollable["Attach behavior nestedScrollConnection to scrolling content"]
    Scrollable --> Policy{"Selected scroll policy"}
    Policy -->|"enter always"| Enter["Pre-scroll and post-scroll update toolbar offset"]
    Policy -->|"exit until collapsed"| Exit["Upward pre-scroll hides bar; downward post-scroll restores it"]
    Policy -->|"pinned"| Pinned["Keep toolbar height fixed; track content offset"]
    Enter --> State["Shared ToolbarComponentState"]
    Exit --> State
    Pinned --> State
```

This diagram summarizes the caller wiring and the behavior-specific state updates.

The toolbar also installs a direct vertical `scrollable` modifier for non-pinned behaviors. In a typical screen, the scrolling content must separately attach `scrollBehavior.nestedScrollConnection`; the toolbar preview shows this arrangement with `LazyColumn` ([animated-family scroll modifier](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L189-L203) [and default-family scroll modifier](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L416-L430) [and preview wiring](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L533-L577)).

## Shared state and settling

[`ToolbarComponentState`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/state/ToolbarComponentState.kt#L27-L87) stores the height offset limit, current height offset, measured expanded/collapsed heights, and content offset. Assigning `heightOffset` clamps it between the negative limit and zero; `collapsedFraction` and `overlappedFraction` derive presentation progress from those values. State created by the composable factories is saveable across recreation, retaining the offset limit, current height offset, and content offset ([state creation and saver](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/state/ToolbarComponentState.kt#L13-L24) [and derived values](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/state/ToolbarComponentState.kt#L42-L87)).

The layouts update the offset limit from measured content dimensions: the default family can collapse by its full measured height, while the animated family uses the expanded-to-collapsed height difference ([default measurement and limit](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L370-L427) [animated measurement](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L81-L112) [and animated limit update](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L178-L187)). After direct toolbar dragging or a supported fling, `settleComponent` applies decay when configured and may snap a partially collapsed bar to its collapsed limit ([settling logic](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/state/utils/Utils.kt#L13-L76)).

The default family also animates shadow elevation based on `overlappedFraction`, using the themed border dimensions; content overlap therefore affects its appearance ([default family shadow](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L354-L362)).

## Top navigation and theme boundary

`TopNavBarComponent` is a separate Material 3 `CenterAlignedTopAppBar`, rather than a toolbar family. It exposes a title, an `actions` list, and optional back and close callbacks; toolbar callers instead build those controls inside their own content lambda. Top navigation reads `LocalPalette` and `LocalTypographies` for its title and uses the palette's surface colors for the app-bar container. It emits the supplied actions before the optional close control ([TopNavBarComponent API and styling](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt#L30-L87)).

The top-nav preview creates `pinnedScrollBehavior()` and attaches its nested-scroll connection to the scrolling content; `TopNavBarComponent` itself has no scroll-behavior parameter. The toolbar component, by contrast, receives an `IToolbarScrollBehavior` directly and lays out content according to its state ([top-nav API](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt#L30-L37) [and preview wiring](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt#L95-L131) [toolbar API](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L52-L71)).

`Theme` supplies the `LocalPalette`, `LocalDimensions`, and `LocalTypographies` composition locals used by these components. Toolbar's default-family overlap shadow reads `LocalDimensions`, while the top bar reads palette and typography values. Toolbar content can also use those locals directly, as shown by its previews ([Theme providers](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/theme/Theme.kt#L26-L75) [toolbar shadow](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L354-L362) [toolbar preview](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L512-L548) [top-nav styling](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/topnavbar/TopNavBarComponent.kt#L38-L88)).
