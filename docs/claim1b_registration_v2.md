# Claim 1b: registration v2 (generalised score-displacement decomposition), Phase 8.1

**Registered 2026-12-09, committed and pushed BEFORE any Phase 4 (perturbation) real data was loaded in Phase 8.1.**
Nothing in this document may be changed after real-data results are seen. If any part proves unworkable, the analysis
stops and the decision goes to the principal investigator.

**Status of the evidence (unchanged):** Phase 4 data DERIVED Claim 1b's regime boundary, so everything computed on it
is diagnostic, never confirmatory. The confirmatory test remains Phase 10 (out-of-battery perturbations, Eyes-Defy).

**Declared context (A3):** this registration was written AFTER Phase 8 had loaded Phase 4 data and reported C1-C9.
The generalisation is designed to remove the assumptions Phase 8 found failing (C1, C2, C3, C4 as class
independence, and the affine form). That is the PI's design, stated openly. The safeguard is that the method, the
condition tests, their thresholds and the success threshold are fixed here before the generalised method touches real
data.

## 0. Repairs (procedures fixed here; executed after this commit)

The phase prompt orders the repairs first. They need Phase 4's real features and labels, and this commit must precede
any real-data load. Resolution: both repair procedures are fixed here and executed after the push (A3).

- **Repair 1 (censoring):** re-run Phase 4's fold procedure exactly (`phase4p_perturbation.oof_predictions` logic:
  Phase 2 fold of record, `model()` = median imputer with indicator + standardised logistic regression, Platt fitted on
  inner 5-fold OOF predictions, seed 42) and record `decision_function` for every row. Reproduction check: on rows
  with 1e-12 < p_raw < 1 - 1e-12, the refit raw logit must equal logit(p_raw) to within 1e-6. If it does not, STOP.
  Then recompute Phase 4's point estimates (AUROC, joint a and b, dAUROC per condition) from the uncensored
  Platt-applied logits, and report every change against `results/tables/phase4p_dose_response.csv` (A7). Bootstrap
  CIs are not recomputed (declared).
- **Repair 2 (single frozen model):** per dataset, ONE model is fitted on ALL labelled participants' unperturbed
  features with the same pipeline, and calibrated by a Platt map fitted on its own 5-fold OOF predictions
  (`shift._fit_calibrated`, seed 42). The score of record is s = Platt logit = a + b x decision_function, for the
  clean image and for every perturbed image. Its clean AUROC is APPARENT (in-sample) and optimistic, and is labelled
  so wherever it appears.
  - **Sensitivity check:** refit the same procedure on a label-stratified random half of participants (seed 42) and
    score the other half. Report the pooled within-class variance sigma2_w of the held-out half's clean scores against
    the apparent sigma2_w on all participants. No other use is made of the split.

## 1. Displacement fit (affine -> smooth)

Delta = s' - s = g(s) + eps.
- g is a natural (restricted) cubic spline in s: 4 knots at the 5th, 35th, 65th and 95th percentiles of the clean s
  of the images in that condition; linear beyond the outer knots; 3 df plus an intercept.
- **Why (one line):** Harrell's default placement for 4 knots (RMS 2015, sec. 2.4.6) allows one bend in each
  direction while staying stable at n = 217.
- Fitted by ordinary least squares, with NO outcome labels (`fit_displacement_spline(s_clean, s_perturbed)` has no
  label argument).
- Same df and knot rule for every dataset, perturbation and level; never tuned.

## 2. Monotonicity (replaces 1 + beta > 0): D2

m(s) = s + g_hat(s).
- **Statistic:** the minimum finite-difference slope of m on a 512-point grid spanning [min s, max s] (observed
  clean range).
- **Test:** a participant bootstrap of the spline fit, B = 1,000 on real data and B = 200 in synthetic validation;
  knots fixed at the full-sample positions; no labels.
- **Verdict:**
  - HOLDS if the bootstrap 5th percentile of the minimum slope is > 0 (a one-sided 95% lower bound);
  - FAILS if the point estimate is <= 0;
  - INCONCLUSIVE otherwise.
- Only HOLDS counts as holding.

## 3. Class-stratified residuals (replaces class independence)

- The residual distribution is estimated separately within each outcome class, empirically, with no distributional
  form assumed.
- **Labels:** this uses the CLEAN set's labels only. In a paired stress test the perturbed image IS the clean image
  with a nuisance applied, so it inherits that label. No new labelling occurs at any magnitude.
- **What is preserved:** the label-free property that matters. g and m(s), the shift's deterministic effect on the
  score, are estimated without labels, and no label is ever needed for a perturbed image.
- **What this does NOT mean:**
  - the predictor is not label-free (the residual pools and the clean AUROC use clean labels);
  - it cannot be applied to unpaired natural shift (hard constraint 6);
  - it gives no access to a quantity that could not be computed directly, since dAUROC is directly computable here.
  Its value is the mechanism (deterministic vs residual part), not unobservable access.

## 4. Prediction by class-stratified Monte Carlo (P1, P2)

- **Simulation:** simulated perturbed score of image i = m(s_i) + a residual drawn with replacement from the empirical
  residuals of image i's class. R = 500 replicates on real data; R = 4 in synthetic validation (N >= 2e5).
- **P1:** the predicted AUROC is the mean replicate AUROC; predicted dAUROC = that minus the clean AUROC.
- **P2:** the joint logistic recalibration (a, b) of y on each replicate's simulated score; the prediction is the mean
  over replicates.
- **MC uncertainty:** SD / sqrt(R), reported on every prediction.
- **P2 is now a SIMULATION-BASED predictor, not an algebraic result.** The Phase 8 closed forms (P1 Jung Thm 4.1 with
  gamma_eff; P2 b = 1/((1+beta)(1+gamma_eff)), a = mu_bar gamma_eff/(1+gamma_eff) - alpha b) remain the validated
  affine-Gaussian special case.
- **Comparison on real data, declared in advance:**
  - The predictions are compared with the OBSERVED dAUROC and (a, b) of the SAME frozen model on the same perturbed
    images. Phase 4's out-of-fold observed values (repaired) are listed beside them for reference only: they belong to
    a different model.
  - **In-sample caveat:** g and the residual pools are estimated from the very images whose observed metrics are
    predicted. Where D1 holds, agreement is close to guaranteed by construction. Agreement in this phase is therefore
    DESCRIPTIVE ONLY (no pass/fail): it checks that the D1/D2 structure is adequate, not out-of-sample predictive power.
- Predictions are produced only where D1 and D2 both HOLD.

## 5. Condition set (replaces C1-C9)

No longer needed: binormality, Gaussian residuals, class independence, equal variances.

- **D1, residual independent of s within class, after removing g(s).**
  - **Within each class:** split s into terciles and compare the residual across them with a Brown-Forsythe test
    (spread) and a Kruskal-Wallis test (location); p_D1 = min of the 4 p-values x 4 (Bonferroni).
  - **Materiality:** D1 is material if, in either class, (a) the ratio of residual IQRs between the top and bottom
    terciles is outside [0.8, 1.25], or (b) the range of the three tercile medians exceeds 0.2 robust SD
    (IQR / 1.349) of that class's residual. Robust scales are used because Phase 8 found the residuals heavy-tailed.
  - **Multiplicity:** BH q = 0.05 across all 32 conditions of a dataset.
  - **Verdict:** HOLDS if not material; FAILS if material and q < 0.05; INCONCLUSIVE if material and q >= 0.05. Only
    HOLDS counts as holding, so an underpowered dataset cannot pass by failing to detect, and an overpowered one cannot
    fail on an immaterial effect.
- **D2, m(s) strictly increasing:** section 2.
- **D3, residuals independent across images:** lag-1 Spearman rho of residuals in participant-ID order (capture-order
  proxy; Eyes-Defy ordered by site, then ID number). The single frozen model removes the Phase 8 fold-pooling cause.
  Material if |rho| >= 0.1. BH across the dataset's 32 conditions. HOLDS / FAILS / INCONCLUSIVE as for D1. Reported;
  not part of the verdict.
- **D4, clean model calibrated (P2 only):** Cox LR test of (a, b) = (0, 1) on the frozen model's clean scores; HOLDS
  if p >= 0.05, otherwise FAILS. The simulation form of P2 does not require D4 algebraically (it fits the
  recalibration directly). D4 is kept because P2's meaning, calibration degradation relative to a calibrated
  baseline, assumes it. P2 is reported regardless and flagged where D4 fails.

## 6. Synthetic validation (Part 2), fixed here

- **(a) Affine-Gaussian reproduction:** the Phase 8 grid exactly (36 cells, N = 2e6, seeds 42 and 7, the same data
  streams). The generalised predictions (R = 4) must agree with the Phase 8 closed forms within the Phase 8
  tolerances: |dAUROC| <= 0.002, |d slope| <= 0.010, |d intercept| <= 0.020.
- **(b) Hard cases:** sigma2 = 3, pi1 in {0.5, 0.15}, N = 2e5, seeds 42 and 7, B = 200, R = 4. The truth is the
  observed AUROC and joint (a, b) of the simulated perturbed scores.

| Case | Perturbation | D1 / D2 by construction |
|---|---|---|
| class_noise | eps sd^2 = 1.0 sigma2 if y = 1, 0.25 sigma2 if y = 0 | hold |
| score_noise | eps sd = sqrt(0.5 sigma2) exp(0.5 (s - L)/sigma) | **D1 must FAIL** |
| heavy_tail | eps = sqrt(0.5 sigma2) t_3 / sqrt(3) | hold |
| skewed | eps = sqrt(0.5 sigma2)(Exp(1) - 1) | hold |
| curved_monotone | s' = 0.5 s + 0.6 sigma tanh((s - L)/sigma) + N(0, 0.25 sigma2) | hold (m' >= 0.5) |
| curved_breaking | s' = s - 1.6 sigma tanh((s - L)/sigma) + N(0, 0.25 sigma2) | **D2 must FAIL** (min m' = -0.6) |
| reversed | s' = -0.5 s + N(0, 0.25 sigma2) | **D2 must FAIL** |

- **Acceptance on (b):**
  - in hold-by-construction cases, D1 and D2 HOLD, and the prediction errors are <= 0.005 AUROC, <= 0.025 slope and
    <= 0.050 intercept (N = 2e5 sampling noise: Phase 8's n = 2e5 dry run gave 0.004, 0.016 and 0.023 for the closed
    form);
  - D1 FAILS in score_noise and D2 FAILS in curved_breaking and reversed, in every seed and prevalence.
  - Errors in the failing cases are reported, not required.
- **If any acceptance criterion fails, STOP; the method is not applied to real data.** All of the above are unit
  tests in `tests/test_decomposition_generalised.py`.

## 7. Real-data application (Part 3)

- **Scope:** every perturbation type and level on Eyes-Defy (n 217) and Girija (n 1,366; mechanism only, B6), using
  the frozen model. Rows whose perturbed features failed to extract are excluded and counted.
- **Classes:**
  - CONTROL conditions are rotation and translation (8 per dataset);
  - NON-CONTROL conditions are white balance, illuminant, exposure, gamma, melanin and JPEG (24 per dataset).
  - Every count is given separately for the two classes.

## 8. Pre-registered success threshold (Part 4), verbatim

> Claim 1b proceeds to Phase 10 if and only if D1 and D2 hold JOINTLY in at least 60% of NON-CONTROL conditions on at
> least one dataset.

- "Hold" means a verdict of HOLDS under sections 2 and 5.
- 60% of 24 = 14.4, so at least 15 of the 24 non-control conditions are needed on one dataset.
- The verdict is PROCEEDS or DOES NOT PROCEED. No softening, reinterpretation or qualifying condition after the
  number is seen.

## 9. Power statement (reported regardless of the verdict)

- **Source:** C8 from Phase 4's paired-bootstrap minimum detectable dAUROC at 80% power
  (`phase4p_dose_response.csv`, column d_auroc_mde80), per dataset.
- **Comparison:** set against the blind-regime effects Claim 1b depends on: Eyes-Defy gamma -0.027, Girija exposure
  -0.020 and JPEG +0.006 (the Eyes-Defy JPEG condition). For each, state whether its CI contains 0 and whether
  |effect| < MDE80.
