# Fallback Research Options: Semantic Inference Approaches

**Date:** 2026-04-30
**Status:** Deferred — to be pursued if Phase 0.4 C-D and the applied phase don't achieve sufficient semantic inference
**Origin:** Emerged from Phase 0.4 B findings and subsequent cogitations on the structure-to-semantics gap

## Context

Phase 0.4 B demonstrated that structural dimensions (organizational and computational complexity) don't predict UI presence or type at the file level. The orthogonal dimensions are real and universal, but they describe structural properties, not functional ones. Bridging the gap between structure and semantics requires supplementary approaches.

The following 8 approaches are catalogued here as fallback research options. They are NOT incorporated into the current Phase 0.4 plan (A-D). They should be pursued as a **new dedicated phase** (Phase 0.5 or Phase 1.0, depending on where the project stands) if the current trajectory doesn't yield sufficient results.

**Why a new phase, not revision of existing phases:** The orthogonal dimensions finding (Phase A) and the predictive value test (Phase B) are complete, self-contained results. Going back to revise them would muddy clean findings. The alternative approaches are qualitatively different from structural analysis — they require different tools, different data, and different methodology. Keeping them separate preserves the empirical rigor of the structural work while giving the semantic work room to develop on its own terms.

---

## Catalogued Approaches

### 1. Linguistic Analysis of Identifiers

**What:** Tokenize function/variable/class names, classify into semantic categories (spatial, temporal, interactive, display, data, navigation, state, network).

**Why promising:** Names carry semantic weight that structure doesn't. `handle_click` vs `sort_array` vs `fetch_user` are structurally identical but semantically distinct. This is the most direct approach to semantic inference.

**Why deferred:** Requires NLP tooling. Token classification categories need to be defined per language. Assumes meaningful naming conventions (fails on `x`, `tmp`, `process_data`). Non-English codebases would fail.

**Estimated effort:** 2-3 days for prototype, 1 week for robust implementation.

**Dependencies:** None — can work on any corpus.

---

### 2. Type Signature Analysis

**What:** Extract type annotations and map type patterns to UI archetypes. `(Event) -> State` = event handler. `() -> Html` = render function. `State -> State` = reducer.

**Why promising:** Very strong signal when types are available. TypeScript and Rust have rich type systems. Hoon has the most expressive types of all — the type system IS a partial semantic encoding.

**Why deferred:** Python type hints are optional and often absent. JavaScript (non-TS) has no types. The mapping from types to UI forms needs to be defined, not inferred — this is specification, not discovery.

**Estimated effort:** 3-5 days. Hoon subset could be done in 1 day (types are explicit).

**Dependencies:** Best paired with approach 4 (API surface) — types + API surface together are stronger than either alone.

---

### 3. Dependency Graph Centrality

**What:** Build import/dependency graphs. Compute centrality measures (in-degree, out-degree, betweenness, PageRank). Test whether graph position predicts UI role.

**Why promising:** Captures relational properties that per-file analysis misses. Language-agnostic. No naming assumptions. A file that bridges multiple modules is likely an orchestrator — and UIs are orchestrators.

**Why deferred:** Requires building the full dependency graph for each codebase (computationally expensive). Graph properties may not map cleanly to UI roles. Circular dependencies confuse centrality measures. Needs per-language import parsers.

**Estimated effort:** 1 week for prototype across all languages.

**Dependencies:** Benefits from approach 1 (names enrich graph nodes) and approach 5 (I/O enriches edge semantics).

---

### 4. API Surface Extraction

**What:** Detect what code exposes to the outside world — exported functions, HTTP endpoints, CLI commands, event emitters. Classify surface types (data endpoints → display, action endpoints → interactive, event streams → live/dynamic).

**Why promising:** Directly relevant to UI generation — the API surface IS the contract between code and interface. Hoon already does this (marks, scry paths, subscriptions). This is the most semantically meaningful approach.

**Why deferred:** Requires parsing framework-specific patterns for each language. `@app.route` (Flask) vs `app.get` (Express) vs `#[get("/")]` (actix-web) — each needs custom extraction. High implementation cost per language.

**Estimated effort:** 1 week per language. Hoon subset already done (enhanced parser).

**Dependencies:** Standalone — this is the most independent approach.

---

### 5. I/O Data Flow Analysis

**What:** Track what data enters a file and what exits. Classify I/O types: user input → interactive, database reads → display, database writes → mutation, network requests → integration, rendering output → display.

**Why promising:** Captures what the code ACTUALLY DOES, not how it's structured. Directly maps to UI semantics.

**Why deferred:** Requires runtime analysis or deep static analysis. Hard to detect I/O from source alone (is `process(data)` reading a database or transforming an array?). Very language/framework specific. Potentially intractable for large codebases.

**Estimated effort:** 2+ weeks. May require instrumentation or dynamic analysis.

**Dependencies:** Best paired with approach 3 (graph) — graph + I/O together define the full data flow through the codebase.

---

### 6. Information-Theoretic Measures

**What:** Compute Shannon entropy of token distributions, depth distributions, branch distributions, operation distributions. Test whether entropy predicts UI properties.

**Why promising:** Truly language-agnostic. Doesn't depend on naming, types, or framework patterns. Captures "surprise" and "information density" directly. If it works, it's the holy grail of framework-independent semantic inference.

**Why deferred:** Very speculative. No clear theoretical reason why entropy would predict UI type rather than just complexity. May just re-discover that complex code is complex. Low prior probability of success.

**Estimated effort:** 1-2 days for prototype (entropy is easy to compute).

**Dependencies:** None — pure statistical analysis.

---

### 7. Phenomenological Operationalization

**What:** Translate Badiou's "transcendental" (the logic of appearance in a world) into computable properties. Operationalize "degree of existence" as a measurable quantity derived from relational context, not intrinsic structure.

**Why promising:** Theoretically grounded in the existing framework. Explains WHY per-file analysis fails (significance is relational). Points toward codebase-level analysis. Provides philosophical foundation for the 2D fingerprint approach.

**Why deferred:** "Transcendental" is a philosophical concept, not a measurable quantity. Needs translation into computable properties — this is a research problem in itself. May be intractable.

**Estimated effort:** Unknown — this is blue-sky research.

**Dependencies:** Best approached after Phase C (2D fingerprint) — if the fingerprint approach works, the phenomenological interpretation may emerge naturally.

---

### 8. Compositional Architecture (Structure + Semantics)

**What:** Two-stage inference: Stage 1 uses structural analysis to determine the UI container (layout, hierarchy, density). Stage 2 uses semantic extraction (any of approaches 1-5) to determine the UI content (what goes inside each container).

**Why promising:** Preserves all structural work (Phases 0.1-0.4 A are Stage 1). Adds semantics as a complementary layer. Doesn't require abandoning the optical metaphor. Provides a clear architecture for the applied phase.

**Why deferred:** The two stages need to be connected — the interface between structural and semantic signals is undefined. Weighted sum? Constraint satisfaction? Neural network? The combination method is an open research question.

**Estimated effort:** Depends on which semantic approach(es) are used for Stage 2.

**Dependencies:** Integrates approaches 1-5 as Stage 2 implementations.

---

## Recommendations

### Phase allocation

These approaches should form a **Phase 0.5: Semantic Inference** (or Phase 1.0 if the project transitions to applied work before pursuing them). Rationale:

1. **Phase 0.4 A-B are complete clean results.** The orthogonality finding and the predictive value test are self-contained. Revising them would compromise empirical clarity.

2. **The approaches are qualitatively different.** Structural analysis uses AST parsing and statistical correlation. Semantic inference uses NLP, graph theory, type systems, and API detection. They need different tools, different skills, and different methodology.

3. **Some approaches are speculative.** Approaches 6 (entropy) and 7 (phenomenological) are blue-sky. Mixing them with the rigorous structural work would dilute the empirical standard.

### Recommended priority order

If pursued, tackle in this order:

1. **Approach 4 (API surface)** — already partially done for Hoon. Extend to Python/JS/Rust. Highest semantic signal per unit effort.
2. **Approach 1 (Linguistic)** — most direct semantic extraction. Quick to prototype. Test whether name categories predict UI properties.
3. **Approach 2 (Type signatures)** — strong for TypeScript and Rust. Hoon subset trivially available.
4. **Approach 8 (Compositional)** — the integration architecture. Define how Stage 1 (structural) and Stage 2 (semantic) combine.
5. **Approach 3 (Graph centrality)** — relational analysis. Expensive but potentially high value.
6. **Approach 5 (I/O analysis)** — high value but high cost. Best approached incrementally.
7. **Approach 6 (Entropy)** — speculative. Quick to test, low probability of success.
8. **Approach 7 (Phenomenological)** — theoretical. Best approached after other approaches provide empirical grounding.

### Decision gate

Pursue Phase 0.5 if:
- Phase 0.4 C (2D fingerprint) shows that codebase-level structural analysis has predictive value (i.e., the container constraint is tight enough)
- AND the applied phase needs semantic inference that the structural layer can't provide
- AND resources/priorities allow for another research phase

Don't pursue if:
- Phase C shows the structural constraints are too loose (even codebase-level analysis doesn't narrow the UI space enough)
- OR the project pivots to pure theoretical contribution (the orthogonality finding is publishable on its own)
- OR Hoon-specific implementation (where semantics IS structural) is sufficient for the first prototype

---

## Files

- This document: `vault/Theory/Phase-0/Fallback-Research-Options-Semantic-Inference.md`
- Related cogitations: `vault/Theory/Phase-0/Phase-0.4-Cogitations-Structure-Semantics-Gap.md`
