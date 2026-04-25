# Phase 0.2: LCARS Research Plan

**Date:** 2026-04-17 (revised 2026-04-23)
**Status:** Phase 0.2 — In Progress
**Previous Phase:** 0.1 Complete
**Blocker:** High-resolution image acquisition

## Research Objectives

Extract implementable algorithms from Star Trek LCARS interface through three analytical lenses:

1. **Primordial/Perceptual**: Hardwired attention triggers and contrast usage
2. **Phenomenological/Intentional**: LCARS as 'world' with appearance logic (Badiou)
3. **Structural/Functional**: Quadrant algorithms, shared functions, dynamic behaviors

## Current Dataset

- **328** original screen images (lcars.org.uk, 72 DPI, 150-350px wide — inadequate for detailed analysis)
- **157** upscaled images (RealESRGAN — source quality too poor for text readability)
- **485** screens with metadata and analysis reports
- **167** animated screens (GIFs)
- Analysis reports: functional distribution, color palettes, complexity metrics, quadrant analysis

**Key limitation:** Original images are 72 DPI thumbnails. Text is unreadable (2-3px per character), colors are unreliable due to JPEG compression at low resolution, and layout details are lost. This is the primary blocker for Phase 0.2 progress.

## Methodology

### Phase A: Data Acquisition (CURRENT — BLOCKING)

Acquire high-resolution source images to replace or augment the existing catalog.

**Candidate sources:**
- **Blu-ray frame captures** — TNG remastered in HD (1080p). Capture frames from key LCARS scenes across TNG S3-7, DS9, VOY
- **Ex Astris Scientia** (ex-astris-scientia.org) — LCARS screen caps, potentially higher quality than lcars.org.uk
- **Memory Alpha / TrekCore** — fan sites with episode stills
- **LCARS fan reconstruction projects** (e.g., LCARS 47) — vector recreations that provide ground-truth geometry
- **AI upscaling from better source material** — the 157 existing upscaled images started from poor originals; better source material would produce usable results

**Acceptance criteria for image quality:**
- Minimum 720p resolution (1280x720) for full-screen captures
- Text readable at native resolution (no upscaling required for basic legibility)
- Colors representative of original broadcast (not degraded by multiple JPEG re-encodes)
- Sufficient coverage: at least 50 high-quality screens spanning science, medical, engineering, tactical, navigation functions

### Phase B: Automated Analysis (IN PROGRESS)

**B1. Complexity & Quadrant Analysis — COMPLETE**
- 473 images analyzed (2026-04-24)
- Complexity, edge density, quadrant variance metrics generated
- Output: `Analysis/Complexity/`, `Analysis/Quadrants/`

**B2. Semantic Analysis — CURRENT**
Use vision AI (gpt-4o-mini) to create a semantic metadata layer over pixel-level analysis. Each image receives structured categorization: functional type, dominant colors, layout structure, alert status, text content.

Category-aware prompting:
- **Screens** (326): Main displays, fixed installations. Prompt emphasizes information hierarchy, quadrant function, alert status.
- **Consoles** (87): Large fixed panels (helm, tactical, engineering). Prompt accounts for multi-function integration, physical station context, control layouts.
- **PADDs** (44): Portable devices. Prompt accounts for small form factor, simplified layouts, data-focused vs. control-focused.
- **MSD** (9): Technical schematics. Prompt focuses on subsystem identification, spatial orientation, engineering detail.
- **Other devices** (7): Handhelds (tricorders, scanners). Prompt accounts for specialized function, compact display.

Cost estimate: ~$0.01-0.02/image × 473 = ~$5-10.

**B3. Color Scheme Extraction — PENDING**
Extract actual hex color values from HD images, validate against prescribed LCARS palette in Pattern Library.

**B4. Animation Timing Analysis — PENDING** (167 animated screens)

### Phase C: Deep Analysis (Three-Layer Framework)

Apply the three-layer analytical framework to a curated subset of ~50 high-quality screens.

**Primordial Layer:**
- Luminance ratios for critical vs. normal elements
- Motion patterns: animation directs attention vs. indicates state
- Anthropomorphic cues: face-like patterns in AI/agent interfaces
- Emergency triggers: red alert protocols and primordial activation

**Phenomenological Layer:**
- World constitution: what makes LCARS a coherent 'world' vs. just a UI
- Transcendental ordering: element ranking by appearance intensity
- Localization functions: spatial and functional element relationships
- Atoms of appearance: minimal appearing units in LCARS

**Structural Layer:**
- Quadrant algorithms: allocation and organization logic
- Shared functions: interstitial element handling
- Emergency/deliberate transitions: significance reversal in crises
- Information hierarchy: what determines placement and timing

## Integration with Hylomorphic Optics

### Framework Application:
1. Primordial factors in refractive index calculations
2. Phenomenological intensity in Snell's Law extensions
3. LCARS world logic as case study for interface 'worlds'
4. Dynamic behaviors as time-dependent optical properties

### Significance Inference Development:
1. Test three-layer model on LCARS examples
2. Develop algorithms for attention vs. significance management
3. Create phenomenological appearance intensity metrics
4. Build primordial trigger detection systems

## Code Implementation

Planned simulation modules:
1. `simulations/examples/lcars_color_extractor.py` — Extract and validate color schemes
2. `simulations/examples/lcars_layout_analyzer.py` — Quadrant and layout pattern analysis
3. `simulations/examples/lcars_animation_analyzer.py` — GIF frame extraction and timing
4. Integration with existing digital optics simulator for LCARS-inspired interface evaluation

## Expected Deliverables

### Documentation:
1. `LCARS-Phenomenological-Analysis.md` — Badiouian appearance logic (exists, needs update with better data)
2. `LCARS-Pattern-Library.md` — Implementable algorithms and patterns (exists, needs validation)
3. `LCARS-Dynamic-Behavior.md` — Animation and transition patterns

### Data Products:
1. High-resolution image catalog (replacing/supplementing existing low-res set)
2. Color scheme database (validated against high-quality sources)
3. Animation timing database
4. Layout pattern database with quadrant analysis

## Success Criteria

- [ ] High-resolution image catalog acquired (min 50 screens at 720p+)
- [ ] Color extraction accuracy > 95% vs manual sampling on high-res images
- [ ] Layout pattern validation across 50+ screens
- [ ] Animation timing database for all 167 animated screens
- [ ] Three-layer analysis completed for curated subset (50 screens)
- [ ] Implementable algorithms extracted for quadrant organization
- [ ] Integration with digital optics simulator demonstrated
- [ ] Updated optical simulation with empirical LCARS parameters

## Risks and Mitigations

### Technical Risks:
1. **Image availability** — high-res LCARS screenshots may be hard to source legally
   - Mitigation: use Blu-ray captures (fair use for research), fan reconstructions, or commission manual recreation of key screens
2. **Color accuracy** — different sources may have different color grading
   - Mitigation: establish reference palette from multiple independent sources
3. **Analysis complexity** — start with clear, well-lit bridge scenes before edge cases

### Methodological Risks:
1. **Observer bias** — use multiple analysis passes with different focuses
2. **Over-interpretation** — ground all analysis in observable visual patterns
3. **Anachronism** — LCARS was designed in 1980s; interpret accordingly

---

**Phase 0.2 Initiated:** 2026-04-17
**Revised:** 2026-04-23
**Current blocker:** Image acquisition
**Next action:** Source high-resolution LCARS screenshots
