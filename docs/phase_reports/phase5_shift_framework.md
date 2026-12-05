# Phase 5 report: distribution-shift evaluation framework, verified on synthetic data (2026-12-05)

No real dataset was touched; every number below comes from data generated in code (seed `config.RANDOM_SEED = 42`
unless stated). Code: `src/pallorshift/evaluation/shift.py` and the Phase 5 additions to `synthetic.py`. Tests:
`tests/test_shift.py` (19 tests; the full suite of 100 passes). Demonstration, figures and tables:
`scripts/phase5_shift_demo.py` (about 4 minutes on the Phase 0 machine; the power grid uses joblib across all cores,
but every cell carries its own seed, so the output does not depend on the core count).

## What was implemented

| Piece | Function(s) | What it does |
|---|---|---|
| Cohort generator | `StratumSpec`, `make_stratified_cohort`, `make_confounded_cohort`, `fragile_transform` | Strata of chosen size and GOLD-label prevalence (exact, by class resampling, so prior shift is pure). Two feature blocks: **robust** = noisy readouts of the latent physiology, identical in every stratum; **fragile** = the same readouts passed through a per-stratum strictly increasing distortion (curvature, then shift and scale). Gold label = 1[latent severity > 0]; noisy label = 1[latent + instrument error + stratum error > 0], with error settable per instrument and per stratum. Every injected value is returned in `params`. |
| Regimes | `evaluate_regimes`, `transfer_loss` | Pooled K-fold random split, leave-one-stratum-out (LOSO) and within-stratum K-fold, all on the SAME rows, so every regime comparison is paired. Tidy long output: regime, stratum, block, metric, value, CI, n, role, reason. |
| Calibration transfer | `calibration_transfer` | Conditions A (source model and calibrator, as deployed), B (source model, target-fitted Platt) and C (target-trained, target-calibrated) on the same held-out target rows; paired-bootstrap gaps; Cox likelihood-ratio test of (a, b) = (0, 1); Claim 1 verdict. |
| Attribution | `attribute_shift` | Prior, covariate and residual-nonlinearity components, each flagged at alpha; an ICI "waterfall" in one unit; the target's calibration curve. |
| Net benefit | `net_benefit`, `decision_curve`, `benefit_forgone` | Vickers-Elkin net benefit, treat-all and treat-none references, and the benefit forgone at the source threshold. |
| Label noise (R2) | `estimate_label_noise`, `label_noise_attribution` | Gold mode (simulates from observed gold values; exact) and model-latent mode (no gold; approximate). |
| Confounding (R3) | `confounding_check` | Instrument availability and type against each stratum variable: chi-square (with a permutation p-value when sparse) and Cramer's V, or Kruskal-Wallis and epsilon-squared; cells below 10 suppressed. |
| Tests and power | `cox_recalibration_test`, `paired_calibration_difference_test`, `power_slope_departure`, `power_block_difference`, `minimum_n` | |

Everything calls the Phase 4 measurement layer. No calibration metric, recalibrator or bootstrap was re-implemented.
Whole-stratum procedures raise `Suppressed` for a stratum with n < 10. The harness turns that into NaN rows carrying
the reason in every regime.

**The intercept used for attribution.** The joint intercept a in logit P = a + b·logit(p) depends on where the slope
pivots. `attribute_shift` therefore measures the intercept AT the source mean logit c_s:
logit P = logit(p) + A + (b − 1)(logit(p) − c_s), so A = a′ − c_s, where a′ is the Phase 4 joint intercept fitted on
logits centred at c_s. Pure prior shift then gives A = delta exactly with b = 1, and a slope change pivoting about the
source centre leaves A = 0. This is what keeps component 1 clean when a slope change is also present.

## Validation against known truth (all in `tests/test_shift.py`; tables `phase5_attribution.csv` and `phase5_transfer_conditions.csv`)

Scenario design: two undistorted source strata of 2,000 rows each at prevalence 0.3, and one target stratum of 4,000
rows (25% used to fit target-side calibrators and models, 75% = 3,000 rows to evaluate). The fragile-block model is used
throughout. Expected intercept shift for prevalence 0.3 → 0.1: logit(0.1) − logit(0.3) = −1.350. Expected slope for
fragile features scaled by 1.6: about 1/1.6 = 0.625.

| Injected | Prior: predicted / observed shift [95% CI] | Remainder | Slope [95% CI] | Residual ICI / null floor | Flags raised |
|---|---|---|---|---|---|
| none | 0.000 / 0.022 [−0.118, 0.161] | 0.022 | 1.065 [0.980, 1.150] | 0.008 / 0.014 | none |
| prior (0.3 → 0.1) | −1.350 / −1.304 [−1.490, −1.118] | 0.046 | 0.982 [0.871, 1.092] | 0.009 / 0.010 | prior only |
| covariate (scale 1.6) | 0.000 / 0.012 [−0.128, 0.152] | 0.012 | 0.666 [0.613, 0.719] | 0.008 / 0.014 | covariate only |
| prior + covariate | −1.350 / −1.313 [−1.500, −1.127] | 0.037 | 0.614 [0.545, 0.683] | 0.009 / 0.010 | prior + covariate |
| non-linear (curvature 1.2, scale 0.4) | 0.000 / 0.114 [−0.019, 0.247] | 0.114 | 1.045 [0.946, 1.144] | **0.027 / 0.012** | residual only |

- **Every scenario raised exactly the injected flags, and no others.**
- The observed intercept CI contains −1.350 in both prior scenarios.
- The slope CI contains 0.625 in both covariate scenarios.
- The non-linear distortion went to component 3, not the slope. The slope CI contains 1, the residual ICI is 2.2 times
  its null floor, and 71% of the deployed ICI survives the best linear recalibration.
- ICI waterfall (`phase5_attribution` figure):
  - prior: 93% of the deployed ICI of 0.137 is removed by the prevalence correction alone;
  - covariate: 87% of 0.059 is removed by linear recalibration;
  - prior + covariate: of 0.165, 0.114 is the prior part and 0.042 the linear part.
- **A finding about the brief's design.** The first non-linear distortion tried, x + w·sin(2x), was invisible: feature
  noise averages a high-frequency distortion away (its amplitude falls by a factor of exp(−2σ²) ≈ 0.28). So the wiggle
  parameter was removed, and strong curvature is the concept-shift stand-in. The practical consequence for real data is
  that only non-linearity that is smooth on the scale of the feature noise is detectable.

**Claim 1 in its testable form** (`calibration_transfer`):
- **Prior, covariate and prior + covariate scenarios: supported.** The AUROC change from target-trained to deployed
  has a CI containing 0 (+0.001 [−0.001, 0.003] in the covariate case). The Cox test rejects (a, b) = (0, 1)
  (p = 9e−35 for covariate alone). The calibration transfer gap, ICI(A) − ICI(B), is 0.048 [0.027, 0.059].
- **Null scenario: correctly not supported.** Cox p = 0.15, and the ICI gap is 0.004 [−0.007, 0.010].
- **Non-linear scenario: not supported, and that is correct.** The target-trained model gains a small but real AUROC
  (+0.003 [0.0004, 0.005]) because a non-linear distortion is not perfectly order-preserving at the level of the
  combined score.

## The Claim 3 dry run (`phase5_regimes` figure; `phase5_transfer_loss.csv`)

Demo cohort: 5 unbalanced strata (2,000 / 1,600 / 1,200 / 800 / 400 rows, prevalence 0.3). Each stratum distorts the
fragile block differently; stratum A is undistorted.

| Held-out stratum | Fragile: ICI excess, LOSO − within | Robust: ICI excess | Fragile LOSO slope | Robust LOSO slope | Fragile AUROC loss, within − LOSO |
|---|---|---|---|---|---|
| A (2000) | 0.070 | 0.003 | 1.97 | 0.96 | 0.001 |
| B (1600) | 0.195 | 0.000 | 0.98 (intercept −1.35) | 0.99 | −0.003 |
| C (1200) | 0.192 | 0.003 | 2.79 | 1.09 | −0.002 |
| D (800) | 0.056 | 0.005 | 1.49 | 1.10 | 0.002 |
| E (400) | 0.041 | 0.007 | 1.19 | 0.80 | −0.007 |

- **The fragile block loses calibration in every held-out stratum.** The mean |b − 1| + |a| under LOSO is 2.31
  against 0.15 for the robust block.
- **Its AUROC does not move.** The loss is at most 0.007 in absolute value. This is Claim 1 and Claim 3 together: the
  fragile block's AUROC would pass any published robustness check.
- **The robust block's LOSO results equal its within-stratum ceiling** to within sampling noise.
- **The pooled split hides the calibration failure in the way it is reported.** On all rows, the pooled fragile model
  has slope 0.996 and intercept −0.002, which is perfect calibration, because pooling averages opposite per-stratum
  errors. The same pooled predictions, broken down by stratum, are as miscalibrated as LOSO (slopes 1.19 to 3.22).
  So the hiding comes from AGGREGATION, not from the split as such.
- **What the pooled split did NOT hide here is AUROC.** Mixing differently distorted strata lowers the fragile block's
  pooled all-rows AUROC (0.782, against 0.835 within-stratum and 0.818 for the robust block). In this design the
  fragile block is the MORE informative one inside each stratum (within-stratum 0.835 against 0.817), and pooling
  turns that advantage into a deficit. In real data, a colour model that looks only slightly worse when pooled may
  therefore be a better within-site model with a site-dependent calibration.

## Pooled-split optimism, quantified (`test_pooled_split_overstates_performance`)

Fragile block, demo cohort, all 6,000 rows, paired over identical rows:

| Measure | Pooled split | LOSO |
|---|---|---|
| AUROC | 0.782 | 0.749 (gap 0.033, paired-bootstrap CI excludes 0) |
| Calibration slope | 0.996 | 0.693 |
| Joint intercept | −0.002 | −0.282 |
| ICI | 0.025 | 0.052 (paired CI of the difference excludes 0) |

On the robust block the two regimes agree (all-rows AUROC 0.818 in both; slope 0.997 and 0.996).

## Net benefit: the common currency (`phase5_decision_curves` figure; `phase5_net_benefit.csv`)

The source threshold is applied to the target exactly as deployed (condition A), and compared with the same model
after target recalibration (condition B). Since A and B have identical ranking, the difference is pure calibration.

| Transfer | AUROC change, A vs C [95% CI] | Benefit forgone per 1000 screened at pt = 0.1 / 0.2 / 0.3 |
|---|---|---|
| prior (0.3 → 0.1) | +0.001 [−0.004, 0.007] | 18.1 / 29.6 / 38.2 |
| covariate (slope 0.67) | +0.001 [−0.001, 0.003] | −2.6 / 2.4 / −0.5 (rising to about 15 at pt ≥ 0.5) |
| prior + covariate | +0.001 [−0.004, 0.007] | 10.7 / 27.3 / 48.6 |

**Headline:**
- With AUROC unchanged (+0.001, CI containing 0), deploying the source calibration into a target with lower prevalence
  loses 27 to 30 net true positives per 1000 screened at a 20% referral threshold.
- At pt = 0.2 the deployed model's net benefit is −0.001 (prior) and +0.001 (prior + covariate), i.e. no better than
  treating no one, while the recalibrated model achieves 0.029.

**Finding that refines Claim 1.** A pure slope error costs almost no net benefit at thresholds near the source mean
risk, because the distortion pivots there and decisions near the pivot do not change. Its cost appears only at
thresholds far from the pivot. A prevalence (intercept) error costs net benefit at every threshold. So for a screening
programme, the intercept component, which is driven by the label definition and the local prevalence, is likely to
matter more than the slope component. This should be stated alongside Claim 1.

## Label-noise attribution, risk R2 (`phase5_label_noise.csv`)

Target with capillary-like label error (bias +0.4, SD 0.8 on the latent scale). The noise was estimated back from the
paired measurements as bias 0.378 and SD 0.797.

| Case | Mode | Noise effect, observed / simulated [95% interval] | Verdict |
|---|---|---|---|
| Noise only | gold | AUROC −0.026 / −0.020 [−0.029, −0.011]; intercept +0.27 / +0.30 [0.23, 0.37]; slope −0.125 / −0.098 [−0.142, −0.047] | consistent with label noise alone; no covariate shift (Cox vs gold labels p = 0.15) |
| Noise only | model-latent | all three metrics inside the label-noise-only null | consistent with label noise alone |
| Noise + covariate (scale 1.6) | gold | noise effect still matches its simulation (all three consistent) | EXCEEDS label noise: slope against gold labels 0.67, Cox p = 9e−35 |
| Noise + covariate | model-latent | slope 0.587 vs null [0.833, 0.981]; intercept and AUROC also outside | EXCEEDS label noise |

- Label noise alone, with the model unchanged, cost 0.026 AUROC, moved the intercept by +0.27 and the slope by −0.13.
  That is the size of a moderate covariate shift, and confirms R2.
- Gold mode separates the two components exactly: the noise part matches its simulation, and the remainder is measured
  against gold labels.
- Model-latent mode separated the cases here, but it rests on an assumption: that the latent residual given the score
  is standard logistic. The real Hb scale need not satisfy that, so **gold mode is the method of record** wherever lab
  Hb exists, which in SEWA is nearly every row.

## Confounding detection, risk R3 (`test_confounding_*`; the strength 0.3 row is from an exploratory run, seed 3)

`make_confounded_cohort` sets the capillary share per stratum to 0.05, 0.35, 0.65 and 0.95 at strength 1, and to 0.5
everywhere at strength 0.

| Cohort | Result |
|---|---|
| Strength 1 (known positive) | chi-square = 1772, Cramer's V = 0.67: CONFOUNDED |
| Strength 0.3 | V = 0.18: CONFOUNDED |
| Strength 0 (known negative) | p = 0.18, V = 0.035: not confounded |
| Independent continuous variable (quartile-banded) | never flagged |
| Capillary error values compared across strata (Kruskal-Wallis) | correctly not flagged: the instrument's error is the same everywhere, only its use differs |

Missing instrument values are their own level, so availability and type are tested together. Crosstab cells below 10
are suppressed in the returned tables.

## Power analysis (`phase5_power` figure; `phase5_power.csv`, `phase5_power_min_n.csv`)

Setup: 200 replicates per point, alpha 0.05. A replicate is counted only if the stratum has **at least 10 cases and
10 non-cases**: hard constraint 5 applied to events. Below that the Wald tests were unreliable (a sandwich test
"detected" a difference 50% of the time with 1 case in 25 rows). The type-I error (the effect = 1.0 rows) is
0.00–0.075 everywhere.

Minimum per-stratum n for 80% power, (a) to detect a calibration slope departure from 1 (AUROC 0.8):

| Prevalence | slope 0.6 | slope 0.7 | slope 0.8 | slope 0.9 |
|---|---|---|---|---|
| 0.50 | 131 (66 cases) | 261 (130) | 663 (331) | > 800 |
| 0.30 | 155 (46) | 302 (91) | 768 (230) | > 800 |
| 0.10 | 251 (25) | 566 (57) | > 800 | > 800 |
| 0.05 | 415 (21) | > 800 | > 800 | > 800 |

(b) To detect a fragile-versus-robust calibration difference (fragile features scaled by 1/effect), the minimum n is
91–232 for effect 0.6–0.7 at prevalence ≥ 0.1. At prevalence 0.05 it is 200, which is the floor set by the 10-case
rule. Effect 0.9 needs 640 or more at every prevalence.

Caveats on (b):
- The effect label is nominal. The same feature scaling induces different calibration changes at different
  prevalences.
- The models were trained on a 40,000-row source on purpose. **With a 4,000-row source, the paired test's size
  at a target n of 800 is about 0.07-0.10** (roughly double the nominal 0.05; **corrected in Phase 5b**, see
  `phase5b_test_correction.md`: this report originally said 0.19, which was the rate for ONE source draw, seed 42 at
  prevalence 0.5; averaged over source draws it is 0.092 at prevalence 0.3 and 0.074 at 0.5), because the two fitted models differ slightly in calibration by estimation error
  alone, and a large target detects it. Power on real data, with source uncertainty propagated, will be lower than (b).

**Implications for SEWA (about 5,782 people):**
1. **One shift axis at a time.**
   - The three devices (about 1,900 each), the indoor/outdoor and collection-place contrasts, sex, and pregnancy
     (1,681) support slope-departure tests down to about 0.7 if the anaemia prevalence in the stratum is 0.1 or more.
   - The field-representative group (429 people) supports only large departures (slope 0.6 at prevalence 0.3 or more).
2. **Crossed cells are not analysable.** Device × lighting band × skin-tone band × age × sex yields cells of tens to
   low hundreds; those must be pooled, or reported as underpowered and excluded from the confirmatory analysis.
3. **Low prevalence costs effective sample size.**
   - For slope 0.7 the minimum n roughly doubles from prevalence 0.5 (261) to 0.1 (566), and is beyond 800 at 0.05.
   - Severe anaemia (711 of about 5,869 rows, about 12%) can be a stratifying OUTCOME only with the full cohort or
     single-axis splits. Per device it gives about 230 cases, which is adequate for slope departures of about 0.7 or
     more.
4. **Small slope departures (0.9) are unmeasurable** at any realistic SEWA stratum size. A null result for a 10% slope
   change is uninformative and must be reported as such.

## Required analysis ORDER on real data

1. **Day one: the confounding check (R3).** Cross-tabulate Hb instrument availability and type against every
   candidate stratum (see CLAUDE.md, risk R3). If an instrument is confounded with a stratum, that stratum's shift
   cannot be attributed until step 2 is done.
2. **Bound the label-noise component (R2)** with `label_noise_attribution` in gold mode (lab Hb as gold; capillary
   and venous HemoCue as the noisy instruments, with noise estimated from the paired measurements). Evaluate all
   model metrics against the lab label.
3. **Only then attribute model degradation** with `attribute_shift`, separating the prior component (local
   prevalence, label definition) from the covariate component (slope) and the residual non-linearity. Show the
   per-stratum calibration curves.
4. **Claim 3 comparison** (fragile/chromatic vs robust/structural) per axis, with source-model uncertainty propagated
   (refit both blocks on bootstrap resamples of the source, or compare against the within-stratum reference). Never
   rely on the fixed-model paired test alone.
5. **Report net benefit (benefit forgone) alongside AUROC** for every transfer, and restrict confirmatory claims to
   strata that the power table marks as adequate.

## Deviations from the Phase 5 brief

- **Pooled regime is K-fold random cross-validation, not a single random split.** Every row then receives one pooled
  out-of-fold prediction, so pooled, LOSO and within-stratum results sit on IDENTICAL rows, and every regime comparison
  (including the optimism gap) is paired. A single split would have made the comparisons unpaired and noisier.
- **Secondary metrics** (ICI, E50, E90, equal-mass ECE) are computed for every cell and marked `role = secondary`.
  They are comparable across regimes within a stratum (same rows, hence the same n and prevalence by construction),
  never across strata.
- **The wiggle distortion was removed.** It was invisible after feature noise, as described above; curvature is the
  non-linear stand-in.
- **The attribution intercept is centred at the source mean logit** (A = a′ − c_s, defined above) rather than being
  the raw joint intercept. Without centring, a slope change leaks into the intercept by an amount that depends on
  where the model's logit pivots.
- **10-events rule in the power analysis**, and a floor on the interpolated minimum n so that it never falls below
  ⌈10 / prevalence⌉.
- **Block-difference power uses a 40,000-row source** to isolate the target-n question (see the caveat above).
- **Additions not in the brief:**
  - `eval_index` on `TransferResult`, to look up gold Hb for exactly the evaluation rows;
  - `cox_recalibration_test`, the joint 2-df test that the (a, b) pair excludes (0, 1);
  - `paired_calibration_difference_test`;
  - `estimate_label_noise`;
  - the ICI waterfall, which puts all three components in one unit for the stacked figure.
- **The `make_shift_pair` refactor.** Its class-resampling step moved into a shared helper. A hash of its output is
  byte-identical before and after, so Phase 4 results are unchanged.
