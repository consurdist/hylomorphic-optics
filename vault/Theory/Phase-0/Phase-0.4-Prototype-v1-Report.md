# Phase 0.4 Prototype: Hoon UI Generator — v1

**Date:** 2026-04-30
**Status:** First working prototype
**Output:** `simulations/output/prototype_20260430_181411/`

## What It Does

Generates LCARS-inspired UI layouts from Hoon source code. Purely imperative — no hand-coded layouts.

**Pipeline:**
1. Parse Hoon file → extract arm definitions
2. Classify arms semantically (lifecycle, data, action, navigation, subscription, rendering, utility)
3. Detect API surface (poke marks, peek paths, JSON output)
4. Assign arms to quadrants by UI role
5. Size elements by structural significance
6. Render as LCARS-style layout image

## Corpus

10 reference apps from Phase 0.3 corpus:

| App | Arms | Categories | Quadrants filled |
|-----|------|------------|-----------------|
| astrolabe | 35 | 7 (data, navigation, rendering, action, subscription, lifecycle, utility) | 4/4 |
| chess | 18 | 5 | 3/4 |
| radio | 19 | 5 | 3/4 |
| gora | 16 | 5 | 3/4 |
| albums | 12 | 5 | 3/4 |
| blog | 10 | 4 | 3/4 |
| Board | 10 | 4 | 3/4 |
| hits | 10 | 4 | 3/4 |
| suite | 10 | 4 | 3/4 |
| fund | 24 | 1 (utility) | 1/4 |

Also generated 32 layouts from MCP/groundwire/base desk infrastructure files.

## Astrolabe Detail

The richest example — 35 arms across all 4 quadrants:

- **Q0 (NAV):** `search-opoints`, `search-opoints-patp`, `search-opoints-sigil` — ship search
- **Q1 (DISPLAY):** `get-point`, `get-chart-data`, `ug-handler-card`, `read-doc` — data display (10 arms)
- **Q2 (INPUT):** `on-poke`, `put-in-fropoints`, `put-in-spawn-mip`, `run-spawned-points` — actions
- **Q3 (LIVE):** `on-watch`, `on-agent`, `on-leave` — subscriptions

This matches the actual astrolabe UI: a star map with search, point details, and live updates.

## What Works

1. **Semantic classification is functional.** Pattern-based arm classification correctly identifies get-* as data, put-*/run-* as action, search-* as navigation, *-card as rendering.

2. **API surface detection adds signal.** `on-poke` and `on-peek` are correctly identified via API surface patterns and boosted in significance.

3. **Quadrant assignment is meaningful.** Arms naturally cluster into functional groups that correspond to UI regions.

4. **Layout generation is purely imperative.** No hand-coded layouts. The spatial arrangement emerges entirely from arm names, categories, and structural significance.

## What's Missing

1. **Arm body analysis.** The prototype only looks at arm names and standard lifecycle classification. It doesn't parse arm bodies to detect Sail templates, HTTP handlers, or JSON encoding patterns. The Phase 0.3 POC gap analysis identified this as the key missing piece.

2. **Mark-aware rendering.** `on-poke` accepting `%chess-agent-action` should render differently than `on-poke` accepting `%blog-action`. The prototype treats all poke handlers identically.

3. **Scry path interpretation.** `on-peek` at `%x /chess/state` should render as a game board. `on-peek` at `%x /blog/posts` should render as a feed. The prototype treats all peek handlers identically.

4. **Visual form selection.** The prototype uses generic rectangles. It doesn't select appropriate visual forms (editor, map, feed, card) based on semantic content.

5. **Companion file integration.** The prototype analyzes one file at a time. A real app spans multiple files (app, lib, sur, mar). The layout should integrate the full codebase.

## Next Steps

1. **Enhanced arm body analysis** — parse arm bodies for Sail templates, HTTP bindings, JSON patterns
2. **Mark-aware rendering** — classify poke marks and render appropriate input forms
3. **Scry path interpretation** — classify peek paths and render appropriate data displays
4. **Visual form library** — beyond rectangles: editors, feeds, cards, maps, charts
5. **Multi-file integration** — aggregate arm profiles across the full codebase

## Files

- Generator: `simulations/examples/hoon_ui_prototype.py`
- Output: `simulations/output/prototype_20260430_181411/`
  - 10 reference app layouts (PNG)
  - 10 reference app metadata (JSON)
  - 32 infrastructure layouts (PNG)
- This report: `vault/Theory/Phase-0/Phase-0.4-Prototype-v1-Report.md`
