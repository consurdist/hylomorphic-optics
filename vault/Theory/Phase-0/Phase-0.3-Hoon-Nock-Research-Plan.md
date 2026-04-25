# Phase 0.3: Hoon AST & Nock Structure Analysis

**Date:** 2026-04-24
**Status:** Phase 0.3 Initiated
**Previous Phase:** 0.2 Complete (LCARS empirical validation)
**Target Environment:** Urbit (Hoon/Nock)

## Research Objectives

Test whether UI significance can be inferred from computational structure itself — from the most primitive level (Nock opcodes) through high-level language constructs (Hoon AST) to application-level patterns.

Core question: **Can we derive an interface from a program's structure without any explicit markup?**

## Background

### Why Hoon/Nock?

From the Synthesis document and Critical Analysis:
- **Nock** has 7 opcodes, no syntactic sugar — ideal for testing whether significance can be inferred from the most primitive computational structures
- **Hoon** provides structured AST with arms, nesting depth, type signatures — these map naturally to visual hierarchy
- **Urbit** is the target environment for the applied phase — Phase 0.3 provides the structural analysis that feeds into imperative UI generation

### What the Theory Predicts

From the Synthesis document ("Structure as Style"):
- **Order of arms** indicates importance
- **Nesting depth** creates visual hierarchy
- **Type signatures** suggest interaction patterns

From the LCARS Pattern Library (validated):
- Functional category determines layout type, density, control presence
- Quadrant allocation should balance for visual equilibrium
- Color system maps to departmental function

### What We Need to Establish

1. **Structural significance mapping:** How do Hoon AST features (arm order, nesting, type annotations) correlate with UI importance?
2. **Nock primordial analysis:** At the 7-opcode level, can we distinguish "significant" from "routine" computation?
3. **Structure-to-optics mapping:** How do structural properties translate to optical parameters (refractive index, focal properties, aberration)?

## Methodology

### Phase A: Hoon AST Analysis

**A1. Hoon Parser/AST Extractor**
- Build or integrate a Hoon parser that produces ASTs
- Extract: arm order, nesting depth, type signatures, function names, gate structure
- Target: parse real Urbit application code (Landscape, groups, chat, etc.)

**A2. Significance Extraction**
- For each AST node, compute structural features:
  - Arm position (first arm = most important?)
  - Nesting depth (deeper = more specific/less important?)
  - Type complexity (compound types = more significant?)
  - Name patterns (convention-based significance: `$` arm, `+$` types, `++` arms)
- Output: structural feature vector per node

**A3. Mapping to Optical Parameters**
- Structural features → refractive index (information density)
- Nesting depth → focal distance (depth in information hierarchy)
- Arm position → quadrant allocation
- Type complexity → aberration weight

### Phase B: Nock Opcode Analysis

**B1. Nock Semantics Mapping**
- Map each of the 7 Nock opcodes to a "primordial significance" level:
  - `0` (axis): structural navigation — high significance
  - `1` (literal): data — context-dependent
  - `2` (evaluate): computation — high significance
  - `3` (cell): structure — medium significance
  - `4` (increment): arithmetic — low significance
  - `5` (equality): comparison — medium significance
  - `6` (if-then-else): branching — high significance
  - `7` (compose): sequencing — medium significance
  - `8` (push): binding — context-dependent
  - `9` (call): invocation — high significance
  - `10` (hint): annotation — metadata significance
  - `11` (edit): modification — medium significance

**B2. Nock-to-UI Mapping**
- Test whether opcode frequency/profile predicts UI characteristics
- E.g., programs with high `6` (branching) might need more conditional display regions
- Programs with high `9` (call) might need more modular/pane-based layouts

### Phase C: Integration Testing

**C1. Test Cases**
- Parse 3-5 real Urbit applications
- Apply structural significance extraction
- Generate optical parameter maps
- Compare predicted layouts against actual (or hypothetical) interfaces

**C2. Validation**
- Do the structural predictions align with LCARS empirical patterns?
- Can a human recognize the "source code" from the generated interface?
- Does the system produce different interfaces for different programs?

## Expected Deliverables

### Documentation:
1. `Phase-0.3-AST-Analysis-Report.md` — Hoon structural analysis findings
2. `Phase-0.3-Nock-Analysis-Report.md` — Nock opcode significance findings
3. Updated `Digital Optics Dictionary.md` — new terms for structural parameters

### Code Implementation:
1. `simulations/examples/hoon_ast_parser.py` — Hoon AST extraction and feature computation
2. `simulations/examples/nock_analyzer.py` — Nock opcode analysis and significance mapping
3. `simulations/examples/structure_to_optics.py` — Structural features → optical parameters
4. Integration with existing digital optics simulator

### Data Products:
1. Hoon AST feature database (parsed applications with structural metadata)
2. Nock opcode profiles per application
3. Structure-to-optics mapping tables

## Technical Requirements

### Hoon Parsing
- **Challenge:** No mature Python Hoon parser exists
- **Approach:** Use Urbit's own parser via `hoonc` (Hoon compiler) or build a simplified parser for common constructs
- **Fallback:** Manual AST extraction from annotated source code

### Nock Analysis
- **Challenge:** Nock is low-level; most Urbit code is Hoon
- **Approach:** Compile Hoon to Nock (via `hoonc`), then analyze the Nock output
- **Fallback:** Analyze Nock from documented examples and textbook Nock programs

### Urbit Application Code
- **Source:** GitHub repositories for Landscape, groups, chat, and other Urbit applications
- **Format:** `.hoon` source files
- **Scope:** Start with 3-5 representative applications

## Success Criteria

- [ ] Hoon parser/AST extractor working on real code
- [ ] Structural feature vectors computed for at least 3 applications
- [ ] Nock opcode profiles generated for at least 3 applications
- [ ] Structure-to-optics mapping tables defined
- [ ] At least one interface generated purely from code structure (no markup)
- [ ] Comparison against LCARS empirical patterns shows alignment
- [ ] Integration with digital optics simulator demonstrated

## Risks and Mitigations

### Technical Risks:
1. **Hoon parsing complexity** — Hoon has unique syntax; existing parsers may be incomplete
   - Mitigation: Start with simplified parser for core constructs (arms, types, gates), expand as needed
2. **Nock compilation** — Requires Urbit toolchain or manual translation
   - Mitigation: Use documented Nock examples; manual compilation for initial test cases
3. **Scale** — Real Urbit applications are complex
   - Mitigation: Start with small, well-documented examples; scale up gradually

### Methodological Risks:
1. **Circular reasoning** — Testing whether structure predicts UI using hand-designed mappings
   - Mitigation: Use blind evaluation (generate interface, have human assess if it matches code intent)
2. **Overfitting to Urbit** — Results may not generalize beyond Hoon/Nock
   - Mitigation: Frame findings as "structural significance" principles, not Urbit-specific rules

---

**Phase 0.3 Initiated:** 2026-04-24
**Target Completion:** TBD (depends on Hoon parsing complexity)
**Next action:** Research Hoon parsing options; download Urbit application source code
