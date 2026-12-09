**Part 4 verdict: NOT EVALUATED. The generalised method FAILED its own pre-registered synthetic validation (Part 2), so it
was not applied to real data, and the 60% proportion does not exist. Claim 1b therefore does not proceed to Phase 10
on this phase's evidence. The decision on how to continue is the principal investigator's.**

# Phase 8.1: generalised decomposition, pre-registered (2026-12-09)

Diagnostic, not confirmatory (Phase 4 is derivation data). Registration: `docs/claim1b_registration_v2.md`, Commit 1
`47453ca`, pushed before any Phase 8.1 real-data load. Code: `decomposition.py` (Phase 8.1 block; the Phase 8 functions
are unchanged), `tests/test_decomposition_generalised.py`, `scripts/phase8_1_repairs.py`. Tables:
`results/tables/phase8_1_*.csv`.

## 1. Order of work (A3, declared)

The prompt placed the repairs (Part 0) first, but they load Phase 4 real data, which Commit 1 had to precede. Both
repair procedures were therefore fixed in the registration (section 0) and executed after the push. The repairs do not
depend on the generalised method, so they were run even though Part 2 failed. Parts 3 and 4 were not run.

## 2. Part 2: synthetic validation, FAILED

| Block | Registered criterion | seed 42 | seed 7 | Result |
|---|---|---|---|---|
| (a) affine-Gaussian, generalised vs Phase 8 closed form (36 cells, N 2e6) | AUROC <= 0.002 | 0.0011 | 0.0007 | PASS |
| | slope <= 0.010 | 0.0056 | 0.0053 | PASS |
| | intercept <= 0.020 | 0.0135 | 0.0187 | PASS |
| (b) hold-by-construction cases: D1 and D2 HOLD | all 16 cells | 7/8 D1 | 7/8 D1 | **FAIL** |
| (b) prediction errors in those cases | AUROC <= 0.005 / slope <= 0.025 / intercept <= 0.050 | max 0.0014 / 0.0137 / 0.0158 (both seeds) | | met |
| (b) D1 detects score-dependent noise | 4/4 FAILS | 2/2 | 2/2 | PASS |
| (b) D2 detects curved_breaking and reversed | 8/8 FAILS | 4/4 | 4/4 | PASS |

- **The failure.** In `curved_monotone` at prevalence 0.15, D1 returns FAILS on both seeds, where it should hold by
  construction. The anaemic class's tercile-median range is 0.24 and 0.23 robust SD, against the 0.2 materiality bound.
  The IQR ratios (1.02, 1.05) are fine.
- **Diagnosis.** The 4 knots are placed at pooled quantiles of s. At prevalence 0.15 that puts them mostly in the
  majority class, and the 3-df spline under-fits the tanh curvature in the minority class's score region. D1 is
  correctly reporting that ĝ misfits there.
- **What breaks.** The registration claimed this case holds. The registered method (fixed df and knot rule) and the
  registered D1 bound do not achieve that. The predictions in the failing cells are still accurate (errors 0.0014,
  0.0137, 0.0158), so the defect is the condition test's specificity under spline misfit, not the predictor.
- **Not done (would be assumption-shopping without PI agreement):** more knots, class-balanced knot placement, or a
  different D1 bound. Each is a candidate for a v3 registration. The failing test is kept as a strict `xfail`
  carrying the reason; its thresholds are unchanged.
- Also observed: in `curved_breaking` at prevalence 0.15, D1 FAILS as well (misfit at the bend) alongside the
  required D2 FAILS.
- Full tables: `phase8_1_generalised_gate_affine.csv` and `phase8_1_generalised_gate_hard.csv`.

## 3. Part 0: the two repairs and what they changed

### Repair 1: censoring

- **Reproduction:** Phase 4's fold procedure was re-run, and it reproduces the stored raw logits to <= 7.3e-11
  wherever min(p_raw, 1 - p_raw) > 1e-6.
- **Declared deviation (A3):** the registered "within 1e-6 on all unclipped rows" check cannot pass as written. On 36
  Eyes-Defy and 58 Girija rows with p_raw within 1e-6 of 1, the STORED logit(p_raw) carries float64 rounding up to
  4 eps/(1 - p), up to 7.7e-5 here. Every such row lies inside that bound. The check was applied in precision-aware form
  (1e-6 + 4 eps/(1 - p)). This concerns a repair's reproduction check, not the method, the conditions or the threshold;
  flagged for PI review.
- **Recovered:** every row Phase 4 had clipped now has its exact deployed logit (s = Platt(decision_function)).
- **What changed in Phase 4 point estimates (A7).** Full table: `phase8_1_phase4_repaired.csv`, old vs new. Bootstrap
  CIs were not recomputed (declared).
  - **Girija clean baseline:** joint (a, b) moves from (0.351, 1.243) to **(0.003, 1.016)**, because of one row. Every
    Girija condition's intercept and slope move with it; for example, the control intercepts shift by about -0.35.
  - **Girija white balance:** AUROC 0.529 -> **0.579** at 2x and 0.513 -> **0.571** at 3x (930 and 1,127 rows
    un-tied). At dataset scale the AUROC is unchanged (0.655), but (a, b) moves from (-1.22, 0.29) to (-1.71, -0.01).
  - **Girija exposure at dataset scale:** AUROC unchanged, (a, b) from (-0.14, 0.81) to (-0.63, 0.54).
  - **Girija illuminant 3x:** (a, b) from (-0.56, 0.15) to (-1.69, 0.00).
  - **Eyes-Defy white balance:** AUROC 0.264 -> **0.187** at 2x and 0.324 -> **0.171** at 3x. At dataset scale it is
    unchanged (0.654), but the slope goes from 0.204 to 0.115.
  - **Eyes-Defy melanin at dataset scale:** slope 0.251 -> **0.014**, intercept -0.04 -> -0.30.
  - **Eyes-Defy illuminant at dataset scale:** AUROC 0.478 -> 0.486.
  - **Unchanged:** the Eyes-Defy clean baseline (no clipped clean row), and every condition without clipped rows,
    including the three blind-regime conditions in section 5.
  - **Summary:** dataset-scale AUROCs change by <= 0.01, so the Phase 4 Claim 1 verdicts on AUROC are not affected.
    Clipping, however, materially biased Phase 4's slopes and intercepts in the strongly perturbed conditions. The
    uncensored slopes sit closer to 0 (melanin at dataset scale 0.251 -> 0.014; white balance 2x -0.370 -> -0.005).
    Phase 4's "slope -> about 0" statement is, if anything, strengthened.

### Repair 2: single frozen model

| | Eyes-Defy | Girija |
|---|---|---|
| clean AUROC, APPARENT (in-sample, optimistic) | **0.978** | **0.849** |
| clean AUROC, held-out half (refit on the other half) | 0.782 | 0.688 |
| sigma2_w, apparent (all participants) | 0.286 | 0.327 |
| sigma2_w, apparent, on the held-out half's participants | 0.262 | 0.357 |
| sigma2_w, held-out half (honest) | **1.509** | **0.143** |
| clean calibration of the apparent score: joint (a, b), Cox p | (2.18, 8.62), p < 1e-10 | (3.81, 3.60), p < 1e-10 |

- **sigma2_w changes 5.3-fold on Eyes-Defy and 2.3-fold on Girija, in OPPOSITE directions.** On Eyes-Defy the apparent
  score's within-class variance is SMALLER than the honest one, which would INFLATE gamma. That contradicts the
  premise in the phase prompt (optimism inflates sigma2_w and deflates gamma). On Girija it is larger, as the prompt
  expected. The direction is dataset-dependent.
- **The frozen model fails D4 at baseline, by a wide margin.** The Platt map is fitted on out-of-fold predictions
  (slope 0.20 / 0.30) and applied to in-sample raw logits, which are already separated. The result is a strongly
  UNDER-confident apparent score (b 8.6 and 3.6).
- **Consequence.** As registered, the frozen-model score would make P2 uninterpretable (D4 fails), and its gamma
  scaling would be off by a dataset-dependent factor of 2-5. This finding about the registered design is reported
  under B12 and goes to the PI with the Part 2 failure.

## 4. Part 3 real-data table

**Not produced.** Under the registration (section 6), a failed validation means the method is not applied. No D1-D4
verdict and no prediction was computed on real data. The frozen-model scores are saved privately
(`data/processed/phase8_1_scores_*.csv`) for whichever design the PI chooses.

## 5. Power statement (C8; reported regardless of the verdict)

Minimum detectable dAUROC at 80% power, from Phase 4's paired bootstrap: median **0.106** on Eyes-Defy (range
0.001-0.151) and **0.043** on Girija (0.002-0.078).

| Blind-regime effect | dAUROC [95% CI] | MDE80 at that condition | Distinguishable from 0? |
|---|---|---|---|
| Eyes-Defy gamma (dataset scale) | -0.027 [-0.076, +0.024] | 0.072 | **No** |
| Girija exposure (dataset scale) | -0.020 [-0.048, +0.008] | 0.040 | **No** |
| Eyes-Defy JPEG q25 (registered reading of "+0.006") | +0.006 [-0.027, +0.041] | 0.049 | **No** |
| (Girija JPEG q50, also +0.006) | +0.006 [-0.000, +0.015] | 0.011 | **No** |

Repair 1 leaves all four unchanged. **None of the effects Claim 1b's "blind regime" depends on is distinguishable from
zero at this n, and none is shown to be zero either:** each CI is compatible with an AUROC loss of up to 0.03-0.08.
The "calibration moved while AUROC held" pattern in Phase 4 is therefore INCONCLUSIVE on AUROC (A1), not a
demonstration that AUROC is unchanged.

## 6. Commitment adherence (A1-A8, B1-B12)

| Item | Status |
|---|---|
| A1 | The power statement makes the blind-regime effects INCONCLUSIVE, not null. The validation results carry their margins. |
| A2 | Limitations sit beside each result: the in-sample caveat (registration section 4), apparent AUROC labelled, CIs not recomputed. |
| A3 | **Declared:** (i) repairs executed after Commit 1, not first; (ii) the repair-1 reproduction check made precision-aware; (iii) the failing acceptance test kept as a strict xfail with unchanged thresholds; (iv) the registration was written after Phase 8 had seen Phase 4 data (stated in the registration). |
| A4 | No new claim. Harrell knot rule cited; Jung cited, not claimed. |
| A5 | The validation failure leads the report. The frozen model's D4 failure and the opposite-direction sigma2_w finding are reported at full weight. |
| A6 | n/a. |
| A7 | **Declared:** Phase 4's clipped scores biased its slopes and intercepts in strong perturbations and its Girija baseline (section 3). AUROC verdicts are unaffected. |
| A8 | No new thread. No v3 method attempted. |
| B1-B4 | No new dataset; data/raw untouched; outcome untouched. |
| B5 | No outcome-based selection. The feature-failure rows (Eyes-Defy 2, Girija 7) are kept as in Phase 4 for the repaired point estimates. |
| B6 | Girija is used for mechanism only. |
| B7 | Cost of the censoring defect quantified per condition. |
| B8 | Unchanged masked features. |
| B9-B12 | The data cannot yet answer whether D1 and D2 hold; that is reported as unanswered (B12), not as answered with limitations. |
| C1-C3 | Claims unchanged. Claim 1b's registered wording is unchanged; it does not proceed on this evidence. |

## 7. Skipped or unchecked

- Parts 3 and 4: not run, by rule.
- Bootstrap CIs of the repaired Phase 4 numbers: not recomputed. ICI and benefit-forgone: not recomputed.
- Phase 8's C3-C5 verdicts: not re-run on the uncensored rows. The generalised conditions were meant to replace them.
- No v3 registration drafted: that is the PI's call. Candidate options:
  - (a) 5 knots or class-balanced knot placement;
  - (b) a D1 materiality bound calibrated on synthetic misfit;
  - (c) a cross-fitted frozen-model score, instead of apparent scores, for D4 and sigma2_w.
