# Prototype v2 Plan: Mark-Aware Rendering & Scry-Path Understanding

**Date:** 2026-04-30
**Status:** Planned
**Scope:** Extend the Hoon UI prototype with semantic understanding of marks and scry paths

## Goal

Move from "on-poke is a rectangle in the INPUT quadrant" to "on-poke accepting %rumor is a text input field with placeholder, in the INPUT quadrant." The structural container (Phase 1) stays the same. The semantic content (Phase 2) is what we're adding.

## Current State

**What works (v1):**
- Arm extraction and semantic classification by name pattern
- Quadrant assignment by UI role (NAV, DISPLAY, INPUT, LIVE)
- Significance-based element sizing
- LCARS-style rendering

**What's missing:**
- Mark-aware rendering: `on-poke` accepting `%rumor` renders the same as `on-poke` accepting `%chess-agent-action`
- Scry-path understanding: `on-peek` at `/x/blog/posts` renders the same as `on-peek` at `/x/chess/state`
- Sail template detection: inline `;div`, `;span` markup is invisible
- Library usage detection: `rudder`, `gossip` usage implies UI patterns
- Visual form selection: everything is a rectangle, not cards/feeds/inputs/boards

## Architecture

```
v1 pipeline:
  source → arms → classify → quadrant → size → render(rectangles)

v2 pipeline:
  source → arms → classify → detect_marks → detect_scry_paths → detect_sail
         → map_to_visual_forms → quadrant → size → render(forms)
```

The structural analysis (classify → quadrant → size) stays unchanged. Three new detection modules feed into a visual form mapper.

## Work Packages

### WP1: Mark Detection in on-poke

**What:** Parse `on-poke` arm body to detect what marks it accepts.

**Method:**
- Pattern match: `?+ mark` or `?- mark` switch statements
- Extract case labels: `%rumor`, `%handle-http-request`, `%chess-agent-action`, etc.
- Classify each mark by naming convention:
  - `%handle-http-request` → HTTP/web UI
  - `%noun` with bespoke handling → internal management
  - Named marks (`%rumor`, `%blog-action`) → domain-specific

**Output:** For each `on-poke`, a list of accepted marks with inferred UI implications.

**Estimated effort:** 2-3 hours.

---

### WP2: Mark File Analysis

**What:** Parse `mar/*.hoon` files to understand the data structure each mark defines.

**Method:**
- Parse mark files to extract:
  - Grab patterns (what types can be converted TO this mark)
  - Grow patterns (what types this mark can be converted FROM)
  - JSON grab/grow (does this mark have JSON conversion?)
  - Type definition (what Hoon type does this mark represent?)
- Classify mark data structures:
  - **Text** (`@t`, `@ta`) → text input
  - **Record** (cells with named fields) → form with labeled fields
  - **List** (`(list ...)`) → feed/list display
  - **Map** (`(map ...)`) → table/grid
  - **Boolean/flag** (`?`, `@f`) → toggle/checkbox
  - **Action** (union of tagged actions) → button set / action menu
  - **Complex** (nested structures) → card/detail view

**Mapping to visual forms:**
```
Text input:     @t, cord, @ta
Rich text:      marl, manx (Sail/HTML)
Form:           [field1=@t field2=@ud ...]  (named cell)
List/Feed:      (list item)                  (where item is uniform)
Table:          (map key value)
Toggle:         ?
Button set:     ?(action-a action-b action-c) (tagged union)
Card:           complex nested structure
Board:          (map [x=@ud y=@ud] piece)     (spatial map)
```

**Output:** For each mark, a visual form type + field schema.

**Estimated effort:** 4-6 hours.

---

### WP3: Scry-Path Interpretation

**What:** Parse `on-peek` to detect scry paths and infer data display type.

**Method:**
- Extract case labels from `?=` pattern matching on paths
- Parse path structure:
  - `/x/rumors` → plural noun → list/feed
  - `/x/chess/state` → state noun → current state card
  - `/x/blog/posts` → plural noun → list/feed
  - `/x/blog/post/123` → singular + ID → detail view
  - `/x/settings` → abstract noun → settings panel
- Classify by path semantics:
  - **Collection** (plural nouns: rumors, posts, items) → list/feed/table
  - **Singleton** (singular nouns: state, config, profile) → card/detail
  - **Detail** (path with ID parameter) → item detail view
  - **Graph** (path with relationship semantics) → chart/network

**Output:** For each `on-peek` case, a display type + data shape hint.

**Estimated effort:** 3-4 hours.

---

### WP4: Sail Template Detection

**What:** Detect inline Sail markup (`;div`, `;span`, etc.) in arm bodies.

**Method:**
- Scan arm bodies for Sail element patterns: `;tag`, `;tag=attr`, `;tag:"text"`
- Extract:
  - Element types (div, span, form, input, button, etc.)
  - Attribute patterns (style=, class=, id=)
  - Nesting depth
  - Content type (static text, dynamic interpolation with `{expr}`)
- Classify the Sail block:
  - **Form:** contains `;input`, `;button`, `;select`, `;textarea`
  - **Feed:** contains repeated `;div` or `;li` in a loop
  - **Card:** contains structured `;div` with headers and content
  - **Layout:** contains `;div` with style positioning

**Output:** For each arm containing Sail, a structural summary (element count, nesting, form/feed/card classification).

**Estimated effort:** 3-4 hours.

---

### WP5: Library Usage Detection

**What:** Detect usage of UI-relevant libraries (rudder, gossip, etc.) and infer UI patterns.

**Method:**
- Check imports (`/+` lines) for known libraries:
  - `rudder` → HTTP page steering (web UI with forms)
  - `gossip` → peer-to-peer data sharing (social/feed UI)
  - `pals` → social graph (friend/connection UI)
  - `markov` → text generation (content generation UI)
  - `default-agent` → standard Gall boilerplate
- Classify library implications:
  - `rudder` + `on-poke` handling `%handle-http-request` → form-based web UI
  - `gossip` + `on-watch` on `/~/gossip/source` → social feed
  - `pals` → friend/connection display

**Output:** For each file, a list of UI-relevant library signals.

**Estimated effort:** 1-2 hours.

---

### WP6: Visual Form Library

**What:** Define visual forms beyond rectangles, mapped from mark/scry/sail analysis.

**Forms to implement:**
1. **Text input** — bordered rectangle with placeholder text, cursor indicator
2. **Button set** — row of labeled buttons
3. **Feed/list** — vertical stack of compact items with dividers
4. **Card** — bordered box with title header and content area
5. **Form** — labeled field rows (label: [input])
6. **Table/grid** — rows × columns with headers
7. **Toggle** — on/off switch indicator
8. **Chart placeholder** — circular or rectangular area with "chart" label
9. **Navigation bar** — horizontal tab bar
10. **Status indicator** — colored dot with label

**Rendering:** Each form type has a distinct visual style (not just a rectangle with a different label). Color, shape, and internal structure differentiate forms.

**Estimated effort:** 4-6 hours.

---

### WP7: Integration & Testing

**What:** Wire all detection modules into the prototype pipeline and test on reference apps.

**Test cases:**
- **rumors:** on-poke with %handle-http-request (via rudder) → text input; on-peek at /x/rumors → feed; update-widget with Sail → card
- **blog:** on-poke with %blog-action → form; on-peek at /x/blog/posts → feed/list
- **astrolabe:** on-peek at /x/astrolabe/points → table; get-chart-data → chart; search-* → navigation bar
- **chess:** on-poke with %chess-agent-action → button set (game actions); on-peek at /x/chess/state → card (game board)

**Success criteria:**
- At least 3 apps have recognizable (not perfect, but recognizable) UI elements
- Form detection works for rudder-based apps
- Feed detection works for gossip-based apps
- Sail detection catches inline templates

**Estimated effort:** 3-4 hours.

---

## Total Estimated Effort

| Work Package | Hours | Dependencies |
|-------------|-------|--------------|
| WP1: Mark detection | 2-3 | None |
| WP2: Mark file analysis | 4-6 | WP1 |
| WP3: Scry-path interpretation | 3-4 | None |
| WP4: Sail template detection | 3-4 | None |
| WP5: Library usage detection | 1-2 | None |
| WP6: Visual form library | 4-6 | WP2, WP3, WP4 |
| WP7: Integration & testing | 3-4 | WP1-6 |
| **Total** | **20-29 hours** | |

## File Organization

```
simulations/
├── examples/
│   ├── hoon_ui_prototype.py          # v1 (existing)
│   ├── hoon_ui_prototype_v2.py       # v2 (new, enhanced pipeline)
│   ├── mark_analyzer.py              # WP1+WP2: mark detection & analysis
│   ├── scry_path_analyzer.py         # WP3: scry-path interpretation
│   └── sail_detector.py              # WP4: Sail template detection
├── output/
│   ├── prototype_YYYYMMDD_HHMMSS/    # v1 outputs (existing)
│   └── prototype_v2_YYYYMMDD_HHMMSS/ # v2 outputs (new)
└── ...

vault/Theory/Phase-0/
├── Phase-0.4-Prototype-v1-Report.md           # (existing)
├── Phase-0.4-Prototype-v2-Plan.md             # this document
├── Phase-0.4-Prototype-v2-Report.md           # post-execution report
├── Prototype-Comparison/                       # (existing)
│   ├── comparison.md
│   └── *.png
└── Prototype-v2-Comparison/                    # new, v2 comparison
    ├── comparison.md
    └── *.png
```

## Decision Points

### Pause and report if:
1. Mark file analysis reveals that marks are too heterogeneous to classify (e.g., every app has unique marks with no common patterns)
2. Scry paths don't follow predictable conventions (e.g., path structure varies wildly across apps)
3. Sail detection is too noisy (e.g., false positives from non-UI Sail usage)

### Pivot if:
1. Mark analysis shows that the data structure is always opaque (vase-wrapped) — means we can't infer form from mark alone, need to parse the actual type definition in the source
2. The `rudder` pattern is the dominant web UI pattern — focus exclusively on rudder page detection rather than general mark analysis

### Success looks like:
1. Rumors renders with an input field and feed (not rectangles)
2. Blog renders with a form and content list
3. Astrolabe renders with a search bar, data table, and chart placeholder
4. The visual output is recognizable as "a UI" even if not production-quality

## Relationship to Fallback Research Options

This work implements **Approach 4 (API surface extraction)** from the Fallback Research Options. It's the highest-priority approach and the most directly relevant to the Hoon substrate.

If WP2 (mark file analysis) succeeds, it also touches **Approach 2 (type signatures)** — mark files define types, and type structure maps to visual forms.

The work does NOT implement approaches 1 (linguistic), 3 (graph), 5 (I/O), 6 (entropy), or 7 (phenomenological). Those remain available for Phase 0.5 if needed.

## Files

- This plan: `vault/Theory/Phase-0/Phase-0.4-Prototype-v2-Plan.md`
- v1 prototype: `simulations/examples/hoon_ui_prototype.py`
- v2 prototype (to create): `simulations/examples/hoon_ui_prototype_v2.py`
