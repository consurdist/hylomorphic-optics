# Phase 0.3: Hoon AST & Nock Structure Analysis

**Date:** 2026-04-24
**Status:** Phase 0.3 Complete
**Previous Phase:** 0.2 Complete (LCARS empirical validation)
**Target Environment:** Urbit (Hoon/Nock)

## Research Objectives

Test whether UI significance can be inferred from computational structure itself — from the most primitive level (Nock opcodes) through high-level language constructs (Hoon AST) to application-level patterns.

Core question: **Can we derive an interface from a program's structure without any explicit markup?**

## Background

### Why Hoon/Nock?

From the Synthesis document and Critical Analysis:
- **Nock** has 12 opcodes (0-11), no syntactic sugar — ideal for testing whether significance can be inferred from the most primitive computational structures
- **Hoon** provides structured AST with arms, nesting depth, type signatures — these map naturally to visual hierarchy
- **Urbit** is the target environment for the applied phase — Phase 0.3 provides the structural analysis that feeds into imperative UI generation

**Note on Nock opcodes:** Our earlier documentation referenced "7 opcodes" — this was incorrect. Nock has 12 opcodes (0-11) in its current specification (vere-4.4). The original Nock had fewer; it has expanded over time.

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
2. **Nock primordial analysis:** At the 12-opcode level, can we distinguish "significant" from "routine" computation?
3. **Structure-to-optics mapping:** How do structural properties translate to optical parameters (refractive index, focal properties, aberration)?

## MCP Access — What This Enables

Running ship ~hopweb on localhost:8082 with MCP server (19 tools) gives us:

**Live code access:**
- `list-files` — enumerate Hoon source on any desk (base, mcp, groundwire)
- `get-file` — read individual Hoon files (has network issues, but files accessible locally via pier at `/home/stephen/.local/share/groundwire-alpha/hopweb-.../`)
- `build-file` — compile Hoon source and verify syntax
- `insert-file` / `commit-desk` — write new Hoon code for testing

**Live execution:**
- `poke-our-agent` — send data to Gall agents (requires Hoon syntax)
- `scry-agent` — read agent state via scry endpoints
- `run-tests` — run Hoon test suites
- `install-app` / `nuke-agent` — manage agent lifecycle

**Available Hoon source (55+ files across 3 desks):**
- MCP desk: server, tools, prompts, libs, marks, types, threads, tests
- Base desk: 30+ apps (dojo, hood, spider, herm, etc.)
- GroundWire desk: Bitcoin/wallet tools, BIP32/39, PSBT

**What this enables for Phase 0.3 that wasn't possible before:**
1. Parse real Hoon code from multiple production codebases (not just examples)
2. Run Hoon code and observe its structure at runtime
3. Create test desks and write Hoon programs to validate structural significance mappings
4. Use MCP to build custom tools that analyze Hoon ASTs on the ship itself
5. Compare structural properties across codebases (MCP server vs standard Urbit apps vs GroundWire)

## Resources

### Official Documentation
- **Hoon Standard Library:** https://docs.urbit.org/hoon/stdlib — comprehensive reference (sections 1a through 5f)
- **Nock Definition:** https://docs.urbit.org/nock/definition — formal specification
- **Nock Specification:** https://docs.urbit.org/nock/specification — implementation details
- **Nock Jets:** https://docs.urbit.org/nock/jetting — fast hints and performance
- **Hoon Reference:** https://docs.urbit.org/language/hoon — language overview, runes, types
- **Zuse (Standard Library):** https://docs.urbit.org/hoon/zuse — practical library functions
- **Dojo Tools:** https://docs.urbit.org/user-manual/os/dojo-tools — command reference
- **LLM-friendly docs:** https://docs.urbit.org/llms.txt — structured for AI consumption

### Books and Tutorials
- **Hoon School:** https://developers.urbit.org/guides/core/hoon-school — official learning path
- **An Urbit Walkthrough (Philip Monk):** step-by-step guide to Urbit development
- **The Urbit Book:** foundational concepts

### GitHub Repositories
- **urbit/urbit** — main Urbit monorepo (vere runtime, hoon compiler, arvo kernel)
- **urbit/hoon** — Hoon compiler source (reference for AST structure)
- **gwbtc/groundwire** — GroundWire Urbit distribution (our ship runs this)
- **gwbtc/urbit-mcp** — MCP server (already cloned, 55 Hoon files to analyze)
- **tlon-io/landscape** — Landscape UI (front-end Urbit app, complex Hoon codebase)
- **urbit/urbit-docs** — documentation source

### On-Ship Resources
- `/mcp` desk: 55 Hoon files (server, tools, libs, marks, types, threads, tests)
- `%base` desk: 30+ standard apps (dojo, hood, spider, herm, etc.)
- `%groundwire` desk: Bitcoin/wallet codebase
- MCP `list-files` and `get-file` tools for programmatic access

### Local Source Files
- MCP desk mounted at: `/home/stephen/.local/share/groundwire-alpha/hopweb-.../mcp/`
- 55+ Hoon files readable directly from filesystem

## Methodology

### Phase A: Hoon AST Analysis — IN PROGRESS

**A1. Hoon Parser/AST Extractor — COMPLETE**
- Built `simulations/examples/hoon_ast_parser.py` — extracts arm definitions, type annotations, imports, core structure, nesting depth
- Tested on MCP desk (60 Hoon files, 60/60 parsed)
- Extracts: arm names, positions, nesting depth, type complexity, import count, code density
- Outputs structural feature vectors and optical parameter mappings

**A2. Significance Extraction — IN PROGRESS**
- First analysis on MCP desk: 27 files with arms, 33 types/resources-only files
- Refractive index range: 1.269–1.906 (maps to LCARS range: text n=1.33 to multimedia n=1.8)
- Structural complexity: 0.187–1.506
- Nesting depth: 0–4.46
- Standard Gall agent arms appear in 7 files (full set: on-init through on-fail)
- Most complex: json-utils (n=1.837, depth=4.46), strandio (n=1.906, 85 arms)
- Output: `Analysis/Hoon-AST/mcp_desk_analysis_20260425.json`

**A3. Mapping to Optical Parameters — COMPLETE**
- First mapping implemented: structural features → refractive index, focal distance, quadrant organisation
- Refractive index formula: n = 1.0 + nesting*0.15 + type_complexity*0.1 + imports*0.05 + density*0.2
- Initial results align with LCARS range (text n=1.33 to multimedia n=1.8)

### Phase B: Nock Opcode Analysis — COMPLETE

**B1. Nock Semantics Mapping — COMPLETE**
- Mapped Hoon AST constructs to all 12 Nock opcodes (0-11)
- Heuristic profile generator: hoon_ast_features → predicted opcode distribution
- Primordial significance levels assigned (0.15–0.95 range)
- 808 files profiled across 14 codebases

**B2. Nock-to-UI Mapping — COMPLETE**
- Top 5 opcodes: compose (19%), call (13.9%), axis (13.2%), push (13.2%), evaluate (11.6%)
- KEY FINDING: UI files have 32.1% compose vs 16.4% non-UI (+15.7% delta)
- Composition is the strongest predictor of UI presence
- Nock and AST refractive indices are orthogonal (correlation 0.001)
- Output: `Analysis/Hoon-AST/nock_opcode_analysis_20260425.json`
- Report: `Phase-0.3-Nock-Analysis-Report.md`

### Phase C: Integration Testing — COMPLETE

**C1. Test Cases — COMPLETE**
- Parsed 5 real Urbit applications (mcp-server, rumors, astrolabe, blog, chess)
- Applied structural significance extraction to all
- Generated optical parameter maps (refractive index, complexity, focal distance)
- Produced two sets of interface layouts:
  - v1: pure imperative (structural features only)
  - v2: reference with semantic classification (documented as hand-coded)

**C2. Validation — COMPLETE**
- Structural predictions produce consistent, non-trivial layouts (v1)
- The v1 output captures organizational structure (quadrant placement, hierarchy) but not visual form
- Gap between v1 and v2 quantifies theory development needed for the applied phase
- Arm-level code body analysis identified as future work (applied phase)
- Methodology divergence documented: `Phase-0.3-POC-Methodology-Note.md`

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
