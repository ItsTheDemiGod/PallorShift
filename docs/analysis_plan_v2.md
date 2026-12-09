# PallorShift analysis plan, version 2

**Date:** 2026-12-08. **Author:** Demian Sharwin Xaxa. **Supersedes:** `docs/analysis_plan_v1.md` (committed 2026-12-06;
kept unchanged as the record of the SEWA-only design).
**Status:** written after the Phase 2 integrity audit of the two IEEE DataPort datasets, and BEFORE any feature
extraction, model fit or outcome-linked analysis on any real data. The audit touched labels only for descriptive label
auditing (distribution, prevalence, cutoff proximity); no feature-label association has been computed.
**Basis:** the Phase 4, 5 and 5b frameworks (synthetic validation), the dataset inclusion protocol
(`docs/dataset_inclusion_protocol_v1.md`) and the Phase 2 audit (`docs/phase_reports/phase2_dual_dataset_audit.md`).

**Rules for changing this plan** (unchanged from v1): before outcome-linked analysis, changes are versioned amendments
(v2.1, ...) with date and reason; after it, every departure goes in the deviations log (section 11). Analyses not
specified here are EXPLORATORY wherever reported.

---

## 1. Design

**PallorShift is a multi-dataset transportability benchmark for image-based anaemia screening, with calibration as the
primary endpoint.** Train on one dataset (or site), test on another, across every dataset that meets the inclusion
protocol. Measure whether discrimination survives, whether calibration survives, and decompose where the failure
originates.

**Primary design: leave-one-DATASET-out (LODO).** LODO is the Phase 5 leave-one-stratum-out harness
(`shift.evaluate_regimes`, `shift.calibration_transfer`, `shift.attribute_shift`, `shift.block_robustness_test`) with
the dataset identifier as `stratum_col`. The pooled and within-stratum regimes run on the same rows (paired), exactly as
in Phase 5. Input shape: `data/processed/combined_participants.csv` (`stratum`, `y_gold`, `participant_id` and
features).

**Included datasets (2026-12-08):**

| Dataset | Status | Participants usable | Body sites | Within-dataset axes |
|---|---|---|---|---|
| Eyes-Defy-Anemia (IEEE DataPort, doi:10.21227/t5s2-4j73) | INCLUDED WITH RESTRICTIONS R-ED1-R-ED5 | 217 (Hb present) | conjunctiva (whole-eye photo + masks) | cohort (India 95 / Italy 122), sex, age |
| Girija et al. (doi:10.21227/n7km-nr64) | EXCLUDED (criteria 1, 3; 4 unverified) | none | n/a | none recorded |
| SEWA Rural | PENDING (access requested 2026-12-05) | (about 5,782) | conjunctiva, tongue, nails | six axes (v1 section 5) |
| NiADA (NRS Medical College) | PENDING (release not established) | (2,476 reported) | to be screened | to be screened |

**Activation rule.** LODO needs at least two included datasets that share a body site. **Until then the primary
transfer experiment is leave-one-COHORT-out inside Eyes-Defy** (India ↔ Italy), reported as a site-transfer pilot,
with the power limits in section 5 stated beside every result. When a second dataset is included (by the same
protocol and audit), LODO becomes primary without further amendment, and each included dataset's internal axes run as
in v1 section 5.

**Common body site:** palpebral conjunctiva, one image per participant (left eye where a choice exists).

## 2. Claims (revised forms)

**Claim 1: calibration transfers worse than discrimination (the paper's spine).** Under cross-dataset (or cross-site)
transfer, the deployed model's joint calibration (intercept a, slope b) departs from (0, 1) while the AUROC change is
indistinguishable from zero or small. This moves from synthetic demonstration (Phase 4: AUROC is invariant to monotone
distortion, calibration is not; Phase 5: pooled evaluation hides per-stratum calibration failure; prior shift moves
the intercept with AUROC unchanged) to real transfer evidence. Decision rules: v1 section 9 Claim 1, with "axis" read as
"transfer direction".

**Claim 2: the label instrument is part of the domain, in its available form.** Different datasets measured Hb with
different instruments, on different populations, against different thresholds. Between-dataset label shift is
estimated by the intercept (prior) component of `shift.attribute_shift`, i.e. the observed intercept shift at the source
mean logit against the predicted logit(prev_t) − logit(prev_s). This is weaker than v1's paired-instrument test and is
reported as such. **Upgradeable:** the sharp version (v1 section 9 Claim 2: same participants, three instruments) is
run if SEWA arrives. Already documented, descriptively: Girija's distributed class is a 12.5 g/dL donor-eligibility cut,
and its Hb values are heaped on whole numbers (71% exactly 13.0). "Anaemia" labels in public datasets are not one
construct.

**Claim 3: chromatic vs structural, HARDER TO INTERPRET cross-dataset, and stated so everywhere it is reported.**
Cross-dataset shift is large and confounded: population type, device, lighting, operator, body-site framing, crop
rule, magnification, age range, prevalence and label definition change together. A chromatic-versus-structural
difference in calibration transfer CAN be measured (same test of record). **Its MECHANISM cannot be isolated
cross-dataset.** A finding that the chromatic block degrades more under LODO does not show that melanin, lighting or
white balance is the cause. Mechanism needs within-dataset shift axes (SEWA's device, lighting and skin-tone axes;
within-person repeats). Additional limitation for Eyes-Defy: its capture hardware fixes lighting and distance, so
within it the lighting mechanism is engineered out.

## 3. Primary outcome, label and unit (carried from v1 section 2, with changes)

- Primary outcome: the jointly fitted recalibration pair (a, b) with Wald CIs and the Cox 2-df test, for the model as
  deployed; AUROC alongside, as the measure blind to monotone miscalibration; net benefit forgone at 0.1/0.2/0.3.
  **Unchanged.**
- Unit: the participant; one conjunctiva image per participant; every split and resample at participant level.
  **Unchanged.**
- **Label (changed):**
  - within a dataset that records sex and age: WHO non-pregnant adult cutoffs, women < 12.0, men < 13.0 (and the v1
    section 8 child and pregnancy cutoffs where those groups exist; none in Eyes-Defy);
  - for cross-dataset LODO, the label must be defined identically on both sides. If every included dataset records
    sex, the WHO sex-specific label is primary. **If any lacks sex, the harmonised primary label is Hb < 12.0 g/dL for
    all participants**, with Hb < 13.0 as a sensitivity analysis and every verdict reported under both;
  - distributed class labels are never used as outcomes (Girija's, and any operational screening label);
  - reference Hb is the depositors' laboratory value; datasets with an unnamed analyser are flagged (Eyes-Defy).
- Model family (unchanged from v1): standardised logistic regression, no tuning, no outcome-informed selection; feature
  definitions fixed label-blind and frozen in amendment v2.1 before any outcome-linked fit.

## 4. Mandatory analysis order (adapted from v1 section 4)

1. **Integrity audit and inclusion** of every dataset before use (done for the two IEEE datasets; must be repeated for
   SEWA, NiADA and any re-screened dataset).
2. **Harmonisation, fixed before features:** the standardised preprocessing in section 6, identical for all datasets.
3. **Label-instrument and label-definition audit** per dataset (instrument, threshold, granularity, cutoff proximity).
   Where a dataset has paired instruments (SEWA), the R2 gold-mode bound runs here.
4. **Confounding check (R3) within each dataset that has strata and instrument variables.** For Eyes-Defy: cohort ×
   sex × age band against Hb availability; descriptive, cells < 10 suppressed.
5. Then transfer evaluation, attribution, Claim 1 and Claim 3 tests, net benefit.

## 5. Power at the real sizes (Phase 2 Task 5; `results/tables/phase2_power_*.csv`)

Synthetic cohorts at the REAL sizes and prevalences (`scripts/phase2_power_real_sizes.py`). Claim 3 uses the Phase 5b
test of record (`d_slope_departure`, both blocks refitted on bootstrap resamples, target resampled, B = 200, 500
replicates per cell, as in Phase 5b). The training stratum is the OTHER dataset (or cohort) at its own size and
prevalence. Label: Hb < 12 for dataset-level cells (the only label definable in both); WHO sex-specific for the
India/Italy cells. Tables: `results/tables/phase2_power_claim3*.csv`, `phase2_power_claim3_mde*.csv`,
`phase2_power_claim1*.csv` (suffix `_eyes_defy_cohorts` for the within-Eyes-Defy cells). Wilson 95% CIs.

**Claim 3 (two-model block comparison):**

| Held out (n, prevalence) | Trained on (n) | Null B false-positive rate | Power, chromatic slope 0.5 | Power, slope 0.7 | Power, slope 0.85 | Minimum detectable slope at 80% / at 70% power |
|---|---|---|---|---|---|---|
| Eyes-Defy (217, 0.350) | Girija (1,428) | 0.016 (0.008-0.031) | 0.422 | **0.080** (0.059-0.107) | 0.012 | 0.32 / 0.38 (both extrapolated) |
| Girija (1,428, 0.116) | Eyes-Defy (217) | 0.006 (0.002-0.017) | 0.684 | **0.268** (0.231-0.308) | 0.012 | 0.47 (extrapolated) / 0.51 (interpolated) |
| India (95, 0.716) | Italy (122) | 0.002 (0.000-0.011) | 0.110 | **0.014** | 0.000 | < 0.2 (extrapolation meaningless) |
| Italy (122, 0.189) | India (95) | 0.002 (0.000-0.011) | 0.118 | **0.006** | 0.002 | < 0.2 (extrapolation meaningless) |

- **Size under Null B is at or below nominal everywhere** (0.002-0.016). The test is conservative at these small
  training sizes, consistent with Phase 5b (0.018-0.020 at 1,000 training rows).
- **No held-out set is adequately powered for Claim 3.** The pre-registered rule (power ≥ 0.70 at slope 0.7) is missed
  by a wide margin in every configuration (best: 0.268). Slope 0.85 is undetectable (≤ 0.012).
- **The earlier 1,900-at-prevalence-0.3 figure does not transfer.** Girija held out (1,428 at 0.116) reaches only
  0.268 at slope 0.7, not about 0.75. That is partly the lower prevalence and mostly the TRAINING side: Phase 5b assumed
  4,000 training rows, and here the other dataset has 217. With Eyes-Defy held out, training is 1,428 but the target is
  only 217.
- **Verdict (binding for this plan): neither dataset, and neither Eyes-Defy cohort, can support Claim 3 as a held-out set.** Under the plan,
  Claim 3 is NOT TESTED in any current configuration; its point estimates would be descriptive only. The contingency
  contribution (minimum detectable effect, required size) applies.

**Claim 1 (single-model calibration slope departure; Wald CI of b excludes 1):**

| Held out (n, prevalence) | Slope 0.6 | 0.7 | 0.8 | 0.85 | 0.9 |
|---|---|---|---|---|---|
| Eyes-Defy (217, 0.350) | 0.944 | 0.732 | 0.384 | 0.220 | 0.106 |
| Girija (1,428, 0.116) | 1.000 | 0.988 | 0.814 | 0.528 | 0.244 |
| India (95, 0.716) | 0.686 | 0.378 | 0.152 | 0.106 | 0.038 |
| Italy (122, 0.189) | 0.676 | 0.384 | 0.218 | 0.138 | 0.078 |

Claim 1 is the cheap question, as expected. A 1,428-participant held-out set would detect slope 0.8 with 81% power.
Eyes-Defy as a held-out set is powered for slope 0.6 (0.94) and near-powered for 0.7 (0.73), i.e. "powered only for
large effects" under the v1 analysability rule. Its India and Italy cohorts are underpowered for any slope above 0.6.
The intercept (prior) component, which Phase 5 showed dominates screening harm, is far easier to detect than the slope;
the India ↔ Italy prevalence gap (72% vs 19%) alone predicts an intercept shift of about 2.4 logits.

**Rules carried from v1:**
- The analysability rule (≥ 10 cases and non-cases; size ≥ the slope-0.7 minimum at the observed prevalence).
- The Claim 3 power rule: below 0.70 power at slope 0.7, a held-out set is NOT tested, and its estimate is
  descriptive.
- A non-significant Claim 3 result is INCONCLUSIVE, never evidence of equal robustness.
- The contingency contribution (minimum detectable effect and required study size).

## 6. Harmonisation and preprocessing (fixed before feature extraction)

As proposed in the Phase 2 report, Task 3:
1. sRGB decode (no-ICC assumed sRGB, recorded);
2. EXIF orientation, then metadata stripped;
3. a tissue mask (the depositor mask where it aligns at r ≥ 0.9, else one common segmentation model applied to every
   dataset); black, white and clipped pixels excluded;
4. resampling to a common conjunctival pixel scale;
5. colour features in CIELAB (D65) from masked pixels only, plus illumination-invariant ratios;
6. one image per participant.

Pre-specified sensitivity analyses: (i) no rescaling; (ii) Gray-World and sclera white-patch colour constancy;
(iii) depositor vs common masks; (iv) other eye; (v) JPEG re-encoding of all images at q75 4:2:0; (vi) excluding
participants with misaligned masks. The Phase 2 measurement showed that JPEG re-encoding and resampling change
whole-image colour statistics by at most 0.04 between-image SD, so (v) is a check, not an expected driver.

**Named threat (risk R5): harmonisation artefacts masquerading as chromatic fragility.** Crop fill, crop rule, scale
and illumination hardware differ across datasets and are not biology. Any cross-dataset chromatic result is reported
with sensitivity analyses (i)-(vi).

## 7. Splits and leakage

- Splits are by PARTICIPANT, stratified on the primary label, seed 42: `data/processed/splits/<dataset>_folds.csv`
  (5 folds).
- **Augmentation is applied only within a training fold, after the split, never before.** (CP-AnemiC's authors
  augmented before splitting and leaked copies of children across the split.)
- Participants linked by a cross-participant duplicate image (exact or confirmed near-duplicate) are one split unit,
  or are excluded. Eyes-Defy has none.
- Distributed labels, folder names, filenames and file-level technical properties are never model inputs.

## 8. Multiplicity (v1 section 7, adapted)

One family = the held-out units of one transfer design for one claim's primary test (the datasets under LODO; the two
cohorts under the Eyes-Defy pilot). BH at q = 0.05 within the family; untested units are not members. Claims 1 and 3 are
separate families.

## 9. Decision rules

v1 section 9, with "axis" read as "transfer design" and the per-axis counting replaced by: **Claim 1 overall supported
if supported in the majority of tested held-out datasets and refuted in none.** Claim 3: as v1 (supported if at least
one tested held-out unit shows a BH-significant positive `d_slope_departure` and none a negative one). The verdict is
always accompanied by the section 2 statement that the mechanism is not isolable.

## 10. What is reported even if every test is underpowered

The descriptive (a, b), AUROC and calibration curves per held-out unit; the power and minimum detectable effects of
section 5; the integrity-audit findings (two of three public IEEE/Mendeley datasets audited so far failed integrity
on cross-participant duplication); and the label-definition audit.

## 11. Deviations log (changes from v1)

| Date | Section | Change from v1 | Reason | Expected effect on conclusions |
|---|---|---|---|---|
| 2026-12-08 | 1 | Primary design changed from SEWA within-dataset leave-one-stratum-out to leave-one-DATASET-out across included datasets; within-Eyes-Defy leave-one-cohort-out is the interim primary transfer experiment until a second dataset is included. | SEWA access did not arrive; IEEE DataPort access did. | External validity across datasets is gained; mechanism attribution is lost (Claim 3). |
| 2026-12-08 | 2 | Claim 2 restated as between-dataset label shift estimated by the attribution intercept; the paired-instrument test is deferred to SEWA. | No included dataset has paired Hb instruments. | Claim 2 is weaker (observational, confounded with population). |
| 2026-12-08 | 2 | Claim 3 explicitly restated as measurable but not mechanistically interpretable cross-dataset. | Cross-dataset shift confounds every nuisance at once. | A positive Claim 3 finding is descriptive of transfer, not causal. |
| 2026-12-08 | 3 | Harmonised label Hb < 12 for all when any dataset lacks sex; WHO sex-specific otherwise; distributed labels never used. | Girija lacks sex (now excluded); labels across datasets must be identical by construction. | Hb < 12 under-calls male anaemia; sensitivity at 13. |
| 2026-12-08 | 2, 3 | Primary image modality is the conjunctiva only; tongue and nails dropped from the primary analysis. | Only common site; Eyes-Defy has conjunctiva only. | Body-site generality not tested. |
| 2026-12-08 | 4, 6 | Integrity audit and fixed harmonisation added as mandatory steps before features. | Phase 2 found format and integrity differences that could pass for chromatic shift. | Guards Claim 3 against artefact. |
| 2026-12-08 | 5 | Power re-simulated at real sizes and prevalences; v1's SEWA-size table no longer applies. | New datasets. | See section 5. |
| 2026-12-08 | 1 | Girija et al. excluded; Eyes-Defy included with restrictions. | Pre-registered protocol applied to the audit (protocol Part B). | Only one dataset is included; LODO cannot yet run. |
| 2026-12-09 | 3, 6, 9 | **Amendment v2.1** (`docs/analysis_plan_v2.1_amendment.md`): chromatic feature definitions frozen at commit 3a8b87e; the Eyes-Defy Italian cohort is analysed pooled as distributed, with a sensitivity analysis stratified at the observed prevalence discontinuity (Italy 1-31 vs 32-123); the India -> Italy transfer is framed as a mechanism demonstration only; the perturbation experiment and transfer pilot are pre-specified. Committed before any model was fitted on Eyes-Defy. | Phase 3 found the discontinuity; the feature set must not drift toward a favourable result; the perturbation design gives Claim 1 a paired real-image test. | The Italy result is reported pooled and stratified; the sensitivity stratum Italy 32-123 is not computable (2 events). |
