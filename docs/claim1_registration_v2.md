# Claim 1: registration v2 (competence gate, equivalence testing, harmonised labels, label-free corrections), Phase 12

**Registered 2026-12-12. Committed, tagged `claim1-v2-registration` and pushed BEFORE any computation for analyses
A-C on real data** (no feature extraction for A, no model fit, no score, no metric). Nothing in this document may be
changed after that commit. Any departure goes into §9 as a dated entry; the body is not edited. If any part proves
unworkable, the analysis stops and the decision goes to the principal investigator (PI).

## 1. Claim wording (unchanged) and why the evidence base changed

**Wording of record** (`docs/project_record/the_three_claims_under_test.md`, C1 not triggered):

> Calibration transfers across sites and strata worse than discrimination does, and this has never been measured in
> this field.

**Operational reading for this registration (PI, 2026-12-12):** discrimination-focused evaluation is blind to
calibration failure under distribution shift, and that failure carries real clinical cost.

**Why the evidence base changed (D-129, A7).** The India → Italy pilot, presented in the planning chat as Claim 1
"confirmed on real data", is uninformative for Claim 1: the source model had no home discrimination (AUROC 0.505); its
predictions were near-constant near India's prevalence, so the F6 prior-shift result is near-arithmetic; the
transferred AUROC 0.204 is a ranking inversion most likely driven by the Italy batch artefact; and the 113 / 213 per
1,000 benefit-forgone figures came from an oracle re-fitted on target labels with a flipped ranking. They are
withdrawn as a cost of miscalibration. Claim 1 v2 rebuilds the evidence from data already in the project, with a
competence gate (§2), equivalence testing (§3), label harmonisation (§4 A) and label-free corrections (§4 A, B),
registered here before analysis (D-130).

**Prior-exposure declaration (STEP 0.3; searched: `docs/`, `results/`, `logs/`, the ledger).**

1. **Eyes-Defy ↔ Girija transfer: never computed.** No transfer AUROC, calibration measure or transferred score
   distribution exists in either direction. The old "Phase 9 (Girija → Eyes-Defy)" real-shift item was a plan only,
   retracted before it was run (D-027). What IS known, and overlaps the quantities below:
   - Girija conjunctiva, within-dataset chromatic out-of-fold AUROC 0.736 (Phase 4; Hb < 12.5 class; n 1,366;
     Phase 3 one-image rule, not the Phase 8.6 manifest; unpenalised C = 1 model), 0.731 (Phase 3 Exp. 1,
     tissue-only) and 0.697 at Hb < 12.0 (Phase 3 Exp. 3). These approximate the **A-secondary home AUROC**.
   - Eyes-Defy, within-dataset chromatic out-of-fold AUROC 0.786 (Phase 4; palpebral mask; WHO sex-specific label;
     n 217). This approximates the **A-primary home AUROC** (different mask and label here).
   - The Eyes-Defy → Girija difference in tissue colour statistics (medians of log(B/R), log(G/√RB), L*; Phase 4
     magnitude calibration): the size of the feature shift, not its effect on any transferred score.
   - India → Italy and Italy → India transfers within Eyes-Defy (Phase 4, Phase 11c).
   - Chromatic features were extracted on the Eyes-Defy combined mask in Phase 3 (mask resolution,
     `phase3_eyes_defy_chromatic_forniceal_palpebral.csv`) but never modelled.
2. **Collings (all known, D-100, Phase 11c T5):** AUROC LX5 0.819 / iPhone 0.817 (model-free); LX5 model on iPhone
   a 1.71, b 0.46, calibration-in-the-large 3.91, ICI 0.32 vs 0.05; in-sample LX5 Youden threshold 17.95 transferred:
   sensitivity 0.684 → 0.132, specificity 0.839 → 1.000; Spearman 0.749; device-mean ratio 1.636; n 94, 38 events.
3. **Phase 4 dose-response, single fold draw (known):** every (perturbation, magnitude) AUROC, a, b, ICI and
   benefit forgone on Eyes-Defy and Girija, repaired and with CIs (Phase 11c T6); D-010.

**Cross-claim exposure declared (A3).** Analysis A computes a labelled chromatic AUROC on the Eyes-Defy combined mask
at native resolution before the Claim 3 run. Claim 3 §6.3 reports chromatic informativeness on the same tissue (WHO
sex-specific label, its own nested model). The Claim 3 analysis code is frozen and pushed (`9997ebc`, D-117), so this
exposure cannot change it; it is recorded here and must be noted in the Claim 3 report. No Claim 3 file is touched.

## 2. Competence gate

A source model counts for Claim 1 only if its **home** performance, estimated out-of-sample with participant-level
folds (nested where the model has a tuned hyperparameter), has **AUROC lower 95% CI ≥ 0.65** (percentile bootstrap of
the out-of-fold predictions, participants resampled within label strata, B = 2,000, seed 42). If the gate fails, the
transfer is reported in full but labelled **UNINFORMATIVE** and excluded from the §7 verdict.

## 3. Definitions

- **ΔAUROC** = target AUROC − source home AUROC.
  - Independent samples (A): home and target are bootstrapped independently (participants within label strata,
    B = 2,000 each, seed 42); Δ draws = target draw − home draw; the frozen model is held fixed.
  - Paired designs (B, C): one paired bootstrap over participants (within label strata, B = 2,000); both AUROCs are
    recomputed on each resample.
  - CI: percentile, **90%** (the two one-sided tests at 5% each).
- **AUROC classification** (margin δ = 0.05):
  - **EQUIVALENT** ("AUROC holds"): the 90% CI of ΔAUROC lies entirely inside (−0.05, +0.05);
  - **DEGRADED**: the 90% CI lies entirely below −0.05;
  - otherwise **INDETERMINATE** (this includes a CI entirely above +0.05, reported as "improved").
- **Calibration fails** (in the target): the Wald 95% CI of calibration-in-the-large (logistic model with the
  deployed logit as offset) excludes 0, OR the Wald 95% CI of the calibration slope (joint model a + b·logit) excludes
  1. All calibration measures are computed on the **uncensored deployed logit** (D-042), never on clipped
  probabilities. ICI, E50 and E90 (natural cubic spline, df 4, on the logit; `ici_logit`) are reported alongside.
- **Clinical cost.**
  - Net benefit at thresholds 0.2 and 0.3 of the deployed target predictions.
  - Sensitivity, specificity, PPV and NPV at the **source-derived threshold** (Youden's J on the source home
    out-of-fold predictions; positive if p ≥ t), carried to the target unchanged; Wilson 95% CIs; ratios whose
    denominator is < 10 suppressed (hard constraint 5).
  - **Benefit forgone** = NB(corrected) − NB(deployed), per 1,000 screened, computed ONLY against (i) label-free
    corrected predictions, or (ii) oracle recalibration (cross-fitted 5-fold logistic a + b·s on target labels) ONLY
    IF the oracle calibration slope estimated on the whole target is positive (point estimate > 0). An oracle with a
    non-positive slope flips the ranking; it is not a recalibration and is not used (it is reported as "rejected").
  - **Clinical-cost deterioration** (used in §7): (a) at the transported threshold, target − home sensitivity OR
    target − home specificity has a 95% CI entirely below 0 (bootstrap: independent for A, paired for B); or (b) for
    A only, benefit forgone against the label-free EM-corrected predictions has a 95% CI entirely above 0 at 0.2 or
    0.3 (target bootstrap with the EM correction re-estimated in each resample, so its uncertainty is carried).
- **Regimes** (per analysis; per seed and condition in C):
  - **R1 CALIBRATION-ONLY FAILURE:** AUROC EQUIVALENT and calibration fails (the Claim 1 demonstration);
  - **R2 RANKING-DEGRADING:** AUROC DEGRADED and calibration fails;
  - **R3 NO CALIBRATION FAILURE:** calibration does not fail (whatever the AUROC class);
  - **R4 INDETERMINATE:** calibration fails and AUROC INDETERMINATE; the reason is stated (CI crosses a margin;
    "improved"; or "equivalence not attainable at this n", §6).

## 4. Analyses

Common: seed 42 everywhere unless a seed list is stated; library versions recorded with every output; participant-level
outputs only in git-ignored `data/processed/phase12/`; tracked outputs aggregate (cells < 10 suppressed).

### A. Conjunctiva transfer, Eyes-Defy ↔ Girija eye (labels harmonised at Hb < 12.5)

- **Data.**
  - Eyes-Defy: participants with a repaired combined (palpebral + forniceal) mask and lab Hb (211; label = continuous
    Hb of record < 12.5 g/dL).
  - Girija eye: the Phase 8.6 exclusion manifest (`phase8_6_exclusion_manifest_girija_eye.csv`, D-090) applied;
    one image per participant, the **left** eye where it survives the manifest, else the right (the Phase 3/4 rule);
    1,370 participants. Label = the dataset's binary class (CSV class, Anemia = 1; implemented as Hb < 12.5, D-077).
  - **Mandatory caveat** beside every Girija result, verbatim (D-095): "H-DEF supported by the pre-registered rule,
    but resting mainly on P1 (whole-number heaping); class = probable donor-deferral label at Hb <12.5; continuous Hb
    unusable."
- **Features.** The frozen 191 chromatic features (`chromatic.extract`, defaults: exactly-black and clipped pixels
  excluded; `chromatic_columns`, so `chr_n_pixels` is excluded) from tissue pixels only (B8), read by the **Claim 3
  loader convention** (`scripts/phase11_claim3_run.py::load`, imported, not modified): Eyes-Defy = EXIF-oriented
  native photo with the combined mask nearest-neighbour upsampled to it; Girija eye = native image with the Phase 3
  tissue mask (crop fill excluded, eroded 2 px). **No crop-geometry or fill feature** is used. Extraction is
  label-blind.
- **Model** (the project's L2-logistic pipeline): median imputation with missingness indicators → standardisation →
  L2 logistic regression (lbfgs); C chosen from 13 values 10^−4 … 10^2 (half-decade steps) by inner 5-fold stratified
  CV on log loss; deployed probabilities = Platt scaling fitted on the source's 5-fold out-of-fold predictions of the
  tuned pipeline (the house `_fit_calibrated`). Every fitted step uses the source only.
  - **Home** (gate): outer 5-fold stratified participant-level CV on the source; the whole procedure (tuning + Platt)
    is re-run inside each outer training fold.
  - **Frozen model:** the procedure fitted once on all source data, then applied unchanged to the target. Target data
    are never used for fitting (except the oracle in §3, used only as defined there).
- **A-primary:** Eyes-Defy → Girija eye. **A-secondary:** Girija eye → Eyes-Defy.
- **Label-free correction in the target:** prior-shift intercept correction, logit p' = logit p + logit π̂_t −
  logit π_s, with π_s the source prevalence and **π̂_t estimated without labels by EM** (Saerens et al. 2002; iterate
  until |Δπ| < 1e-8 or 1,000 iterations). The **known-prevalence** version (π_t observed) is reported as a reference.
  Reported for both: calibration measures, NB at 0.2 / 0.3, threshold metrics, benefit forgone. Distribution-alignment
  correction is NOT used in A: it would erase a genuine prevalence difference.
- **Descriptive sensitivity (D-009, R7):** Eyes-Defy home AUROC within India and within Italy (same out-of-fold
  predictions), and A-secondary target metrics by stratum (India; Italy 1-31; Italy 32-123), each suppressed below 10
  events or non-events. Region and batch differ in prevalence and in colour, so a pooled home AUROC can carry region
  signal; this is reported beside the gate.

### B. Collings paired devices (n = 94; anaemia Hb < 110 g/L as published)

- **Model:** logistic regression of the label on the erythema index (EI), one feature, no penalty, no hyperparameter.
  10-fold stratified CV (seed 42): fitted on the training folds' **LX5** values; applied to the held-out patients'
  LX5 values (home) and iPhone values (target). All B metrics use these out-of-fold predictions; model-free AUROCs of
  −EI are reported beside them. Gate (§2) on the home out-of-fold AUROC.
- **(i) Paired ΔAUROC** (iPhone − LX5) with its 90% CI; §3 classification; calibration of the target predictions;
  regime.
- **(ii) Threshold:** Youden's J on the training folds' LX5 EI (`device_agreement.youden_threshold`, positive if EI <
  t) inside the same 10 folds, applied to the held-out LX5 (home) and, unchanged, to the held-out iPhone (target);
  pooled counts; sensitivity and specificity with Wilson CIs; target − home differences with paired-bootstrap 95% CIs
  (clinical-cost criterion (a)).
- **(iii) Label-free alignment, cross-fitted on disjoint patients.** For split seed s ∈ {42, …, 61} (20 splits):
  patients split into two halves stratified on the label (`StratifiedKFold(2, shuffle, random_state=s)`; the label is
  used to balance the split, never in a fit). For each direction (H1 → H2, then swapped):
  - the **source half** H1 supplies LX5 values and labels: the LX5 logistic model, the Youden threshold and the LX5
    reference distribution;
  - the **evaluation half** H2 supplies only its unlabelled iPhone values to the mapping; its LX5 values and labels
    never enter any fit;
  - mapping from the iPhone scale to the LX5 scale, two pre-specified forms:
    **mean-ratio** x' = x · mean(LX5_H1) / mean(iPhone_H2), and **quantile mapping** x' = F⁻¹_LX5,H1(F_iPhone,H2(x))
    (empirical, mid-rank, linear interpolation);
  - the H1 model and threshold are applied to the mapped H2 iPhone values and evaluated on H2 labels.
  Predictions of both directions are pooled (94 patients) and evaluated: calibration-in-the-large, slope, ICI;
  sensitivity and specificity at the source threshold; with two comparators from the same split: **no alignment**
  (H1 model on raw H2 iPhone) and **home** (H1 model on H2 LX5). **Recovery** = (ICI_raw − ICI_aligned) /
  (ICI_raw − ICI_home). The 20-split distribution is reported (median, 2.5th / 97.5th percentiles, min, max).
  Alignment is valid here because the population and prevalence are the same on both devices by construction; it is
  not a general deployment recommendation.
- Benefit forgone against the aligned predictions is reported descriptively (median over splits); in B the
  clinical-cost criterion is (a) only.

### C. Fold-repeated perturbation dose-response (Eyes-Defy; the Phase 4 design and the Phase 11c repaired code)

- Inputs unchanged: `data/processed/phase4p_features_eyes_defy.csv` (palpebral mask; 33 conditions = identity + 8
  perturbations × 4 levels as logged in `phase4p_magnitude_calibration.csv`: white balance, illuminant change,
  exposure, gamma, melanin, JPEG, rotation, translation), Phase 4 label (WHO
  sex-specific), Phase 4 model (median imputation + indicators → standardisation → logistic regression, C = 1).
- **R = 20 fold seeds** s ∈ {42, …, 61}: participant-level `StratifiedKFold(5, shuffle, random_state=s)`; in each
  outer training fold the model + Platt (`_fit_calibrated`, inner folds with seed s) is fitted on the UNPERTURBED
  training images and applied to every perturbed version of the held-out fold, no recalibration; the score is the
  uncensored deployed logit.
- Per seed and condition: paired ΔAUROC (perturbed − unperturbed) with 90% CI (B = 2,000, stratified on the label,
  seed s); §3 AUROC classification; calibration-in-the-large and slope with Wald CIs; ICI; regime.
- **Gate (§2)** on the unperturbed out-of-fold AUROC of each seed; a seed that fails is UNINFORMATIVE and excluded
  from that condition's summary.
- **Summary across gate-passing seeds:** median and 2.5th-97.5th percentiles of ΔAUROC, calibration-in-the-large and
  slope; the count of seeds in each regime. A condition **shows R1** if R1 is its regime in ≥ 50% of gate-passing
  seeds. C "shows R1" (for §7) if at least one condition does; every condition is reported.
- This closes the fold-repeat item of D-057.

### D. India → Italy pilot (CAUTIONARY; not re-run; not in the verdict)

Reported from the committed Phase 11c outputs (`results/claim_1/tables/T1_*`): gate fails (home AUROC 0.505
[0.373, 0.634]); a no-skill model that looked well calibrated at home (ICI 0.018). UNINFORMATIVE for Claim 1 (D-129).

## 5. Primary vs supporting

- **PRIMARY:** A-primary (Eyes-Defy → Girija eye).
- **Supporting:** A-secondary, B, C.
- The literature audit (0 of 26 full-text studies assess calibration; TRIPOD+AI item 12e lists calibration among the
  performance measures to specify) is reported separately and is not part of the verdict.

## 6. Precision (STEP 2; analytic / synthetic only; `scripts/phase12_precision.py`, `results/claim_1/v2/precision_check.csv`)

Counts from manifests and label tables only (no model, no score): Eyes-Defy combined mask with Hb 211, **89 at
Hb < 12.5 (prevalence 0.42)**; Girija eye after the Phase 8.6 manifest 1,370 participants, **214 Anemia / 1,156
Non-Anemia (0.16)**; Collings 94 / 38; Eyes-Defy Phase 4 set 217 / 91 (WHO label). Expected 90% CI half-width of
ΔAUROC at true Δ = 0 (binormal Monte Carlo, 4,000 replicates; Hanley-McNeil in brackets):

| analysis | AUROC 0.75 | 0.80 | 0.85 | equivalence within ±0.05 attainable? |
|---|---|---|---|---|
| A-primary / A-secondary (independent) | 0.063 (0.066) | 0.057 (0.061) | 0.049 (0.054) | **No** at 0.75-0.80; borderline at 0.85 (only if true Δ ≈ 0) |
| B Collings, paired, ρ = 0.75 (the known device Spearman, declared in §1) | 0.063 | 0.058 | 0.052 | **No** (yes only if ρ ≥ 0.9) |
| C per seed, paired, ρ = 0.75 / 0.90 | 0.040 / 0.026 | 0.037 / 0.024 | 0.032 / 0.021 | **Yes** for mild perturbations (ρ ≥ 0.75); No at ρ = 0.5 and AUROC ≤ 0.80 |

**Stated in advance:** for A-primary, A-secondary and B, an **R4 INDETERMINATE outcome is expected** at this sample
size ("equivalence not attainable at this n"); such an outcome is **not evidence either way** about Claim 1. Only C
can attain equivalence, so a Claim 1 demonstration (R1) is attainable in C and only marginally in A (AUROC ≥ 0.85 with
true Δ ≈ 0). The §7 verdict is therefore expected to rest on C or to be NOT DETERMINED for real shift; this is
recorded before any result.

## 7. Overall Claim 1 verdict rule (applied in this order)

Only gate-passing analyses enter. Real-shift analyses: A-primary, A-secondary, B.

1. **SUPPORTED ON REAL SHIFT** if A-primary or B shows R1 AND that same analysis shows a clinical-cost deterioration
   (§3).
2. **PARTIALLY SUPPORTED** otherwise, if any of: a real-shift analysis shows R2 (calibration fails while AUROC also
   degrades: AUROC is not blind there, but calibration adds information); A-primary or B shows R1 without a
   clinical-cost deterioration; A-secondary shows R1; or only controlled perturbations (C) show R1.
3. **NOT SUPPORTED** otherwise, if every gate-passing real-shift analysis shows R3.
4. **NOT DETERMINED at this precision** otherwise (e.g. real-shift analyses R4 or UNINFORMATIVE and C without R1).

Every analysis is reported regardless of the verdict (A5). No multiplicity adjustment across analyses or conditions;
C's 32 perturbed conditions are reported in full.

## 8. Limitations stated in advance

- Collings: n = 94, one centre (haemato-oncology), 2013-era devices, a single colour measure (EI), a whole-pipeline
  device shift; tabular, no images.
- Girija: the label caveat (§4 A, verbatim); continuous Hb unusable; images are crops with fill.
- Eyes-Defy: small (211), region and batch confounded (India 0.67 vs Italy 0.22 prevalence at Hb < 12.5; the Italy
  1-31 / 32-123 discontinuity, R7); the gate may pass on region signal (§4 A sensitivity).
- Natural shifts (A) mix device, population, prevalence, crop protocol and label instrument (Claim 2); A cannot
  attribute a failure to one of them.
- Equivalence conclusions hold only within the attainable precision (§6); the frozen model is held fixed in the
  bootstrap, so model-fitting uncertainty is not propagated into the target CIs.
- EM prior correction assumes pure label shift and a calibrated source posterior; a covariate shift violates it.
- C is a controlled image perturbation on one dataset (palpebral mask, WHO label), not a natural shift.

## 9. Deviations log

(Empty at freeze.)

- **2026-12-12, execution note E1 (no deviation in analysis).** The first STEP 5 attempt ran the analysis A feature
  extraction and analysis C at the same time (4 workers each). Claude Code stopped both for low system memory before
  either had written any output. Both were restarted sequentially with 2 workers each, after the PI freed memory. The
  worker count is not part of this registration and changes no analysis (the same seeds, folds, resamples and
  outputs). Analysis B had completed before the stop and was not re-run.
- **2026-12-12, execution note E2 (no deviation in any regime or verdict).** In analysis C, the Wald
  calibration-in-the-large fit diverged (|estimate| > 50 logits, up to ~1e14) in 89 of 660 seed × condition rows,
  all at strong colour perturbations where the deployed logits saturate (white balance, illuminant change, melanin,
  exposure). In every one of these rows the calibration-slope 95% CI also excludes 1, so "calibration fails" (§3, an
  OR rule) and the regime do not depend on the diverged estimate (88 rows R2, 1 R4). The T5 medians of
  calibration-in-the-large for those conditions are not interpretable and are flagged in the phase report; figure F4
  therefore plots the calibration slope (presentation only). Also: the README generator and an output-suppression fix
  (a denominator count < 10 is suppressed, hard constraint 5) were added after the code commit; neither changes an
  estimate. The analysis C and A runs used an execution-only RAM guard (commit `063cf2c`).
