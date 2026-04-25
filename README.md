# Hylomorphic Optics

**A mathematical framework for generating user interfaces from code structure, without markup.**

This project develops a first-principles theory of how computational structures propagate through digital space to form interfaces. It applies classical optical principles — refraction, focal properties, aberration analysis — to the problem of UI generation from code.

The practical goal: given code (Hoon, targeting Urbit), infer the significance of each element from its structural, semantic, and functional properties, then generate an interface that emerges from that structure. No CSS. No explicit layout. MITNEA — Minimum Information-Theoretically Necessary Annotation only.

## What's Here

### Working Simulation Engine

A Python-based digital optics simulator that models information propagation through interface boundaries. Currently validates:

- **Ray tracing** through multi-medium interface regions with refraction at boundaries
- **Interface comparison** using optical quality metrics (aberration scoring, focal analysis)
- **LCARS-inspired layouts** tested against simulated user attention patterns

```
simulations/
├── core/
│   ├── digital_optics_simulator.py    # Core engine
│   └── digital_optics_marimo.py       # Interactive reactive notebook
├── examples/
│   ├── ray_tracing_demo.py            # Information ray propagation
│   └── interface_comparison.py        # Comparative interface analysis
├── analysis/lcars/                    # LCARS pattern extraction tools
└── tests/                             # Test suite (12/12 passing)
```

Run:
```bash
cd simulations/
pip install numpy matplotlib
python digital_optics_simulator.py
```

### Theoretical Framework

Formal mathematical definitions in `vault/Theory/`:

- **Snell's Law of Digital Refraction** — information bends at interface boundaries with different information densities
- **Fermat's Principle of Least Cognitive Time** — information finds paths minimizing cognitive resistance
- **Lensmaker's Equation for Interface Design** — focal properties of interface elements
- **Three-layer significance model** — primordial (perceptual biases), phenomenological (relational appearance), structural (intrinsic importance)

The key insight: **structural importance is intrinsic** (what an element does), **phenomenological intensity is relational** (how it appears relative to other elements). These are different kinds of properties that must be computed separately.

### Empirical Research

Analysis of 474 Star Trek LCARS interface screens (HD frame captures, 1920p+), providing empirical grounding for the optical metaphor:

- **Complexity analysis:** mean 0.289 (range 0.134-0.420), confirming LCARS constrains visual complexity
- **Quadrant balance:** variance 0.003 — layouts are deliberately balanced across all four quadrants
- **Functional distribution:** screens → science/operations, consoles → engineering/tactical, PADDs → operations/medical
- **Color validation:** gold (57%), purple (11%), red (10%) match prescribed departmental coding
- **Alert rarity:** 95% normal status, only 1% red alerts — primordial triggers are deliberately reserved
- **Layout dominance:** 39% quadrant, 31% complex mixed — quadrant system is the primary organizational pattern

LCARS is a case study, not a specification — it demonstrates **imperative vectoring of UI in arbitrary environments** with a minimalist aesthetic.

## Project Phases

| Phase | Status | Focus |
|-------|--------|-------|
| 0.1 | **Complete** | Optical metaphor formalization, simulation framework |
| 0.2 | **Complete** | LCARS empirical validation — 474 HD images, Pattern Library validated |
| 0.3 | Planned | Hoon AST and Nock structure analysis |
| Applied | Post-research | Imperative UI generation engine |

## Key Documents

For the theoretical foundation:
- `vault/Theory/Toward a New Theory of Digital Optics.md` — foundational paper
- `vault/Theory/Phase-0/Digital Optics Dictionary.md` — mathematical definitions
- `vault/Theory/Phase-0/Phase-0-Progress-Report.md` — current status and findings

For critical analysis of the framework:
- `vault/Theory/Agent-Critical-Analysis.md` — identified tensions and refinements
- `vault/Theory/Phenomenological-Structural-Boundary.md` — layer boundary elaboration

## Philosophical Foundation

**Hylomorphic** — from Aristotle's hylomorphism:
- **Hyle** (ὕλη): computational matter — code, data, intent
- **Morphe** (μορφή): emergent form — interface, presentation
- **Optics**: propagation — how matter takes form through attention space

The name captures the project's ambition: not another UI framework, but a theory of how interfaces *naturally emerge* from computation.

## Getting Started

```bash
# Clone with submodule
git clone --recurse-submodules https://github.com/fischsauce/hylomorphic-optics.git
cd hylomorphic-optics

# Set up environment
cd simulations/
pip install numpy matplotlib

# Run the core simulation
python digital_optics_simulator.py

# Try ray tracing
python examples/ray_tracing_demo.py

# Run tests
python tests/test_digital_optics.py
```

## Target Environment

Urbit (Hoon/Nock) — chosen for its mathematical purity and first-principles computing model. Nock's simplicity (7 opcodes) makes it an ideal substrate for testing whether significance can be inferred from primitive computational structures. The principles should generalize beyond Urbit.

## Status

Phase 0 foundational research. The optical metaphor has been formalized mathematically and validated through simulation. Current focus: empirical LCARS analysis and preparation for Hoon/Nock structure analysis.

---

*Hylomorphic Optics — where computation meets form.*
