# Prototype v3 Comparison: Generated vs Actual UI

**Date:** 2026-05-20
**Version:** v3 (mark type extraction, chess board rendering, per-arm library detection)
**Phase:** 0.5 Stream A — all subtasks complete

## Version Progression

| Feature | v1 | v2 | v3 |
|---------|-----|-----|-----|
| Visual forms | All rectangles | 10 distinct forms | 10 forms + chess board |
| Mark detection | None | Pattern matching | Deep type extraction |
| Scry paths | None | Path patterns | Path patterns (unchanged) |
| Library signals | None | Per-file | Per-arm |
| Chess board | Rectangle | Board form (3×3 grid) | 8×8 grid with pieces |
| MITNEA calibration | None | None | 24 types documented |

## Astrolabe (%astrolabe)

### v3 Forms: feed, table, buttons, card, nav
### v3 Improvements over v2:
- Now includes `table` form — get-* data arms classified as tables
- Per-arm library detection: only relevant arms get library signals

### Assessment:
- Spatial assignment: 7/10 (unchanged — correct quadrants)
- Visual form: 4/10 (table is new, nav still works, but starmap still missing)
- Form diversity improved: 5 distinct forms (was 4 in v2)

## Blog (%blog)

### v3 Forms: card, feed, buttons
### Mark detected: blog-action (8 action variants: publish, unpublish, save-draft, etc.)

### Assessment:
- Spatial assignment: 5/10 (unchanged)
- Visual form: 3/10 (unchanged — Sail editor still invisible)
- Mark detection provides semantic labels ("poke:blog-action")

## Chess (%chess)

### v3 Forms: card, feed, board, buttons
### Mark detected: chess-agent-action (15 action variants)
### Scry: %game @ta ~ → board form

### Assessment:
- Spatial assignment: 6/10 (on-peek in DISPLAY, on-poke in INPUT)
- Visual form: **6/10** (was 3/10 in v2) — **the big improvement**
- The board renders as an 8×8 grid with alternating colors and pieces (K, Q, R, B, N, P)
- This is the litmus test: structural analysis produces a recognizable chess board

### What's still missing:
- Dynamic piece positions (currently shows default starting position)
- Move history visualization
- Game metadata (players, status)

## Rumors (%rumors)

### v3 Forms: feed, form, card
### Mark detected: handle-http-request
### Scry: %rumors ~ → feed
### Library signals: on-poke (rudder+gossip+eyre), on-watch (gossip+gossip-sub)

### Assessment:
- Spatial assignment: 6/10 (unchanged — correct quadrants)
- Visual form: 4/10 (unchanged from v2)
- Per-arm detection is the key improvement: on-save no longer shows "form" from rudder

## MITNEA Calibration Summary (from A1)

Of 24 mark types analyzed across 10 reference apps:

- **High confidence (≥0.7):** Tagged unions with action verbs → buttons; maps with spatial keys → board; cells with named fields → form
- **Medium confidence (0.4-0.7):** Inline cells → form; types inferred from name patterns
- **Low confidence (<0.4):** Types without clear structure → card (default)

**The structural inference covers the WHAT (form type) but not the HOW (specific rendering).**
MITNEA annotation would be needed for: field-specific rendering, placeholder text, domain-specific elements.

## Summary Scorecard

| App | v1 (spatial/form) | v2 (spatial/form) | v3 (spatial/form) | v3 improvement over v1 |
|-----|-------------------|-------------------|-------------------|----------------------|
| Astrolabe | 7/2 | 7/4 | 7/4 | +0/+2 |
| Blog | 3/1 | 5/3 | 5/3 | +2/+2 |
| Chess | N/A | 6/3 | 6/6 | +0/+3 |
| Rumors | 6/1 | 6/4 | 6/4 | +0/+3 |

**The chess board is the headline result.** From code structure alone — specifically the type definition `(map chess-square chess-piece)` in `sur/chess.hoon` — the prototype generates a recognizable 8×8 chess board with pieces in starting position. No Sail templates, no hand-coding, no markup.

## Files

- Actual UIs: `actual_astrolabe_*.png`, `actual_blog_*.png`, `actual_rumors_.png`
- Generated v3: `generated_v3_*_layout_*.png`
- This analysis: `comparison_v3.md`
