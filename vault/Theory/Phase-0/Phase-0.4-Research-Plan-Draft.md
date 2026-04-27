# Phase 0.4: Orthogonal Structural Dimensions

**Date:** 2026-04-25
**Status:** Draft — pending approval
**Previous Phase:** 0.3 Complete (Hoon AST & Nock analysis)
**Branch:** Emerged from empirical calibration tangent
**Scope:** 1-2 days, tightly focused

## Research Question

During Phase 0.3, we discovered that organizational complexity (AST) and computational complexity (Nock) are orthogonal structural dimensions (r = -0.049). This raises a foundational question:

**Is code structure inherently multi-dimensional, and does each dimension predict different aspects of the interfaces that emerge from code?**

If yes, this is a new first principle: any complete theory of code-to-UI mapping must account for multiple independent structural dimensions, not a single scalar "complexity."

## Scope

### Phase A: Universality Testing

**Question:** Is the orthogonality Hoon-specific or universal?

**Method:**
1. Select 2-3 non-Hoon languages with different structural characteristics:
   - **Python** — indentation-based nesting, class hierarchies, import graphs
   - **JavaScript** — callback depth, promise chains, module dependencies
   - **Rust** — trait complexity, type system depth, lifetime nesting

2. For each language, compute two independent structural measures:
   - **Organizational measure** (analogous to AST refractive index): nesting depth, import count, code density, class/function hierarchy depth
   - **Computational measure** (analogous to Nock profile): branching frequency, data operation count, function call density, arithmetic operations

3. Test orthogonality: Pearson correlation between the two measures across a corpus of files

**Expected outcomes:**
- If r < 0.1 in all languages: orthogonality is universal
- If r varies by language: orthogonality depends on language structure
- If r > 0.3 in all languages: the finding is Hoon-specific (Hoon's unique tree structure creates the independence)

**Data sources:** GitHub repositories for popular open-source projects in each language

### Phase B: Predictive Value Testing

**Question:** Does each dimension predict different things?

**Method:**
1. Using the Hoon data we already have (1,270 files, 35 UI-serving files):
   - Test whether organizational complexity predicts **UI layout properties** (density, hierarchy, quadrant balance)
   - Test whether computational complexity predicts **UI behavior properties** (interactivity, data flow, state management)

2. If other language data is available:
   - Test the same predictions in Python/JavaScript
   - Compare: do the same dimensions predict the same things across languages?

**Specific tests:**
- Does organizational n predict information density? (from LCARS data)
- Does computational n predict interactivity? (from UI detection)
- Does the 2D combination predict UI presence better than either dimension alone? (logistic regression)

**Expected outcomes:**
- If organizational predicts layout and computational predicts behavior: the two dimensions have distinct semantic roles
- If both predict the same things: the dimensions are redundant despite being uncorrelated
- If neither predicts anything: the dimensions are structurally real but not practically useful (yet)

### Phase C: 2D Code Fingerprint

**Question:** Can the two dimensions be combined into a useful characterization?

**Method:**
1. For each file, plot (organizational_n, computational_n) as a point in 2D space
2. Cluster files by their 2D position
3. Test whether clusters correspond to meaningful categories:
   - UI-serving vs non-UI
   - Complex vs simple
   - Application vs library
   - Different functional roles (identity, social, game, tool)

4. Define a "code fingerprint" as the 2D position

**Expected outcomes:**
- If clusters are meaningful: the 2D fingerprint is a useful characterization
- If clusters are random: the dimensions are real but not practically useful for classification
- If one dimension dominates: the 2D space collapses to 1D

### Phase D: Third Dimension

**Question:** Is there a dimension that neither organizational nor computational captures?

**Method:**
1. Analyze residuals: what structural variance is NOT captured by the two existing dimensions?
2. Candidate third dimensions:
   - **API surface complexity** — number of marks, scry paths, subscription channels
   - **State management complexity** — number of state transitions, migration patterns
   - **Dependency graph complexity** — import depth, circular dependencies, external coupling
   - **Temporal complexity** — event handling, scheduling, async patterns

3. For each candidate, test:
   - Is it correlated with organizational? (if yes, it's redundant)
   - Is it correlated with computational? (if yes, it's redundant)
   - Is it orthogonal to both? (if yes, it's a genuine third dimension)
   - Does it predict anything the other two don't?

**Expected outcomes:**
- If a third orthogonal dimension exists: code structure is at least 3-dimensional
- If no third dimension exists: two dimensions may be sufficient
- If the third dimension predicts UI properties the others don't: it's practically valuable

## Deliverables

### Documentation:
1. `Phase-0.4-Universality-Report.md` — orthogonality test results across languages
2. `Phase-0.4-Predictive-Value-Report.md` — what each dimension predicts
3. `Phase-0.4-Code-Fingerprint-Report.md` — 2D characterization results
4. Updated `Tangent-Orthogonal-Dimensions.md` — findings integrated

### Code Implementation:
1. Language-agnostic structural analyzer (extends AST parser to Python/JS/Rust)
2. Computational complexity profiler (language-agnostic opcode/operation counting)
3. 2D fingerprint visualization tool
4. Third dimension candidate analyzer

### Decision Point:
- If universality confirmed + predictive value demonstrated: formalize as new foundational principle
- If Hoon-specific or not predictive: record limitation, proceed to applied phase
- If third dimension found: extend framework before proceeding

## Success Criteria

- [ ] Orthogonality tested in at least 2 non-Hoon languages
- [ ] Predictive value tested for both dimensions
- [ ] 2D code fingerprint generated and clusters analyzed
- [ ] At least one third dimension candidate tested
- [ ] Decision made: formalize, extend, or proceed to applied phase

## Timeline

- Phase A (universality): 4-6 hours
- Phase B (predictive): 2-3 hours
- Phase C (fingerprint): 2-3 hours
- Phase D (third dimension): 2-3 hours
- Documentation: 1-2 hours

**Total: 1-2 days**

## Relationship to Existing Framework

This phase does NOT modify or replace the optical metaphor framework. It explores whether the orthogonal dimensions finding is a new principle that should be developed alongside (or eventually inform) the existing theory.

If the finding is confirmed as universal and predictive, it becomes a new foundational principle. If not, the limitation is recorded and the project proceeds to the applied phase with the existing framework.
