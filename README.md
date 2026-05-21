# Hylomorphic Optics + Computational Kinetics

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

Validated empirically: combining structural + semantic signals achieves r=0.90 for JavaScript UI prediction (vs r=0.64 structural alone).

### The prototype works

A Hoon UI generator produces LCARS-inspired layouts from source code, purely imperative — no Sail templates, no CSS, no hand-coded layouts. The v3 prototype:

- **Mark types:** chess-board → 8×8 grid with pieces, blog-action → buttons, handle-http-request → form
- **Scry paths:** /x/rumors → feed, /x/game → board, /x/posts → feed
- **Per-arm library detection:** rudder in on-poke → form, gossip in on-watch → feed
- **10 visual forms:** input, feed, form, table, buttons, card, board, chart, toggle, nav

## What's Here

### Analysis Scripts

```
simulations/examples/
├── structural_analyzer.py         # Cross-language structural analysis
├── predictive_analysis.py         # UI prediction + logistic regression
├── fingerprint_analysis.py        # 2D code fingerprint per repo
├── hoon_ast_parser.py             # Hoon AST analysis
├── nock_analyzer.py               # Nock opcode profiling
├── mark_analyzer.py               # Mark detection + basic classification
├── mark_type_extractor.py         # Deep mar/sur type extraction
├── scry_path_analyzer.py          # Scry paths + per-arm library detection
├── linguistic_analyzer.py         # Identifier tokenization + classification
├── hoon_ui_prototype.py           # v1: basic quadrant layout
├── hoon_ui_prototype_v2.py        # v2/v3: mark-aware rendering + board
├── interface_comparison.py        # Optical interface comparison
└── ray_tracing_demo.py            # Information ray propagation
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
│   └── prototype/                     # Organized output (v1, v2, v3)
│       ├── v1/                        # Phase 0.4 prototype v1
│       ├── v2/                        # Phase 0.4-0.5 prototype v2
│       └── v3/                        # Phase 0.5 Stream A (all fixes)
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

**Semantic inference (Phase 0.5):**
- Compositional architecture validated: structural + semantic r=0.90 for JS
- TypeScript type patterns: strongest single semantic signal (r=0.71)
- Chess board generated from code structure alone (8×8 grid with pieces)
- MITNEA empirically calibrated across all streams

**Entropy analysis (Phase 0.5):**
- No universal entropy signal exists
- Python UI apps: low entropy, high compression (repetitive framework patterns)
- JavaScript UI apps: moderate entropy (diverse hooks/events)
- Hoon: lowest entropy, highest compression (structural uniformity)

## Limitations

1. **Cross-language prediction fails.** R² < 0.03 when languages are mixed. Each language has a distinct structural baseline — any structural-to-semantic mapping must be language-specific.

2. **Structure doesn't predict semantics.** Organizational and computational dimensions describe HOW code is arranged and WHAT it computes, not WHAT ROLE it plays. UI presence is a functional property, not a structural one.

3. **Prototype scores vary by app.** Chess board: 6/6 (spatial/form). Rumors: 6/4. Blog: 5/3. Astrolabe: 7/4. Sail-driven apps (blog) are the hardest case.

4. **Sail templates excluded.** Hoon's Sail is markup (HTML in Hoon syntax). Detecting it would violate the core thesis.

5. **Rust is the exception.** Rust UI code (iced, egui) is structurally similar to non-UI code. The 2D fingerprint doesn't predict UI in Rust.

6. **MITNEA boundary is language-dependent.** Structural inference covers form type (domain-independent). Specific rendering requires domain knowledge (language-specific). The boundary varies by language and framework.

## Project Phases

| Phase | Status | Key Result |
|-------|--------|------------|
| 0.1 | **Complete** | Optical metaphor formalized, simulation framework |
| 0.2 | **Complete** | LCARS principles extracted, 474 HD images analyzed |
| 0.3 | **Complete** | Hoon AST + Nock analysis, orthogonality discovered |
| 0.4 | **Complete** | Orthogonality universal, 2D fingerprint predictive |
| 0.5 | **Complete** | Semantic inference validated, compositional r=0.90 |
| 1 | **Next** | Applied implementation — imperative UI generation (Hoon) |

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

Urbit (Hoon/Nock) — chosen for its mathematical purity and first-principles computing model. Nock's simplicity (12 opcodes) makes it an ideal substrate for testing whether significance can be inferred from primitive computational structures. Hoon's mark system and scry paths provide structurally explicit semantic signals that other languages lack — marks define data types, scry paths define API surface, both are structural elements carrying semantic meaning.

The principles generalize: the structural dimensions (optics + kinetics) are universal. The semantic inference approaches (linguistic, API surface, type analysis) extend to Python, JavaScript, and Rust, but require language-specific modules.

## Status

Phase 0 foundational research — **complete**. All five sub-phases delivered. Two universal structural dimensions confirmed. Compositional architecture validated (r=0.90). MITNEA empirically calibrated. Prototype v3 generates recognizable chess boards, forms, and button sets from Hoon source code.

Next: Phase 1 — applied implementation targeting Hoon/Urbit. See `vault/Theory/Phase-0/Phase-1-Plan.md`.

---

*Hylomorphic Optics + Computational Kinetics — where computation meets form.*
