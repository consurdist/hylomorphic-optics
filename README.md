# Hylomorphic Optics

**A mathematical framework for generating user interfaces from code structure, without markup.**

This project develops a first-principles theory of how computational structures propagate through digital space to form interfaces. It applies classical optical principles — refraction, focal properties, aberration analysis — to the problem of UI generation from code.

The practical goal: given code (Hoon, targeting Urbit), infer the significance of each element from its structural, semantic, and functional properties, then generate an interface that emerges from that structure. No CSS. No explicit layout. MITNEA — Minimum Information-Theoretically Necessary Annotation only.

## Key Findings

### Code structure is two-dimensional

Analysis of 44,648 files across 50 repositories and 4 languages (Python, JavaScript, Rust, Hoon) reveals that code structure has two independent dimensions:

- **Hylomorphic Optics (organizational):** How code is arranged — module structure, import density, class hierarchy
- **Computational Kinetics (computational):** What code computes — branch density, loop frequency, operation count

These dimensions are orthogonal (r ≈ 0) and universal across languages. Every codebase occupies a position in (optics, kinetics) space.

### Structure constrains, semantics selects

Structural analysis predicts the UI container — layout, hierarchy, density. Semantic analysis (mark types, scry paths, naming conventions) must provide the content — what the UI shows and does. Neither alone is sufficient. The compositional architecture:

- **Stage 1:** Structural fingerprint → container type
- **Stage 2:** Semantic signals → content type
- **Combined:** Recognizable UI elements

### The prototype works

A Hoon UI generator produces LCARS-inspired layouts from source code, purely imperative — no hand-coded layouts. The v2 prototype detects:

- **Mark types:** blog-action → buttons, chess-agent-action → buttons, handle-http-request → form
- **Scry paths:** /x/rumors → feed, /x/game → board, /x/posts → feed
- **Library signals:** rudder → web form, gossip → social feed
- **10 visual forms:** input, feed, form, table, buttons, card, board, chart, toggle, nav

## What's Here

### Analysis Scripts

```
simulations/examples/
├── structural_analyzer.py         # Phase A: cross-language structural analysis
├── predictive_analysis.py         # Phase B: UI prediction + logistic regression
├── fingerprint_analysis.py        # Phase C: 2D code fingerprint per repo
├── hoon_ast_parser.py             # Phase 0.3: Hoon AST analysis
├── nock_analyzer.py               # Phase 0.3: Nock opcode profiling
├── mark_analyzer.py               # Prototype v2: mark detection + analysis
├── scry_path_analyzer.py          # Prototype v2: scry path interpretation
├── hoon_ui_prototype.py           # Prototype v1: basic quadrant layout
├── hoon_ui_prototype_v2.py        # Prototype v2: mark-aware rendering
├── interface_comparison.py        # Phase 0.1: optical interface comparison
└── ray_tracing_demo.py            # Phase 0.1: information ray propagation
```

### Working Simulation Engine

A Python-based digital optics simulator that models information propagation through interface boundaries:

- **Ray tracing** through multi-medium interface regions with refraction at boundaries
- **Interface comparison** using optical quality metrics (aberration scoring, focal analysis)
- **LCARS-inspired layouts** tested against simulated user attention patterns

```
simulations/
├── core/
│   ├── digital_optics_simulator.py    # Core engine (652 lines)
│   └── digital_optics_marimo.py       # Interactive reactive notebook
├── examples/                          # All analysis scripts (above)
├── output/
│   └── prototype_v2_YYYYMMDD_HHMMSS/  # Generated UI layouts
└── tests/
    └── test_digital_optics.py         # Test suite (12/12 passing)
```

### Theoretical Framework

Formal mathematical definitions in `vault/Theory/`:

- **Snell's Law of Digital Refraction** — information bends at interface boundaries with different information densities
- **Fermat's Principle of Least Cognitive Time** — information finds paths minimizing cognitive resistance
- **Lensmaker's Equation for Interface Design** — focal properties of interface elements
- **Three-layer significance model** — primordial (perceptual biases), phenomenological (relational appearance), structural (intrinsic importance)
- **Computational kinetics** — the independent second dimension of code structure

### Empirical Research

**LCARS analysis (Phase 0.2):** 474 Star Trek LCARS interface screens analyzed:
- Complexity constrained (mean 0.289, range 0.134-0.420)
- Quadrant balance deliberate (variance 0.003)
- Color coding validated (gold 57%, purple 11%, red 10%)
- Primordial triggers reserved (95% normal, 1% red alerts)

**Structural analysis (Phase 0.4):** 44,648 files across 4 languages:
- Orthogonality confirmed (r < 0.05)
- Within-language prediction: Python r=0.81, JavaScript r=0.64
- No third structural dimension found

**Prototype comparison (v1 vs v2):** 3 Urbit apps compared against actual UIs:
- Astrolabe: 7/4 (spatial/form) — search → nav, actions → buttons
- Blog: 5/3 — mark detection (blog-action), scry paths (%md)
- Rumors: 6/4 — rudder library detected, feed form from scry path

## Limitations

1. **Cross-language prediction fails.** R² < 0.03 when languages are mixed. Each language has a distinct structural baseline — any structural-to-semantic mapping must be language-specific.

2. **Structure doesn't predict semantics.** Organizational and computational dimensions describe HOW code is arranged and WHAT it computes, not WHAT ROLE it plays. UI presence is a functional property, not a structural one.

3. **Visual form scores are low (4/10).** The prototype correctly assigns elements to quadrants and selects appropriate form types, but the rendered forms are schematic — rectangles with different colors, not recognizable UI elements.

4. **Sail templates excluded.** Hoon's Sail is markup (HTML in Hoon syntax). Detecting it would violate the core thesis. Apps driven primarily by Sail (like blog) are the hardest case for the prototype.

5. **Rust is the exception.** Rust UI code (iced, egui) is structurally similar to non-UI code. The 2D fingerprint doesn't predict UI in Rust.

6. **MITNEA boundary undefined.** We know annotation is needed where inference fails, but haven't empirically calibrated the threshold.

## Project Phases

| Phase | Status | Key Result |
|-------|--------|------------|
| 0.1 | **Complete** | Optical metaphor formalized, simulation framework |
| 0.2 | **Complete** | LCARS principles extracted, 474 HD images analyzed |
| 0.3 | **Complete** | Hoon AST + Nock analysis, orthogonality discovered |
| 0.4 | **Complete** | Orthogonality universal, 2D fingerprint predictive, prototype v1+v2 |
| 0.5 | **Planned** | Semantic inference — 3 streams + entropy phase |
| 1 | **Future** | Applied implementation — imperative UI generation |

## Key Documents

Start here:
- `vault/Theory/Phase-0/Phase-0-Synthesis.md` — **state of the theory**
- `vault/Theory/Phase-0/Phase-1-Plan.md` — **decision point and path forward**

Foundational theory:
- `vault/Theory/Toward a New Theory of Digital Optics.md` — foundational paper
- `vault/Theory/Phase-0/Digital Optics Dictionary.md` — mathematical definitions

Current status:
- `vault/Theory/Phase-0/Phase-0-Progress-Report.md` — all phases summarized
- `vault/Theory/Phase-0/Phase-0.5-MITNEA-Calibration.md` — annotation boundary

Research reports:
- `vault/Theory/Phase-0/Phase-0.4-Universality-Report.md` — orthogonality across 4 languages
- `vault/Theory/Phase-0/Phase-0.4-Code-Fingerprint-Report.md` — 2D fingerprint
- `vault/Theory/Phase-0/Phase-0.5-Hoon-Deep-Dive-Report.md` — mark types, chess board
- `vault/Theory/Phase-0/Phase-0.5-Linguistic-Report.md` — cross-language semantic inference
- `vault/Theory/Phase-0/Phase-0.5-Entropy-Report.md` — information-theoretic analysis

Prototype comparisons:
- `vault/Theory/Phase-0/Prototype-v2-Comparison/comparison_v2.md` — v2 vs actual UIs
- `vault/Theory/Phase-0/Prototype-v3-Comparison/comparison_v3.md` — v3 vs actual UIs

Critical analysis:
- `vault/Theory/Agent-Critical-Analysis.md` — tensions and refinements
- `vault/Theory/Phase-0/Fallback-Research-Options-Semantic-Inference.md` — 8 approaches catalogued
- `vault/Theory/Phase-0/Phase-0.4-Cogitations-Structure-Semantics-Gap.md` — deep thinking

## Getting Started

```bash
# Clone
git clone --recurse-submodules https://github.com/fischsauce/hylomorphic-optics.git
cd hylomorphic-optics

# Set up environment
cd simulations/
pip install numpy matplotlib Pillow

# Run structural analysis
python examples/structural_analyzer.py

# Generate a UI from Hoon source
python examples/hoon_ui_prototype_v2.py

# Run the optical simulation
python core/digital_optics_simulator.py

# Run tests
python tests/test_digital_optics.py
```

## Target Environment

Urbit (Hoon/Nock) — chosen for its mathematical purity and first-principles computing model. Nock's simplicity (12 opcodes) makes it an ideal substrate for testing whether significance can be inferred from primitive computational structures. Hoon's mark system and scry paths provide structurally explicit semantic signals that other languages lack.

The principles generalize: the structural dimensions (optics + kinetics) are universal. The semantic inference approaches (linguistic, API surface, type analysis) extend to Python, JavaScript, and Rust.

## Status

Phase 0 foundational research — **complete through 0.4**. Two universal structural dimensions confirmed empirically. Prototype v2 generates differentiated UI layouts from Hoon source code using mark-aware rendering. Phase 0.5 (semantic inference) is planned. The theoretical foundation is sound; the remaining work is extending semantic inference and building the applied implementation.

---

*Hylomorphic Optics + Computational Kinetics — where computation meets form.*
