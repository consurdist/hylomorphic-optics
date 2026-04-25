# Phase 0.3 Nock Heuristic Correction

**Date:** 2026-04-25
**Status:** Inflection point — compose dominance finding was an artifact

## What Happened

The initial Nock opcode analysis (Phase B) predicted that UI files have 32.1% compose vs 16.4% non-UI — a +15.7% delta. This was reported as the key finding of the Nock analysis.

Validation against known Hoon-to-Nock compilation rules revealed the heuristic was significantly miscalibrated:

| Opcode | Heuristic | Rule-based | Delta |
|--------|-----------|------------|-------|
| literal | 10.2% | 30.5% | -20.3% |
| compose | 19.0% | 3.6% | +15.4% |
| push | 13.2% | 4.2% | +9.0% |
| increment | 1.0% | 10.0% | -9.0% |
| axis | 13.2% | 21.3% | -8.1% |
| edit | 1.0% | 6.9% | -5.9% |
| call | 13.9% | 8.1% | +5.8% |
| evaluate | 11.6% | 0.0% | +11.6% |

**7 of 12 opcodes had significant (>5%) discrepancies.**

## Impact on Findings

**REVOKED:** The "compose dominance" finding (UI files = 32.1% compose) was an artifact of the heuristic, not a real structural property. The rule-based analysis shows compose is only 2-7% of actual Nock operations.

**REVISED:** The actual most common Nock opcodes are:
1. **Literal (opcode 1): ~30%** — Hoon code is full of constant values
2. **Axis (opcode 0): ~21%** — limb/arm access is fundamental
3. **Increment (opcode 4): ~10%** — arithmetic is more common than predicted
4. **Call (opcode 9): ~8%** — function invocation
5. **Edit (opcode 11): ~7%** — mutation is more common in practice

## Root Cause

The heuristic mapped structural features (arm count, nesting depth) to opcode frequencies, but the relationship is not linear. For example:
- Arm count doesn't predict literal frequency (literals are everywhere, not just in arms)
- Nesting depth doesn't predict composition (composition happens within arms, not between them)
- The heuristic over-weighted structural operations (axis, push, compose) and under-weighted data operations (literal, edit, increment)

## Corrective Action

1. Re-run the Nock analysis using the rule-based approach (construct counting) rather than the heuristic
2. Re-test the UI/non-UI comparison with corrected profiles
3. Update the Nock Analysis Report with corrected findings
4. If the UI/non-UI difference is no longer significant, report that honestly

## What Survives

- The AST refractive index analysis (Phase A) is unaffected — it uses structural features directly, not opcode predictions
- The LCARS alignment finding (median n=1.443) is unaffected
- The standard Gall agent arms finding is unaffected
- The orthogonal dimensions finding (AST vs Nock correlation = 0.001) used the heuristic, so it needs re-validation
