# Hylomorphic Optics: Project Scope

## Beyond UI Design: An Imperative Framework

Hylomorphic Optics is **not just about UI design**. It's a theoretical foundation for:

### 1. **Imperative Interface Frameworks**
- **Goal:** Render interfaces from code without markup
- **Approach:** Dynamic generation from intent specifications
- **Example:** Hoon code → Interface without CSS/HTML decoration
- **Key insight:** Structure as style, significance as emergent property

### 2. **Significance Inference Systems**
- **Problem:** How to determine what matters in an interface
- **Solution:** Two independent structural dimensions:
  - **Hylomorphic Optics (organizational):** Module structure, import density, class hierarchy — how code is arranged
  - **Computational Kinetics (computational):** Branch density, loop frequency, operation count — what code computes
  - These dimensions are orthogonal (r ≈ 0), universal across languages
- **Supplementary semantic layer:** Mark types, scry paths, API surface, naming conventions — what the code means

### 3. **The Compositional Architecture**
- **Stage 1 (structural):** Organizational + computational dimensions → UI container (layout, hierarchy, density)
- **Stage 2 (semantic):** Mark analysis, scry path interpretation, linguistic signals → UI content (what goes inside)
- **Key finding:** Structure constrains, semantics selects. Neither alone is sufficient.

### 4. **Dynamic, Procedural Presentation**
- **Not decoration:** Interfaces as emergent from computation
- **Not markup:** Sail, HTML, CSS are excluded — they're explicit UI specification, not inference
- **Not static:** Real-time adaptation to context, user, intent
- **Example:** LCARS-like quadrant allocation based on function significance

## The Grand Telos

A system where:

1. **Code is interface** — No separation between computation and presentation
2. **Significance is inferred** — From structure AND semantics, via compositional architecture
3. **Forms emerge** — Through optical propagation (organization) and kinetic dynamics (computation)
4. **MITNEA** — Minimum Information-Theoretically Necessary Annotation: only where inference genuinely can't work

## Empirical Findings (Phase 0)

### Structural Dimensions
- **Orthogonality confirmed:** Organizational and computational structure are independent (r < 0.05) in Python, JavaScript, Rust, Hoon — 44,648 files, 50 repositories
- **Universality:** The two dimensions exist in all tested languages, not Hoon-specific
- **File size confound:** Raw counts are dominated by file size (r > 0.9). Density measures (per line) are essential
- **Nesting depth is computational:** Correlates r = 0.52 with branching. What looks organizational is actually kinetic

### Predictive Value
- **Cross-language prediction fails:** R² < 0.03 when languages are mixed. Each language has a distinct structural baseline
- **Within-language prediction works:** Repository-level 2D fingerprint predicts UI rate — Python r = 0.81, JavaScript r = 0.64
- **Organizational dimension carries more signal** than computational for UI prediction
- **No third structural dimension:** 6 candidates tested, none both orthogonal and predictive

### Semantic Inference (Prototype)
- **Mark detection works:** blog-action → buttons, chess-agent-action → buttons, handle-http-request → form
- **Scry path interpretation works:** /x/rumors → feed, /x/game → board, /x/posts → feed
- **Library detection works:** rudder → web form, gossip → social feed
- **Visual form differentiation:** 10 distinct forms (input, feed, form, table, buttons, card, board, chart, toggle, nav)

### Limitations
- **Structure doesn't predict semantics at file level.** UI presence is a functional property, not a structural one
- **Sail templates are markup, not code.** Excluded from scope — detecting them would violate the core thesis
- **Rust is the exception.** UI code in Rust (iced, egui) is structurally similar to non-UI code
- **Prototype v2 scores are low (4-5/10 for visual form).** Spatial assignment works, visual content doesn't — yet
- **MITNEA boundary undefined.** We know annotation is needed where inference fails, but haven't calibrated the threshold

## Current Research Focus

### Phase 0: Foundational Research

| Phase | Status | Key Result |
|-------|--------|------------|
| 0.1 | **Complete** | Optical metaphor formalized, simulation framework, 12/12 tests |
| 0.2 | **Complete** | LCARS principles extracted, 474 HD images analyzed |
| 0.3 | **Complete** | Hoon AST + Nock analysis, orthogonality discovered |
| 0.4 | **Complete** | Orthogonality universal, 2D fingerprint predictive, no third dimension |
| 0.5 | **Complete** | Semantic inference validated, compositional architecture confirmed |
| 1 | **Next** | Applied implementation — imperative UI generator targeting Hoon |

### Phase 0.5: Semantic Inference

**Stream A** (10-15h): Deepen Hoon inference — mark type extraction, chess board rendering, per-arm library detection, prototype v3

**Stream B** (12-17h): Extend to Python/JS — linguistic analysis, Python API surface, TypeScript types, compositional test

**Entropy Phase** (3-5h): Information-theoretic analysis — Shannon entropy of code distributions, Kolmogorov complexity proxy, test whether entropy predicts UI properties independent of structure

**Stream C** (4-6h): Theoretical synthesis — state of theory document, decision point (Phase 1 or further research)

### Future Phases
- **Phase 1:** Applied implementation — imperative UI generation engine targeting Hoon
- **Phase 2:** Cross-language generalization — Python/JS/Rust structural-to-semantic mapping
- **Phase 3:** MITNEA formalization — calibrate the annotation threshold where inference fails

## Why "Hylomorphic Optics + Computational Kinetics" Fits

The dual name captures the complete structural framework:

- **Hyle (ὕλη):** The "matter" = computational structures, code, intent
- **Morphe (μόρφη):** The "form" = emergent interface, presentation
- **Optics:** The organizational propagation = how code arrangement shapes information flow
- **Kinetics:** The computational dynamics = how operations, branches, and transformations flow through code

This is not about decorating interfaces — it's about understanding how interfaces naturally emerge from computation, through two independent structural channels, and building systems that let this happen dynamically and beautifully.

## Blue Sky → Focused Research

We have moved beyond the "blue sky" phase. The foundation is empirically established:
- Two universal, independent structural dimensions confirmed
- Predictive value within languages demonstrated
- Prototype generating recognizable UI differentiation
- Clear path forward (Phase 0.5 → Phase 1)

The remaining work is engineering and refinement, not speculation.
