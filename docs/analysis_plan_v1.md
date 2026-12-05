# PallorShift analysis plan, version 1 (pre-registration)

**Date:** drafted 2026-12-05, completed and committed 2026-12-06. **Status:** written and committed BEFORE any SEWA
data has been seen. The SEWA access request is pending, and no SEWA file exists on any project machine.
**Author:** Demian Sharwin Xaxa.
**Basis:** the measurement and shift frameworks were validated on synthetic data with known ground truth in
Phases 4, 5 and 5b (`docs/phase_reports/phase4_calibration_framework.md`, `phase5_shift_framework.md`,
`phase5b_test_correction.md`). Every number in this plan that is not a SEWA design fact comes from those phases.

**Rules for changing this plan:**
- Before first data access, changes are versioned amendments (v1.1, ...) with a date and a reason.
- After first data access, every departure is recorded in the deviations log (section 10) with date, reason and
  expected effect. Departures are never silently absorbed.
- Analyses not specified here are labelled EXPLORATORY wherever they are reported.

---

## 1. Research question and claims

**Primary question.** Does non-invasive anaemia screening from smartphone images fail across populations, devices and
capture conditions mainly through CALIBRATION rather than discrimination? And is that failure carried by the
CHROMATIC channel rather than by structural/morphological features?

**Claim 1: calibration transfers worse than discrimination.** When a model is transferred to an unseen stratum of a
shift axis, the jointly fitted calibration (intercept a, slope b) departs from (0, 1), while the AUROC change is
statistically indistinguishable from zero or negligibly small. The intercept component (local prevalence, label
definition) is expected to dominate the clinical harm measured as net benefit forgone.

**Claim 2: the label instrument is part of the domain.** Measured shift decomposes into:
- covariate shift: device, lighting, skin tone, capture context;
- label shift: capillary HemoCue vs venous HemoCue vs lab analyser;
- concept/prior shift: prevalence, and whether a haemoglobin threshold means the same thing in this population.

Changing only the label instrument, with the same model on the same participants, changes the measured calibration.

**Claim 3: chromatic features carry the shift; structural features carry the physiology.** A model built on chromatic
features loses more calibration (primarily |b − 1|) under transfer than a matched model built on structural features.
Prior work argued this from principle (Hong et al.; see CLAUDE.md "Related work") and did not measure it.

## 2. Primary outcome measure

- **The jointly fitted logistic recalibration pair (intercept a, slope b) with 95% Wald CIs**, per held-out stratum,
  for the model as deployed (source model with its source calibration; "condition A").
  - The intercept is measured at the source mean logit (Phase 5 definition), so that a slope change pivoting at the
    source centre does not leak into it.
  - The joint test that the pair is (0, 1) is the Cox 2-df likelihood-ratio test (`shift.cox_recalibration_test`).
- **AUROC, reported alongside every calibration result,** explicitly as the measure that cannot detect monotone
  miscalibration.
- **Net benefit forgone** at referral thresholds 0.1, 0.2 and 0.3 (deployed vs target-recalibrated): the
  common-currency summary.
- **Unit of analysis: the participant.** One capture per participant: the base capture, whose ID has no `_INDOOR_n` or
  `_OUTDOOR_n` suffix. Repeat captures are used only in the secondary within-person analysis (section 5.3). All
  splits and resamples are made at participant level.
- **Model family, fixed in advance.** Standardised logistic regression (`shift.default_model`), with no
  hyperparameter tuning and no outcome-informed feature selection, for chromatic-only, structural-only and combined
  models. Feature DEFINITIONS are fixed label-blind (without reference to haemoglobin) in Phases 2 and 3, and frozen in
  amendment v1.1 before any outcome-linked model is fitted. Any outcome-informed selection or alternative model is
  exploratory.
- **Primary image modality: palpebral conjunctiva.** All participants have it, including the field repeats. The tongue
  and fingernail modalities are secondary. Nail images flagged by `survey_nail_polish_or_henna` are excluded from nail
  analyses.

## 3. Secondary measures and when they may be compared (Phase 4 metric-behaviour table)

| Measure | May be compared across strata? |
|---|---|
| ICI with E50/E90; equal-mass ECE (10 bins) | Only across REGIMES within one stratum (identical rows), or between strata at matched n, binning and prevalence against each stratum's own bootstrap null floor. Never raw across strata. |
| Signed calibration error, over/under decomposition; O/E | Within stratum. O/E and the slope-fixed intercept absorb slope error by a prevalence-dependent amount. |
| Brier, Brier skill score, AUPRC (unadjusted), sensitivity/specificity at a fixed threshold, equal-width ECE, MCE | **Never compared across strata** (prevalence- or binning-dependent). |
| ACE | Not reported (identical to equal-mass ECE for binary outcomes). |
| Per-stratum calibration curves (spline) | Always shown: the (a, b) summary is exact only for logit-linear miscalibration. |
| Attribution (`shift.attribute_shift`): prior / covariate (slope) / residual | Per stratum, after step 2 of section 4. |

## 4. Mandatory analysis ORDER

1. **Instrument-by-stratum confounding check (risk R3), on day one of data access, before any modelling.**
   - Call `shift.confounding_check`. Stratum variables:
     - device (`survey_device_modal`);
     - collection place, with missing values as the field group;
     - light-intensity and skin-tone (L*, b*) bands as defined in section 5;
     - sex, pregnancy, age band, and the repeat-capture flag.
   - Instrument variables:
     - availability of `survey_hemocue_capillary_blood`, `survey_hemocue_venus_blood` and `cbc_hgb_g_dl`;
     - the paired differences capillary − lab and venous − lab.
   - Only the aggregate summary is published, with cells under 10 suppressed.
2. **Label-noise bounding (risk R2), in GOLD mode against the lab analyser.**
   - Use `shift.estimate_label_noise` (capillary − lab and venous − lab), then `shift.label_noise_attribution` with
     `gold_continuous` = the lab Hb (`cbc_hgb_g_dl`).
   - All model metrics are evaluated against lab-analyser labels.
3. **Only then covariate-shift attribution and the Claim 1 and Claim 3 tests.** This order is mandatory and is
   confirmed unchanged by Phase 5b. No degradation may be attributed to
   covariate shift on an axis until (a) that axis has passed step 1, or its confounding has been bounded in step 2, and
   (b) the label-noise share for the instruments in use on that axis has been bounded.

## 5. Shift axes, one at a time; minimum stratum sizes; analysability

Axes are analysed **one at a time**, by leave-one-stratum-out (LOSO) within the axis. **Crossed cells (e.g. device ×
lighting × skin tone × age × sex) are NOT analysed; they are reported as underpowered.** Band cut-points for continuous
axes are tertiles computed on the full cohort's covariate values only, before any outcome is examined.

**Analysability rule (mechanical).** A held-out stratum enters a confirmatory test only if (Claim 3 has an additional
power rule, section 9):
- it has at least 10 cases and 10 non-cases (lab-Hb label), AND
- its size reaches the 80%-power minimum for detecting a calibration slope of 0.7 at its observed prevalence
  (Phase 5 `results/tables/phase5_power_min_n.csv`, interpolating between the tabulated prevalences, using the higher
  requirement):

  | Prevalence | 0.05 | 0.10 | 0.30 | 0.50 |
  |---|---|---|---|---|
  | Minimum n, slope 0.7 | > 800 | 566 | 302 | 261 |
  | Minimum n, slope 0.6 | 415 | 251 | 155 | 131 |

- A stratum that is too small for slope 0.7 but large enough for slope 0.6 is analysed and reported as "powered only
  for large effects".
- Smaller strata are reported descriptively as UNDERPOWERED, with no test.
- A slope departure of 0.9 is undetectable at any SEWA stratum size, so a null result is never read as evidence of
  calibration transfer for small departures.

**Claim 3 test power** (Phase 5b; `results/tables/phase5b_sewa_size_power.csv`,
`phase5b_statistic_comparison.csv`, `phase5b_minimum_detectable_effect.csv`). The test of record (section 6) was
simulated with 4,000 training rows, prevalence 0.3, B = 200 and 500 replicates per cell, with the chromatic block's
slope set to about 0.7 or 0.85 and the structural block unshifted:

| Held-out stratum size | SEWA stratum | Power, slope 0.7 (95% CI) | Power, slope 0.85 (95% CI) | Minimum detectable slope at 80% power | Size under Null B |
|---|---|---|---|---|---|
| 1,900 | one device model; one light or skin-tone tertile | 0.788 (0.750-0.822) | 0.228 (0.193-0.267) | 0.70 (0.696; slight extrapolation) | 0.058 |
| 1,681 | pregnant women | 0.746 (0.706-0.782) | 0.210 (0.177-0.248) | 0.68 (extrapolation) | 0.054 |
| 800 | (reference) | 0.506 (0.462-0.550) | 0.076 (0.056-0.103) | 0.61 (extrapolation) | 0.062 |
| 429 | field-representative group | 0.272 (0.235-0.313) | 0.026 (0.015-0.044) | 0.54 (extrapolation; the fitted model gives 0.41) | 0.038 |

The minimum detectable slope is obtained by probit-linear interpolation in the departure (1 − slope) through the two
simulated effects. Every 80% point lies beyond slope 0.7, so all are EXTRAPOLATIONS, small at 1,900 rows and large at
429.

**No SEWA stratum reaches 80% power for a chromatic slope of 0.85.** With about 4,000 training participants, no
held-out stratum of any size reaches it. The training data alone give the statistic a sampling SD of 0.029, and 80%
power at slope 0.85 needs 0.030. The study that would settle a 0.85 departure is a model-based extrapolation (fitted to
held-out sizes 429-1,900, largest power error 0.08): about **8,100 participants per held-out stratum, with twice that in
training**, i.e. about **24,000 participants for a three-level axis**, roughly four times the largest stratum simulated.

### 5.1 Axes and expected analysability (SEWA design facts; overall anaemia prevalence not yet known)

| Axis | Strata (held out in turn) | Expected size | Expected analysability |
|---|---|---|---|
| Device | Samsung A14, A05, S24 | about 1,900 each | Analysable at any prevalence ≥ 0.1 for slope 0.7. Training on the other two (about 3,800) matches the Phase 5b SEWA-sized configuration. |
| Pregnancy | pregnant / not pregnant | 1,681 / about 4,100 | Analysable (prevalence-dependent; pregnancy carries its own cutoff, see section 8). |
| Capture context | each collection place; the field-representative group | places: sizes unknown until access; field: 429 people | Places: by the mechanical rule. Field group: slope 0.7 needs ≥ 302 at prevalence 0.3, so analysable at prevalence ≥ about 0.3, and powered only for large effects at prevalence about 0.1 (≥ 251 for slope 0.6). |
| Lighting | tertiles of `survey_light_intensity` | about 1,930 each | Analysable. |
| Skin tone | tertiles of `survey_skin_tone_l` (primary); `survey_skin_tone_b` (secondary) | about 1,930 each | Analysable. |
| Sex | female / male | unknown split | By rule. |
| Age band | children (< 15) / adults (≥ 15), with WHO child sub-bands only if each passes the rule | unknown | By rule. Children's sub-bands are likely underpowered. |

The haemoglobin INSTRUMENT is not a covariate-shift axis. It is the label-shift analysis of Claim 2 (section 9).

### 5.2 Severe anaemia

Severe anaemia (711 of about 5,869 rows) is a secondary outcome. It is analysed on the full cohort and on the device
axis only (about 230 cases per device). No further splits.

### 5.3 Secondary: within-person feature stability (label-free)

**Design.** Participants with both indoor and outdoor captures (conjunctiva only) are about 87 extra captures in
total, too few for any calibration test. For each feature, compute the within-person change between conditions,
standardised by the between-person SD of that feature. Compare the mean |standardised change| of the chromatic and
structural feature sets with a paired Wilcoxon test across participants.

**Reporting.** Suppressed if fewer than 10 participants. This is a direct, outcome-free test of "chromatic features
carry the shift", but it is SECONDARY because of its size.

## 6. Methods of record

- **Claim 1:** `shift.calibration_transfer` (conditions A/B/C, paired bootstrap B = 2000) with the Cox test.
- **Claim 3, test of record:** the difference in |slope − 1| between the chromatic and the structural model,
  `d_slope_departure` = |b_chromatic − 1| − |b_structural − 1|, from `shift.block_robustness_test` with
  `resample_target=True`, `group_col` = participant ID and B = 1000.
  - **Bootstrap-refit procedure.** On each of the B resamples, whole participants are redrawn with replacement within
    each training stratum, BOTH feature blocks are refitted, and the held-out stratum's participants are redrawn too.
    The same resample is used for both blocks.
  - The training data exclude every participant with a capture in the held-out stratum.
  - Inference: percentile 95% CI, and the two-sided bootstrap p-value 2 · min(P*(d ≤ 0), P*(d ≥ 0)).
  - Validated on synthetic data in Phase 5b. Under Null B (both blocks equally miscalibrated), its size was 0.054-0.062
    at the SEWA sizes, nominal to within sampling error and possibly marginally liberal. Under Null A (neither block
    miscalibrated) it is very conservative (0 of 500), which is harmless because no claim can be made wrongly there.
- **Rejected as the test of record** (Phase 5b, `docs/phase_reports/phase5b_test_correction.md`):
  - the fixed-model `shift.paired_calibration_difference_test`: averaged over source draws, its false-positive rate
    is 0.074-0.092 at SEWA size, about double the nominal rate, and it depends on which source dataset was drawn
    (0.06-0.18);
  - the squared-departure difference, which gives p-values identical to the test of record;
  - the ICI difference: no power gain, and weaker in the mirrored and slope-0.85 cases;
  - the joint Wald-distance difference: it blames whichever block has a slope below 1.

## 7. Multiplicity

**Rule.** One test FAMILY = the held-out strata of ONE shift axis, for ONE claim's primary test.
- Benjamini-Hochberg FDR control at q = 0.05 within each family (`shift.fdr_bh`).
- Strata excluded by the analysability rule are not family members.
- No further correction across axes. Each axis is a separately pre-registered question and is reported separately, and
  the overall verdicts in section 9 are defined by counting axes, which is itself conservative.
- Claims 1 and 3 form separate families.
- Secondary and exploratory analyses are not multiplicity-controlled and are labelled as such.

## 8. Haemoglobin label definition

- **Reference value:** the lab analyser haemoglobin `cbc_hgb_g_dl` (Sysmex XN-550, venous). Rows lacking it are
  excluded from every label-dependent analysis (4 known).
- **The distributed `hemoglobin_category` is NOT used.** It applies adult cutoffs to everyone and relabels 1,834 rows
  (1,681 of them pregnant women) relative to correct cutoffs.
- **Anaemia is recomputed from `cbc_hgb_g_dl` with WHO age-, sex- and pregnancy-specific cutoffs** (g/dL):

  | Group | Anaemic if Hb below |
  |---|---|
  | Children 5-11 years | 11.5 |
  | Children 12-14 years | 12.0 |
  | Non-pregnant women ≥ 15 | 12.0 |
  | Men ≥ 15 | 13.0 |
  | Pregnant women | 11.0 |
  | Children under 5 (if present) | WHO 2024 values for 6-23 months (10.5) and 24-59 months (11.0) |

  These values are to be verified against the WHO 2024 guideline text before first data access; a correction made
  then is amendment v1.1, not a deviation.
- **Trimester is not recorded, so trimester-specific cutoffs cannot be applied.** The primary analysis uses 11.0 for
  all pregnant women. A sensitivity analysis uses the second-trimester value (10.5), and any result whose verdict
  changes between the two is reported as cutoff-dependent.
- No altitude adjustment (Bharuch district is near sea level). No smoking adjustment (not recorded).
- Severe anaemia uses the WHO severe cutoffs for the same groups.
- **Claim 2 labels:** capillary HemoCue and venous HemoCue values, thresholded with the same cutoffs.

## 9. Pre-declared decision rules (what supports, what refutes)

General: "significant" means BH-adjusted p < 0.05 within the axis family. Verdicts are per axis, then overall.
INCONCLUSIVE is a reportable outcome and is never reported as support.

### Claim 1
- **Supported on an axis** if at least one analysable held-out stratum shows a significant calibration failure of the
  deployed model (Cox test), AND in the majority of such strata the AUROC change (deployed vs target-trained, paired
  bootstrap 95% CI) either contains 0 or has |change| < 0.02.
- **Refuted on an axis** if either of the following holds:
  - (i) among analysable strata powered for slope 0.7, none shows a significant calibration failure; or
  - (ii) in the majority of strata that do show one, AUROC also falls by ≥ 0.02 with a CI excluding 0 (discrimination
    degrades as much as calibration).
- **Overall:** supported if supported on at least 2 axes and refuted on none; refuted if refuted on the majority of
  analysable axes; otherwise inconclusive.
- Every verdict is reported both for the total miscalibration and after removing the predicted prior component
  (logit(prev_target) − logit(prev_source)). A Claim 1 verdict that rests entirely on the prior component is reported
  as "calibration failure driven by prevalence/label definition".

### Claim 2
- **Supported** if switching the evaluation label from the lab analyser to capillary or venous HemoCue, with the same
  model and the same participants, changes the calibration intercept by ≥ 0.2 (logit) or the slope by ≥ 0.1, with the
  observed effect's 95% simulation interval (gold mode) excluding 0, for at least one HemoCue instrument.
- **Refuted** if for BOTH HemoCue instruments the intercept change lies within ±0.1 and the slope change within ±0.05
  (95% intervals inside these equivalence margins).
- **Otherwise inconclusive.**
- Reported alongside: the prevalence change, and the predicted intercept shift, caused by applying correct WHO cutoffs
  instead of the distributed adult-cutoff category.

### Claim 3
**Test of record:** `d_slope_departure` from the bootstrap-refit block test (section 6; B = 1000, participant-level
resampling of the training and held-out strata, both blocks refitted on each resample).

**Multiplicity family:** the held-out strata of ONE shift axis. Benjamini-Hochberg at q = 0.05 is applied across the
TESTED strata of that axis (`shift.fdr_bh`). Strata that are not tested are not family members.

**Per-stratum preconditions, checked in this order:**
1. The section 5 analysability rule (at least 10 cases and 10 non-cases).
2. **Power rule.** Before any Claim 3 test is run, re-simulate the test's power at slope 0.7 with that stratum's
   observed size, training size and anaemia prevalence. Use `scripts/phase5b_sewa_size_power.py` with those
   parameters and 500 replicates. This uses no model output.
   - Power below **0.70**: the stratum is declared UNDERPOWERED and is **not tested at all**. Its point estimate is
     reported descriptively.
   - Power 0.70 to 0.80: tested, and labelled "near-adequately powered".
   - Power ≥ 0.80: tested, and labelled "adequately powered".
   - Why 0.70 and not 0.80: at the planning prevalence no SEWA stratum reaches 0.80 at slope 0.7. The largest
     (about 1,900) reach 0.788, with a CI that includes 0.80. A 0.80 threshold would make Claim 3 untestable by
     construction; below 0.70 a non-significant result carries almost no information.
3. **Signal precondition.** Both the chromatic and the structural model reach within-stratum (ceiling) AUROC ≥ 0.60.
   Otherwise the comparison is UNTESTABLE in that stratum: a block with no signal is trivially "robust".

**Expected strata, at the planning prevalence of 0.3 with about 4,000 training rows** (to be confirmed by rule 2 at
the observed values):

| Stratum | Size | Power, slope 0.7 | Status |
|---|---|---|---|
| Each device model (A14, A05, S24) | about 1,900 | 0.79 | tested (near-adequate) |
| Each light-intensity tertile | about 1,930 | about 0.79 | tested (near-adequate) |
| Each skin-tone (L*) tertile | about 1,930 | about 0.79 | tested (near-adequate) |
| Pregnant women | 1,681 | 0.75 | tested (near-adequate) |
| Field-representative group | 429 | 0.27 | NOT tested (underpowered) |
| Non-pregnant women, each sex, each age band, each collection place | unknown, or a different training size | not simulated | decided by rule 2 at the observed values |

No SEWA stratum is adequately powered for slope 0.85 (power 0.21-0.23 at about 1,700-1,900).

**Verdicts.**
- **Supported on an axis** if at least one tested stratum has a BH-significant `d_slope_departure` > 0 (chromatic
  departs more from slope 1), AND no stratum on that axis has a BH-significant `d_slope_departure` < 0.
- **Refuted on an axis** if either of the following holds:
  - (i) any tested stratum has a BH-significant `d_slope_departure` < 0 (structural degrades more); or
  - (ii) in every tested stratum the 95% CI of `d_slope_departure` lies inside the equivalence margin
    (−0.10, +0.10).
  - Route (ii) is NOT expected to be reachable in SEWA. The statistic's sampling SD is about 0.06 at 1,900 rows,
    so a 95% CI is about ±0.12 wide.
- **INCONCLUSIVE** otherwise. **A non-significant Claim 3 result is reported as INCONCLUSIVE**, with the stratum's
  achieved power at slopes 0.7 and 0.85 and its minimum detectable slope at 80% power. **It is NOT reported as
  evidence that the two feature blocks are equally robust.**
- **Overall:** supported if supported on at least 2 of the 4 covariate axes (device, lighting, skin tone, capture
  context) and refuted on none of them; refuted if refuted on at least 2 of them; otherwise inconclusive.

**Pre-declared contingency if Claim 3 is inconclusive.** The reported contribution becomes the measurement itself:
- the minimum detectable chromatic-versus-structural calibration difference at each SEWA stratum size;
- the sample size needed to settle the question: about 8,100 per held-out stratum, with twice that in training, to
  detect a chromatic slope of 0.85 against a well-calibrated structural block (Phase 5b extrapolation; re-estimated at
  SEWA's observed prevalence).

This is framed against Hong et al., who argued from principle that structural (radiomic) features are more robust to
device and lighting than colour, but did not measure it. The contingency states what study WOULD measure it.

**Reported DESCRIPTIVE quantities (NOT hypothesis tests).** None of these enters the verdict or the BH family. They
are reported for the attribution decomposition:
- `d_slope` = b_chromatic − b_structural, the plain (signed) slope difference, with its CI. It carries the DIRECTION
  of each block's departure, which magnitude-based statistics discard. It is not a test of Claim 3: it is significant
  when the blocks are equally miscalibrated in opposite directions (demo stratum E: p = 0.002 against p = 0.969 for the
  test of record).
- `d_ici` = ICI_chromatic − ICI_structural, on the SAME held-out rows. This does not breach the Phase 4 rule against
  comparing ICI across strata, because both blocks share the rows and the prevalence.
- `d_intercept_departure` and `d_intercept`, with CIs. A prior shift affects both blocks alike, so a block difference
  in the intercept is informative about differential fragility, but it is secondary.

## 10. Deviations log

| Date | Section | Deviation | Reason | Expected effect on conclusions |
|---|---|---|---|---|
| (none) | | | | |
