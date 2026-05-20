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
- **MITNEA calibration:** For each mark, document whether the type extraction succeeds without annotation. Marks where inference fails define the MITNEA boundary.
- **Effort:** 4-6 hours
- **Deliverable:** `mark_type_extractor.py` module, updated mark_analyzer.py, MITNEA boundary notes

**A2. Chess board rendering**
- Detect `(map [file=@ud rank=@ud] piece)` type from chess mark files
- Render 8×8 grid with alternating colors, piece indicators
- This is the litmus test: can structural analysis produce a specific, recognizable visual form?
- **MITNEA calibration:** If the board renders from type alone, no annotation needed. If it requires knowing "chess = 8×8 grid", that knowledge is MITNEA.
- **Effort:** 2-3 hours
- **Deliverable:** Board form with chess-specific rendering in prototype v3

**A3. Per-arm library detection**
- Check arm body for actual library usage, not just imports
- `on-poke` that calls `steer:rudder` → form; `on-poke` that doesn't → card
- Reduces false positives (gora's rudder import shouldn't make on-save a form)
- **MITNEA calibration:** Library signals are structural (imports are code). But knowing "rudder = web forms" is domain knowledge. Document where the structural signal ends and the domain assumption begins.
- **Effort:** 2-3 hours
- **Deliverable:** Updated resolve_visual_form with arm-level library signals

**A4. Full reference app run with fixes**
- Run prototype v3 on all 10 reference apps with A1-A3 fixes
- Generate comparison v3 against actual UI screenshots
- **MITNEA calibration:** For each app, document which visual elements were inferred from structure alone and which required external knowledge (mark types, domain conventions). This defines per-app MITNEA requirements.
- **Effort:** 2-3 hours
- **Deliverable:** Prototype-v3-Comparison directory, v3 report, MITNEA calibration table

**Stream A total: 10-15 hours**

---

### Stream B: Extend to Python/JavaScript (cross-language semantic inference)

**Goal:** Test whether semantic inference approaches work on non-Hoon languages.

**Work packages:**

**B1. Linguistic analysis of identifiers (Approach 1)**
- Tokenize function/variable names across Python/JS corpus
- Classify tokens into semantic categories: spatial, interactive, display, data, navigation, state
- Test: does token category density predict UI presence within language?
- **MITNEA calibration:** If name-based classification works, no annotation needed. If it fails on poorly-named code (x, tmp, process_data), that's a MITNEA boundary — annotation would help where naming conventions fail.
- **Effort:** 4-6 hours
- **Deliverable:** `linguistic_analyzer.py`, Phase-0.5-Linguistic-Report.md

**B2. Python API surface extraction (Approach 4)**
- Detect Flask/Django/FastAPI route decorators and their HTTP methods
- Classify: GET routes → display, POST routes → input/action, WebSocket → live
- Map route structure to UI element types
- **MITNEA calibration:** Route decorators are structural (they're code). But knowing that `@app.route('/posts')` is a "feed" requires domain knowledge of REST conventions. Document this boundary.
- **Effort:** 3-4 hours
- **Deliverable:** `python_api_surface.py`, integration with predictive_analysis.py

**B3. TypeScript type analysis (Approach 2)**
- Extract type annotations from TypeScript files
- Map type patterns to UI archetypes: `(Event) → State` → event handler, `() → Html` → render
- Test on cal.com, affine, nocodb (large TS codebases)
- **MITNEA calibration:** TypeScript types are structural (they're in the code). But the mapping from type patterns to UI forms requires domain knowledge. Document which mappings succeed from structure alone.
- **Effort:** 3-4 hours
- **Deliverable:** `ts_type_analyzer.py`, Phase-0.5-Type-Report.md

**B4. Compositional architecture test (Approach 8)**
- Combine Stage 1 (structural fingerprint from Phase C) with Stage 2 (semantic from B1-B3)
- Test: does the combined model predict UI characteristics better than either alone?
- **MITNEA calibration:** The compositional model defines a MITNEA framework — Stage 1 requires no annotation (structural), Stage 2 may require annotation where semantic inference fails. Document the combined MITNEA requirements.
- **Effort:** 2-3 hours
- **Deliverable:** Phase-0.5-Compositional-Report.md

**Stream B total: 12-17 hours**

---

### Entropy Phase: Information-Theoretic Analysis (Approach 6)

**Goal:** Test whether information-theoretic measures of code capture semantic weight independent of naming, types, and framework patterns.

**Why here (after A+B, before C):** Streams A and B test deterministic semantic inference (marks, names, types). The entropy approach is statistical and framework-independent. If it works, it's the most generalizable finding. If it doesn't, we know that from the data before synthesizing.

**Why it matters:** Entropy is the only approach that's truly language-agnostic and framework-independent. It doesn't rely on naming conventions (approach 1), type systems (approach 2), or framework patterns (approach 4). If entropy captures semantic information, it would be the holy grail — a universal signal that works everywhere without domain knowledge.

**Computational kinetics connection:** Entropy of operational distributions (branch entropy, loop entropy, call entropy) is a natural extension of the computational kinetics dimension. Instead of measuring MEAN density (what we do now), entropy measures DISTRIBUTION SHAPE — how unevenly operations are distributed across code. A file with 50% branches in one function has different entropy than a file with branches evenly distributed, even if the mean is the same.

**Work packages:**

**E1. Token entropy analysis**
- Compute Shannon entropy of token distributions within files
- Test: does token entropy predict UI properties independent of org/comp density?
- **MITNEA calibration:** Entropy is purely structural — it requires no domain knowledge. If it predicts UI properties, that's inference without any annotation.
- **Effort:** 2-3 hours
- **Deliverable:** `entropy_analyzer.py`, initial entropy results

**E2. Operational entropy analysis**
- Compute entropy of branch, loop, call, and arithmetic distributions
- Test: does operational distribution SHAPE (not just mean density) predict UI characteristics?
- **Computational kinetics extension:** This extends the kinetics dimension from mean density to distribution entropy
- **Effort:** 2-3 hours
- **Deliverable:** Operational entropy results, kinetics dimension refinement

**E3. Kolmogorov complexity proxy**
- Use compression ratio as a proxy for Kolmogorov complexity
- Test: does compressibility predict UI properties? (Simple UIs → compressible code?)
- **Effort:** 1-2 hours
- **Deliverable:** Compression ratio analysis

**E4. Entropy vs structure vs semantics comparison**
- Compare predictive value of entropy vs structural dimensions vs semantic signals
- Test: does entropy add signal beyond what structure and semantics provide?
- **Effort:** 1-2 hours
- **Deliverable:** Phase-0.5-Entropy-Report.md

**Entropy phase total: 6-10 hours**

---

### Stream C: Theoretical Synthesis

**Goal:** Formalize the findings into a coherent framework. Includes MITNEA formalization.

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

## Execution Sequence

1. **Stream A** (Hoon deepening) — first, extends existing prototype
2. **Stream B** (Python/JS extension) — parallel with A if resources allow
3. **Entropy Phase** (information-theoretic) — after A+B, before synthesis. Tests the most generalizable approach
4. **Stream C** (synthesis) — last, integrates all findings into coherent framework including MITNEA formalization

## Total Effort

| Stream | Hours | Priority |
|--------|-------|----------|
| A: Deepen Hoon inference | 10-15 | First |
| B: Extend to Python/JS | 12-17 | Second (parallel with A) |
| Entropy: Information-theoretic | 6-10 | Third (after A+B) |
| C: Theoretical synthesis | 4-6 | Last |
| **Total** | **32-48 hours** | **~1-1.5 weeks** |

## Success Criteria

### Minimum (Phase 0.5 is worth doing if):
- At least one app (chess) renders with a recognizable specific visual form (8×8 grid)
- Linguistic analysis shows that name categories predict UI presence within language (r > 0.3)
- Compositional model (structure + semantics) beats either alone

### Target (Phase 0.5 is a success if):
- 3+ reference apps have recognizable UI elements (not just correct form types)
```
## File Organization

simulations/examples/
├── mark_type_extractor.py                   # Stream A1
├── linguistic_analyzer.py                   # Stream B1
├── python_api_surface.py                    # Stream B2
├── ts_type_analyzer.py                      # Stream B3
├── entropy_analyzer.py                      # Entropy Phase
├── hoon_ui_prototype_v3.py                  # Stream A4
└── ...
```

```
vault/Theory/Phase-0/
├── Phase-0.5-Semantic-Inference-Plan.md     # this document
├── Phase-0.5-Hoon-Deep-Dive-Report.md       # Stream A results
├── Phase-0.5-Linguistic-Report.md           # Stream B1 results
├── Phase-0.5-Type-Report.md                 # Stream B3 results
├── Phase-0.5-Entropy-Report.md              # Entropy phase results
├── Phase-0.5-Compositional-Report.md        # Stream B4 results
├── Phase-0.5-MITNEA-Calibration.md          # MITNEA boundary documentation
├── Phase-0-Synthesis.md                     # Stream C results
└── ...
```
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
