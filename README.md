# Hylomorphic Optics

*A theory of digital optics for emergent interface design*

---

## What is Hylomorphic Optics?

**Hylomorphic Optics** is a theoretical framework that applies optical principles to user interface design, based on the philosophical concept of hylomorphism (from Aristotle: ὕλη = matter + μορφή = form).

**Core insight:** Interfaces are the *form* (morphe) given to digital *matter* (hyle = data/code/information), and this form-matter relationship follows optical laws.

## Project Structure

### Theory Development
- `vault/Theory/` - Foundational documents and mathematical formalizations
- `vault/Praxis/` - Implementation roadmaps and practical applications
- `vault/Source material/` - Research materials and references

### Simulation Framework
- `simulations/` - Digital optics simulator and analysis tools
  - Core engine: `digital_optics_simulator.py`
  - Example analyses: `examples/`
  - Jupyter & Marimo notebooks: `notebooks/`
  - Comprehensive tests: `test_digital_optics.py`

### Project Management
- `uui-project-management/` - 3-month research plan and tracking

## Current Phase: Phase 0 - Foundational Research

### Phase 0.1 Complete: Optical Metaphor Formalization ✅
- **Digital Optics Dictionary**: Mathematical definitions of optical principles applied to UI
- **Simulation Framework**: Python-based tools for interface analysis
- **Validation**: Core optical principles validated for UI applications

### Phase 0.2 Planned: LCARS Principle Extraction
- Analysis of Star Trek LCARS interface patterns
- Development of LCARS Pattern Library
- Integration with optical framework

## Key Concepts

### 1. Snell's Law of Digital Refraction
Information flow bends at interface boundaries:
```
n₁·sin(θ₁) = n₂·sin(θ₂)
```
Where `n` = information density, `θ` = angle relative to attention focus.

### 2. Fermat's Principle of Least Cognitive Time
Information finds paths minimizing:
```
∫ n ds
```
Cognitive path integral through attention space.

### 3. Lensmaker's Equation for Interface Design
Calculates focal properties of interface elements.

### 4. Optical Aberration Analysis
Quantifies distortion in information propagation:
- Chromatic: Different info types focus differently
- Spherical: Edge distortion  
- Coma: Asymmetric distortion
- Distortion: Pincushion/barrel effects

## Getting Started

### Prerequisites
```bash
pip install numpy matplotlib
```

### Running Simulations
```bash
cd simulations/
python digital_optics_simulator.py
```

### Interactive Exploration
```bash
# Jupyter notebook
cd simulations/notebooks
jupyter notebook Digital_Optics_Phase0.ipynb

# Marimo notebook (reactive)
cd simulations
pip install marimo
marimo edit digital_optics_marimo.py
```

### Running Tests
```bash
cd simulations/
python run_all_examples.py
```

## Philosophical Foundation

The name **Hylomorphic Optics** reflects the project's theoretical grounding:

- **Hyle** (ὕλη): The digital "matter" - data, code, information
- **Morphe** (μόρφη): The emergent "form" - interface, representation, structure
- **Optics**: The study of how this form-matter relationship propagates and is perceived

This framework bridges ancient philosophical concepts with modern interface design, creating a mathematically rigorous approach to understanding and building interfaces.

## Repository Structure

```
hylomorphic-optics/
├── README.md                 # This file
├── PROJECT_NAME.md          # Name selection rationale
├── vault/                   # Knowledge base
│   ├── Theory/             # Foundational theory
│   ├── Praxis/             # Practical implementation  
│   └── Source material/    # Research references
├── simulations/            # Optical simulation framework
│   ├── digital_optics_simulator.py
│   ├── examples/          # Analysis examples
│   ├── notebooks/         # Jupyter & Marimo notebooks
│   └── test_digital_optics.py
└── uui-project-management/ # Project planning
```

## Contributing

This is an active research project. The current focus is Phase 0: Foundational Research, with ongoing work on mathematical formalization and simulation tool development.

---

**Hylomorphic Optics** - Where ancient philosophy meets modern interface theory.