# Analysis plan v2, amendment v2.1

**Date:** 2026-12-09. **Author:** Demian Sharwin Xaxa. **Amends:** `docs/analysis_plan_v2.md` (recorded in its
section 11 deviations log).
**Status:** written and committed BEFORE any model is fitted in the perturbation phase (CLAUDE.md changelog
"Phase 4 (perturbation)"), and before any model has ever been fitted on Eyes-Defy. Before this amendment, the only
real-data label contact on Eyes-Defy was descriptive: prevalence by cohort and by participant-number range (Phase 3).
The only models fitted on real data were the Phase 3 Girija diagnostics. The magnitude calibration in section 4.3 is
label-blind: it read image statistics only.

---

## Decision 1. The chromatic feature definitions are frozen

The chromatic block is `src/pallorshift/features/chromatic.py` exactly as committed in **`3a8b87e`** (Phase 3).
- git blob: `e3f14a0eccea768b9857ad953c33e3ad0ca3f912`
- file SHA-256: `30468bf3ed3b752b3b22289d734e519df8f35f8ac3fd0feda8ab938babfd2978`
- SHA-256 of the newline-joined model-input column list: `72f182717af16b82fd967051da4b266ff0e9e4ad8b276e4a04cf5256e266b830`

**No chromatic feature may be added, removed or redefined after this point without a further dated amendment.**
This guards against the feature set drifting toward whatever produces a nicer result.

**Call parameters (frozen):** `extract(rgb, mask, bins=16, red_threshold=20.0, exclude_extremes=True,
min_pixels=50)`. The model inputs are `chromatic_columns(columns)`; the pixel count `chr_n_pixels` is never an input.

**191 model features**, by family:

| Family | n | Columns |
|---|---|---|
| rgb_stats | 27 | `chr_rgb_{r,g,b}_{mean,sd,median,skew,kurt,p05,p25,p75,p95}` |
| hsv_stats | 27 | `chr_hsv_{hshift,s,v}_{...same 9 statistics}`. Hue is shifted by 0.5 mod 1. |
| lab_stats | 27 | `chr_lab_{L,a,b}_{...same 9 statistics}`. CIELAB D65, 2° observer, skimage. |
| index | 8 | `chr_idx_{r_chroma,g_chroma,b_chroma,erythema,a_over_L,chroma_ab,hue_ab,red_frac}` |
| histogram | 96 | `chr_hist_{r,g,b,L,a,bb}_b{00..15}of16`. Ranges: RGB 0-256, L* 0-100, a*/b* −128 to 128. |
| entropy | 6 | `chr_ent_{r,g,b,L,a,bb}`: Shannon entropy in bits of each 16-bin histogram |

**Computation rules** (full text in the module docstring, which is part of this freeze):
- Input is 8-bit sRGB with no ICC conversion.
- Pixels are used only inside the boolean mask; a missing, mis-shaped or empty mask raises.
- Exactly-black pixels and pixels with any channel at 255 are excluded.
- Statistics are mean, population sd, median, skew, Fisher excess kurtosis, and the 5/25/75/95th percentiles. Skew and
  kurtosis are 0 for a constant channel.
- `erythema = log10 R − log10 G`; `hue_ab = atan2(mean b*, mean a*)`; `red_frac = P(a* > 20)`.

**Mask handling (frozen):**
- **Eyes-Defy:** the repaired palpebral mask from `data/interim/phase3_masks_eyes_defy/`. Colour is read from the
  SOURCE PHOTOGRAPH (EXIF-oriented, box-resampled to the mask size, `repairs.photo_at`), **never from the mask
  cut-out** (commitment B8; Phase 3 found cut-outs about 67 grey levels off for a 16-bit participant).
- **Girija:** `repairs.girija_tissue_mask` (crop fill removed, eroded 2 px).

## Decision 2. The Eyes-Defy Italian cohort is treated as a single cohort, as distributed

- **The authors never declared a batch structure, and this project will not name a collection cause it cannot
  evidence.** Phase 3 recorded that masks for participants 1-31 were saved on a white background. That is a property
  of the files, not evidence of how or when participants were recruited.
- **A prevalence discontinuity is nevertheless present in the data as a measured property.** WHO-anaemic
  participants are 21 of 31 (67.7%) among Italy 1-31 and 2 of 91 with Hb (2.2%) among Italy 32-123. Median age is
  about 70 and 45 respectively. This is an observation, not an assumption, and it is stated wherever the Italian
  cohort is used.
- **PRIMARY analyses use Italy pooled, as distributed** (n = 122 with Hb; WHO prevalence 18.9%).
- **A SENSITIVITY ANALYSIS stratified at the observed discontinuity** (Italy 1-31 vs Italy 32-123) is reported
  alongside every primary result involving the Italian cohort.
  - Rationale: this project's central finding is that pooling conceals heterogeneity. Phase 5 found a pooled
    calibration slope of 0.996 while per-stratum slopes ranged from 1.19 to 3.22. Pooling a known heterogeneity in our
    own analysis without disclosure would commit the error the paper identifies.
- **Where the sensitivity analysis cannot be computed because a stratum has too few events, that is stated
  explicitly, never omitted.** Italy 32-123 has 2 events, so no discrimination or calibration measure is computable
  for it (fewer than 10 events). Italy 1-31 has exactly 10 non-events, the minimum.
- **Islomova, Nishanova and Qodirov identified this discontinuity post hoc and are cited for it** (Zenodo
  10.5281/zenodo.24528767 and 10.5281/zenodo.24628403; manuscript under review).
- Supersedes risk R7's wording ("Italy is two batches"). The batch cause is not asserted; the discontinuity is.

## Decision 3. Framing of the India → Italy transfer

Any result from the India-to-Italy transfer is a **demonstration that calibration degrades under prior shift while
discrimination holds, or fails to**. It is **NOT a claim about Italy, India or either country's population.** The
cohorts differ in prevalence, age, recruitment and possibly capture batch at once. The transfer exhibits the
mechanism; it measures nothing about a population.

## Section 4. Pre-specified design of the perturbation experiment (Claim 1 on real images, Part 1)

### 4.1 Data, label, splits, model
- **Eyes-Defy (primary):** 217 participants with lab Hb; label WHO sex-specific (plan v2 section 3), prevalence
  41.9%.
- **Girija (replication of the MECHANISM only):** the repaired analysis set; one conjunctiva image per participant
  (left where available); label Hb < 12.5, which is the depositors' donor-deferral cut. Girija is excluded as a
  screening dataset (commitment B6), so its results say nothing about anaemia screening performance.
- **Splits:** the Phase 2 participant folds of record, `data/processed/splits/<dataset>_folds.csv` (plan v2 section 7).
- **Model:** median imputation (with missingness indicators) followed by `shift.default_model` (standardised logistic
  regression, no tuning), on the 191 frozen features.
- **Deployed calibration:** a Platt calibrator fitted on the training folds' inner out-of-fold predictions
  (`shift._fit_calibrated`), exactly as a deployed model would be calibrated. Training and calibration use
  UNPERTURBED images only.
- **Deployment:** the fitted model and its calibrator are applied to every perturbed version of the held-out fold
  WITHOUT recalibration. Pooled out-of-fold predictions give every participant one prediction per condition.
- **Feature-extraction failures** under a perturbation (fewer than 50 unclipped tissue pixels) are a real deployment
  failure. They are counted and reported per condition, and handled by the training-fitted imputer, as deployment
  would.

### 4.2 Perturbations
`src/pallorshift/features/perturbations.py`; the physical interpretation of each is in the module docstring.
Perturbations act on the analysis-resolution image (Eyes-Defy: the photo resampled to mask size; Girija: the native
crop). The seed for each image is `RANDOM_SEED + participant index`.

**Colour (1-5):**
1. white balance, in kelvin;
2. illuminant change, D65 → F11, as a fraction of the xy distance;
3. exposure, in EV;
4. gamma, as log2 of the exponent;
5. simulated melanin, as optical density added at the red channel.

**Encoding (6):** JPEG recompression, with magnitude = 100 − quality.

**Controls (7-8):** rotation in degrees and translation in pixels, with the mask transformed identically.

### 4.3 Magnitude calibration (label-blind; `results/tables/phase4p_magnitude_calibration.csv`)
For each colour perturbation a calibration statistic S is measured on tissue-masked pixels:
- `log(B/R)` of the channel means for white balance;
- `log(G/sqrt(RB))` for illuminant change;
- mean L* for exposure, gamma and melanin.

S is read from the Phase 3 chromatic tables, for Eyes-Defy (217 palpebral masks, photo pixels) and the Girija analysis
set (1,366 tissue masks). The levels are:
- 0: identity;
- **within Eyes-Defy:** a change of 1 between-image SD of S;
- **Eyes-Defy → Girija:** a change equal to the difference of the dataset medians of S;
- **beyond:** 2× and 3× max(SD, difference).

Each magnitude is the value at which the median change of S over 40 randomly drawn Eyes-Defy images (seed 42) equals
the target, solved by bisection. The direction is toward Girija, except for melanin, which is one-sided (darkening).

| Perturbation | S | ED SD | Girija − ED | 1 SD | ED→Girija | 2× | 3× |
|---|---|---|---|---|---|---|---|
| white balance (K shift from 6504 K) | log B/R | 0.195 | +0.113 | +2673 | +1301 | +10404 | +18496 (capped at 25,000 K; reaches 0.45 of the 0.58 target) |
| illuminant (fraction D65→F11) | log G/√RB | 0.100 | +0.316 | 1.34 | 2.00 | 2.30 | 2.41 |
| exposure (EV) | L* | 6.50 | +6.69 | +0.43 | +0.44 | +0.92 | +1.25 (capped; L* saturates at +13.7 because clipped pixels are excluded) |
| gamma (log2 exponent) | L* | 6.50 | +6.69 | −0.32 | −0.33 | −0.66 | −1.02 |
| melanin (OD at red) | L* (darkening) | 6.50 | +6.69 (Girija is LIGHTER) | 0.114 | 0.117 | 0.254 | 0.416 |

Recorded limitations of the calibration (A2: stated here, next to the magnitudes):
- **The Eyes-Defy → Girija difference compounds everything:** illumination hardware, camera, population and crop
  rule. It is the size of a real between-dataset difference, not an estimate of any single physical cause.
- **For white balance, the within-dataset SD exceeds the between-dataset difference,** so the "dataset" level is the
  smaller magnitude.
- **Illuminant:** the measured green-axis difference is twice the D65 → F11 distance. Levels at or above 2.0 lie
  beyond any real lamp, crush the blue channel toward 0 and are a stress test, not a lamp.
- **Melanin:** the direction is opposite to the measured dataset difference. No dataset records pigmentation, so the
  levels are expressed only as the luminance drop they cause, matched to the measured luminance differences.

**Non-colour levels:**
- **JPEG:** the Phase 2 measurement found both datasets at about q95 and recompression moving colour statistics by
  ≤ 0.04 between-image SD. Levels are q95 (native), q75 (a common app default), q50 and q25 (beyond), all 4:2:0.
- **Rotation:** 2°, 5° (hand-held tilt), 10° and 15°.
- **Translation:** 6 px (the Phase 3 alignment search window), 12, 25 and 50 px.

**Deviation from the phase brief, declared (A3):** the brief asked for magnitudes from the Phase 2 harmonisation
measurements. Phase 2 measured WHOLE-IMAGE statistics, which for Girija are dominated by the 42% black fill and for
Eyes-Defy by the whole eye. Commitment B8 forbids using them as colour measurements. The same two datasets'
tissue-masked statistics (Phase 3 tables) are used instead. Phase 2's measurement is used directly for JPEG.

### 4.4 Measures (all on the same held-out participants, per condition)
- AUROC, and ΔAUROC against the unperturbed condition.
- The jointly fitted calibration intercept a and slope b, with Wald CIs, and Δa, Δb against unperturbed.
- ICI and ΔICI, plus the smoothed reliability curve.
- Net benefit at the plan v2 thresholds 0.1, 0.2 and 0.3, applied to the deployed (unperturbed-calibrated)
  probability; 0.2 is primary. Benefit forgone is relative to recalibrating the perturbed predictions with a Platt
  calibrator cross-fitted over the same participant folds.
- Every difference uses a paired bootstrap over participants (`bootstrap.paired_bootstrap_difference`, 2,000
  resamples, seed 42, stratified on the label). One image per participant, so a row is a participant.
- Achieved power (A1): the 80%-power minimum detectable difference, 2.80 × bootstrap SE, for every difference.

### 4.5 The prediction and its decision rules (stated in advance)
**Prediction:** under colour perturbations, AUROC stays approximately unchanged while the calibration slope departs
from 1 and the intercept displaces, with the departure increasing monotonically in magnitude. Under the geometric
controls, neither moves appreciably.

Per dataset and perturbation:
- **Colour perturbations (1-5): HELD** only if all three hold:
  - (i) AUROC stable at every level: |ΔAUROC| ≤ 0.02, or its 95% CI contains 0;
  - (ii) calibration moves at the Eyes-Defy → Girija level and both beyond levels: the CI of Δa or of Δb excludes 0;
  - (iii) monotone: Spearman ρ ≥ 0.9 between |magnitude| rank (identity included) and ICI.

  Otherwise **FAILED**, with the criteria that failed named.
- **Controls (7-8): HELD** if at every level the CIs of ΔAUROC, Δa and Δb all contain 0. Otherwise **FAILED**. A
  failed control is reported as a defect of the experiment, not explained away.
- **JPEG (6), expected:** no appreciable change at q95 and q75 (same rule as the controls, at those two levels).
  There is no prediction at q50 or q25.
- A FAILED prediction is a result about Claim 1 and is reported at the same weight as a held one (commitment A5).
- Eyes-Defy's held-out n is 217 (91 events). A HELD criterion (i) at that size means "no change detectable at the
  reported minimum detectable difference", not "no change" (commitment A1).

## Section 5. Pre-specified design of the India → Italy pilot
- **Source:** India (95; WHO prevalence 71.6%). Model and Platt calibrator from `shift._fit_calibrated` (5-fold
  inner out-of-fold). The source reference is India's out-of-fold calibrated predictions.
- **Target:** Italy pooled (122 with Hb; 18.9%), applied with no recalibration. Sensitivity targets: Italy 1-31 and
  Italy 32-123 (Decision 2).
- **Measures:**
  - AUROC change, target minus source out-of-fold, with a bootstrap stratified by domain and class;
  - a and b with Wald CIs, and the Cox test;
  - `shift.attribute_shift`: predicted prior component logit(0.189) − logit(0.716) ≈ −2.38, observed intercept
    displacement at the source mean logit, unexplained remainder, slope, residual ICI against its null floor;
  - net benefit and benefit forgone at 0.1/0.2/0.3, against a target recalibration cross-fitted over 5 folds;
  - achieved power from the Phase 2 simulation at these sizes, plus the intercept minimum detectable effect.
- **Framing:** Decision 3.
