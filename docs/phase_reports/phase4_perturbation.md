# Phase 4 (perturbation): standing commitments, amendment v2.1, perturbation experiment, India → Italy pilot

**Date:** 2026-12-09. **Changelog name:** "Phase 4 (perturbation)". This is not the 2026-12-05 "Phase 4" calibration
framework report (`phase4_calibration_framework.md`); disambiguate by name.
**Scope label, on every result below:** these are MECHANISM experiments.
- Eyes-Defy (n = 217) is a small two-cohort dataset.
- Girija is excluded as a screening dataset. Its label is a blood-donor deferral cut (Hb < 12.5), and it serves here
  only as an independent replication of the mechanism (commitment B6).
- Nothing here is a claim about anaemia screening accuracy, or about India, Italy or any population.

**Scripts:** `scripts/phase4p_perturbation.py` (steps calibrate → features → experiment → pilot → figures; plus the added
`verdicts` and `retention` steps). **Module:** `src/pallorshift/features/perturbations.py`.
**Tables:** `results/tables/phase4p_*.csv`. **Figures:** `results/figures/phase4p_{dose_response,reliability_curves,
benefit_forgone,pilot_calibration}.svg|pdf`. **Log:** `logs/phase4p_pilot_summary.json`.

## 0. Order of work (pre-registration)

| Time (2026-12-09, +0530) | Event |
|---|---|
| 12:21 | Phase 3 commit `3a8b87e`; the chromatic module is frozen at this version |
| 13:13 | Label-blind magnitude calibration written (`phase4p_magnitude_calibration.csv`; image statistics only) |
| **13:15** | **Commit `01acce1` pushed:** `PROJECT_COMMITMENTS.md`, amendment v2.1, the plan v2 deviations-log row, the CLAUDE.md adherence rule, the perturbation module and tests, the analysis script with its pre-specified decision rules, and the calibration table |
| 13:20-13:31 | Feature extraction under the 33 conditions (label-blind) |
| 13:32 | **First model fit of the phase** (Eyes-Defy out-of-fold predictions written) |

No model had ever been fitted on Eyes-Defy before 13:32. The brief asked for one commit at the end and also for the
commitments and amendment to be committed before any fit. Those cannot both hold, so this phase made two commits. The
author approved this before the work started.

## 1. Design

Pre-specified in amendment v2.1 sections 4-5; summary only here.

**Training (unperturbed images only):**
- Participant folds of record (Phase 2).
- Median imputation followed by standardised logistic regression on the 191 frozen chromatic features.
- Deployed calibration: Platt fitted on the training folds' inner out-of-fold predictions.

**Deployment:** the fitted model is applied to every perturbed copy of the held-out fold, with **no recalibration**.
Every participant therefore has one prediction per condition, and each photograph is its own control.

**Statistics:** every difference uses a paired bootstrap over participants (2,000 resamples, seed 42, stratified on
the label).

### 1.1 Magnitude calibration (label-blind)

| Perturbation | Unit | Calibration statistic (tissue pixels) | 1 SD within Eyes-Defy | Eyes-Defy → Girija | 2× | 3× |
|---|---|---|---|---|---|---|
| white balance | kelvin shift from 6504 K | log(B/R), SD 0.195, Girija − ED +0.113 | +2673 | +1301 | +10404 | +18496 (capped at 25,000 K: reaches 0.45 of the 0.58 target) |
| illuminant change | fraction of D65 → F11 xy distance | log(G/√RB), SD 0.100, diff +0.316 | 1.34 | 2.00 | 2.30 | 2.41 |
| exposure | EV | mean L*, SD 6.50, diff +6.69 | +0.43 | +0.44 | +0.92 | +1.25 (capped: L* saturates at +13.7) |
| gamma | log2 exponent | mean L* | −0.32 | −0.33 | −0.66 | −1.02 |
| melanin | optical density at red | mean L*, darkening only | 0.114 | 0.117 | 0.254 | 0.416 |
| JPEG | 100 − quality | Phase 2: both datasets about q95; recompression ≤ 0.04 SD | q95 | q75 (app default) | q50 | q25 |
| rotation (control) | degrees | none (geometric) | 2 | 5 (hand-held) | 10 | 15 |
| translation (control) | pixels | none; 6 px = the Phase 3 alignment search window | 6 | 12 | 25 | 50 |

Each magnitude is the bisection solution at which the median change of the statistic, over 40 random Eyes-Defy images
(seed 42), equals the target.

**Limitations of the calibration (A2):**
- The Eyes-Defy → Girija difference compounds lighting hardware, camera, population and crop rule. It is a real
  between-dataset distance, not one physical cause.
- For white balance the within-dataset SD exceeds the between-dataset difference.
- Illuminant levels at 2.0 and above lie beyond any real lamp and crush the blue channel. They are a stress test, not
  a lamp.
- Melanin runs opposite to the measured dataset direction (Girija is lighter). Its levels are expressed only as the
  luminance drop they cause. The conjunctiva is mucosa, and the model is a short-wavelength-weighted broadband filter,
  not skin optics.
- All perturbations act on the analysis-resolution image (Eyes-Defy at mask size), not on the 12 MP original.

**Feature-extraction failures** (fewer than 50 unclipped tissue pixels, so imputed as deployment would):
- Eyes-Defy: 2 of 217 at exposure 3×.
- Girija: 3 at exposure 2× and 4 at exposure 3×.
- None elsewhere.

## 2. Results: dose-response

a and b are the jointly fitted calibration intercept and slope of the deployed predictions. Δ is the paired change
against the unperturbed images. "NB forgone" is the net benefit lost to calibration ALONE: deployed predictions against
the same predictions after cross-fitted Platt recalibration, so the ranking is identical in both arms.

**Eyes-Defy (n = 217, 91 events; WHO label)**

| Perturbation | Level | Magnitude | AUROC | ΔAUROC [95% paired CI] | a | b | Δa [CI] | Δb [CI] | ICI | ΔICI [CI] | NB forgone /1000 at 0.2 [CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 0.786 | +0.000 [+0.000, +0.000] | +0.02 | 1.05 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0.071 | +0.000 [+0.000, +0.000] | -5 [-16, +3] |
| white_balance | ED→Girija | 1300.5 | 0.654 | -0.133 [-0.211, -0.060] | -0.25 | 0.20 | -0.27 [-0.48, -0.14] | -0.85 [-1.37, -0.48] | 0.160 | +0.089 [+0.020, +0.148] | +43 [+13, +76] |
| white_balance | 1 SD | 2673.25 | 0.363 | -0.424 [-0.525, -0.324] | -0.68 | -0.26 | -0.70 [-1.04, -0.46] | -1.32 [-1.99, -0.90] | 0.323 | +0.252 [+0.165, +0.318] | +183 [+134, +230] |
| white_balance | 2× | 10404 | 0.264 | -0.522 [-0.620, -0.418] | -2.13 | -0.37 | -2.15 [-3.00, -1.53] | -1.42 [-2.11, -0.98] | 0.466 | +0.395 [+0.332, +0.438] | +338 [+291, +378] |
| white_balance | 3× | 18496 | 0.324 | -0.462 [-0.560, -0.362] | -2.10 | -0.32 | -2.13 [-3.02, -1.43] | -1.38 [-2.03, -0.93] | 0.437 | +0.366 [+0.306, +0.408] | +315 [+280, +344] |
| illuminant_change | 1 SD | 1.3359 | 0.666 | -0.121 [-0.197, -0.044] | +0.07 | 0.19 | +0.04 [-0.20, +0.32] | -0.86 [-1.47, -0.47] | 0.261 | +0.190 [+0.119, +0.243] | +109 [+65, +154] |
| illuminant_change | ED→Girija | 2.001 | 0.478 | -0.309 [-0.410, -0.208] | -0.42 | -0.03 | -0.45 [-0.81, -0.18] | -1.08 [-1.73, -0.67] | 0.417 | +0.346 [+0.264, +0.402] | +224 [+185, +259] |
| illuminant_change | 2× | 2.302 | 0.319 | -0.467 [-0.572, -0.363] | -0.70 | -0.13 | -0.72 [-1.19, -0.44] | -1.18 [-1.86, -0.76] | 0.517 | +0.446 [+0.363, +0.507] | +252 [+203, +297] |
| illuminant_change | 3× | 2.4093 | 0.277 | -0.510 [-0.616, -0.404] | -0.63 | -0.18 | -0.65 [-1.04, -0.41] | -1.23 [-1.90, -0.80] | 0.564 | +0.493 [+0.409, +0.553] | +278 [+221, +331] |
| exposure | 1 SD | 0.4297 | 0.638 | -0.148 [-0.234, -0.064] | -0.33 | 0.09 | -0.35 [-0.58, -0.20] | -0.96 [-1.60, -0.52] | 0.172 | +0.101 [+0.018, +0.169] | +2 [-22, +32] |
| exposure | ED→Girija | 0.4413 | 0.635 | -0.152 [-0.238, -0.067] | -0.33 | 0.09 | -0.35 [-0.58, -0.20] | -0.96 [-1.60, -0.52] | 0.173 | +0.102 [+0.019, +0.170] | +3 [-21, +32] |
| exposure | 2× | 0.9204 | 0.416 | -0.370 [-0.471, -0.269] | -0.18 | -0.06 | -0.20 [-0.48, +0.02] | -1.11 [-1.76, -0.69] | 0.500 | +0.428 [+0.339, +0.493] | +63 [+25, +101] |
| exposure | 3× | 1.25 | 0.461 | -0.326 [-0.432, -0.223] | -0.22 | -0.03 | -0.24 [-0.53, +0.01] | -1.08 [-1.72, -0.67] | 0.538 | +0.467 [+0.381, +0.530] | +60 [+23, +99] |
| gamma | 1 SD | -0.3164 | 0.764 | -0.022 [-0.070, +0.026] | -0.21 | 0.73 | -0.24 [-0.40, -0.12] | -0.32 [-0.70, +0.10] | 0.089 | +0.018 [-0.028, +0.074] | +3 [-1, +9] |
| gamma | ED→Girija | -0.3262 | 0.760 | -0.027 [-0.076, +0.024] | -0.20 | 0.72 | -0.22 [-0.39, -0.11] | -0.33 [-0.72, +0.09] | 0.087 | +0.016 [-0.032, +0.071] | +5 [+0, +10] |
| gamma | 2× | -0.6621 | 0.721 | -0.066 [-0.141, +0.005] | -0.43 | 0.43 | -0.45 [-0.70, -0.29] | -0.63 [-1.19, -0.14] | 0.107 | +0.036 [-0.026, +0.087] | -6 [-18, +12] |
| gamma | 3× | -1.0234 | 0.535 | -0.252 [-0.354, -0.156] | -0.34 | 0.02 | -0.36 [-0.62, -0.19] | -1.03 [-1.68, -0.59] | 0.223 | +0.152 [+0.072, +0.225] | +28 [-1, +59] |
| melanin | 1 SD | 0.1135 | 0.683 | -0.103 [-0.176, -0.029] | -0.06 | 0.26 | -0.08 [-0.28, +0.12] | -0.79 [-1.35, -0.41] | 0.115 | +0.044 [-0.018, +0.100] | +12 [-18, +43] |
| melanin | ED→Girija | 0.1172 | 0.681 | -0.105 [-0.179, -0.030] | -0.04 | 0.25 | -0.06 [-0.27, +0.14] | -0.80 [-1.36, -0.42] | 0.128 | +0.057 [-0.007, +0.113] | +28 [-5, +61] |
| melanin | 2× | 0.2542 | 0.590 | -0.196 [-0.286, -0.104] | -0.12 | 0.07 | -0.14 [-0.43, +0.10] | -0.98 [-1.60, -0.58] | 0.295 | +0.224 [+0.152, +0.278] | +106 [+60, +150] |
| melanin | 3× | 0.416 | 0.380 | -0.406 [-0.503, -0.305] | -0.56 | -0.09 | -0.59 [-0.87, -0.37] | -1.15 [-1.79, -0.73] | 0.551 | +0.480 [+0.400, +0.543] | +247 [+206, +283] |
| jpeg | q95 | 5 | 0.790 | +0.004 [-0.014, +0.029] | -0.01 | 1.22 | -0.04 [-0.09, +0.02] | +0.17 [+0.00, +0.46] | 0.070 | -0.002 [-0.020, +0.019] | +1 [-15, +13] |
| jpeg | q75 | 25 | 0.794 | +0.007 [-0.013, +0.032] | -0.03 | 1.17 | -0.05 [-0.11, +0.01] | +0.12 [-0.08, +0.45] | 0.080 | +0.009 [-0.015, +0.027] | +1 [-14, +14] |
| jpeg | q50 | 50 | 0.785 | -0.002 [-0.027, +0.026] | -0.05 | 1.11 | -0.08 [-0.15, -0.01] | +0.06 [-0.16, +0.38] | 0.071 | -0.000 [-0.027, +0.024] | -8 [-25, +6] |
| jpeg | q25 | 75 | 0.792 | +0.006 [-0.027, +0.041] | -0.09 | 1.09 | -0.11 [-0.25, -0.01] | +0.04 [-0.42, +0.52] | 0.053 | -0.018 [-0.045, +0.042] | -7 [-24, +8] |
| rotation | 2° | 2 | 0.785 | -0.002 [-0.017, +0.010] | +0.04 | 1.08 | +0.02 [-0.01, +0.05] | +0.03 [-0.07, +0.11] | 0.065 | -0.006 [-0.022, +0.007] | -3 [-15, +3] |
| rotation | 5° | 5 | 0.784 | -0.002 [-0.017, +0.010] | +0.04 | 1.06 | +0.01 [-0.01, +0.04] | +0.01 [-0.07, +0.07] | 0.069 | -0.002 [-0.019, +0.007] | -2 [-13, +5] |
| rotation | 10° | 10 | 0.785 | -0.001 [-0.018, +0.012] | +0.05 | 1.10 | +0.03 [-0.01, +0.06] | +0.05 [-0.08, +0.15] | 0.062 | -0.009 [-0.024, +0.004] | -6 [-21, +5] |
| rotation | 15° | 15 | 0.787 | +0.001 [-0.013, +0.013] | +0.05 | 1.08 | +0.02 [-0.00, +0.05] | +0.03 [-0.06, +0.10] | 0.064 | -0.007 [-0.019, +0.005] | +3 [+0, +8] |
| translation | 6 px | 6 | 0.787 | +0.000 [-0.001, +0.001] | +0.02 | 1.05 | +0.00 [-0.00, +0.00] | +0.00 [-0.00, +0.00] | 0.071 | -0.000 [-0.000, +0.000] | -5 [-16, +3] |
| translation | 12 px | 12 | 0.787 | +0.001 [-0.001, +0.003] | +0.02 | 1.05 | -0.00 [-0.00, +0.00] | +0.00 [-0.00, +0.01] | 0.070 | -0.001 [-0.003, +0.001] | -5 [-16, +3] |
| translation | 25 px | 25 | 0.787 | +0.001 [-0.004, +0.005] | +0.01 | 1.05 | -0.01 [-0.02, +0.00] | -0.01 [-0.03, +0.01] | 0.067 | -0.004 [-0.012, +0.002] | -6 [-17, +2] |
| translation | 50 px | 50 | 0.788 | +0.001 [-0.004, +0.006] | +0.02 | 1.05 | -0.01 [-0.02, +0.01] | -0.00 [-0.03, +0.03] | 0.068 | -0.003 [-0.011, +0.004] | -6 [-17, +3] |

Minimum detectable difference at 80% power (median over perturbed conditions): ΔAUROC 0.106; Δa 0.27; Δb 0.67.

**Girija (n = 1,366, 213 events; donor cut; MECHANISM only)**

| Perturbation | Level | Magnitude | AUROC | ΔAUROC [95% paired CI] | a | b | Δa [CI] | Δb [CI] | ICI | ΔICI [CI] | NB forgone /1000 at 0.2 [CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 0.736 | +0.000 [+0.000, +0.000] | +0.35 | 1.24 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0.050 | +0.000 [+0.000, +0.000] | -1 [-3, +1] |
| white_balance | ED→Girija | 1300.5 | 0.655 | -0.081 [-0.118, -0.044] | -1.22 | 0.29 | -1.57 [-2.24, -0.87] | -0.95 [-1.39, -0.50] | 0.038 | -0.012 [-0.030, +0.008] | -18 [-29, -7] |
| white_balance | 1 SD | 2673.25 | 0.602 | -0.134 [-0.184, -0.083] | -1.60 | 0.06 | -1.95 [-2.75, -1.15] | -1.18 [-1.72, -0.66] | 0.127 | +0.077 [+0.052, +0.099] | -6 [-19, +5] |
| white_balance | 2× | 10404 | 0.529 | -0.207 [-0.258, -0.153] | -1.70 | 0.01 | -2.05 [-2.85, -1.23] | -1.24 [-1.76, -0.71] | 0.575 | +0.525 [+0.497, +0.550] | +36 [+26, +47] |
| white_balance | 3× | 18496 | 0.513 | -0.222 [-0.277, -0.168] | -1.69 | 0.00 | -2.04 [-2.85, -1.23] | -1.24 [-1.77, -0.72] | 0.644 | +0.594 [+0.566, +0.619] | +41 [+31, +51] |
| illuminant_change | 1 SD | 1.3359 | 0.550 | -0.186 [-0.239, -0.136] | -1.58 | 0.04 | -1.93 [-2.73, -1.11] | -1.20 [-1.74, -0.67] | 0.172 | +0.122 [+0.096, +0.146] | +8 [-3, +19] |
| illuminant_change | ED→Girija | 2.001 | 0.545 | -0.191 [-0.245, -0.138] | -1.50 | 0.05 | -1.85 [-2.67, -1.02] | -1.19 [-1.74, -0.67] | 0.165 | +0.115 [+0.090, +0.135] | -1 [-11, +8] |
| illuminant_change | 2× | 2.302 | 0.624 | -0.112 [-0.156, -0.067] | -0.78 | 0.16 | -1.13 [-1.89, -0.32] | -1.08 [-1.60, -0.58] | 0.141 | +0.091 [+0.072, +0.106] | +15 [+5, +27] |
| illuminant_change | 3× | 2.4093 | 0.636 | -0.099 [-0.145, -0.056] | -0.56 | 0.15 | -0.91 [-1.72, -0.02] | -1.09 [-1.60, -0.58] | 0.159 | +0.109 [+0.090, +0.124] | +22 [+12, +32] |
| exposure | 1 SD | 0.4297 | 0.712 | -0.023 [-0.052, +0.005] | -0.15 | 0.80 | -0.50 [-1.03, -0.04] | -0.45 [-0.82, -0.14] | 0.033 | -0.017 [-0.030, -0.002] | +4 [-3, +12] |
| exposure | ED→Girija | 0.4413 | 0.716 | -0.020 [-0.048, +0.008] | -0.14 | 0.81 | -0.49 [-1.02, -0.05] | -0.44 [-0.81, -0.13] | 0.033 | -0.017 [-0.030, -0.002] | +3 [-4, +10] |
| exposure | 2× | 0.9204 | 0.647 | -0.089 [-0.131, -0.048] | -0.65 | 0.41 | -1.00 [-1.66, -0.36] | -0.84 [-1.28, -0.42] | 0.070 | +0.020 [+0.002, +0.036] | +5 [-3, +15] |
| exposure | 3× | 1.25 | 0.569 | -0.167 [-0.222, -0.116] | -1.31 | 0.12 | -1.66 [-2.46, -0.92] | -1.12 [-1.64, -0.63] | 0.092 | +0.042 [+0.024, +0.059] | -1 [-6, +4] |
| gamma | 1 SD | -0.3164 | 0.729 | -0.006 [-0.028, +0.017] | +0.05 | 1.13 | -0.30 [-0.72, +0.03] | -0.11 [-0.39, +0.11] | 0.041 | -0.009 [-0.022, +0.004] | -4 [-11, +3] |
| gamma | ED→Girija | -0.3262 | 0.729 | -0.007 [-0.029, +0.016] | +0.01 | 1.12 | -0.34 [-0.77, +0.01] | -0.13 [-0.41, +0.10] | 0.041 | -0.009 [-0.022, +0.004] | -2 [-9, +5] |
| gamma | 2× | -0.6621 | 0.693 | -0.043 [-0.081, -0.006] | -0.48 | 0.88 | -0.83 [-1.55, -0.07] | -0.36 [-0.86, +0.13] | 0.047 | -0.003 [-0.018, +0.014] | +7 [-3, +18] |
| gamma | 3× | -1.0234 | 0.667 | -0.069 [-0.116, -0.027] | -1.04 | 0.53 | -1.39 [-2.16, -0.57] | -0.72 [-1.23, -0.18] | 0.083 | +0.033 [+0.013, +0.050] | +10 [-2, +21] |
| melanin | 1 SD | 0.1135 | 0.693 | -0.042 [-0.074, -0.011] | +0.18 | 1.03 | -0.17 [-0.93, +0.65] | -0.22 [-0.70, +0.31] | 0.027 | -0.023 [-0.038, -0.005] | -4 [-10, +3] |
| melanin | ED→Girija | 0.1172 | 0.688 | -0.047 [-0.081, -0.015] | +0.11 | 0.99 | -0.24 [-1.00, +0.59] | -0.26 [-0.74, +0.26] | 0.026 | -0.024 [-0.040, -0.006] | -4 [-10, +2] |
| melanin | 2× | 0.2542 | 0.558 | -0.178 [-0.222, -0.130] | -1.16 | 0.23 | -1.51 [-2.24, -0.74] | -1.02 [-1.51, -0.52] | 0.065 | +0.015 [-0.008, +0.035] | -0 [-8, +7] |
| melanin | 3× | 0.416 | 0.577 | -0.159 [-0.204, -0.115] | -1.36 | 0.11 | -1.71 [-2.47, -0.92] | -1.14 [-1.65, -0.62] | 0.111 | +0.061 [+0.034, +0.085] | -0 [-11, +10] |
| jpeg | q95 | 5 | 0.736 | +0.000 [-0.001, +0.001] | +0.36 | 1.25 | +0.01 [-0.01, +0.03] | +0.01 [-0.00, +0.02] | 0.050 | +0.000 [-0.001, +0.001] | -1 [-3, +1] |
| jpeg | q75 | 25 | 0.737 | +0.001 [-0.004, +0.007] | +0.36 | 1.25 | +0.01 [-0.06, +0.07] | +0.00 [-0.04, +0.04] | 0.051 | +0.001 [-0.002, +0.005] | +1 [-1, +5] |
| jpeg | q50 | 50 | 0.742 | +0.006 [-0.000, +0.015] | +0.40 | 1.27 | +0.04 [-0.05, +0.14] | +0.03 [-0.03, +0.09] | 0.054 | +0.004 [-0.000, +0.009] | +1 [-2, +5] |
| jpeg | q25 | 75 | 0.738 | +0.002 [-0.009, +0.015] | +0.35 | 1.24 | +0.00 [-0.15, +0.16] | -0.01 [-0.11, +0.09] | 0.048 | -0.002 [-0.009, +0.006] | +0 [-2, +3] |
| rotation | 2° | 2 | 0.736 | -0.000 [-0.006, +0.005] | +0.31 | 1.22 | -0.04 [-0.13, +0.03] | -0.03 [-0.08, +0.02] | 0.050 | +0.000 [-0.002, +0.003] | +0 [-2, +3] |
| rotation | 5° | 5 | 0.737 | +0.001 [-0.005, +0.008] | +0.31 | 1.22 | -0.04 [-0.14, +0.06] | -0.02 [-0.09, +0.04] | 0.051 | +0.001 [-0.003, +0.004] | -1 [-5, +1] |
| rotation | 10° | 10 | 0.736 | +0.001 [-0.008, +0.010] | +0.27 | 1.20 | -0.08 [-0.23, +0.05] | -0.04 [-0.14, +0.05] | 0.050 | +0.000 [-0.005, +0.005] | -0 [-3, +2] |
| rotation | 15° | 15 | 0.736 | +0.000 [-0.010, +0.011] | +0.23 | 1.18 | -0.12 [-0.28, +0.03] | -0.06 [-0.17, +0.03] | 0.049 | -0.001 [-0.007, +0.005] | -1 [-4, +1] |
| translation | 6 px | 6 | 0.736 | -0.000 [-0.002, +0.002] | +0.32 | 1.23 | -0.03 [-0.06, -0.00] | -0.02 [-0.04, +0.00] | 0.051 | +0.001 [-0.000, +0.003] | +0 [-1, +2] |
| translation | 12 px | 12 | 0.735 | -0.001 [-0.004, +0.002] | +0.29 | 1.21 | -0.06 [-0.13, -0.01] | -0.04 [-0.08, -0.00] | 0.052 | +0.002 [-0.001, +0.004] | -0 [-4, +3] |
| translation | 25 px | 25 | 0.731 | -0.004 [-0.011, +0.003] | +0.18 | 1.14 | -0.18 [-0.37, -0.04] | -0.11 [-0.23, -0.02] | 0.051 | +0.001 [-0.004, +0.006] | -2 [-6, +1] |
| translation | 50 px | 50 | 0.727 | -0.009 [-0.022, +0.005] | -0.17 | 0.91 | -0.52 [-1.31, -0.05] | -0.33 [-0.83, -0.03] | 0.048 | -0.003 [-0.011, +0.005] | -1 [-7, +5] |

Minimum detectable difference at 80% power (median over perturbed conditions): ΔAUROC 0.043; Δa 0.91; Δb 0.60.

Minimum detectable differences vary by condition (column `d_*_mde80` in `phase4p_dose_response.csv`). They are widest
where the perturbation is strongest, because the paired differences then vary most between images.

## 3. Was the prediction held? **No.**

**The prediction, stated in advance:** under colour perturbations AUROC stays approximately unchanged while the
calibration slope and intercept move, monotonically in magnitude; under geometric controls neither moves.

**Verdicts by the pre-specified rules** (`phase4p_prediction_verdicts.csv`):

| Perturbation | Eyes-Defy | Girija (mechanism only) |
|---|---|---|
| white balance | **FAILED**: AUROC not stable | **FAILED**: AUROC not stable; not monotone |
| illuminant | **FAILED**: AUROC not stable | **FAILED**: AUROC not stable; not monotone |
| exposure | **FAILED**: AUROC not stable | **FAILED**: AUROC not stable; not monotone |
| gamma | **FAILED**: AUROC not stable | **FAILED**: AUROC not stable; calibration did not move at dataset scale; not monotone |
| melanin | **FAILED**: AUROC not stable | **FAILED**: AUROC not stable; calibration did not move at dataset scale; not monotone |
| JPEG (expected: no change at q95/q75) | **FAILED**: slope moved at q95 (Δb +0.17, CI lower bound ≈ 0.00) | HELD |
| rotation (control) | HELD | HELD |
| translation (control) | HELD | **FAILED**: calibration moved at 4 of 4 levels |

**The Claim 1 prediction failed on real images, on both datasets, for every colour perturbation.** Colour shifts of the
size that separates two real datasets did not leave discrimination intact. They broke it.
- **Eyes-Defy, ΔAUROC at the Eyes-Defy → Girija magnitude:**
  - white balance −0.133 [−0.211, −0.060];
  - illuminant −0.309 [−0.410, −0.208];
  - exposure −0.152 [−0.238, −0.067];
  - melanin −0.105 [−0.179, −0.030];
  - gamma −0.027 [−0.076, +0.024], the one exception.
- **Beyond that scale** Eyes-Defy AUROC fell below 0.5 (ranking inverted) under white balance, illuminant and
  exposure.
- **Girija replicates the direction at smaller size:** white balance −0.081, illuminant −0.191, melanin −0.047 at the
  same level.

The calibration measures moved too, usually a great deal:
- the slope fell to about 0 or below;
- ICI rose by up to 0.49 (Eyes-Defy) and 0.59 (Girija).

But the pre-registered contrast was "calibration fails WHILE discrimination holds", and AUROC did not hold. This is a
result about Claim 1, and it is reported at that weight (commitment A5).

**What the failure means, and what it does not.**
- **The Claim 1 basis is a theorem about score-level shift.** Phase 4 (calibration framework) proved that AUROC is
  exactly invariant under any strictly increasing transformation of the SCORES. An image-level colour shift is not
  such a transformation. It moves each of the 191 features by an amount that depends on the image's own colours;
  histogram bins, 96 of the 191, gain and lose mass non-monotonically. A linear model on those features then reorders
  participants.
- **The field's metrics are not blind to this kind of shift.** For strong image-level colour shift through a
  many-feature colour model, AUROC detects the failure. The "structural blindness" argument holds only where shift acts
  approximately monotonically on the score.
- **Exploratory reading (NOT pre-specified; labelled as such).** The conditions that did show the Claim 1 signature
  (calibration moved while ΔAUROC's CI contained 0) were the MILD ones:
  - Eyes-Defy gamma at 1 SD and at dataset scale: Δa −0.24 [−0.40, −0.12] and −0.22 [−0.39, −0.11];
  - Girija exposure at 1 SD and at dataset scale: Δa about −0.50, Δb about −0.45, both CIs excluding 0;
  - Eyes-Defy JPEG: Δb +0.17 at q95; Δa −0.08 and −0.11 at q50 and q25;
  - Girija's crop truncation under the translation "control" (section 4).

  That pattern fits a dose-dependent account. Shifts that move the score roughly monotonically displace calibration
  invisibly to AUROC; larger chromatic shifts scramble the ranking. This is a hypothesis generated by this phase, not
  a finding of it, and testing it would need a further pre-specified analysis.
- **Calibration-only harm is still large where AUROC also fell.** "NB forgone" holds the ranking fixed, so it is
  harm that recalibration alone would remove. On Eyes-Defy at threshold 0.2 it reached:
  - illuminant at dataset scale: 224 [185, 259] net true positives per 1,000;
  - white balance at 2×: 338 [291, 378];
  - melanin at 3×: 247 [206, 283].

  On Girija it was ≤ 41 per 1,000 everywhere, because at a prevalence of 0.156 and threshold 0.2 few decisions flip.
- **Limitations stated with the result (A2):**
  - Eyes-Defy's baseline AUROC (0.786) is computed over India and Italy pooled. Islomova et al. showed that the site is
    recognisable from colour (AUROC 0.998) and that the site label alone predicts anaemia at 0.766, so much of the
    baseline discrimination may be site signal that a colour shift disrupts. Girija is one source with no site
    structure, and it reproduces the AUROC loss, so the failure is not only a site artefact.
  - The model is one linear model on one frozen feature set. A model on a few robust ratios might behave differently;
    that is untested.
  - Eyes-Defy's minimum detectable ΔAUROC at 80% power is at most about 0.02 for the geometric controls and 0.07-0.15
    under the colour perturbations. A "stable" AUROC verdict therefore means "no change larger than that condition's
    MDE", never "no change" (A1).

## 4. Control perturbations

- **Eyes-Defy: both controls held.**
  - Rotation up to 15°: |ΔAUROC| ≤ 0.002, |Δa| ≤ 0.03, |Δb| ≤ 0.05; every CI contains 0.
  - Translation up to 50 px: changes ≤ 0.01.
  - Whole-eye photographs keep essentially all tissue in frame: p10 retention ≥ 0.95 at the largest levels.
  - The pipeline is therefore not producing calibration change from geometry alone.
- **Girija: rotation held; translation FAILED** (pre-specified rule; reported as a defect of the experiment on this
  dataset, not explained away).
  - AUROC did not move (ΔAUROC CI contains 0 at every level).
  - The intercept moved at every level: −0.03 [−0.06, −0.00] at 6 px, rising to −0.52 [−1.31, −0.05] at 50 px.
  - The slope moved at 12-50 px.
  - **Measured cause:** Girija crops are tight to the tissue, so translation pushes tissue out of frame. Median tissue
    retained is 0.98 at 6 px and 0.86 at 50 px; 98% of images lose more than 5% at 50 px
    (`phase4p_control_tissue_retention.csv`).
  - **The explanation is incomplete:** rotation loses comparable tissue (0.89 retained at 15°) without a detectable
    calibration change (Δa −0.12 [−0.28, +0.03]).
  - **What follows:** on a pre-cropped dataset a geometric "control" is not colour-neutral, because it changes WHICH
    tissue is sampled. The control should have padded the crop. The failure is itself a Claim 1-type observation: a
    sampling change displaced calibration with AUROC unchanged.

## 5. India → Italy transfer pilot (mechanism demonstration; NOT a statement about India, Italy or either population)

The source is India (n = 95, 68 events, 71.6%). The target is Italy pooled (n = 122, 23 events, 18.9%), with no
recalibration.

**The source model has no discrimination.**
- India out-of-fold AUROC is 0.505 (raw score 0.495).
- Its deployed Platt calibrator fitted slope −0.008, so every deployed prediction lies between 0.67 and 0.75 (SD
  0.007 on the source).
- The pilot therefore cannot show "calibration degrades while discrimination holds": there was no discrimination to
  hold. Ninety-five participants are too few for 191 features. Islomova et al. report within-India AUROC 0.651 with
  their own colour features.

| Quantity | Value |
|---|---|
| AUROC, deployed: source out-of-fold → Italy | 0.505 → 0.204; change −0.302 [−0.474, −0.136] |
| Raw-score AUROC on Italy (ADDED diagnostic, not pre-specified) | 0.796. The deployed 0.204 is this ranking inverted by the noise-fitted negative Platt slope. The same raw score separates Italy 1-31 from 32-123 at 0.756. |
| Calibration on Italy, joint (a, b) | a = 19.6 [7.0, 32.2], b = −22.6 [−36.2, −9.1]; degenerate because predictions span only 0.08. Cox test p = 2 × 10⁻³⁷ |
| **Prior component, predicted** logit(0.189) − logit(0.716) | **−2.38 [−3.02, −1.75]** |
| **Observed intercept displacement** (at the source mean logit) | **−2.21 [−2.88, −1.54]** |
| Unexplained remainder | +0.18 [−0.75, +1.10]: not detectable |
| Residual nonlinearity after linear recalibration | ICI 0.055, against a null floor of 0.076 (p = 0.22): not detectable |
| ICI waterfall | 0.534 deployed → 0.147 after the prior correction alone → 0.055 after linear recalibration |
| Net benefit forgone, threshold 0.1 / 0.2 / 0.3 (net true positives per 1,000) | +2 [−28, +26] / **+113 [+74, +148]** / **+213 [+170, +258]**. Deployed, the model treats everyone, so its net benefit equals treat-all (negative at 0.2 and 0.3). |
| Achieved power (A1) | Intercept displacement: SE 0.34, so MDE80 is 0.95 logit units; the observed −2.21 is far above it. Slope: the Phase 2 simulation (power 0.68 / 0.38 / 0.22 at slope 0.6 / 0.7 / 0.8) assumes a discriminating model and **does not apply** here; the slope is not interpretable. |

**What the pilot does show.** A source-calibrated model transported to a lower-prevalence population is miscalibrated
by almost exactly the prior shift:
- the observed intercept displacement (−2.21) matches the predicted one (−2.38) within its CI;
- correcting the prior alone removes 72% of the ICI.

This is the attribution decomposition working on real data. It is also the degenerate case: a model that outputs the
source base rate is miscalibrated in a new population by the base-rate change, almost by definition.

**Sensitivity analysis (amendment v2.1, Decision 2; Italy stratified at the observed prevalence discontinuity, which
Islomova et al. identified first):**
- **Italy 1-31** (n = 31, 21 events, 10 non-events: computable at the minimum):
  - predicted prior component −0.18 [−1.06, +0.69];
  - observed displacement −0.27 [−1.17, +0.63];
  - remainder −0.09;
  - deployed AUROC 0.262 (raw 0.733);
  - ICI 0.177; Cox p = 0.20.

  The prevalence here (67.7%) is close to India's, and the intercept barely moves. That is consistent with the
  mechanism, but at n = 31 the displacement MDE80 is about 1.3 logit units, so the absence of a shift is
  **INCONCLUSIVE**, not evidence of none. The reliability bins all hold fewer than 10 participants and are not drawn.
- **Italy 32-123** (n = 91, 2 events): **NOT COMPUTABLE.** No discrimination or calibration measure is defined with
  fewer than 10 events. The mean deployed prediction is 0.722 against 2 observed events.
- **Reading:** the pooled Italy displacement is carried by the prevalence contrast between the two Italian ranges and
  India. The pooled result and the stratified one tell the same mechanistic story; neither says anything about a
  country.

## 6. Deviations from the brief, and fixes (A3, A7)

1. **Two commits instead of one,** so that the commitments and amendment demonstrably preceded the first fit. The
   author approved this before work started.
2. **Magnitude basis:** tissue-masked Phase 3 statistics of the same two datasets, not Phase 2's whole-image
   measurements, which are dominated by crop fill and background (B8 forbids using them as colour measurements). Phase
   2's JPEG measurement is used directly. Recorded in the amendment before any fit.
3. **Melanin calibrated on L*, not ITA.** ITA was tried first and dropped: conjunctival L* sits near 50, where ITA is
   unstable (Eyes-Defy SD 72°). The direction is darkening, opposite to the measured dataset difference. Done before
   the freeze.
4. **Bugs found and fixed:**
   - **Calibration bracket (before the freeze):** the exposure bisection failed because at +4 EV every pixel clipped
     and the statistic was NaN. Fixed with physical bounds and NaN-tolerant medians.
   - **Verdict code (after the first run):** a Spearman ρ of exactly 0.9 was computed as 0.8999… and failed "≥ 0.9".
     Fixed by rounding. No verdict changed: every affected perturbation also failed on AUROC.
   - **Pilot power:** the intercept MDE was first computed from the joint intercept's Wald SE, which is meaningless at
     slope −22. It is now taken from the attribution's centred intercept (SE 0.34).
5. **Diagnostics added after seeing results** (not pre-specified; labelled in their tables):
   - raw-score AUROCs in the pilot;
   - tissue retention under the geometric controls;
   - the exploratory "Claim 1 signature at mild magnitudes" reading in section 3.
6. **The pilot figure shows binned points only.** The smoothed calibration spline over a prediction range 0.08 wide
   was an artefact and was removed.
7. **Perturbations act on the analysis-resolution image,** not the 12 MP original (computational cost; JPEG artefacts
   are therefore at a different spatial scale than in a phone).

## 7. Changes to the research plan

1. **Claim 1 needs the author's decision (commitment C1).** Its real-image test failed as stated: strong chromatic
   shift breaks discrimination too. The evidence supports a narrower form: calibration fails invisibly to AUROC under
   shifts that act approximately monotonically on the score (prior shift, mild tone-curve and exposure changes,
   sampling changes). Under strong chromatic shift, discrimination also fails. The claim has NOT been changed; that
   needs explicit agreement. A pre-specified test of the dose-dependent form would be the next experiment.
2. **The pilot is uninformative about "discrimination holds"** at n = 95 with 191 features. A credible transfer test
   needs either a larger source (SEWA, NiADA) or a lower-dimensional pre-specified model, which would need a further
   amendment.
3. **Geometric controls on pre-cropped datasets must pad the crop.** Otherwise they change the sampled tissue.
4. **Part 2 (chromatic against structural response)** inherits this design, and Section 3 shows it is informative:
   real colour shifts move both discrimination and calibration of a colour model, so a structural block's response to
   the same perturbations is directly measurable.
5. **Prior art (A4):** perturbation-based robustness and calibration-under-corruption testing exist in the general
   machine-learning literature. Ovadia et al. 2019 and Hendrycks & Dietterich 2019 are recalled from memory here, not
   yet verified. A literature search is required before any perturbation claim enters the manuscript.

## 8. Adherence to `docs/PROJECT_COMMITMENTS.md`

| # | Verified | Evidence / breach and resolution |
|---|---|---|
| A1 | Yes | Every difference has a paired 95% CI and an 80%-power MDE (`d_*_mde80`). The pilot reports the intercept MDE80 (0.95) and states that the slope power table does not apply. Italy 1-31's null displacement is reported as INCONCLUSIVE (MDE about 1.3). |
| A2 | Yes | Limitations sit beside each result: the calibration basis (section 1.1), the site-signal caveat and MDE meaning (section 3), the incomplete truncation explanation (section 4), and the degenerate pilot model (section 5). |
| A3 | Yes | Seven deviations named in section 6, including the two-commit split, the magnitude basis, the melanin statistic and the post hoc diagnostics. |
| A4 | **Partial, declared** | No claim entered a manuscript this phase. The perturbation design has general-ML prior art (Ovadia et al. 2019; Hendrycks & Dietterich 2019), named from memory and **not yet searched or verified**. **Resolution:** a literature search on corruption-based calibration testing, and on any perturbation study of anaemia image models, is a precondition for writing Part 1 into the manuscript. |
| A5 | Yes | The failed prediction is the headline of section 3 and of the CLAUDE.md findings. The failed controls (Girija translation, Eyes-Defy JPEG) are reported as defects. The pilot's lack of discrimination is stated, not hidden behind its calibration result. |
| A6 | n/a | No pipeline is recommended in this phase. The finding that the Claim 1 contrast failed will constrain it. |
| A7 | Yes | Own errors reported in section 6.4: the bracket bug, the ρ rounding bug and the meaningless first MDE. In addition, the 2026-12-05 synthetic "AUROC invariant, calibration degraded" demonstration rested on score-level monotone distortion, and **that assumption does not carry over to image-level colour shift with this model**. Recorded in CLAUDE.md. |
| B1 | Yes | Eyes-Defy passed the audit (included with restrictions). Girija failed it and is used only as diagnostic evidence (B6). |
| B2/B3 | Yes | No new defects needing repair; Phase 3 repairs reused unchanged. The Girija tight-crop behaviour is classified as a property of the data that the control design failed to accommodate. |
| B4 | Yes | Only FEATURES are imputed (training-fitted median, for 2-4 failed extractions). No Hb or label is imputed, corrected or reconstructed. |
| B5 | Yes | No outcome-based selection. Eyes-Defy excludes the 1 participant without Hb (missing, not selected on value). Girija's analysis set is Phase 3's, selected on duplication, not Hb. |
| B6 | Yes | Every Girija table row carries a `scope` value: "MECHANISM test only … donor-deferral cut … excluded from screening analysis". |
| B7 | Yes | Defect costs quantified: Girija crop truncation shifts the calibration intercept by −0.52 at 50 px; the pilot's degenerate model costs 113-213 net true positives per 1,000 at thresholds 0.2-0.3. |
| B8 | Yes | All colour comes from the source photograph (Eyes-Defy, via `photo_at`) or the native crop (Girija), inside the validated tissue mask. Cut-outs are never read. |
| B9 | Yes | Limitations declared; the findings (the failed prediction, the prior-shift recovery) lead. |
| C1 | Yes, with an open decision | The claims are unchanged. The evidence bears against Claim 1 as stated for strong colour shift, and a narrower form is PROPOSED in section 7.1 for the author's decision; it is not adopted. |
| C2 | Yes | No country framing. The pilot is labelled a mechanism demonstration in every table and figure. |
| C3 | Yes | Work serves the paper (Claim 1, real images). |

**Tests:** `pytest` (full suite): 154 passed (129 existing + 25 in `tests/test_perturbations.py`), 35 known statsmodels overflow warnings, 445.7 s.
