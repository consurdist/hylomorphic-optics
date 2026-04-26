# Phase 0.3 C: POC Methodology Note

**Date:** 2026-04-25
**Status:** Methodology divergence documented

## The Divergence

Two versions of the proof of concept were produced:

**v1 (`proof_of_concept.py`):** Purely imperative. Arm names mapped to quadrants and sizes from structural significance. Output: text labels in a grid. No semantic understanding.

**v2 (`poc_v2.py`):** Semi-imperative, semi-hand-coded. Semantic classification of arms was imperative (derived from name patterns). But the rendering was hand-coded per app type — chess boards drawn as 8x8 grids because the renderer "knows" what chess looks like, not because the code structure implies a grid.

**The violation:** v2's rendering methods (`_render_chess`, `_render_blog`, etc.) contain human-designed layouts. This violates the core theoretical goal of Hylomorphic Optics: interfaces should **emerge** from code structure, not be designed onto it.

**Why it happened:** When the purely imperative v1 didn't resemble real UIs, the gap was filled with hand-design rather than improving the theory. This was a methodological error.

**What both versions are kept for:**
- v1: baseline imperative output (what the theory produces without embellishment)
- v2: reference implementation showing what the final output *should* approximate
- The gap between v1 and v2 quantifies how much the theory needs to develop

## The Missing Bridge

The theory currently predicts:
- **Organizational structure**: quadrant placement, hierarchy, density (validated)
- **Optical parameters**: refractive index, focal distance, complexity (validated)

The theory does NOT predict:
- **Visual form**: whether an element should render as a card, chart, board, or editor
- **Content rendering**: what goes inside each visual element

The bridge from "this arm is a data query" to "render it as a card" requires a general-purpose rendering algorithm. This is not hand-design — it's a deterministic mapping from structural/semantic features to visual primitives.

## What a True Imperative Method Requires

1. **Structural → Visual form mapping**: Derive visual form from CODE PROPERTIES, not from knowing what the app does
   - Has grid-like data operations → grid rendering
   - Has sequential list operations → list rendering
   - Has text processing → editor rendering
   - Has coordinate/spatial operations → map/chart rendering
   - This is derived from the code, not from knowing it's "chess"

2. **Generic visual primitives**: A library of visual forms (grid, list, card, chart, map, editor, feed) that can be composed algorithmically

3. **Composition rules**: How visual primitives combine based on the quadrant system and optical parameters

4. **No app-type knowledge**: The renderer should NOT know whether it's rendering chess or a blog. It should only know: "element 1 has grid properties → render as grid; element 2 has text properties → render as editor"

## Both versions preserved
- v1: `poc_v1.png` / `proof_of_concept.py` — pure imperative baseline
- v2: `v2_*.png` / `poc_v2.py` — reference with hand-coded rendering
