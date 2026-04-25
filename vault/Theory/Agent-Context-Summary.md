# Agent Context Summary

*Compiled: 2026-04-20 | Source: Session transcripts, vault documents, project management files*
*Author: Hermes (new agent, first session)*

---

## What This Project Is

**Hylomorphic Optics** is a theoretical framework for dynamically generating user interfaces from code structure, without explicit markup. The name comes from Aristotle:

- **Hyle** (ὕλη): matter = computational structures, code, data, intent
- **Morphe** (μορφή): form = emergent interface, presentation
- **Optics**: propagation = how matter takes form through attention space

The core claim: **interfaces should emerge from computation, not be decorated onto it.** Code is interface. Significance is inferred. Forms are generated procedurally.

This is not a CSS framework. It's an attempt at a first-principles mathematical theory of how meaning propagates through digital space to reach human consciousness.

---

## Theoretical Foundation

### The Optical Metaphor (Formalized)

The project maps classical optical principles to UI/UX concepts:

| Optical Principle | UI Interpretation |
|---|---|
| **Snell's Law** | Information bends at interface boundaries with different information densities |
| **Fermat's Principle** | Information finds the path minimizing cognitive resistance |
| **Lensmaker's Equation** | Interface elements have measurable focal properties |
| **Refractive Index (n)** | Information density of a medium (text n≈1.33, multimedia n≈1.8, AR/VR n≈2.4) |
| **Optical Aberrations** | Distortions in meaning propagation (chromatic, spherical, coma) |
| **Wave-Particle Duality** | Information is discrete (buttons) AND continuous (context/meaning) |
| **Uncertainty Principle** | Can't simultaneously know where attention IS and where it WILL BE |

### Key Theoretical Documents

1. **[[Toward a New Theory of Digital Optics]]** — Foundational paper. Covers Snell's Law, Fermat's Principle, Lensmaker's Equation adapted for UI. Introduces quantum analogies (Schrödinger's Interface, wavefunction collapse on observation). Defines new optical elements: prisms (semantic dispersion), lenses (attention focusing), mirrors (self-reflection), filters (meaning modulation).

2. **[[Digital Optics Dictionary]]** — Mathematical definitions and measurement protocols. How to calculate n, focal length, meaning propagation velocity. Validation framework with standardized tests.

3. **[[Phenomenological Dimensions of Digital Optics]]** — Extends optical equations with Badiou's phenomenology. Three-layer significance inference:
   - **Layer 1: Primordial/Perceptual** — Hardwired biases (contrast detection, face recognition, motion cues)
   - **Layer 2: Phenomenological/Intentional** — How intensely an element "appears" in experience
   - **Layer 3: Structural/Functional** — Code organization, execution frequency, system impact

   Extended Snell's Law: `P₁·n₁·sin(θ₁) = P₂·n₂·sin(θ₂)` where P = phenomenological intensity.

4. **[[Synthesis - Urbit UI Ontology and Future Optics]]** — Integration document. Bridges "wordcells" (semantic/code) and "shape-rotators" (spatial/visual). LCARS as philosophical foundation. 50-year anticipatory patterns.

5. **[[50-Year Interface Speculation - Beyond Screens]]** — Long-term vision through neural interfaces (2040s), ambient intelligence (2050s), consciousness merger (2060s+).

### The Badiou Extension

The phenomenological layer is critical. Badiou's "Logics of Worlds" provides:
- **Transcendental (T)**: The logic of appearance in a world
- **Degree of Existence (Id)**: How intensely an object appears
- **Localization**: How objects relate within a world's logic
- **Atom**: Minimal appearing unit

Each interface constitutes a **"world"** with its own transcendental logic. LCARS, for example, has its own rules of appearance: quadrant-based significance, color coding, shared functions.

The Susuwatari observation (black soot-sprites from Spirited Away) demonstrates primordial attention capture: extreme contrast + anthropomorphic patterns + potential motion = instant perceptual seizure. Interface emergency controls might need similar triggers.

---

## The LCARS Insight

LCARS (Star Trek: The Next Generation) isn't just aesthetic inspiration. It's the primary empirical test case because it demonstrates:

1. **Modular Coexistence** — Multiple applications sharing screen space organically
2. **Significance Hierarchy** — Multi-axis system: size, color, position, shape
3. **Interstitial Zones** — The reverse-S shape that houses shared functionality between two outer segments
4. **Emergency/Deliberate Reversal** — "DIS-ENGAGE" button larger than "ENGAGE" (significance reversal based on consequence, like heavy machinery stop buttons)
5. **Single Templates, Multiple Roles** — Same layout serves navigation AND weapons targeting (both spatial vector selection)

474 LCARS images have been analyzed at HD resolution (87% at 1920p+). 167 animated GIFs exist but haven't been timing-analyzed yet. Empirical data exists for complexity metrics, quadrant patterns, semantic classification, and color validation.

The original LCARS was supposed to be generated on-the-fly by the ship's computer — itself an AI. This is exactly what Hylomorphic Optics aims to achieve.

---

## Project Phases

### Phase 0: Foundational Research (Current)

**0.1: Optical Metaphor Formalization** ✅ COMPLETE
- Digital Optics Dictionary created
- Simulation framework built (`uui/simulations/core/digital_optics_simulator.py`)
- Ray tracing validated with 20 refraction events
- All 12 tests pass
- Mobile-First interface scored highest quality (0.929)
- LCARS-inspired scored highest focal area (0.237)

**0.2: LCARS Principle Extraction** COMPLETE
- 474 HD images analyzed (user-curated from episode video, 87% at 1920p+)
- Complexity/quadrant metrics, semantic analysis via vision AI ($0.67)
- Pattern Library validated and LCARSQuadrant algorithm empirically revised
- Phenomenological Analysis validated against three-layer framework
- Key finding: LCARS produces balanced (variance 0.003), moderate-density (64%) interfaces

**0.3: Hoon Structure Analysis** PLANNED
- Parse Hoon AST to extract implicit significance hierarchy
- Order of arms → importance
- Nesting depth → visual hierarchy
- Type signatures → interaction patterns

### Applied Phase: Imperative UI Generation (Post-Phase 0)

**Goal:** Design a first-principles system for generating UI from code/data without explicit markup.

**Target:** Urbit computing environment (Hoon/Nock). May refine based on research findings.

**Inputs:**
- Hoon AST analysis (Phase 0.3)
- Optical principles (Phase 0.1)
- LCARS patterns (Phase 0.2)
- Minimal styling notation: `!*` (maximum) / `*` (high) / `#` (medium) / `##` (low)

**Output:** Interfaces that emerge from code structure, with significance inferred from:
1. Structural position (AST traversal)
2. Semantic meaning (function names, type signatures)
3. Temporal patterns (execution frequency)
4. Consequential impact (potential effects)

### Future Phases

- **Phase 1** (Months 4-6): Minimal styling notation, optical layout engine v0.1, quadrant renderer
- **Phase 2** (Months 7-12): Significance hierarchy engine, adaptive LCARS, digital optics simulation suite
- **Phase 3** (Year 2): Neural style transfer, predictive optical correction, collective creation tools
- **Phase 4** (Year 3+): Post-screen compatibility, consciousness-scale architecture

---

## Current Status (2026-04-20)

### Completed
- All theoretical documents written
- Simulation engine working
- Ray tracing validated
- LCARS empirical analysis (474 HD images, validated)
- Image upscaling tests
- Git repository organized

### Immediate Priorities
1. Regenerate ray tracing animation (verify blit fix)
2. Begin animated GIF timing analysis (167 screens)
3. Extract color schemes from upscaled images
4. Document science/medical interface patterns

### Workspace Structure
```
workspace-uui/
├── uui/                          # Git submodule (core engine + vault)
│   ├── simulations/              # Simulation framework
│   │   ├── core/                 # Digital optics simulator
│   │   ├── examples/             # Ray tracing demo, interface comparison
│   │   ├── analysis/lcars/       # LCARS analysis tools
│   │   └── tests/                # Test suite
│   ├── vault/                    # Knowledge base (THIS DIRECTORY)
│   │   ├── Theory/               # Foundational documents
│   │   ├── Praxis/               # Implementation roadmap
│   │   ├── materials/            # Research materials
│   │   └── Theory/Phase-0/Analysis/  # Empirical data (LCARS color, complexity, etc.)
│   └── uui-project-management/   # Kanban, daily work tracking
├── scripts/                      # Workspace scripts
│   ├── analysis/                 # GIF, frame, ray tracing analysis
│   ├── debugging/                # Debug tools
│   └── simulation/               # Unified runner
├── outputs/                      # Timestamped experimental outputs
└── config/                       # Configuration files
```

---

## Key Questions This Framework Addresses

1. **Why are all LLM apps a linear experience?** — Because we lack a theory of how computation maps to spatial presentation. The wordcell→shape-rotator bridge is missing.

2. **How do you infer significance from code?** — Through multi-axis analysis: structural (AST), semantic (names/types), temporal (execution), consequential (impact).

3. **What are the "optical laws" of interfaces?** — Information bends at boundaries (Snell's), finds optimal paths (Fermat's), has focal properties (Lensmaker's), and exhibits aberrations.

4. **Why LCARS?** — Because it's a fictional system that was supposed to be AI-generated on-the-fly, demonstrating modular coexistence, multi-axis significance, and the programmer-user continuum.

5. **Why Urbit?** — Mathematical purity, first-principles computing, Hoon's structural semantics make it ideal for significance inference from code.

---

## For New Agents Starting Work

1. Read `[[Toward a New Theory of Digital Optics]]` first — it's the foundation
2. Then `[[Digital Optics Dictionary]]` for the math
3. Then `[[Phenomenological Dimensions of Digital Optics]]` for the three-layer model
4. Check `[[Phase-0-Progress-Report]]` and `[[Phase-0.2-Status-Summary]]` for current status
5. The simulation engine is at `uui/simulations/` — `examples/ray_tracing_demo.py` is the entry point
6. Empirical data is in `vault/Theory/Phase-0/Analysis/` (color, complexity, quadrants, LCARS, animation)
7. Project management is in `uui/uui-project-management/`

---

*This document should be updated as the project evolves. It represents one agent's synthesis of the vault's contents as of 2026-04-20.*
