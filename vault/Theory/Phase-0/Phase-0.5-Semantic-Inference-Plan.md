# Phase 0.5: Semantic Inference — PLAN

**Date:** 2026-04-30
**Status:** Planned — decision gate met
**Previous phase:** 0.4 (Complete) — structural dimensions characterized, prototype v2 working
**Scope:** 3-5 days, focused on extending semantic inference from code structure

## Decision Gate: Met

The Phase 0.4 fallback document defined three conditions for pursuing Phase 0.5:

1. ✅ **Phase C shows codebase-level structural analysis has predictive value** — Python r=0.81, JS r=0.64. The container constraint is tight enough.
2. ✅ **Applied phase needs semantic inference** — prototype v2 confirms the gap: spatial assignment works (7/10), visual form doesn't (2-4/10). Mark/scry detection helps but isn't sufficient alone.
3. ✅ **Resources/priorities allow** — prototype v2 proves the approach is tractable. 3 modules built in one session.

## What Phase 0.4 Established

**The structural foundation (complete):**
- Two universal, independent dimensions: organizational and computational
- 2D fingerprint predicts UI characteristics within languages
- No third structural dimension found

**The semantic gap (defined):**
- Structure constrains the container (layout, hierarchy, density)
- Semantics must provide the content (what the UI shows and does)
- The prototype v2 proves that mark/scry/library detection helps but doesn't close the gap

**What the prototype v2 achieved:**
- Mark detection: blog-action, chess-agent-action, handle-http-request → correct visual forms
- Scry path interpretation: `%rumors` → feed, `%game` → board, `%md` → card
- Library detection: rudder → form, gossip → social feed
- Visual form differentiation: 10 distinct forms, not just rectangles

**What the prototype v2 didn't achieve:**
- Chess board doesn't render as an 8×8 grid (form type is right, visual rendering isn't specific)
- Blog editor is invisible (Sail-driven, excluded from scope)
- No text input forms triggered (no simple text marks detected)
- Library signals propagate too broadly (per-file, not per-arm)

## Phase 0.5 Scope

Three work streams, pursued in priority order. Each stream produces standalone results that contribute to the compositional architecture.

### Stream A: Deepen Hoon Semantic Inference (extends prototype v2)

**Goal:** Close the gap between "correct visual form type" and "recognizable UI element."

**Work packages:**

**A1. Mark file type extraction**
- Parse `mar/*.hoon` to extract actual type definitions, not just pattern matching
- Map Hoon types to visual field schemas: `@t` → text input, `(list item)` → feed, `(map [x y] piece)` → board
- Priority marks: chess moves, blog-action variants, rumor types
- **Effort:** 4-6 hours
- **Deliverable:** `mark_type_extractor.py` module, updated mark_analyzer.py

**A2. Chess board rendering**
- Detect `(map [file=@ud rank=@ud] piece)` type from chess mark files
- Render 8×8 grid with alternating colors, piece indicators
- This is the litmus test: can structural analysis produce a specific, recognizable visual form?
- **Effort:** 2-3 hours
- **Deliverable:** Board form with chess-specific rendering in prototype v3

**A3. Per-arm library detection**
- Check arm body for actual library usage, not just imports
- `on-poke` that calls `steer:rudder` → form; `on-poke` that doesn't → card
- Reduces false positives (gora's rudder import shouldn't make on-save a form)
- **Effort:** 2-3 hours
- **Deliverable:** Updated resolve_visual_form with arm-level library signals

**A4. Full reference app run with fixes**
- Run prototype v3 on all 10 reference apps with A1-A3 fixes
- Generate comparison v3 against actual UI screenshots
- **Effort:** 2-3 hours
- **Deliverable:** Prototype-v3-Comparison directory, v3 report

**Stream A total: 10-15 hours**

---

### Stream B: Extend to Python/JavaScript (cross-language semantic inference)

**Goal:** Test whether semantic inference approaches work on non-Hoon languages.

**Work packages:**

**B1. Linguistic analysis of identifiers (Approach 1)**
- Tokenize function/variable names across Python/JS corpus
- Classify tokens into semantic categories: spatial, interactive, display, data, navigation, state
- Test: does token category density predict UI presence within language?
- **Effort:** 4-6 hours
- **Deliverable:** `linguistic_analyzer.py`, Phase-0.5-Linguistic-Report.md

**B2. Python API surface extraction (Approach 4)**
- Detect Flask/Django/FastAPI route decorators and their HTTP methods
- Classify: GET routes → display, POST routes → input/action, WebSocket → live
- Map route structure to UI element types
- **Effort:** 3-4 hours
- **Deliverable:** `python_api_surface.py`, integration with predictive_analysis.py

**B3. TypeScript type analysis (Approach 2)**
- Extract type annotations from TypeScript files
- Map type patterns to UI archetypes: `(Event) → State` → event handler, `() → Html` → render
- Test on cal.com, affine, nocodb (large TS codebases)
- **Effort:** 3-4 hours
- **Deliverable:** `ts_type_analyzer.py`, Phase-0.5-Type-Report.md

**B4. Compositional architecture test (Approach 8)**
- Combine Stage 1 (structural fingerprint from Phase C) with Stage 2 (semantic from B1-B3)
- Test: does the combined model predict UI characteristics better than either alone?
- **Effort:** 2-3 hours
- **Deliverable:** Phase-0.5-Compositional-Report.md

**Stream B total: 12-17 hours**

---

### Stream C: Theoretical Synthesis

**Goal:** Formalize the findings into a coherent framework.

**Work packages:**

**C1. State of the Theory document**
- Tie together Phase 0.1-0.5 findings
- Define the optical metaphor's scope and limits
- Formalize the compositional architecture: structure → container, semantics → content
- State what the theory can and can't predict
- **Effort:** 3-4 hours
- **Deliverable:** `Phase-0-Synthesis.md` or `Toward-a-Theory-of-Imperative-Interfaces.md`

**C2. Decision point: Phase 1 or further research**
- Based on Phase 0.5 results, define the path forward:
  - If semantic inference works: Phase 1 (applied implementation)
  - If it partially works: continue Phase 0.5 with remaining approaches
  - If it doesn't work: document the limits, publish what we have
- **Effort:** 1-2 hours
- **Deliverable:** Phase-1-Plan.md or Phase-0.5-Continuation-Plan.md

**Stream C total: 4-6 hours**

---

## Total Effort

| Stream | Hours | Priority |
|--------|-------|----------|
| A: Deepen Hoon inference | 10-15 | First |
| B: Extend to Python/JS | 12-17 | Second (parallel with A if resources allow) |
| C: Theoretical synthesis | 4-6 | After A+B |
| **Total** | **26-38 hours** | **~1 week** |

## Success Criteria

### Minimum (Phase 0.5 is worth doing if):
- At least one app (chess) renders with a recognizable specific visual form (8×8 grid)
- Linguistic analysis shows that name categories predict UI presence within language (r > 0.3)
- Compositional model (structure + semantics) beats either alone

### Target (Phase 0.5 is a success if):
- 3+ reference apps have recognizable UI elements (not just correct form types)
- Python API surface extraction works on Flask/Django apps
- The compositional architecture is validated empirically

### Stretch (Phase 0.5 is a breakthrough if):
- The prototype generates a layout that a human could mistake for a real UI
- Cross-language semantic inference works (not just within-language)
- A third dimension is found in the semantic layer (not structural)

## File Organization

```
vault/Theory/Phase-0/
├── Phase-0.5-Semantic-Inference-Plan.md     # this document
├── Phase-0.5-Hoon-Deep-Dive-Report.md       # Stream A results
├── Phase-0.5-Linguistic-Report.md           # Stream B1 results
├── Phase-0.5-Type-Report.md                 # Stream B3 results
├── Phase-0.5-Compositional-Report.md        # Stream B4 results
├── Phase-0-Synthesis.md                     # Stream C1 results
└── ...

simulations/examples/
├── mark_type_extractor.py                   # Stream A1
├── linguistic_analyzer.py                   # Stream B1
├── python_api_surface.py                    # Stream B2
├── ts_type_analyzer.py                      # Stream B3
├── hoon_ui_prototype_v3.py                  # Stream A4
└── ...

simulations/output/
└── prototype_v3_YYYYMMDD_HHMMSS/            # Stream A4 output
```

## Relationship to Existing Work

- **Stream A** extends the prototype v2 (already working, just needs depth)
- **Stream B** tests the fallback approaches that were catalogued but not implemented
- **Stream C** synthesizes everything into a coherent theoretical contribution

This is the last research phase before the applied phase. If Phase 0.5 succeeds, Phase 1 is implementation. If it partially succeeds, we know exactly what's missing. If it fails, we have a complete empirical record of what structural analysis can and can't do.

## Files

- This plan: `vault/Theory/Phase-0/Phase-0.5-Semantic-Inference-Plan.md`
- Fallback catalog: `vault/Theory/Phase-0/Fallback-Research-Options-Semantic-Inference.md`
- Cogitations: `vault/Theory/Phase-0/Phase-0.4-Cogitations-Structure-Semantics-Gap.md`
- Prototype v2: `simulations/examples/hoon_ui_prototype_v2.py`
