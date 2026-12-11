# Phase 11c: Claim 1 results package (results/claim_1/)

**Date:** 2026-12-11. **PI request** in the planning chat (D-125). **Script:** `scripts/phase11c_claim1.py` (steps
`transfer`, `dose`, `collings`, `figures`, `markdown`, `readme`). **Outputs:** `results/claim_1/` (README, 6 tables
T1-T6 as CSV + Markdown, 2 reproduction checks, 5 figure-data tables, 8 figures F1-F8 as SVG + PDF). **Tests:**
`tests/test_phase11c_claim1.py` (5). **Claim 3 was not touched:** no Claim 3 run, feature, registration, levels file,
runner or analysis-code change.

Every number in the tables and figures was produced by the script in this phase, or read from a committed result file
(source column in every table). The README is generated from the tables, and each number in it carries a footnote
naming its table row and column. This report quotes headline values from those tables.

## 0. Preconditions and reproduction check

- Repository clean at `98d7c45`, in sync with origin.
- **The India → Italy participant-level predictions did not exist on disk.** The Phase 4 `pilot` step never saved them.
  They were regenerated with the committed pipeline (`phase4p_perturbation.labelled`, `model`, `shift._fit_calibrated`,
  seed 42) and checked against the logged pilot (`results/tables/phase4p_pilot_metrics.csv` @ `167e706`).
  **All 9 checks PASS, maximum absolute difference 0.0** (AUROC, joint intercept and slope for India OOF, Italy
  pooled and Italy 1-31; tolerances 0.005 and 0.02). Output: `results/claim_1/tables/reproduction_check.csv`.
- **The dose-response refit reproduces the Phase 8.1 repaired estimates** (`phase8_1_phase4_repaired.csv` @
  `19d7aa9`) to 3.8e-15 on all 66 conditions (`reproduction_check_dose.csv`).
- The India → Italy pilot predictions were never censored (they span 0.67-0.75). The censoring repair (D-042/D-043)
  concerns only the perturbed dose-response rows, and only those were recomputed on the uncensored logit.

## 1. Results

### 1.1 Region transfer, India → Italy (PRE-SPECIFIED, amendment v2.1 §5); T1-T3, F1-F6

| quantity | A HOME (India OOF) | B TRANSFERRED | C + prior correction | D + recalibration (oracle) |
|---|---|---|---|---|
| n / events | 95 / 68 | 122 / 23 | 122 / 23 | 122 / 23 |
| AUROC | 0.505 [0.373, 0.634] | 0.204 [0.101, 0.328] | 0.204 (unchanged by construction) | 0.784 [0.654, 0.889] |
| calibration-in-the-large | 0.000 | −2.404 [−2.913, −1.980] | −0.021 [−0.446, 0.446] | −0.011 [−0.598, 0.459] |
| joint a (Wald CI) | 0.000 [−12.02, 12.02] | 19.64 [7.05, 32.23] | — | −0.28 [−1.14, 0.58] |
| slope b (Wald CI) | 1.000 [−12.01, 14.01] | −22.65 [−36.22, −9.07] | −22.65 | 0.80 [0.28, 1.32] |
| ICI | 0.018 | 0.534 [0.474, 0.601] | 0.147 [0.090, 0.240] | 0.059 [0.033, 0.164] |
| ECE (10 equal-width / equal-mass) | 0.007 / 0.113 | 0.531 / 0.531 | 0.031 / 0.184 | 0.111 / 0.114 |
| Brier / scaled Brier | 0.203 / 0.000 | 0.438 / −1.865 | 0.155 / −0.016 | 0.132 / 0.135 |

- ΔAUROC B − A (pre-specified stratified bootstrap): −0.302 [−0.474, −0.136], as logged in Phase 4.
- **Intercept decomposition (Wald):** predicted prior component −2.383 [−3.019, −1.747]; observed intercept shift
  −2.208 [−2.876, −1.540]; remainder +0.175 [−0.747, 1.098] (not detectable).
- **ICI reduction B → C:** 0.387 [0.262, 0.499], fraction 0.724 [0.529, 0.843]. Waterfall 0.534 → 0.147 → 0.055
  (linear recalibration; null floor 0.076, p = 0.22), as logged.
- **Benefit forgone B vs D (pre-specified), net true positives per 1,000:** 0.1: +2 [−32, 27]; 0.2: +113 [66, 156];
  0.3: +213 [129, 287]. B vs C (exploratory): 0.2: −6 [−84, 96]; 0.3: +159 [−1, 253].
- **Reading.** The model has no home discrimination, so this transfer cannot test "calibration fails while
  discrimination holds". Both failed. What it does show is the prior-shift mechanism, and that mechanism is close to
  arithmetic on prevalences when predictions are near-constant (prior_art_v1 F6 caveat).

### 1.2 Italy strata (PRE-SPECIFIED, v2.1 Decision 2); T4

- **Italy 1-31** (n 31, 21 events, 10 non-events): B AUROC 0.262 [0.065, 0.495], ICI 0.177 [0.127, 0.401].
  Stratum-specific attribution: predicted −0.18 [−1.06, 0.69], observed −0.27 [−1.17, 0.63]. The intercept MDE80 is
  about 1.3, so the result is INCONCLUSIVE.
  - **New in this phase (exploratory):** the POOLED Italy prior correction applied to this stratum leaves
    calibration-in-the-large at +2.217 [1.528, 3.119] and ICI at 0.491 [0.360, 0.661], worse than uncorrected. The
    pooled correction "works" only on the pooled set.
- **Italy 32-123:** fewer than 10 events, so NOT COMPUTABLE. Mean deployed prediction 0.722.

### 1.3 Region transfer, Italy → India (plan v2 §1 "India ↔ Italy"; first executed here); T1-T3

- **AUROC:** home (Italy OOF) 0.873 [0.787, 0.938], transferred 0.757 [0.644, 0.860]. Change −0.116
  [−0.249, 0.014]; MDE80 0.19, so stability is INCONCLUSIVE.
- **Calibration failed:**
  - calibration-in-the-large 5.875 [4.872, 6.895];
  - slope 0.327 (Wald [0.151, 0.503]);
  - ICI 0.545 [0.453, 0.636].
- **The prior correction removed only 0.387 [0.271, 0.509] of the ICI.** The intercept remainder is +1.42
  [0.24, 2.60], so more than prior shift is at work.
- **Benefit forgone against the oracle:** 379 [266, 497] per 1,000 at 0.2.
- **Limitation, adjacent:**
  - the Italy model's home discrimination is computed across the Italy 1-31 / 32-123 discontinuity, which the image
    itself predicts (prior_art_v1 F9), so it may be batch and age signal;
  - 23 source events for 191 features;
  - the direction was run after the India → Italy result was known.

### 1.4 Collings paired devices (SUPPORTING; Claim 3 registration §10, D-100); T5, F7

- **AUROC held:** LX5 0.819 [0.725, 0.901], iPhone 5S 0.817 [0.722, 0.894].
- **The LX5 model on iPhone values was miscalibrated:**
  - a 1.713 [1.031, 2.660];
  - b 0.459 [0.284, 0.713];
  - calibration-in-the-large 3.907 [2.393, 6.728];
  - ICI 0.320 [0.250, 0.391] against 0.050 on LX5 (ICI added here, EXPLORATORY).
- **Threshold transfer:** sensitivity 0.684 → 0.132, specificity 0.839 → 1.000. The LX5 threshold was chosen
  in-sample.
- **Device-mean ratio:** 1.636 [1.573, 1.703].
- **Reading:** this is the clean Claim 1 pattern (discrimination held, calibration broke).

### 1.5 Phase 4 dose-response, censoring-repaired (SUPPORTING; v2.1 §4; SINGLE FOLD DRAW); T6, F8

- **CIs, ICI and benefit forgone recomputed on the uncensored deployed logit** for both datasets (2,000 resamples
  stratified on the label, the Phase 4 resamples). This closes that part of D-057.
- **Eyes-Defy white balance 2×/3×:** AUROC 0.187 [0.132, 0.247] / 0.171 [0.119, 0.227], ranking inverted (the
  two-failure-mode result). The values are as recorded in D-010.
- **Eyes-Defy gamma 1 SD:** Δa −0.236 [−0.432, −0.115] with ΔAUROC −0.022 [−0.071, 0.027]. This is the exploratory
  "mild-shift" signature.
- **D-010 AUROC verdict re-checked:** at the Eyes-Defy → Girija magnitude the ΔAUROC CI excludes 0 for white balance,
  illuminant, exposure and melanin, and not for gamma. The verdict is unchanged.

## 2. Differences from earlier recorded Claim 1 numbers (A3, A7)

1. **Dose-response repaired values differ from the Phase 4 report**, which predates the repair:
   - Eyes-Defy, largest changes: AUROC 0.153 (white balance 3×: 0.324 → 0.171); joint a 1.49 (white balance 2×);
     slope 0.365; ICI 0.098 (illuminant 3×); NB forgone at 0.2: 35 per 1,000 (white balance 2×: 338 → 303).
   - Girija, largest changes: AUROC 0.058; a 1.13; slope 0.30; ICI 0.009.
   - Girija's baseline moved (D-043), so its Δa at dataset scale changed. For example, exposure is now −0.63
     [−1.05, −0.20] and gamma/melanin are now near 0.
   - The Phase 4 report §2 tables and its "exploratory reading" bullet on Girija are superseded by T6 for numbers. No
     verdict changes.
2. **Benefit-forgone CIs in the pilot differ slightly** (0.2: [66, 156] now, [74, 148] in Phase 4). The point
   estimate is identical; Phase 4 used a label-stratified bootstrap, while T1/T2 use an unstratified participant
   bootstrap with source and target resampled independently. Both are recorded.
3. **No earlier recorded India → Italy value changed.**

## 3. Deviations from the brief (A3)

1. **PNG not produced.** The brief asked for SVG + PDF + PNG. `save_figure` refuses PNG for non-imagery figures and the
   pre-commit guard blocks `.png` (CLAUDE.md code conventions), so figures are SVG + PDF.
2. **`save_figure` gained a `directory=` option** so that the figures land in `results/claim_1/figures/`. It accepts
   only aggregate figures under `results/` and outside `figures_private`; this is tested.
3. **F1 title.** The brief's title "AUROC holds, calibration breaks" is not what the region-transfer panel shows (no
   home discrimination; inverted ranking). The title states what is plotted, and the caption states the result.
   The Collings panel does show that pattern.
4. **F2 and F6: no rug or histogram.** Participant-level marks and histogram cells below 10 would breach hard
   constraint 5, so predicted-risk distributions are shown as 5-25-50-75-95th percentiles per class (all groups
   ≥ 23).
5. **F2 spline.** The India predictions are near-constant, so every curve is a near-vertical segment. Phase 4 had
   removed this spline as an artefact; it is drawn here because it was requested, with that warning on the figure,
   and binned points with Wilson CIs are drawn beside it.
6. **Bootstrap scheme for T1/T2/T4.** The resampling is participant-level and unstratified, so prevalence varies.
   - Source and target are resampled independently, so condition C's correction is re-estimated in each resample.
   - D's cross-fitted recalibration and the HOME Youden threshold are held fixed (as Phase 4 held its comparator
     fixed).
   - Percentile CIs for ICI near its floor can exclude the point estimate (HOME rows); this is stated.
7. **Condition C in the Italy strata uses the pooled correction** (deployment-like). The stratum-specific prior
   correction is in T3 (attribution).
8. **ICI on the repaired dose-response is computed on the logit.** `ici_logit`, which is new and tested, avoids
   re-censoring through probability clipping. The benefit-forgone comparator is a cross-fitted logistic recalibration
   of the logit (Phase 4 used Platt on clipped probabilities).
9. **Collings ICI and calibration curves were added.** They were missing from the Phase 9 outputs. The curves use 5
   equal-mass bins, because 10 would leave bins below 10.
10. **Italy → India labelled PRE-SPECIFIED design.** Plan v2 §1 and §8 name "India ↔ Italy"; the measures were
    detailed only for India → Italy (v2.1 §5). Every row carries this basis in `label_basis`.
11. **The fold-repeat of the dose-response was not run.** T6 and F8 are labelled SINGLE FOLD DRAW; D-057 stays open for
    that item and for Phase 8 C3-C5.

## 4. Adherence to `docs/PROJECT_COMMITMENTS.md`

| # | Verified | Evidence / breach and resolution |
|---|---|---|
| A1 | Yes | ΔAUROC Italy → India reported with MDE80 (0.19), INCONCLUSIVE; Italy 1-31 INCONCLUSIVE (MDE ≈ 1.3); 32-123 NOT COMPUTABLE |
| A2/B11 | Yes | README section 3 puts limitations beside each result; captions carry the prevalence dependence of ECE, the oracle status of D, single fold draw, in-sample Collings threshold |
| A3 | Yes | Section 3 lists 11 deviations |
| A4 | Yes | Novelty paragraph follows the D-114 re-grade (Godau V6; F1, F2 ESTABLISHED; F6 caveat); TRIPOD+AI 12e worded as in prior_art_v1 V53 |
| A5 | Yes | The pre-specified transfer's failure to show "discrimination holds" leads section 1.1 and the README |
| A6 | n/a | No pipeline recommended |
| A7 | Yes | Section 2: repaired numbers supersede the Phase 4 report values; no own error found in this phase |
| A8 | Yes | Claim 1 only; Claim 3 untouched |
| A9 | Yes | D-125 entered first (🔄) and closed (✅); D-057 updated |
| B4/B5 | Yes | No outcome imputed or selected; only features imputed, as in Phase 4 |
| B6 | Yes | Girija rows in T6 scoped as mechanism-only |
| B7 | Yes | Defect costs given in net benefit per 1,000 |
| C1 | Yes | Claim wording unchanged |
| HC2, HC5 | Yes | Participant-level predictions only in `data/processed/phase11c/` (git-ignored); tracked tables aggregate; cells < 10 suppressed (Italy 32-123, small PPV/NPV denominators, reliability bins); the Collings scatter (F7) plots a public CC0 tabular dataset, as the Phase 9 figure did |
