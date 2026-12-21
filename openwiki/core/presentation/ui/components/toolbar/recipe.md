---
type: implementation guide
title: Toolbar Recipes
description: Practical Compose recipes for choosing a toolbar family, creating scroll behavior with the supported factories, and connecting it to scrolling content. Explains pinned, enter-always, and exit-until-collapsed behavior and the state each one changes.
tags: [toolbar, compose, scrolling, ui-patterns]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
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
  - id: openwiki-source-eb85d7580b615eea5425ab90
    resource: repo://core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Toolbar Recipes

`ToolbarComponent` combines one toolbar family with one scroll behavior. The family decides what content is rendered; the behavior decides how nested scrolling affects it. See [Toolbar](Toolbar.md) for the component overview.

## Shared setup: connect the behavior to the list

Create a behavior in composition, pass it to the toolbar, and attach its `nestedScrollConnection` to the scrolling content. The toolbar does not attach that connection to the `LazyColumn` for you.

```kotlin
@Composable
fun FeedScreen() {
    val behavior = enterAlwaysScrollBehavior()

    Scaffold(
        topBar = {
            ToolbarComponent(
                modifier = Modifier,
                scrollBehavior = behavior,
                toolbarFamilyType = ToolbarFamilyType.Animate(
                    expandedContent = { ExpandedToolbar() },
                    collapsedContent = { CollapsedToolbar() }
                )
            )
        }
    ) { contentPadding ->
        LazyColumn(
            modifier = Modifier
                .padding(contentPadding)
                .nestedScroll(behavior.nestedScrollConnection)
        ) {
            items(50) { index ->
                Text("Item $index")
            }
        }
    }
}
```

Replace `ExpandedToolbar` and `CollapsedToolbar` with composable content from the app. In a `Scaffold`, apply its content padding to the body as shown so list content is laid out below the top bar. The toolbar component and nested-scroll wiring follow the pattern used in its [preview examples](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L507-L655).

## Choose a family

### `Default`: collapse one continuous block

Use `ToolbarFamilyType.Default(content = { ... })` for a single content slot. The component measures that slot and uses its full height as the collapse range. With a non-pinned behavior, it scrolls out of view; there is no separate compact slot to remain visible.

```kotlin
val behavior = exitUntilCollapsedScrollBehavior()

ToolbarComponent(
    modifier = Modifier,
    scrollBehavior = behavior,
    toolbarFamilyType = ToolbarFamilyType.Default {
        Text("One-piece toolbar")
    }
)
```

Attach `behavior.nestedScrollConnection` to the body scroller as in the shared setup. The component measures the default slot and applies the behavior's height offset to the measured layout ([family dispatch and default layout](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L52-L74), [default measurement and offset](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L313-L449)).

### `Animate`: provide expanded and collapsed slots

Use `ToolbarFamilyType.Animate` when the toolbar should retain a distinct compact presentation after the expanded portion collapses. Supply both slots; the component measures them separately and establishes a collapse interval from their heights.

```kotlin
ToolbarComponent(
    modifier = Modifier,
    scrollBehavior = behavior,
    toolbarFamilyType = ToolbarFamilyType.Animate(
        expandedContent = { ExpandedToolbar() },
        collapsedContent = { CollapsedToolbar() }
    )
)
```

The `Animate` family is a two-slot layout, not a content crossfade API: it clips and offsets the expanded slot while laying out the collapsed slot separately ([animated family layout](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L77-L250), [expanded and collapsed layout](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L251-L311)).

## Choose a scroll behavior

| Behavior factory | Use it when | Scroll response |
| --- | --- | --- |
| `pinnedScrollBehavior()` | Toolbar height must not respond to list scrolling. | Keeps the toolbar height fixed; tracks content offset for overlap state. |
| `enterAlwaysScrollBehavior()` | The toolbar should reappear as soon as the user scrolls toward the start. | Uses nested pre-scroll and post-scroll to change height offset in either direction. |
| `exitUntilCollapsedScrollBehavior()` | The toolbar should first leave while scrolling forward, then expand as the list returns toward its start. | Collapses on upward/forward scroll and expands from available downward/backward scroll after the child scrolls. |

These are composable factories in [`behavior/utils/Utils.kt`](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/utils/Utils.kt#L1-L49). Enter-always and exit-until-collapsed default to a medium-low spring snap and spline-based decay; pinned has no snap or fling spec. All three default `canScroll` to `true`; pass a condition when scrolling should be gated.

### Pinned toolbar

Choose pinned behavior for a toolbar that stays visible at its measured height. It does not change `heightOffset`; it updates `contentOffset` and resets that value when the child is at its start. The component also uses the pinned flag to omit its own direct vertical scroll modifier ([pinned behavior](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarPinnedScrollBehavior.kt#L13-L44), [pinned modifier selection](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L162-L185)).

```kotlin
val behavior = pinnedScrollBehavior()
```

Use the same toolbar and list wiring as the shared setup, substituting this behavior. A pinned `Default` toolbar can still show the component's overlap shadow as content scrolls; pinned means the height stays fixed, not that every visual property is static.

### Enter always

Choose enter-always behavior when downward/backward scrolling should reveal the toolbar immediately, even while list content is still scrolling. Its pre-scroll callback changes the height offset for either direction; post-scroll also accounts for content consumed by the child. After a fling, it can decay and snap the partial toolbar offset ([enter-always behavior](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarEnterAlwaysScrollBehavior.kt#L14-L80)).

```kotlin
val behavior = enterAlwaysScrollBehavior()
```

### Exit until collapsed

Choose exit-until-collapsed behavior when the toolbar should collapse before the list returns toward its start. It changes height in pre-scroll only for upward/forward movement; on the return direction it expands from scroll remaining after the child. Partial offsets can settle after a fling ([exit-until-collapsed behavior](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarExitUntilCollapsedScrollBehavior.kt#L14-L96)).

```kotlin
val behavior = exitUntilCollapsedScrollBehavior()
```

## State and customization

Each behavior factory accepts an optional `ToolbarComponentState`. By default, it creates state with the internal `rememberSaveable` helper, so the common setup only needs one behavior instance shared by `ToolbarComponent` and the body scroller. The helper saves the offset limit, current height offset, and content offset; measured expanded and collapsed heights are initialized by the component when it lays out ([state creation and saver](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/state/ToolbarComponentState.kt#L13-L24), [layout measurements](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L81-L112)).

If another part of the screen needs the same state, construct and remember one `ToolbarComponentState`, then pass it to the behavior factory. Its `Saver` can be used with `rememberSaveable` when the custom state should survive recreation; `rememberToolbarComponentState` itself is internal.

The component derives `heightOffsetLimit` from measured slot heights. `heightOffset` is clamped between that limit and zero; `collapsedFraction` describes height progress, while `overlappedFraction` derives from the content offset. The default family sets the limit to the negative of its measured height, while `Animate` uses the negative difference between expanded and collapsed heights ([default measurement](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L370-L427), [animated measurement](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L81-L112), [state calculations and saver](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/state/ToolbarComponentState.kt#L35-L88)).

`canScroll` defaults to `true` and gates nested-scroll pre/post callbacks. It is not a global interaction lock: non-pinned toolbars also install their own direct vertical `scrollable` modifier, and the enter/exit fling-settling callbacks do not check `canScroll` ([direct toolbar scrolling](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/ToolbarComponent.kt#L162-L185), [enter-always callbacks](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarEnterAlwaysScrollBehavior.kt#L24-L79), [exit-until-collapsed callbacks](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/ToolbarExitUntilCollapsedScrollBehavior.kt#L24-L95)). `snapAnimationSpec` and `flingAnimationSpec` are customizable on the enter-always and exit-until-collapsed factories; set either to `null` to omit that settling stage ([factory defaults](../../../../../../core/presentation/src/main/java/com/core/presentation/ui/components/toolbar/behavior/utils/Utils.kt#L16-L49)).

```kotlin
val behavior = exitUntilCollapsedScrollBehavior(
    canScroll = { isToolbarScrollEnabled },
    snapAnimationSpec = null
)
```

```mermaid
flowchart TD
    List["Scrollable content"] --> Nested["nestedScroll connection"]
    Nested --> Behavior["Selected toolbar behavior"]
    Behavior -->|enter or exit| Height["heightOffset changes"]
    Behavior -->|pinned| Content["contentOffset changes"]
    Drag["Non-pinned toolbar drag"] --> Height
    Height --> Layout["Toolbar layout responds"]
    Content --> Layout
```

List-driven nested scroll passes through the selected behavior; a non-pinned toolbar can also update height directly from a drag. Both paths update the state read by the toolbar layout.
