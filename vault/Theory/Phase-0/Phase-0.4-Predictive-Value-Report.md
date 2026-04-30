# Phase 0.4 B: Predictive Value Test — COMPLETE

**Date:** 2026-04-30
**Status:** Complete
**Verdict:** Organizational and computational complexity have weak predictive value for UI presence at the file level. Computational complexity has essentially no signal. Organizational complexity has a weak signal that varies in direction by language.

## Research Question

Does organizational complexity predict UI layout properties? Does computational complexity predict UI behavior properties?

## Method

1. Analyzed 22,076 non-trivial files (>50 lines) across 36 repos, 3 languages
2. Detected UI-serving files via pattern matching (framework imports, decorators, templates, route handlers)
3. Computed organizational density (imports + classes per line) and computational density (branches + loops per line)
4. Tested predictive value via logistic regression: P(UI) = f(org_density), P(UI) = f(comp_density), P(UI) = f(org_density, comp_density)
5. Compared model accuracy against naive baseline (always predict majority class)

### UI Detection

Improved detection added framework-specific patterns:
- **Python:** Odoo `@http.route`/`http.Controller`, Django `@api.route`, GTK `gi.repository`, templates `qweb`/`t-name`
- **JavaScript:** React/Vue/Angular imports, JSX patterns, hooks, Express routes
- **Rust:** actix-web, axum, warp, rocket route macros; iced/egui/gtk patterns; TUI frameworks

Detection rates after improvement:
- Python: 39.5% of files flagged as UI-serving
- JavaScript: 58.7%
- Rust: 51.1%

## Results

### Logistic regression: predicting UI presence from complexity

| Language | UI Rate | Model | R² (McFadden) | Accuracy | vs Naive |
|----------|---------|-------|---------------|----------|----------|
| Python (n=6,652) | 39.5% | Org → UI | +0.001 | 60.8% | +0.3% |
| | | Comp → UI | -0.003 | 60.5% | +0.0% |
| | | Both → UI | +0.001 | 60.9% | +0.4% |
| JavaScript (n=12,920) | 58.7% | Org → UI | +0.026 | 61.6% | +2.9% |
| | | Comp → UI | +0.002 | 58.7% | +0.0% |
| | | Both → UI | +0.027 | 61.8% | +3.1% |
| Rust (n=2,504) | 51.1% | Org → UI | +0.012 | 57.1% | +6.0% |
| | | Comp → UI | +0.000 | 51.2% | +0.1% |
| | | Both → UI | +0.013 | 56.7% | +5.6% |
| Overall (n=22,076) | 52.0% | Org → UI | +0.009 | 56.0% | +4.0% |
| | | Comp → UI | +0.011 | 58.3% | +6.2% |
| | | Both → UI | +0.019 | 57.6% | +5.6% |

### Weight directions (positive = UI files have higher density)

| Language | Org weight | Comp weight | Interpretation |
|----------|-----------|-------------|----------------|
| Python | +0.11 | -0.02 | UI files import slightly more, same computation |
| JavaScript | +0.29 | +0.10 | UI files import more and branch more |
| Rust | **-0.19** | -0.03 | UI files import LESS (direction conflict) |

### Relative weight: org vs comp

In all three languages, |w_org| > |w_comp|. Organizational density carries more signal than computational density for predicting UI presence, though neither is strong.

## Key Findings

### 1. Predictive power is weak

R² < 0.03 for all models. Neither dimension is a strong predictor of UI presence at the file level. The best model (JavaScript, bivariate) improves accuracy by only 3.1% over the naive baseline.

### 2. Computational complexity has essentially no predictive value

Comp → UI never beats the naive baseline in any single language. The computational dimension, while structurally real (orthogonal to organizational), does not predict whether a file is UI-serving.

### 3. Organizational complexity has a language-dependent signal

- Python/JS: positive correlation (UI files import more framework code)
- Rust: **negative** correlation (UI files are structurally simpler)

The direction conflict means organizational density does not universally predict UI. In Rust, imperative UI patterns (iced, egui) produce code with LESS module structure than non-UI code.

### 4. The theory predicts containers, not content

Consistent with the Phase 0.3 gap analysis: structural complexity predicts the CONTAINER (layout, hierarchy, density) but not the CONTENT (semantic meaning, UI type). UI presence is a content-level property — it's about what the code *does*, not how it's organized.

## Interpretation

### Why the signal is weak

UI presence is determined by **functional role** (does this code handle HTTP requests? render components? manage subscriptions?), not by **structural complexity**. A Flask controller with 3 lines of code and 1 decorator is UI-serving. A sorting algorithm with 200 lines of nested loops is not. The complexity measures capture the wrong dimension for this prediction.

### Why this doesn't invalidate the theory

The orthogonal dimensions are real structural properties. The question is whether they predict UI properties. The answer for UI *presence* is "barely." But this is the wrong question. The right question — which requires per-repository analysis, not per-file — is:

**Within a codebase, does the distribution of organizational and computational complexity across files predict how the UI is structured?**

This requires the 2D code fingerprint (Phase C), not per-file classification.

### The Rust direction conflict is informative

Rust UI code (iced, egui) is imperative — functions that define widgets inline, with minimal imports and class structure. Python/JS UI code is declarative — frameworks, imports, class hierarchies. The same functional role (UI) manifests as different structural profiles depending on the language paradigm. This means:

- The **role** of a file (UI vs non-UI) is independent of its structural profile
- The **structural profile** of UI code depends on language conventions
- A universal structural-to-UI mapping doesn't exist at the file level

## Implications

### For Phase C

The 2D code fingerprint should be tested at the **repository level**, not file level. A repo's aggregate position in (org, comp) space may predict its UI characteristics even if individual files don't.

### For the theory

The optical metaphor's "refractive index" (organizational density) and the new computational dimension both describe structural properties. Neither directly maps to functional properties like UI presence. The gap between structural characterization and functional prediction is the core challenge for the applied phase.

### For Phase B success criteria

- [x] Predictive value tested for both dimensions
- [x] Result: weak signal, language-dependent direction
- [x] Computational dimension has no independent predictive value for UI presence
- [ ] Predictive value for UI *type* and *density* (not tested — requires different methodology)

## Limitations

1. **File-level analysis may be the wrong granularity.** UI properties are emergent at the application level, not the file level.
2. **UI detection is imperfect.** Pattern matching misses unconventional UI patterns and false-positives utility files.
3. **Binary UI/non-UI classification is crude.** A more nuanced categorization (display vs input vs navigation vs data) might reveal relationships hidden by binary classification.

## Files

- Analyzer: `simulations/examples/predictive_analysis.py`
- Results data: `vault/Theory/Phase-0/Analysis/phase_0.4b_predictive_results.json`
- This report: `vault/Theory/Phase-0/Phase-0.4-Predictive-Value-Report.md`
