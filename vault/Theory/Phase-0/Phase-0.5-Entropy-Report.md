# Phase 0.5 Entropy Phase: Information-Theoretic Analysis — COMPLETE

**Date:** 2026-05-20
**Status:** Complete
**Verdict:** Entropy signals are language-dependent, not universal. Confirms that no single statistical measure captures UI semantics across languages.

## Results

### Entropy measures tested
- **Token entropy:** Shannon entropy of word token distribution
- **Character entropy:** Shannon entropy of character distribution
- **Keyword entropy:** Shannon entropy of control flow keyword distribution
- **Compression ratio:** Kolmogorov complexity proxy (zlib compression ratio)

### Predictive value

**Cross-language (n=22 repos):**
| Measure | r(UI rate) |
|---------|-----------|
| Token entropy | -0.38 |
| Keyword entropy | -0.31 |
| Char entropy | +0.16 |
| Compression ratio | +0.17 |

**Within Python (n=10):**
| Measure | r(UI rate) |
|---------|-----------|
| Keyword entropy | **-0.84** |
| Token entropy | **-0.76** |
| Compression ratio | **+0.51** |
| Char entropy | -0.20 |

**Within JavaScript (n=12):**
| Measure | r(UI rate) |
|---------|-----------|
| Keyword entropy | +0.38 |
| Token entropy | +0.24 |
| Char entropy | +0.15 |
| Compression ratio | -0.29 |

## Key Findings

### 1. Entropy signals are language-dependent, not universal
Python UI apps have LOW entropy (repetitive framework patterns). JS UI apps have HIGH entropy (diverse hooks/events). The directions are opposite.

### 2. Python: framework code is compressible
r(compression ratio, UI) = +0.51 — Python web apps (Flask, Django, Odoo) use repetitive framework patterns that compress well. Tools and libraries have more diverse code.

### 3. JavaScript: UI code has higher keyword entropy
r(keyword entropy, UI) = +0.38 — JS UI apps use a wider variety of control flow keywords (hooks, events, handlers). This makes sense: React components use useState, useEffect, useCallback, useMemo — many different keyword patterns.

### 4. No universal entropy signal exists
The opposite directions in Python vs JavaScript mean entropy cannot be used as a universal, language-agnostic predictor. It's framework-dependent.

### 5. Computational kinetics extension
Entropy of operational distributions (keyword entropy) does capture something real — the diversity of control flow patterns. But it doesn't extend the kinetics dimension in a useful way for prediction.


## Hoon Entropy Analysis

Hoon was also analyzed (10 reference apps, 679 files).

### Entropy ranges by language

| Measure | Hoon | Python | JavaScript |
|---------|------|--------|------------|
| Token entropy (mean) | 5.27 | 6.46 | 5.91 |
| Char entropy (mean) | 4.31 | 4.65 | 4.80 |
| Compression ratio (mean) | 0.440 | 0.348 | 0.372 |

### Key observations

1. **Hoon has the lowest token entropy** — constrained vocabulary (runes, standard arm names). The symbolic syntax uses fewer distinct tokens.

2. **Hoon has the lowest character entropy** — rune-based syntax (|=, ^-, ?+, etc.) is more repetitive than English keywords.

3. **Hoon has the highest compression ratio** — LEAST compressible. Its information-dense symbolic syntax doesn't compress well. Python/JS compress better because of whitespace, English keywords, and repetitive patterns.

4. **Hoon's compression ratio range is the tightest** (0.424–0.458 vs Python 0.310–0.410). Hoon code is structurally more uniform regardless of app complexity.

5. **Hoon keyword entropy is very low** (0.42–0.92 vs Python 2.08–2.78). Hoon's rune system produces highly predictable keyword distributions.

### Implications

Hoon's structural uniformity means entropy-based signals would have less discriminating power — all Hoon files look similar at the entropy level. This reinforces the finding from Stream A: Hoon's advantage is in its TYPE system (marks, scry paths), not in statistical properties of its code.

## MITNEA Note
Entropy is purely structural — it requires no domain knowledge. But it doesn't predict UI properties universally. The finding that it's language-dependent is itself a MITNEA-relevant result: even the most "pure" structural measure requires language-specific calibration.

## Files
- Data: `vault/Theory/Phase-0/Analysis/phase_0.5_entropy_results.json`
- This report: `vault/Theory/Phase-0/Phase-0.5-Entropy-Report.md`
