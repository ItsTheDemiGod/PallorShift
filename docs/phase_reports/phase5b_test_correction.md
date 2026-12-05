# Phase 5b: correcting the Claim 3 block test (synthetic data only)

**Date:** 2026-12-05 to 2026-12-06. **Data:** synthetic only; no dataset was read. **Seed:** `config.RANDOM_SEED` (42),
with explicit per-replicate seeds throughout.

**Scripts and tables:**
- `scripts/phase5b_block_test_validation.py`: old test vs bootstrap refit, and the Phase 5 demo re-run. Writes
  `results/tables/phase5b_{block_test_replicates,false_positive_rates,power,claim3_rerun}.csv`.
- `scripts/phase5b_statistic_comparison.py`: the four-statistic comparison. Writes
  `phase5b_statistic_{replicates,comparison}.csv` and the figures `phase5b_statistic_{size,power}`.
- `scripts/phase5b_sewa_size_power.py`: the test of record at SEWA stratum sizes. Writes
  `phase5b_sewa_size_{replicates,power}.csv`, `phase5b_minimum_detectable_effect.csv`, `phase5b_required_n.csv` and the
  figure `phase5b_power_vs_target_size`.

Tests: `tests/test_block_test.py`. Code: `shift.block_robustness_test`, `shift.GroupSampler`, `shift.fdr_bh`, and the
`synthetic.StratumSpec` options `distort_robust` and `robust_scale`.

## 1. The original defect, with its corrected magnitude

Phase 5's `paired_calibration_difference_test` compares the two blocks' calibration on the held-out rows with BOTH
fitted models treated as FIXED. It propagates test-set variability but not training-set variability. The two models'
own estimation error makes their calibration differ slightly even with no shift, and a large target detects that
difference.

**Phase 5 reported a false-positive rate of 0.19 at the SEWA configuration (4,000 source rows, 800 target rows). That
figure overstated the defect.**
- It reproduces exactly (0.19, 200 replicates) for ONE source draw: seed 42 at prevalence 0.5. The same source gives
  0.175 at prevalence 0.3 and 0.13 at 0.1.
- Averaged over source draws with the exact Phase 5 pipeline (`power_block_difference`; out-of-fold Platt-calibrated
  models; 10 sources × 50 targets), the rate is **0.092 at prevalence 0.3** (95% CI 0.070-0.121) and **0.074 at
  prevalence 0.5** (0.054-0.100).
- Over 20 further single sources at prevalence 0.3 (100 targets each), the rate ranged from 0.06 to 0.18 (mean 0.095).
- A simplified reproduction without Platt scaling (500 replicates, a fresh source for each) gave 0.104, or 0.070 with
  B = 1000.

**Corrected statement: the old test roughly DOUBLES the nominal 5% rate. It does not quadruple it.**

The source-dependence is a second defect beyond the inflated average. Because the test conditions on one fitted pair
of models, its error rate depends on which source dataset happened to be drawn: anywhere from near-nominal to more
than three times nominal. A real study draws exactly one source and cannot know where in that range it sits.

Corrected in `docs/phase_reports/phase5_shift_framework.md`, the `shift.py` docstrings and CLAUDE.md.

## 2. Two nulls, and why size under Null B is the criterion

- **Null A: neither block is shifted.** Both are well calibrated on the target. There is no difference to detect and
  no Claim 3 conclusion to draw wrongly.
- **Null B: both blocks are shifted equally** (both slopes about 0.7). Both are miscalibrated by the same amount.
  This is the null that could produce a FALSE Claim 3 ("chromatic is more fragile"). The test's size must hold here.

A third null checks that the statistic measures MAGNITUDE, not direction:
- **Null C: equal |b − 1|, opposite directions** (slopes about 1.19 vs 0.80, plus the mirror 0.80 vs 1.19). This is
  the replicated form of demo stratum E.

**The corrected Null A diagnosis.** The test of record rejects 0 of 500 under Null A. The explanation is simple. Both
blocks are near-perfectly calibrated, so across bootstrap replicates the sign of the block difference
|b_chrom − 1| − |b_struct − 1| is essentially a coin flip. The two-sided p-value 2 · min(P*(d ≤ 0), P*(d ≥ 0)) therefore
sits near 1, and the test does not reject. This conservatism is harmless: under Null A no claim can be made wrongly.

(An earlier explanation, attributing this to bootstrap variance inflation at the non-differentiable point of the
absolute value, was wrong and has been withdrawn.)

## 3. The bootstrap-refit test

`shift.block_robustness_test(df, chromatic_features, structural_features, target, group_col=participant,
resample_target=True, n_boot=1000)`:
- On each resample, whole participants are redrawn with replacement within each training stratum, BOTH blocks are
  refitted, and the held-out stratum's participants are redrawn too.
- The same resample is used for both blocks.
- Any participant with a capture in the held-out stratum is removed from training.
- Inference: percentile CI, and the two-sided bootstrap p-value with the +1 correction.
- The ≥ 10 cases and non-cases rule is enforced for both the target and the training data.

The variant with the target held fixed (`resample_target=False`) is anti-conservative and is NOT used. Under Null A it
rejected 0.402 at 4,000/200 and 0.178 at 4,000/800, because it ignores test-set variability.

Phase 5 demo re-run (`phase5b_claim3_rerun.csv`, B = 1000, BH across the five strata):

| Stratum | Chromatic slope | Structural slope | Test of record p (BH) | Verdict |
|---|---|---|---|---|
| A | 1.97 | 0.96 | 0.005 | chromatic more fragile |
| B | 0.98 | 0.98 | 0.969 | no difference (B's distortion is mainly intercept) |
| C | 2.79 | 1.09 | 0.005 | chromatic more fragile |
| D | 1.49 | 1.10 | 0.007 | chromatic more fragile |
| E | 1.19 | 0.80 | 0.969 | no difference (equal magnitude, opposite direction) |

The old fixed-model test rejected all five strata (p from 2e-70 to 2e-15), including E.

## 4. Four candidate statistics

All four were computed inside the same bootstrap-refit test, on the same resamples:
1. **|b − 1| difference** (incumbent): |b_chrom − 1| − |b_struct − 1|.
2. **Squared-deviation difference:** (b_chrom − 1)² − (b_struct − 1)².
3. **ICI difference:** ICI_chrom − ICI_struct on the same held-out rows. The Phase 4 rule against comparing ICI across
   strata is not breached: both blocks share the rows, so n and prevalence are identical on both sides of this paired
   difference.
4. **Joint Wald-distance difference:** W_chrom − W_struct, where W is each block's 2-df Wald statistic for
   (a, b) = (0, 1) under the fitted covariance.

**The squared deviation is identical to the incumbent.** For any x and y,
x² − y² = (|x| − |y|)(|x| + |y|), and the second factor is non-negative. So sign(|x| − |y|) = sign(x² − y²) always.
Every bootstrap draw therefore has the same sign under both statistics, and a sign-based bootstrap p-value cannot
distinguish them. The simulations confirm it: every p-value identical in every cell, and a regression test
(`test_squared_departure_gives_identical_p_values`) guards it.

**Comparison table** (`phase5b_statistic_comparison.csv`; prevalence 0.3, B = 200, 500 replicates per cell; SEWA
configuration = 4,000 training and 800 target rows unless stated):

| Condition | \|b−1\| (= (b−1)²) | ICI | Joint Wald |
|---|---|---|---|
| Null A, size (all six grid cells) | 0.000 everywhere | 0.000-0.002 | 0.000 everywhere |
| Null B, size, 1,000 training rows, targets 200 / 400 / 800 | 0.018 / 0.020 / 0.044 | 0.002 / 0.010 / 0.022 | 0.016 / 0.028 / 0.042 |
| Null B, size, 4,000 training rows, targets 200 / 400 / 800 | 0.018 / 0.030 / **0.062** | 0.002 / 0.008 / 0.038 | 0.020 / 0.032 / 0.050 |
| Power, chromatic slope ~0.7, 4,000 training, targets 200 / 400 / 800 | 0.124 / 0.254 / **0.506** | 0.048 / 0.178 / 0.520 | 0.240 / 0.464 / 0.796 |
| Power, chromatic slope ~0.85, 4,000 training, targets 200 / 400 / 800 | 0.012 / 0.030 / 0.076 | 0.004 / 0.008 / 0.026 | 0.024 / 0.050 / 0.128 |
| Power, MIRRORED: chromatic slope ~1.43 | **0.594** | 0.394 | 0.510 |
| Null C (1.19 vs 0.80): rejections declaring chromatic / structural worse, of 500 | 16 / 15 | 3 / 11 | **2 / 41** |
| Null C mirror (0.80 vs 1.19): chromatic / structural worse, of 500 | 18 / 11 | 14 / 1 | **37 / 0** |
| Demo stratum E (1.19 vs 0.80), p | 0.969 | 0.068 | 0.226 |

Figures:
- `results/figures/phase5b_statistic_size.{svg,pdf}`: false-positive rate under Null A and Null B, with the nominal
  0.05 line.
- `results/figures/phase5b_statistic_power.{svg,pdf}`: power at the SEWA configuration including the mirror, and the
  Null C rejections split by direction.

The incumbent's power at the SEWA configuration was 0.556 in the first study and 0.506 in this one: two independent
500-replicate estimates (about 0.53 pooled). The two Null B estimates at 4,000/800 are 0.058 and 0.062, about 0.060
pooled over 1,000 replicates. That is roughly 1.5 standard errors above 0.05: nominal to within sampling error,
possibly marginally liberal. Null B size also rises with target size (0.018 at 200 rows, about 0.06 at 800 and above),
so the test is more conservative for small strata.

## 5. Selecting the test of record

The rules, applied in order:
1. **Approximately nominal size under Null B at the SEWA configuration (mandatory).** All four pass: |b − 1| 0.062,
   ICI 0.038, Wald 0.050.
2. **Non-significant on demo stratum E.** All four pass on the single demo dataset: p = 0.969, 0.068, 0.226.
   - **Joint Wald fails the replicated form of rule 2 (Null C).** It systematically blames whichever block has a
     slope below 1: 2 vs 41 in one orientation and 37 vs 0 in the mirror.
   - Its apparent power advantage at chromatic slope 0.7 (0.796 vs 0.506) **vanishes in the mirrored case** (0.510 vs
     0.594), where it is worse than the incumbent. The power gain and the directional bias are the same phenomenon.
   - A statistic whose sensitivity depends on the direction of the deviation is biased, not sensitive. Applied to an
     overconfident chromatic model it would manufacture a false Claim 3. **Joint Wald is disqualified.** This is
     consistent with rule 2, not an extension of it: rule 2 disqualifies a statistic that fires when both blocks are
     equally miscalibrated in magnitude, and Null C is exactly that case, replicated.
3. **Highest power among the survivors** (|b − 1|, which equals (b − 1)², and ICI):
   - ICI gains nothing: 0.520 vs 0.506 (paired McNemar p = 0.57).
   - ICI is weaker at slope 0.85 (0.026 vs 0.076, McNemar p = 5e-6), in the mirror (0.394 vs 0.594), and at every
     smaller target.
   - ICI is also tilted by direction (3 vs 11 and 14 vs 1 under Null C).
   - **ICI is dropped as a primary candidate** and kept as a reported descriptive secondary.
4. **Conservatism under Null A is acceptable** (all four reject 0%). Under Null A there is no difference to detect,
   so a conservative test cannot produce a false claim there.

**Test of record: the |b − 1| difference (`d_slope_departure`), unchanged.** No candidate beats it on power while
satisfying rules 1 and 2. This null result is reported as found.

**The plain slope difference** b_chrom − b_struct is NOT a test of Claim 3. On demo stratum E it gives p = 0.002,
against 0.969 for the test of record. It tests a different hypothesis (direction rather than magnitude). It is
retained as a DESCRIPTIVE quantity for the attribution decomposition.

## 6. Achieved power and minimum detectable effect at SEWA sizes

`phase5b_sewa_size_power.csv` (test of record only; 4,000 training rows, prevalence 0.3, B = 200, 500 replicates per
cell, 8 workers; 1,809,000 model fits, 48 minutes):

| Held-out size (SEWA stratum) | Null B size | Power, slope 0.7 | Power, slope 0.85 | Min. detectable slope, 80% power |
|---|---|---|---|---|
| 1,900 (one device; one light or skin-tone tertile) | 0.058 (0.041-0.082) | 0.788 (0.750-0.822) | 0.228 (0.193-0.267) | 0.696 (extrapolation, slight) |
| 1,681 (pregnant women) | 0.054 (0.037-0.077) | 0.746 (0.706-0.782) | 0.210 (0.177-0.248) | 0.682 (extrapolation) |
| 429 (field-representative group) | 0.038 (0.024-0.059) | 0.272 (0.235-0.313) | 0.026 (0.015-0.044) | 0.537 (extrapolation; model: 0.41) |

All rejections under the alternatives were in the correct direction (chromatic worse), and Null B rejections were
balanced (15/14, 17/10, 9/10).

**Minimum detectable slope.** Probit(power) is taken as linear in the departure 1 − b through the two simulated
effects (0.15 and 0.30). Every 80% point lies beyond 0.30, so every value is an EXTRAPOLATION. A second estimate,
from the model below, agrees at 1,681 and 1,900 rows (0.676, 0.692) but not at 429 (0.41), so the 429-row value is
uncertain.

**80% power at slope 0.85 is not achievable at any SEWA stratum size.** The required-size extrapolation uses this
model, fitted to the six alternative cells at held-out sizes 429-1,900 (largest absolute power error 0.08):
- sampling SD of the statistic: sd² = K + B_t / n_target, with K = 0.00087 the training-data floor at 4,000 training
  rows;
- mean of the statistic: mean = δ − 0.85 · sd, where δ = 1 − b_chrom. The structural block's own |b − 1| noise biases
  the statistic down by this much;
- power: probit(power) = −1.885 + 0.661 · mean / sd, so 80% power needs mean / sd = 4.13.

It gives:
- **With SEWA's roughly 4,000 training participants, 80% power at slope 0.85 is unreachable in practice.** The
  training data alone give an SD of 0.029, and 80% power needs 0.030, so the nominal required target (about 138,000)
  is effectively infinite and extremely sensitive to the fit.
- **The study that would settle a chromatic slope of 0.85 against a well-calibrated structural block:** about **8,100
  participants per held-out stratum, with about 16,000 in training**, i.e. about **24,000 participants for a
  three-level axis** (one device or lighting level held out at a time). This is a model-based extrapolation to about
  four times the largest simulated stratum. It depends on prevalence (0.3 here) and should be re-estimated at SEWA's
  observed prevalence.

This is the deliverable that frames Hong et al.'s open question. They argued from principle that structural features
resist device and lighting change better than colour does, and measured nothing. Even a 5,800-person dataset with
three devices can detect only large calibration differences (slope about 0.7). A 15% slope difference needs a study
about four times larger.

Figure: `results/figures/phase5b_power_vs_target_size.{svg,pdf}` shows power against held-out size, with SEWA sizes
marked and an 80% line, plus Null B size against held-out size.

The test is less efficient than an ideal normal test, which reaches 80% power at mean / sd = 2.80. This test needs
4.13. This is observed and its cause has not been diagnosed. It does not affect size.

## 7. Multiplicity

`shift.fdr_bh`: Benjamini-Hochberg at q = 0.05.
- **One family = the tested held-out strata of ONE shift axis, for ONE claim's test of record.**
- Suppressed, not estimable or underpowered (untested) strata are reported but are not family members.
- No correction across axes: each axis is a separately pre-registered question.
- Validity: BH holds under independence and under positive regression dependence (PRDS). LOSO tests whose models share
  training data are expected to satisfy PRDS.
- Tests (`test_benjamini_hochberg_controls_fdr`, 4,000 families each): FDR at or below α under the global null, the
  mixed family (α·m0/m) and an equicorrelated (ρ = 0.5) null, and non-trivial power in the mixed family.

## 8. Regression tests (`tests/test_block_test.py`)

Thresholds come from the study rates. Each bound is the binomial 0.1% tail, so a correct implementation fails with
probability < 0.001. The suite uses B = 100 and 8 workers.
- Null A: ≤ 3/100 (0.03).
- Null B at the SEWA configuration: ≤ 23/200 (0.115). This catches gross inflation only; it cannot separate 0.06 from
  0.09 at this replicate count.
- Power at slope 0.7: ≥ 89/200 (0.445).
- The squared-departure identity; whole-participant resampling; the held-out stratum and its participants never in
  training; determinism; strong-distortion detection on the demo strata; BH FDR control and family membership.

## 9. Deviations from the Phase 5b brief

- **Null C and its mirror were added** (equal |b − 1|, opposite directions, 500 replicates each), with the mirrored
  power condition (chromatic slope about 1.43). Demo stratum E alone is a single dataset, and its structural slope of
  0.80 is partly sampling noise. The replicated version was needed to apply rule 2 reliably, and it is what
  disqualifies the joint Wald difference.
- **The required-size model includes the mean-bias term** mean = δ − c · sd. With a constant mean, the required n would
  have been overstated. c was fitted by least squares (0.85). Per-cell values range from 0.71 to 0.91, close to √(2/π) = 0.80, the
  expected |N(0, 1)|.
- **The Claim 3 power threshold for testing is 0.70, not 0.80** (analysis plan, section 9). At the planning prevalence
  no SEWA stratum reaches 0.80 at slope 0.7.
- **Workers.** The four-statistic grid ran on all cores. A later all-core run was stopped by Claude Code for low system
  memory, and the SEWA-size study and the test suite were then run with 8 workers.
- **New code.**
  - `synthetic.StratumSpec.robust_scale`, so the two blocks can be scaled independently (needed for Null C).
  - `shift.BLOCK_STATS` gained `d_slope_sq_departure`, `d_ici` and `d_wald`. They are computed on the same resamples
    as before; existing seeds reproduce the earlier p-values exactly, which was verified on the demo re-run.
