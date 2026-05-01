# Phase 0.4 Prototype v2: Mark-Aware Rendering — COMPLETE

**Date:** 2026-04-30
**Status:** Working prototype
**Output:** `simulations/output/prototype_v2_20260430_185923/`

## What Changed from v1

**v1:** All arms rendered as identical rectangles. Labels show arm names (on-poke, on-peek).

**v2:** Arms rendered with distinct visual forms based on mark analysis, scry path interpretation, and library detection. Labels show semantic info ("poke:blog-action", "peek:%game @ta ~").

## Pipeline

```
source → arms → classify → detect_marks → detect_scry_paths → detect_libraries
       → map_to_visual_forms → quadrant → size → render(forms)
```

All signals from code structure — types, paths, imports. No markup parsing.

## Modules Built

1. **mark_analyzer.py** (WP1+WP2): Detects marks in on-poke, analyzes mar/*.hoon files, maps data structures to visual forms
2. **scry_path_analyzer.py** (WP3): Interprets on-peek paths, classifies collection vs singleton vs detail
3. **hoon_ui_prototype_v2.py** (WP6+WP7): Integrates all modules, 10 visual form types, form-specific rendering

## Results

### 10 reference apps analyzed

| App | Arms | v1 forms | v2 forms | Marks detected | Libraries |
|-----|------|----------|----------|----------------|-----------|
| astrolabe | 35 | rectangles | buttons, card, feed, nav | — | default-agent |
| blog | 10 | rectangles | buttons, card, feed | blog-action | default-agent |
| chess | 18 | rectangles | buttons, card, feed | chess-agent-action | pals |
| gora | 16 | rectangles | form, card, feed | handle-http-request | rudder, gossip, eyre |
| Board | 10 | rectangles | form | handle-http-request | — |
| albums | 12 | rectangles | buttons, card, feed | albums-action | — |
| fund | 24 | rectangles | form | — | — |
| hits | 10 | rectangles | feed | — | — |
| radio | 19 | rectangles | buttons, card, feed | radio-action | — |
| suite | 10 | rectangles | form | handle-http-request | — |

### Mark detection results

- **blog-action** → buttons (conf=0.80) ✓
- **chess-agent-action** → buttons (conf=0.80) ✓
- **handle-http-request** → form (conf=0.90) ✓ — detected in gora, Board, suite
- **albums-action** → buttons ✓
- **radio-action** → buttons ✓

### Scry path results

- blog: `%md ^` → card (markdown content)
- chess: `%game @ta ~` → card (game state by ID)
- gora: `%slam ~` → card
- astrolabe: `%nop ~` → card

### Library signal results

- **gora:** rudder + gossip + gossip-sub + eyre → web form + social feed
- **chess:** pals → social graph signal
- All apps: default-agent (boilerplate, low signal)

### Visual form distribution

| Form | v1 count | v2 count | Description |
|------|----------|----------|-------------|
| rectangle | 100% | 0% | No longer used |
| card | — | 62% | Default (header + content) |
| buttons | — | 11% | Action marks (poke handlers) |
| feed | — | 15% | Subscriptions, list data |
| form | — | 8% | HTTP request handlers (rudder) |
| nav | — | 3% | Search arms |
| input | — | 0% | Text input (not yet triggered) |
| table | — | 0% | Map data (not yet triggered) |
| board | — | 0% | Game state (not yet triggered) |
| chart | — | 0% | Chart data (not yet triggered) |

## What Works

1. **Mark detection is functional.** Action marks (blog-action, chess-agent-action) correctly map to button sets. HTTP marks (handle-http-request) correctly map to forms.

2. **Library detection adds signal.** Gora's rudder+gossip combination correctly signals web form + social feed patterns.

3. **Form differentiation is visible.** The rendered layouts show distinct visual forms — buttons, feed lines, form fields — not just rectangles.

4. **Labels are semantic.** "poke:blog-action" tells the user what the element does. "on-poke" told them nothing.

## What's Missing

1. **Mark files are not being parsed deeply enough.** The mar/ directory analysis finds files but doesn't always extract type structure. Many marks show as "unknown" data type.

2. **Scry path classification is too conservative.** Most paths map to "card" (generic display). The plural-noun heuristic needs more path examples to calibrate.

3. **Board and chart forms not triggered.** Chess has `%game` scry path but it maps to "card" not "board". The path-to-form mapping needs chess-specific patterns.

4. **Input form not triggered.** No app produced an "input" form. The text-type detection in mark analysis needs to fire for simple text marks.

5. **Library signals are too broad.** When gora imports rudder, ALL arms inherit the form signal. Library detection should be per-arm (check if the arm actually uses the library), not per-file.

## Next Steps

1. **Deeper mark file parsing** — extract actual type definitions from mar/*.hoon, not just pattern matching
2. **Chess-specific scry patterns** — `%game` → board, not card
3. **Per-arm library detection** — check arm body for library usage, not just imports
4. **More mark visual forms** — input (text marks), table (map marks), chart (spatial data)

## Files

- Mark analyzer: `simulations/examples/mark_analyzer.py`
- Scry analyzer: `simulations/examples/scry_path_analyzer.py`
- V2 prototype: `simulations/examples/hoon_ui_prototype_v2.py`
- Output: `simulations/output/prototype_v2_20260430_185923/`
- This report: `vault/Theory/Phase-0/Phase-0.4-Prototype-v2-Report.md`
