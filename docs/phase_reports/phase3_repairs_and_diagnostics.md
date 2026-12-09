# Phase 3 report: repairs, chromatic feature extractor, and three dataset diagnostics (2026-12-09)

> **Scope statement.** Nothing in this report is a claim about anaemia screening accuracy. The three experiments run
> on Girija et al., a dataset EXCLUDED from analysis by the inclusion protocol. They are diagnostics ABOUT THAT DATASET
> and about evaluation protocols: what its artefacts, its duplicates and its label definition do to reported
> performance. The model is a deliberately simple standardised logistic regression. Its numbers are not estimates of
> what any screening method achieves.

**Scripts:** `scripts/phase3_repairs.py` (Task 2 and feature extraction), `scripts/phase3_girija_diagnostics.py`
(Tasks 4-6). **Code:** `src/pallorshift/data/repairs.py`, `src/pallorshift/features/chromatic.py`. **Tests:**
`tests/test_repairs.py`, `tests/test_chromatic.py`. **Seed:** 42 everywhere; 8 workers. **Tables:**
`results/tables/phase3_*.csv`, each row tagged with its scope. **Figures:** `results/figures/phase3_girija_prevalence_cliff`
and `phase3_girija_diagnostics` (.svg and .pdf). **Logs:** `logs/phase3_repairs_summary.json`,
`logs/phase3_diagnostics_summary.json`. `data/raw` was fingerprinted before and after: unchanged.

---

## 0. Related work read first: Islomova, Nishanova and Qodirov (Zenodo 10.5281/zenodo.24528767 and .24628403)

Summary here; positioning in CLAUDE.md ("Related work and positioning").
- **Metrics:** AUROC throughout. Their two-hospital code adds PR-AUC, sensitivity, specificity, PPV and NPV at a
  threshold, and Hb-regression agreement (MAE, RMSE, bias and limits of agreement, Bland-Altman). **Calibration of a
  risk score is not assessed in any form** in any file read: the plan v2 (Uzbek, 13 dated amendments), the Eyes-Defy
  plan, the 40 code files and the Eyes-Defy output. Every "kalibr-" word refers to the colour calibration sheet, or to
  checking the simulation against observed numbers.
- **Simulation** (`69_simulyatsiya.py`): two sites; 25 Gaussian "image features". Site adds a mean shift on feature
  1, sized to a chosen site-recognition AUROC (0.60-0.95). Anaemia adds a shift on feature 2, sized to a chosen true
  within-site AUROC (0.50-0.70). The two are independent, so the site signature carries no anaemia information. The
  prevalence difference between sites is varied (0-0.5). Measured: pooled versus within-site AUROC (5-fold logistic
  regression), with and without per-site standardisation, and the site-only AUROC. Discrimination only.
- **Eyes-Defy use:** both cohorts (Italy 122 with Hb, India 95). Palpebral-mask colour features (55, read from the
  mask cut-out pixels). WHO sex-specific label. Repeated stratified 5-fold CV, pooled and within site; no
  leave-one-country-out transfer. Findings: site recognisable from colour (AUROC 0.998); the site label alone predicts
  anaemia at 0.766; pooled AUROC 0.867 against 0.915 (Italy) and 0.651 (India) within site. Post hoc, labelled as
  such: Italy 1-31 is a separate batch holding 21 of Italy's 23 anaemic patients.

## 1. Repairs (full record: `docs/repair_log.md`)

| Repair | Decision | Affected | Excluded |
|---|---|---|---|
| ED-a iCCP CRC | Decode skipping ancillary CRC; IEND still required | 187 files | 0; **644/644 pixel-identical to OpenCV** (3 are 16-bit, compared at 8 bits) |
| ED-b mask alignment | Eroded-interior (3 px) r ≥ 0.9 at shift (0, 0); colour always read from the photo | 50 masks, 30 participants re-measured | **0**: the "misaligned 30" (Italy 2-31) were an edge-blending artefact of a white-background mask batch (r ≥ 0.990 on the interior) |
| ED-c missing Hb | Label-dependent analyses only | 1 | 1 (label-dependent only) |
| GI-a zero-byte | Drop files; flag participants left without a conjunctiva image | 19 files, 15 participants | 4 by this repair (51 without a conjunctiva image in total) |
| GI-b duplicates | Drop every ID in any cross-participant byte-identical group | 363 groups (355 after the near-uniform filter; same IDs) | **72** (62 with a conjunctiva image): 1,428 → **1,366** |
| GI-c tissue mask | Border-connected max(RGB) ≤ 10 is fill; tissue eroded 2 px | 2,845 images | 0 |
| GI-d labels | Hb < 12.0 / 12.5 / 13.0 from HbValue | all | n/a |

**Girija prevalence after deduplication** (conjunctiva set): Hb < 12.5 15.20% → **15.59% (+0.39 pp)**; Hb < 12.0
11.55% → 11.86%; Hb < 13.0 19.89% → 20.20%. The removed IDs are mostly non-anaemic (5.6% at 12.5). Unlike
CP-AnemiC (−16.8 pp), deduplication here barely moves the case mix.

**Eyes-Defy batch confound (new; replicates Islomova et al.'s post-hoc finding):** Italy 1-31 (white-background masks)
has WHO prevalence 21/31 = 67.7%, median age 70; Italy 32-123 has 2/91 = 2.2%, median age 45. Within Italy,
anaemia status and recruitment/mask batch nearly coincide.

**Fill mask validation (all 2,845 images):** captures a median 100% (mean 99.8%) of exactly-black pixels; 91% of
fill pixels are exactly black; FILL_MAX 5 → 20 changes the fill fraction by a median 0.8 pp (95th percentile 1.2);
near-black pixels left inside tissue: median 0, maximum 4.3%. A private overlay montage exists for the author's
visual check (not viewed in the session).

## 2. Chromatic feature extractor (`features/chromatic.py`)

191 model features per image plus a pixel count: 27 RGB, 27 HSV and 27 L*a*b* first-order statistics (mean, SD,
median, skewness, kurtosis, 5th/25th/75th/95th percentiles); 8 indices (r, g, b chromaticity, erythema index
log10 R − log10 G, a*/L*, chroma, hue angle, fraction a* > 20); 6 × 16 histogram bins and 6 entropies. Computed only
inside a boolean mask; a missing, mis-shaped or empty mask raises. Exactly-black and clipped pixels are excluded by
default. Hue is shifted by 0.5 so conjunctival reds do not straddle the wrap-around. `feature_families()` maps every
column to its family. Verified against analytic values on synthetic constant and two-colour images: integer-valued
statistics are bit-exact; ratio indices are equal to 1e-12 relative, the floating-point rounding of a mean.
Extracted for Eyes-Defy (palpebral 218, forniceal 212, combined 212; photo pixels inside the repaired mask) and
Girija (tissue and fill regions); feature files are git-ignored. **No model was fitted on Eyes-Defy.**

## 3. Experiment one: the shortcut test (the headline)

Girija, deduplicated, one conjunctiva image per participant (n = 1,366; 213 with Hb < 12.5). Same model and the same
participant-grouped 5-fold split for every feature set. 95% CIs: participant-level cluster bootstrap (B = 1,000).
Chance: label-permutation null refitting the whole cross-validated pipeline (200 permutations; null mean 0.49-0.50,
null 95th percentile 0.536-0.548).

| Feature set (region) | AUROC [95% CI] | Permutation p | Calibration slope [CI] |
|---|---|---|---|
| Tissue only (191 chromatic) | **0.730** [0.694, 0.768] | 0.005 | 0.44 [0.34, 0.58] |
| **Fill only, tissue entirely excluded** (fill-pixel colour + fill geometry, 202) | **0.654** [0.614, 0.693] | 0.005 | 0.36 [0.14, 0.64] |
| Fill geometry only (area, boundary, edge coverage, components, solidity; no pixel values) | **0.609** [0.568, 0.653] | 0.005 | 0.81 [0.45, 1.22] |
| Fill pixel values only | 0.647 [0.608, 0.684] | 0.005 | 0.33 [0.11, 0.64] |

(0.005 is the smallest p-value 200 permutations can give.)

**The fill carries the label.** A model that never sees a single tissue pixel reaches AUROC 0.654, well above chance:
two thirds of the tissue model's margin above 0.5 (0.154 of 0.230). The tissue model is better by 0.076 [0.025, 0.123].

**What in the fill carries it, measured:**
- **Geometry alone (pure crop artefact): AUROC 0.609 [0.568, 0.653].** Anaemic crops have more fill (median area
  0.552 vs 0.512 of the image; probability of superiority 0.59 [0.54, 0.63]), longer fill boundaries (0.60), more
  fill on the top and right edges (0.59, 0.60) and a less convex tissue outline (solidity, 0.43). The crops themselves
  are larger (width 578 vs 505 px, 0.62 [0.58, 0.65]; height 0.60). These are properties of how the crops were cut,
  and the class-named folders use different naming (`*_crop` vs `*_conjunctiva`), consistent with the two classes
  having been cropped in different passes.
- **Fill pixel values: mostly tissue colour bled across the boundary, not an independent artefact.** 82% (median) of
  the non-zero fill pixels lie within 8 px (one JPEG block) of the tissue; beyond 8 px only 1.4% of fill pixels are
  non-zero (95th percentile 3.4%). With 4:2:0 chroma subsampling, the tissue's colour leaks into the black ring around
  it. Fill mean intensity is lower in anaemic crops (probability of superiority 0.43), and the modal fill colour is
  exactly (0, 0, 0) in effectively every image (no class difference). So "fill-only" is tissue-free in its pixels but
  not entirely in its information: about 0.04 AUROC of it is boundary bleed.
- **Effect size, stated plainly:** an unmasked model would have a shortcut worth at least AUROC 0.61 from crop geometry
  alone, which is not anatomy. A CNN given the whole crop has that shortcut available, and nothing in a pooled
  accuracy figure would reveal whether it used it.

Calibration (descriptive only): all models are strongly overconfident out of fold (slopes 0.3-0.5, except the
low-signal geometry model). That is overfitting by an untuned 191-feature logistic regression at about 170 events
per training fold, the same in every arm. It is not a dataset finding.

## 4. Experiment two: duplicate and leakage inflation

Girija conjunctiva, both eyes per participant (2,845 images; 1,428 participants before dedup), chromatic tissue
features, Hb < 12.5, same model. Augmentation: identity, horizontal flip, vertical flip, rotation 15° (bilinear,
mask nearest): 4× (CP-AnemiC: 3.7×). Augmented features were re-extracted from the transformed image and mask.
**Flips leave first-order colour features exactly unchanged (100% of flipped rows identical to their original);
the rotation changes them slightly (interpolation).** So augmenting before the split here mostly plants exact copies
of test rows in training.

| Protocol | AUROC [95% CI] | Accuracy | Calibration slope | Joint intercept |
|---|---|---|---|---|
| **A** augment, then image-level split (CP-AnemiC protocol) | **0.801** [0.771, 0.827] | 0.859 | 0.91 [0.79, 1.04] | −0.12 |
| A0 image-level split, augment training fold only (extra) | 0.742 [0.712, 0.772] | 0.847 | 0.59 | −0.57 |
| **B** participant-grouped split, duplicates present | **0.732** [0.698, 0.762] | 0.848 | 0.54 [0.41, 0.66] | −0.65 |
| **C** participant-grouped split, deduplicated | **0.731** [0.697, 0.762] | 0.837 | 0.50 [0.38, 0.62] | −0.71 |

Paired differences (same participant resamples):
- **Augmentation leakage, A − B: AUROC +0.069 [0.058, 0.081]**, accuracy +0.011 [0.006, 0.016], calibration slope
  +0.37 [0.30, 0.45]. Split further: A − A0 (augmenting before the split) +0.058 [0.049, 0.069]; A0 − B (left and
  right eyes of one person on both sides of an image-level split) +0.011 [0.000, 0.021].
- **Duplicate leakage, B − C: AUROC +0.001 [−0.012, 0.015], i.e. none detectable.** Accuracy +0.011 [0.003, 0.018],
  but C's prevalence is 0.4 pp higher, and accuracy at a 0.5 threshold tracks the majority-class rate, so this is not
  attributable to leakage. Girija's duplicates touch only 62 of 1,428 conjunctiva participants, mostly non-anaemic.
- **Leakage also manufactures calibration.** Protocol A looks almost perfectly calibrated (slope 0.91) because its
  "held-out" rows have copies in training. The honest protocols show the overfitting (slope about 0.5). A leaked
  evaluation therefore inflates discrimination AND hides miscalibration.
- **Accuracy is uninformative here:** every protocol's accuracy (0.837-0.859) sits within about 1 point of the
  no-information rate (0.847 = 1 − prevalence). The headline accuracies of this literature cannot be read without the
  prevalence.
- **Bound, not total:** this is a lower bound for the field's protocol. A low-capacity linear model on 191 summary
  features barely memorises; a CNN fine-tuned on pixels memorises exact copies far more, so its A − B gap would be
  larger. This dataset does not reproduce CP-AnemiC's 99.12% and is not meant to.

## 5. Experiment three: the label definition

**The prevalence cliff** (deduplicated, n = 1,366; figure `phase3_girija_prevalence_cliff`). Prevalence of Hb < c,
c = 10.0 to 14.0 in 0.1 steps:
- Hb < 12.0: 11.9%; Hb < 12.5 (the shipped class): 15.6%;
- **Hb < 13.0: 20.2%; Hb < 13.1: 89.9%. A single 0.1 g/dL step adds 69.7 percentage points**, because 69.7% of
  participants have Hb recorded as exactly 13.0. The largest jump anywhere else on the curve is 3.7 points.
- On all 1,479 participants the curve has the same shape (table `phase3_exp3_prevalence_curve.csv`, columns `_all`).
- A haemoglobin distribution measured on a laboratory analyser does not look like this. The label is an
  administrative artefact: a donor-screening pass value written as 13.0.

**Same model, three definitions** (fixed participant folds; only the label changes):

| Label | Prevalence | AUROC [95% CI] | Accuracy | Sensitivity | Specificity | Joint intercept | Slope |
|---|---|---|---|---|---|---|---|
| Hb < 12.0 (WHO, women) | 11.9% | 0.697 [0.653, 0.741] | 0.861 | 0.086 | 0.965 | −1.13 | 0.35 |
| Hb < 12.5 (shipped; donor deferral) | 15.6% | 0.730 [0.689, 0.769] | 0.829 | 0.174 | 0.950 | −0.78 | 0.44 |
| Hb < 13.0 (WHO, men) | 20.2% | 0.710 [0.676, 0.744] | 0.782 | 0.232 | 0.921 | −0.69 | 0.41 |

Paired, 12.0 minus 12.5: AUROC −0.033 [−0.061, −0.007]; accuracy +0.032; sensitivity −0.087; intercept −0.35
[−0.51, −0.19]. 12.0 minus 13.0: accuracy +0.079, sensitivity −0.145, intercept −0.44 [−0.64, −0.22]; AUROC
difference CI includes 0. **Purely by choosing which definition of anaemia to adopt, with the same images, features
and model, accuracy moves 8 points and sensitivity nearly triples, while AUROC moves by at most 0.03.** Accuracy and
sensitivity track prevalence; the calibration intercept moves with the label too.

**Implication for Claim 2.** A dataset distributed as an anaemia benchmark carries, as its class label, a
blood-donor deferral decision at a non-WHO cutoff (12.5 g/dL), recorded on a scale where 70% of values are one
placeholder. Nothing in the files says so. A downstream user would train and report "anaemia detection" against a
screening decision whose prevalence depends on where the cutoff sits relative to an administrative heap: at 13.0 it
jumps from 20% to 90% in one decimal step. Label definition is part of the domain, and in this dataset it changes
every threshold metric more than any modelling choice would.

## 6. Deviations from the Phase 3 brief

- **Fill-only model split into geometry and values (addition).** Without it, "the fill carries the label" would
  conflate a crop artefact with JPEG bleed of tissue colour. Both are reported; the geometry result is the
  artefact-only lower bound.
- **Protocol A0 added (addition).** A − B as briefed mixes augmentation-before-split with eye-pair leakage; A0
  separates them. A − B is still reported as the briefed quantity.
- **Experiment 2 evaluates at the image level in all arms** (both eyes are rows; CIs resample participants), so that
  only the protocol differs. Experiments 1 and 3 use one image per participant (left where available).
- **Median imputation with missingness indicators precedes `shift.default_model`** (needed only for 122 fill images
  with < 50 fill pixels; a no-op for tissue features).
- **Bootstrap:** participant-level cluster bootstrap (`shift.GroupSampler`) of out-of-fold predictions, not the Phase
  5b refit bootstrap. The Phase 5b refit test answers a block-comparison question across strata, which none of these
  experiments asks; the chance baseline instead refits the whole pipeline under label permutation.
- **No mask was excluded for misalignment.** The brief expected exclusions; the measurement showed the Phase 2 flag
  was an artefact of its own metric. Recorded with evidence in the repair log.
- **Ratio indices are tested to 1e-12 relative, not bit-exactly:** a mean of identical floating-point ratios can
  differ from the ratio in the last bit. Integer-valued statistics are bit-exact.
