# Phase 0 → Phase 1: Decision Point

**Date:** 2026-05-20
**Status:** Decision — ready for review
**Previous:** Phase 0.5 (Streams A, B, Entropy, C complete)

## Where We Are

Phase 0 foundational research is complete. Five sub-phases delivered:

| Phase | Result |
|-------|--------|
| 0.1 | Optical metaphor formalized, simulation framework |
| 0.2 | LCARS principles extracted, 474 images analyzed |
| 0.3 | Hoon AST + Nock analysis, orthogonality discovered |
| 0.4 | Orthogonality universal, 2D fingerprint predictive |
| 0.5 | Semantic inference validated, compositional architecture confirmed |

The theory has a solid empirical foundation, a working prototype, and a clear architecture.

## What Phase 0.5 Established

**The three-layer framework:**
1. Structural universals (optics + kinetics) — universal, language-independent
2. Semantic layers — language-specific (marks, types, names, API surface)
3. Compositional architecture — structure constrains, semantics selects

**Key empirical results:**
- Orthogonality: r < 0.05 across 4 languages, 44,648 files
- Within-language prediction: Python r=0.81, JavaScript r=0.64
- Compositional model: r=0.90 for JavaScript (structural + linguistic)
- Chess board generated from code structure alone

**The MITNEA boundary is empirically calibrated.** We know what structural inference can and can't do.

## The Path Forward

### Phase 1: Applied Implementation (Hoon)

**Target:** Build a working imperative UI generator for Urbit/Hoon.

**Why Hoon first:**
- Type system provides structurally explicit semantics (marks, scry paths)
- The prototype v3 already generates recognizable layouts
- The MITNEA boundary is narrowest for Hoon (most inference, least annotation)
- Urbit's constrained ecosystem makes validation tractable

**What Phase 1 would deliver:**
- A Gall agent that takes Hoon source code and produces LCARS-inspired layouts
- Mark-aware rendering: chess boards, forms, feeds, buttons from type definitions
- Scry-path-driven display: data visualization from API surface analysis
- Real-time: layouts update as code changes

**Estimated effort:** 2–4 weeks

**Success criteria:**
- 3+ reference apps produce recognizable, usable UIs
- Layouts are generated imperatively (no Sail templates, no CSS)
- The system works on a running Urbit ship

### Phase 2: Cross-Language Generalization

**Target:** Extend to Python, JavaScript, and/or Rust.

**Why not first:**
- Python/JS lack structurally explicit semantics (no mark system)
- Semantic inference requires framework-specific modules (Flask ≠ Django ≠ Express)
- The MITNEA boundary is wider (more annotation needed)
- The fallback approaches (linguistic, API surface, types) are language-specific

**What Phase 2 would deliver:**
- Python module: Flask/Django route → UI layout
- JavaScript module: React component tree → UI layout
- Rust module: iced/egui widget tree → UI layout

**Dependencies:**
- Phase 1 must demonstrate the architecture works on Hoon
- Fallback approaches (Approach 4: API surface, Approach 1: Linguistic) must be extended per language
- Language-specific semantic extraction modules need to be built

**Estimated effort:** 4–8 weeks per language

### Phase 0.6 (if needed): Additional Research

**When to pursue:**
- If Phase 1 reveals that the compositional architecture has fundamental gaps
- If a third structural dimension is discovered during implementation
- If the MITNEA boundary is wider than expected (more annotation needed than anticipated)

**What it would cover:**
- Approach 3 (Graph centrality) — dependency graph analysis
- Approach 5 (I/O analysis) — data flow tracking
- Further entropy investigation — different entropy measures
- Phenomenological operationalization — Badiou's transcendental formalized

**Estimated effort:** 1–2 weeks

## Decision Criteria

### Proceed to Phase 1 if:
- ✅ The compositional architecture is validated (r=0.90 for JS)
- ✅ The prototype generates recognizable UIs (chess board, forms, buttons)
- ✅ The MITNEA boundary is empirically calibrated
- ✅ Hoon's type system provides sufficient semantic signals

**Verdict: All criteria met. Recommend proceeding.**

### Delay Phase 1 if:
- ❌ The prototype can't produce recognizable UIs (it can — chess board is 6/6)
- ❌ The compositional architecture doesn't work (it does — r=0.90)
- ❌ MITNEA requires too much annotation (it doesn't — type structure handles most cases)

### Pivot to theoretical contribution if:
- The empirical results are publishable on their own (orthogonality finding, 2D fingerprint)
- Resources don't allow applied implementation
- The project's priority shifts from building to publishing

## Recommendation

**Proceed to Phase 1 (Hoon applied implementation).**

The foundation is solid. The architecture is validated. The prototype demonstrates feasibility. Hoon's type system is the right first target — it has the narrowest MITNEA boundary and the most structurally explicit semantics.

Phase 2 (cross-language) follows Phase 1, using the fallback approaches catalogued in the Phase 0.5 plan. Each language gets its own semantic extraction module, but they all share the same structural universals and compositional architecture.

Phase 0.6 (additional research) is available if needed but shouldn't block Phase 1.

## Files

- Theory synthesis: `vault/Theory/Phase-0/Phase-0-Synthesis.md` (this document's companion)
- This document: `vault/Theory/Phase-0/Phase-1-Plan.md`
- Fallback approaches: `vault/Theory/Phase-0/Fallback-Research-Options-Semantic-Inference.md`
- Phase 0.5 plan: `vault/Theory/Phase-0/Phase-0.5-Semantic-Inference-Plan.md`
- MITNEA calibration: `vault/Theory/Phase-0/Phase-0.5-MITNEA-Calibration.md`
