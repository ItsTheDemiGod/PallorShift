<!-- CLAUDE.md section "Shift framework". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## Shift framework (Phase 5; `src/pallorshift/evaluation/shift.py`, cohorts in `synthetic.py`)

Full record: `docs/phase_reports/phase5_shift_framework.md`. All validated against injected truth in `tests/test_shift.py`.

**API.**
- **Cohort generator.** `synthetic.make_stratified_cohort([StratumSpec(n, prevalence, shift, scale, curvature,
  label_bias, label_sd, instrument_mix, name)], instrument_noise={name: (bias, sd)})` returns `(df, params)`.
  - Columns: stratum, instrument, y_gold, y_noisy, latent_z, measured_z, latent_logit, fragile_*, robust_*.
  - The fragile block is distorted per stratum; the robust block never is.
  - The gold prevalence is exact by class resampling, so it is pure prior shift.
  - `make_confounded_cohort(strength)`: instrument mix correlated with stratum; strength 0 is the known negative.
- **Regimes.** `evaluate_regimes(df, features, block, stratum_col, label_col, model_factory=default_model)` runs
  pooled K-fold, LOSO and within-stratum K-fold on IDENTICAL rows (paired) and asserts no leakage.
  - Output `ShiftEvaluation(results, predictions, splits)`, where `results` is tidy: regime, stratum (+ "ALL"), block,
    metric, value, ci_low, ci_high, n, role, reason.
  - `transfer_loss(results)` gives per-stratum losses against the within-stratum ceiling.
- **Transfer.** `calibration_transfer(df, features, target, ...)` evaluates conditions A (deployed), B (target Platt)
  and C (target-trained) on the same held-out target rows.
  - Gaps: `discrimination_gap` = AUROC(A) − AUROC(C) and `calibration_gap` = ICI(A) − ICI(B), both paired bootstrap.
  - Also: `cox_test_A` (2-df LR test of (a, b) = (0, 1)), `claim1`, `eval_index`.
- **Attribution.** `attribute_shift(y_t, p_t, y_s, p_s)` returns the components below, plus flags, an ICI waterfall
  and the target calibration curve:
  - prior: predicted delta = logit(prev_t) − logit(prev_s), against the observed intercept shift MEASURED AT THE
    SOURCE MEAN LOGIT (so slope changes do not leak into it), and the remainder;
  - covariate: the slope b with CI;
  - residual: ICI, E50 and E90 after Platt on the target, against a parametric-bootstrap null floor.
- **Net benefit.** `net_benefit`, `decision_curve`, `benefit_forgone(y, p_deployed, p_recalibrated, threshold)`.
- **Label noise.** `estimate_label_noise(gold, measured)`;
  `label_noise_attribution(p, y_noisy, bias, sd, gold_continuous=...)`. Gold mode is exact and is the method of record;
  model-latent mode is approximate.
- **Confounding.** `confounding_check(df, stratum_cols, instrument_cols)` returns (summary, crosstabs with cells
  < 10 masked).
- **Tests and power.** `cox_recalibration_test`, `paired_calibration_difference_test`, `power_slope_departure`,
  `power_block_difference`, `minimum_n`.
- **Suppression.** `Suppressed` is raised for a stratum with n < 10. The harness turns it into NaN rows with the
  reason.

**Validated (exact injected flags in every scenario):**
- prior 0.3 → 0.1: observed shift −1.30 [−1.49, −1.12] against the injected −1.35, slope 0.98;
- feature scale 1.6: slope 0.666 [0.613, 0.719] against the expected 0.625, prior about 0;
- both together: both recovered;
- curvature: residual ICI 2.2 times the null floor, slope CI contains 1.

**Claim 3 dry run.** Under LOSO the fragile block lost calibration in all 5 strata (mean |b − 1| + |a| = 2.31 against
0.15 for robust) with AUROC unchanged (at most 0.007). The pooled split reported on ALL rows showed it perfectly
calibrated (slope 0.996), because aggregation averages opposite per-stratum errors.

**Net-benefit finding.**
- Prior shift with AUROC unchanged lost 30 net true positives per 1000 at a 20% threshold.
- A pure slope error lost about 0 near the source mean risk (it pivots there).
- So the intercept component (prevalence, label definition) matters more for screening decisions than the slope.

**Power** (80%, alpha 0.05, at least 10 cases AND 10 non-cases required per stratum). Minimum n to detect calibration
slope 0.7 is 261 / 302 / 566 / > 800 at prevalence 0.5 / 0.3 / 0.1 / 0.05. Slope 0.6 needs 131 to 415. A 0.9 slope is
undetectable below 800. Consequences for SEWA:
- analyse one shift axis at a time (devices about 1,900 each, pregnancy 1,681, place);
- the field group (429) supports only large effects;
- crossed cells are underpowered: pool them or report them as such.

**Caveat (RESOLVED in Phase 5b).** `paired_calibration_difference_test` conditions on the fitted models. **Corrected
magnitude:** with a 4,000-row source and an 800-row target its size is 0.092 at prevalence 0.3 and 0.074 at 0.5,
averaged over source draws. That is about DOUBLE the nominal 5%, not the 0.19 first reported: 0.19 reproduces only for
one source draw (seed 42, prevalence 0.5). It also depends on which source was drawn (0.06-0.18 across single
sources), a second defect. Replaced for Claim 3 by the bootstrap-refit test (next section).
