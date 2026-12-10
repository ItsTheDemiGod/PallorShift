<!-- CLAUDE.md section "Calibration framework". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## Calibration framework (Phase 4; `src/pallorshift/evaluation/`)

**The basis of Claim 1 (proven in `tests/test_calibration.py::test_monotone_distortion_invisible_to_auroc_but_not_to_calibration`).**
AUROC depends only on the ORDER of the scores, so it is exactly invariant under any strictly increasing transformation.
Calibration depends on score VALUES. A shift acting monotonically on scores (lighting or white balance on a colour
score) therefore leaves AUROC exactly unchanged while degrading calibration arbitrarily. On synthetic data: AUROC change
0.0 (bit-identical) across 3 distortion kinds x 3 strengths, while ECE rose from 0.004 to as much as 0.205 and the
slope fell from 1.0 to as low as 0.51.

**Real-image caveat (Phase 4 (perturbation), 2026-12-09; A7).** The sentence above assumed that lighting or white
balance acts monotonically on the SCORE. On real images, with the 191 frozen chromatic features and a linear model,
it does not: colour perturbations of between-dataset size moved AUROC by −0.10 to −0.31 on Eyes-Defy (gamma the
exception), and the pre-registered Claim 1 prediction FAILED. The theorem still holds for score-monotone shift (prior
shift; mild tone changes behaved that way), but Claim 1 as stated is not supported for strong chromatic shift. See
"Phase 4 (perturbation) findings".

**API.** Every metric is `f(y_true, y_pred_proba, ...)` and returns a `MetricResult(name, value, n, reason, note,
details)`.
- Invalid input raises `ValueError`.
- n < `config.MIN_CELL` (10) gives NaN with reason "suppressed".
- A single class gives NaN where the metric is undefined, otherwise the value plus a `note`.
- Exact 0 or 1 probabilities give NaN for logit-based metrics unless `clip_eps` is passed.

Functions:
- Family A: `brier_score`, `brier_skill_score`, `expected_calibration_error(n_bins, binning="equal_mass"|"equal_width")`,
  `maximum_calibration_error`, `adaptive_calibration_error`, `signed_calibration_error` (+ = over-prediction; details
  hold the over/under decomposition).
- Family B: `calibration_intercept_and_slope` returns `(intercept, slope)`. The intercept is CITL with the slope fixed
  at 1, and a > 0 means under-prediction. The slope's details hold `slope_model_intercept`, the JOINT intercept. Also
  `integrated_calibration_index` (spline by default; E50/E90/Emax), `observed_expected_ratio` and `reliability_curve`
  (binned with thin bins suppressed, plus smoothed).
- `discrimination_metrics` returns auroc, auprc (with `auprc_minus_base_rate`), sensitivity and specificity.
- `bootstrap.bootstrap_ci` and `bootstrap.paired_bootstrap_difference` (2000 resamples, seeded, `strata=` keeps
  per-domain sizes fixed).
- `recalibration.PlattScaling`, `TemperatureScaling` (cannot fix CITL) and `IsotonicCalibration` (creates ties),
  each with fit, apply and params.
- `synthetic.make_calibrated`, `inject_intercept_shift` (+delta gives a = -delta), `inject_slope_distortion` (the
  parameter IS the calibration slope), `inject_monotone_distortion` (order preservation verified, raises on
  floating-point ties), `make_shift_pair(ShiftSpec(...))` with exact ground truth for label shift, score distortion and
  label noise or bias.

**Metric selection for cross-domain comparison** (evidence: `results/tables/phase4_metric_behaviour.csv`,
`docs/phase_reports/phase4_calibration_framework.md`):
- **Primary:** the JOINT logistic recalibration pair (intercept a, slope b) with CIs. It was the only measure that was
  base-rate invariant (under logit-linear miscalibration), binning-free and direction-preserving. Prior shift appears in
  a; monotone score distortion appears mainly in b. Report AUROC alongside as the instrument blind to the failure.
  Claim 1 test: the paired-bootstrap CI of the AUROC change includes 0 or is small, while the (a, b) CI excludes (0, 1).
- **Secondary (within domain, or at matched n, binning and prevalence, against that domain's bootstrap null floor):**
  ICI (E50/E90), equal-mass ECE (10 bins), the signed-error over/under decomposition, and O/E.
- **Never compared raw across domains:** Brier, Brier skill score, AUPRC (unadjusted), sensitivity or specificity at a
  fixed threshold, equal-width ECE, MCE. Do not report ACE alongside ECE: for binary outcomes it is identical to
  equal-mass ECE.
- **Caveats:**
  - ECE and ICI have positive noise floors that depend on n, bin count and prevalence.
  - The slope-fixed CITL and O/E absorb slope error by a prevalence-dependent amount.
  - Equal-mass ECE is not uniformly better than equal-width: it has the higher null floor at low prevalence.
  - The (a, b) invariance is proven only for logit-linear miscalibration, so also show per-domain spline curves.
