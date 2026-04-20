# Hylomorphic Optics Simulation Framework

Digital optics simulations for emergent interface design

This directory contains simulation tools and notebooks for Phase 0: Foundational Research of the Hylomorphic Optics project.

## New Reorganized Structure (2026-04-20)

### Consolidation Summary
**16 files consolidated into 7 comprehensive tools** (56% reduction)

| Original Files (16) | Consolidated Files (7) | Improvement |
|---------------------|------------------------|-------------|
| analyze_colors_now.py, final_color_analysis.py, simple_color_analysis.py, fixed_color_analysis.py | `analysis/lcars/color_analysis.py` | Comprehensive color analysis |
| analyze_lcars_screens.py, analyze_lcars_quadrants.py, analyze_lcars_complexity.py, analyze_curated_lcars.py, analyze_science_medical_patterns.py | `analysis/lcars/pattern_analysis.py` | Unified pattern analysis |
| download_lcars_aggressive.py, download_lcars_resources.py, download_youtube_lcars.py | `data/download_lcars.py` | Consolidated data collection |
| run_all_examples.py, run_simple_tests.py, run_tests_properly.py | `utilities/run_tests.py` | Unified test runner |
| search_lcars_videos.py, search_lcars_videos_updated.py | (integrated into download_lcars.py) | Integrated search |
| extract_lcars_colors.py, extract_lcars_colors_comprehensive.py | (integrated into color_analysis.py) | Integrated extraction |
| find_lcars_videos_simple.py | (integrated into download_lcars.py) | Integrated finding |

**Files moved to logical locations:**
- Core simulation files moved to `core/`
- LCARS analysis files moved to `analysis/lcars/`
- Test files moved to `tests/`
- Utility files moved to `utilities/`
- Examples kept in `examples/`

### Benefits
1. **Clear separation**: Different concerns in different directories
2. **Reduced duplication**: Consolidated similar functionality
3. **Better naming**: Logical module names
4. **Easier maintenance**: Related code grouped together
5. **Improved discoverability**: Clear directory structure

### Backup
All original files are backed up in `_reorg_backup_20260420_1345/uui_backup/`

### Core Simulation Engine
- `core/digital_optics_simulator.py` - Core simulation engine implementing optical principles
- `core/digital_optics_marimo.py` - Interactive notebook implementation

### Analysis Tools
- `analysis/lcars/color_analysis.py` - Consolidated LCARS color analysis tool
- `analysis/lcars/pattern_analysis.py` - LCARS pattern and layout analysis
- `analysis/lcars/lcars_animation_analyzer.py` - Animation sequence analysis
- `analysis/lcars/lcars_patterns.py` - Pattern library and recognition
- `analysis/lcars/lcars_optical_integration.py` - Digital optics integration

### Data Collection
- `data/download_lcars.py` - Consolidated LCARS data collection tool

### Examples
- `examples/ray_tracing_demo.py` - Ray tracing demonstration
- `examples/interface_comparison.py` - Interface comparison example

### Tests
- `tests/test_digital_optics.py` - Core simulation tests
- `tests/test_lcars.py` - LCARS analysis tests
- `tests/test_pil.py` - Image library tests
- `tests/test_single_image.py` - Single image analysis tests

### Utilities
- `utilities/run_tests.py` - Consolidated test runner
- `utilities/check_dependencies.py` - Dependency checker
- `utilities/check_gif_animation.py` - GIF animation verification
- `utilities/check_gifs.py` - GIF file validation
- `utilities/debug_image_analysis.py` - Image analysis debugging
- `utilities/demonstrate_nbformat.py` - Notebook format demonstration

### Notebooks
- `notebooks/` - Jupyter notebooks for exploration and visualization
- `output/` - Generated results and exports (created during simulation)

## Phase 0: Optical Metaphor Formalization

### Key Components Implemented

1. **Digital Optics Dictionary** (mathematical foundations)
   - Information refractive index calculation
   - Snell's Law of Digital Refraction
   - Fermat's Principle of Least Cognitive Time
   - Lensmaker's Equation for interface elements
   - Optical aberration analysis

2. **Interface Media Definitions**
   - Text-only: n ≈ 1.33
   - Text + icons: n ≈ 1.5
   - Multimedia: n ≈ 1.8
   - AR/VR: n ≈ 2.2
   - Expert mode (anisotropic): horizontal focus
   - Novice mode (anisotropic): vertical reading

3. **Simulation Capabilities**
   - Ray tracing through interface boundaries
   - Optimal path finding (Fermat's Principle)
   - Focal length calculation for interface elements
   - Aberration detection and scoring
   - Interface quality evaluation

## Getting Started

### Prerequisites
```bash
pip install numpy matplotlib notebook
```

### Running the Simulator

**Command-line simulation:**
```bash
python core/digital_optics_simulator.py
```

**Jupyter notebook:**
```bash
cd notebooks
jupyter notebook Digital_Optics_Phase0.ipynb
```

### Key Simulations

1. **Snell's Law Demonstration**
   - Shows bending of information flow at interface boundaries
   - Calculates refraction angles for different media transitions
   - Identifies critical angles for total internal reflection

2. **Fermat's Principle Application**
   - Finds optimal information paths through interface space
   - Minimizes cognitive path integral ∫ n ds
   - Demonstrates natural flow around high-density barriers

3. **Lensmaker's Equation Analysis**
   - Calculates focal properties of interface elements
   - Compares different "lens" types (convex, concave, etc.)
   - Determines optimal viewing distances

4. **Aberration Analysis**
   - Quantifies distortion in information propagation
   - Scores interfaces for different information types
   - Identifies specific design problems

5. **Complete Ray Tracing**
   - Simulates information propagation from multiple sources
   - Tracks boundary interactions and intensity loss
   - Provides statistical analysis of interface performance

## Optical Metrics for Interface Evaluation

The simulator calculates several key metrics:

1. **Optical Quality Score**: Composite score based on:
   - Information density consistency
   - Boundary gradient magnitudes
   - Aberration scores across information types

2. **Aberration Scores** (per information type):
   - Chromatic: Different info types focus differently
   - Spherical: Edge distortion
   - Coma: Asymmetric distortion
   - Distortion: Pincushion/barrel effects

3. **Path Efficiency Metrics**:
   - Path length vs. cognitive path integral
   - Boundary interaction count
   - Information intensity preservation

## Example Applications

### Interface Design Evaluation
```python
from digital_optics_simulator import DigitalOpticsSimulator, evaluate_interface_design

simulator = DigitalOpticsSimulator()
# Create or load interface media map
score = evaluate_interface_design("My Interface", media_map)
```

### Design Optimization
1. Simulate current interface design
2. Identify optical problems (aberrations, sharp boundaries)
3. Test alternative designs
4. Compare optical quality scores
5. Implement improvements

### Predictive Analysis
- How will information flow through this layout?
- Where will users' attention naturally go?
- What information types might get lost?
- How can we optimize the cognitive path?

## Theoretical Foundations

This implementation is based on the mathematical formalizations in:
- `vault/Theory/Phase-0/Digital Optics Dictionary.md`
- `vault/Theory/Toward a New Theory of Digital Optics.md`
- `vault/Theory/Synthesis - Urbit UI Ontology and Future Optics.md`

Key equations implemented:
- Snell's Law: n₁·sin(θ₁) = n₂·sin(θ₂)
- Fermat's Principle: minimize ∫ n ds
- Lensmaker's Equation: 1/f = (n₂/n₁ - 1)(1/R₁ - 1/R₂ + ...)
- Aberration scoring algorithms

## Exporting Results

The simulator can export:
- JSON summaries of simulation results
- NumPy arrays of interface media maps
- Configuration files for reproducible experiments
- Visualizations as PNG images

## Next Steps (Phase 0.2)

1. **LCARS Pattern Extraction**
   - Analyze quadrant-based layout principles
   - Implement shared-function detection
   - Develop LCARS-inspired layout algorithms

2. **Hoon Structure Analysis**
   - Parse Hoon AST for significance inference
   - Develop structure-to-style mapping
   - Integrate with optical simulation

3. **Integration with Urbit**
   - Connect to actual Hoon code analysis
   - Test with real Urbit applications
   - Develop styling notation prototype

## Contributing

To extend the simulator:

1. Add new interface media types
2. Implement additional optical principles
3. Create new analysis metrics
4. Develop visualization tools
5. Integrate with real interface testing

## References

1. *Toward a New Theory of Digital Optics* (vault/Theory/)
2. *Digital Optics Dictionary* (vault/Theory/Phase-0/)
3. *Implementation Roadmap* (vault/Praxis/)
4. Star Trek LCARS interface principles
5. Classical optics textbooks (for mathematical foundations)
## Notebook Creation Best Practices

When creating notebooks programmatically (for Phase 0.2+), use the `nbformat` library:

```python
import nbformat
from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell

# Create notebook
nb = new_notebook()
nb.cells = [
    new_markdown_cell("# Title"),
    new_code_cell("print('example')"),
]

# Write with validation
with open('notebook.ipynb', 'w') as f:
    nbformat.write(nb, f)
```

This ensures valid Jupyter notebook format and compatibility. The current `Digital_Optics_Phase0.ipynb` was created with valid JSON structure following nbformat conventions.

See `demonstrate_nbformat.py` for a complete example.
