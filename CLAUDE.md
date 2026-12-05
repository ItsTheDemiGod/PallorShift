# CLAUDE.md: PallorShift project memory

This is the only context carried between sessions. Read it fully before doing anything. Update it at the end of every phase.

## Project

- **Name:** PallorShift
- **Author:** Demian Sharwin Xaxa, B.Tech Artificial Intelligence and Machine Learning, Karunya Institute of Technology and
  Sciences, Coimbatore, India
- **Goal:** a journal publication.

## Research thesis

Pallor is the wrong channel. Colour is exactly the feature that melanin, ambient lighting and camera white-balance corrupt,
which is why non-invasive anaemia screening models fail across regions, devices and demographic groups. Structural and
morphological features encode the same physiology and should be far less corrupted by those nuisances. The fix for
cross-population failure is therefore not more data or a new body site, but changing which channel is read.

## The three claims under test

- **Claim 1: calibration transfers worse than discrimination.** Calibration transfers across sites and strata worse than
  discrimination does, and this has never been measured in this field. Almost all published work reports AUC, accuracy or
  sensitivity. Calibration is what a screening programme actually needs, because it determines triage decisions under
  scarce resources.
- **Claim 2: the label instrument is part of the domain.** Shift in anaemia screening decomposes into three components that
  the literature treats as one:
  - *covariate shift*: skin tone, device, lighting, operator;
  - *label shift*: capillary HemoCue vs venous HemoCue vs venous lab analyser;
  - *concept shift*: aetiology mix, altitude, and whether an imported haemoglobin threshold means the same thing in this
    population.
- **Claim 3: chromatic features carry the shift; structural features carry the physiology.** Testable by building matched
  chromatic-only, structural-only and combined models and comparing their degradation across shift axes.

## Why this is novel

A 2026 systematic review of 58 machine-learning studies on non-invasive anaemia diagnosis (Ghahroudi et al., *Health
Science Reports*) found that roughly 46% carry high risk of bias in the analysis domain, that only a limited subset
performed external validation, and that calibration is essentially never evaluated. It names device variation, lighting,
camera quality, imaging angle and skin tone as the open confounds. Every reviewed study reduces its images to colour
features.

The one large well-run study that does report calibration (Liao et al. 2026, *BioData Mining*, chest X-ray based anaemia
detection in Taiwan, n=305,793) recalibrates post hoc and separately on each validation set, so it never tests whether
calibration transfers.

## The specific published claim this project re-examines

Desai et al. 2026, "Smartphone-based Non-Invasive Classification of Anemia Severity using Deep Learning: A Cross-Sectional
Study in Rural India", report that accuracy held across lighting conditions, skin tones and smartphone types, on the basis
of discrimination metrics (overall Hb MAE 1.12 g/dL; any-anaemia sensitivity and specificity both 70%; severe-anaemia
sensitivity 90%, specificity 80%). This project tests whether that robustness also holds for calibration, and whether the
chromatic channel carries the fragility, using the dataset those authors released.

## Measurement background that motivates Claim 2

- WHO haemoglobin cutoffs descend from a 1968 expert group working from five studies of predominantly Caucasian European
  and North American populations, slightly modified in 2001 (Garcia-Casal et al. 2023, *Ann NY Acad Sci*).
- HemoCue on venous blood agrees with an automated analyser to within a 95% CI width under 3 g/L, but on single-drop
  capillary finger-prick blood the 95% CI width is 12 g/L or more even with trained personnel, with systematic per-device
  bias up to 4 g/L.
- Matched national surveys of the same country and period differed in anaemia prevalence by a median of 16 percentage
  points (range 1 to 31) purely from blood source and method.
- Locks et al. 2024, *Maternal & Child Nutrition*, measured both capillary HemoCue and venous cyanmethemoglobin in the same
  200 pregnant women in Eastern Maharashtra, India: first-trimester anaemia prevalence was 51.1% by capillary and 37.5% by
  venous, a 13.6 percentage point gap, with capillary running about 0.5 g/dL lower. Only 56% of anaemic women had
  concurrent iron deficiency, so anaemia and iron-deficiency anaemia are not interchangeable labels.

## Datasets

**Current reality (2026-12-05): SEWA is the project's sole dataset, and its access request is still pending.** There
is no external arm at present. CP-AnemiC was dropped (see below), and the tier-2 IEEE DataPort fallback depends on
resolving access. See the risk register.

### PRIMARY AND SOLE: SEWA Rural anaemia survey (access requested, under manual review as of 2026-12-05)

- Hugging Face: `sewa-rural-care/anemia-survey-dataset`. SEWA Rural hospital, Jhagadia, Bharuch district, rural tribal
  Gujarat, India.
- About 5,869 capture rows covering about 5,782 people, including 1,681 pregnant women and 711 with severe anaemia.
- Licence CC BY-NC 4.0 with a stricter Data Use Policy that governs.
- Gated: requires a Hugging Face account, approved access request, and read token (`HF_TOKEN` in `.env`, see
  `.env.example`).
- Stored as roughly 734 Parquet shards of about 8 participants each.
- Four image modalities per person: conjunctiva (lower eyelid), tongue, fingernails with fingers open, fingernails with
  fingers closed. Each image has an accompanying Camera2 settings record of 131 parameters.
- Also about 900 PPG JPEG frames per participant at 30 fps over about 30 seconds (roughly 650 GB in total; **excluded unless
  needed**).

Key columns known so far:

```
patient_uuid
image_conjunctiva, image_tongue, image_fingernails_open, image_fingernails_closed
camera_meta_conjunctiva, camera_meta_tongue, camera_meta_fingernails_open, camera_meta_fingernails_closed
survey_age, survey_gender, survey_pregnancy_status
survey_device_modal            (one of three Samsung phones: A14, A05, S24)
survey_light_intensity
survey_skin_tone_l, survey_skin_tone_b   (measured CIE L* and b*)
survey_nail_polish_or_henna
survey_eye / tongue / nail examination findings  (clinician pallor assessment)
survey_hemocue_venus_blood, survey_hemocue_capillary_blood
survey_data_collection_place
cbc_* (9 columns), incl. cbc_hgb_g_dl = ground-truth venous Hb from a Sysmex XN-550 analyser
hemoglobin_category            (normal / mild / moderate / severe, ADULT cutoffs only)
ppg_frame_count, ppg_frame_metadata
```

Known data quality issues to handle:

- 5,869 rows cover 5,782 people. Repeat field captures carry `_INDOOR_n` or `_OUTDOOR_n` suffixes; 29 people appear 3 or 4
  times. **Group by the ID before the suffix.** These repeats are valuable: they give within-person lighting shift.
- 516 rows (429 people) have no `survey_data_collection_place`; these are the field-representative group and their repeat
  captures include only the conjunctiva photo.
- 7 rows unusable: 4 lack lab Hb, 2 lack survey data, 1 has survey columns shifted by one position.
- Numeric columns are stored as strings in most shards and as numbers in 2 shards. Parse with `pd.to_numeric`.
- `hemoglobin_category` uses adult cutoffs only. Applying correct WHO cutoffs relabels 1,834 rows, 1,681 of them pregnant
  women, and trimester is not recorded. Anaemia labels for children must be recomputed from `cbc_hgb_g_dl` using WHO
  age-specific cutoffs.
- Reported capillary HemoCue MAE against lab Hb is about 0.52 g/dL.
- The dataset is large and will be processed **shard by shard, never loaded whole**, because available RAM varies by machine.

### DROPPED 2026-12-05: CP-AnemiC (Ghana; Mendeley DOI 10.17632/m53vz6b7fx)

**Not part of this project.** It was dropped after the Phase 1 audit, for three reasons:
1. **Withdrawn by its depositors.** Both Mendeley versions are marked "removed, requested by author" (the API returns
   451 "in moderation"). No reason is given, so consent or ethics grounds cannot be ruled out for photographs of
   children.
2. **The image-to-Hb link is broken.** There are only 485 distinct images for 710 IDs. 303 files are byte-identical in
   91 groups and 13 more are pixel-identical, and the IDs sharing an image disagree on Hb, age, sex or hospital. That
   makes 316 or more IDs unreliable. Deduplicating would drop prevalence from 59.7% to 43.0%, which is a biased remnant.
3. **The format is unusable.** The images are background-removed conjunctival crops (median 228x88 px) whose mask
   outline is the source authors' segmentation artefact. They carry no EXIF and no ICC profile, so there is no device,
   capture or exposure proxy and the structural features are not measurable.

Provenance: obtained during the author's earlier HemoSight project from Mendeley Data while the record was live
(under the licence shown at that time; exact download date not recorded); copied into `data/raw/` on 2026-12-05 at
17:37; both versions later withdrawn by the depositors ("Requested by author"). An independent third-party duplicate
audit (of v1, obtained on or before 2026-05-28; it publishes per-file SHA-256 digests and withholds per-child metadata) has
been **verified by the author** to exist and to agree, so the integrity finding is not novel to this project.

The raw files stay on disk, **untracked**, at `data/raw/CP-AnemiC dataset/` (`config.CP_ANEMIC_RAW`) only as the
evidence base for this decision. They **must not be redistributed, must not be used for modelling, and must not be cited
as a data source in any publication from this project.** Full record: `docs/phase_reports/phase1_cp_anemic_closeout.md`
(audit detail: `phase1_report.md`). Lesson carried forward: the dataset's HOSPITAL column made site grouping directly
possible, so it failed on integrity and format, not on design. Audit before modelling, always.

### TIER-2 FALLBACK for an external arm (contingent on IEEE DataPort access)

An Indian multimodal set on IEEE DataPort: 1,485 participants with left and right conjunctiva, left and right palm, and up
to 10 nail-bed images; lab Hb from 6.0 to 18.7 g/dL; 166 anaemic and 1,318 non-anaemic. IEEE DataPort access is not yet
resolved. If access comes through, it gets the same Phase 1-style integrity audit before any use.

## Hard constraints

1. **Existing datasets only.** No real-world or field data collection of any kind.
2. **SEWA images are identifiable patient photographs.** They must never be redistributed, re-uploaded, pasted into any
   chat, or committed to version control. All image processing stays local to the current machine. Only aggregate
   statistics, metrics and figures leave the project. (Treat the CP-AnemiC files on disk the same way.) Never display or describe
   individual images in a Claude session; work with aggregates.
3. Published outputs must cite every dataset actually used and its associated publication: currently SEWA only.
   CP-AnemiC is NOT cited as a data source (dropped, withdrawn).
4. The project is developed across multiple machines. No code may assume a specific GPU, VRAM size, RAM size, or absolute
   path.
5. Tracked outputs (`docs/`, `results/`, `logs/`) are aggregate-only: no participant identifiers, no per-participant
   rows. Statistics for any stratum with fewer than 10 participants are suppressed. Participant-level tables live only in
   `data/` (git-ignored).

### Code conventions that enforce the constraints

- All paths come from `src/pallorshift/config.py` (`PROJECT_ROOT` derived from `Path(__file__).resolve()`). Use
  `pathlib.Path` only; never string path concatenation, never absolute paths.
- Device via `config.get_device()` (CUDA if available, else CPU). Hardware via `utils.hardware.describe_hardware()`: detect
  and record, never assert.
- Process data incrementally (shards/batches); never assume large RAM.
- `.gitignore` excludes all of `data/` (except `.gitkeep`), all image/media, array/parquet/pickle formats and model weights.
  `results/figures`, `results/tables`, `results/metrics` are explicitly allowed (aggregate outputs only; never save patient
  images or crops there). Do not weaken `.gitignore`. Before every commit, check that no image or data file is staged.
- **Figures:** every figure is saved through `pallorshift.utils.figures.save_figure(fig, name, contains_imagery, dpi=300,
  formats=None)`; direct `savefig` calls are not permitted. `contains_imagery` is required (no default). True routes to
  `results/figures_private/` (`config.FIGURES_PRIVATE`, git-ignored, only `.gitkeep` tracked): use it for anything with
  patient image content (crops, segmentation overlays, vessel maps, heatmaps/attention maps over images, montages).
  False routes to `results/figures/`. Every save is logged to `logs/figure_saves.log` (timestamp, path, flag).
- **Pre-commit guard:** `scripts/check_no_private_data.py` inspects the STAGED files and blocks the commit if any is under
  `data/` or `results/figures_private/` (except `.gitkeep`), has an image/video/DICOM extension (jpg jpeg png tif tiff bmp
  webp gif mp4 avi mov dcm), an array/table/weight extension (parquet arrow h5 hdf5 npz npy pkl pt pth ckpt safetensors),
  case-insensitive, or is named `.env`. Installed as `.git/hooks/pre-commit` (calls the venv Python explicitly); a
  versioned copy is `scripts/pre-commit-hook.sh`. The hook does not travel with a clone: reinstall on every machine.
  The guard blocks PNG everywhere, including `results/figures/`, so `save_figure` writes non-imagery figures as **both
  .svg and .pdf by default and raises an error if .png is requested for them**. Imagery figures default to .png in the
  untracked private directory. Do not bypass the guard with `--no-verify`. `.gitignore` and the guard block the same
  image set, gif included.
- `RANDOM_SEED = 42` everywhere.

## Environment and hardware (LIVING SECTION)

This section records the machine the project is currently being developed on. It WILL change over the project's lifetime.
Whenever work resumes on a different machine, re-run `python scripts/verify_environment.py` (writes
`logs/phase0_environment.txt`) and **add a new dated entry below; do not overwrite old ones.**

Note: **NVIDIA RTX 50-series (Blackwell, compute capability 12.0 / sm_120) requires PyTorch cu128 or newer wheels.** CUDA
12.1 wheels lack sm_120 kernels and fail at the first GPU op with "no kernel image is available". `torch.cuda.is_available()`
returns True even then, so always verify with a real matmul (the verification script does this).

### Entry 2026-12-05: Phase 0 machine

| Item | Detected |
|---|---|
| OS | Windows 11 (10.0.26300) |
| Python | 3.12.4 via the `py` launcher (venv at `.venv`; plain `python` on this machine is the Microsoft Store placeholder) |
| CPU | AMD Ryzen 9 8940HX with Radeon Graphics, 32 logical cores |
| RAM | 15.22 GB |
| GPU | NVIDIA GeForce RTX 5070 Laptop GPU, 7.96 GB VRAM, compute capability 12.0 (sm_120, Blackwell) |
| NVIDIA driver | 596.13 (nvidia-smi reports driver CUDA 13.2) |
| PyTorch wheel | `torch 2.11.0+cu128`, `torchvision 0.26.0+cu128` from `https://download.pytorch.org/whl/cu128` |
| CUDA runtime (torch build) | 12.8; arch list sm_75, sm_80, sm_86, sm_90, sm_100, sm_120 |
| CUDA matmul verification | **PASSED** (512x512 on GPU, matches CPU result) |

Implications: about 8 GB VRAM and about 15 GB RAM on this machine, so batch sizes and shard processing must stay modest
here. Never hardcode these values; read them at runtime. (Phase 0.1 re-checked every value in this table against
`logs/phase0_environment.txt`, i.e. against detection, not assumption.)

### Planned second machine

A second machine with an **NVIDIA RTX 4060 Laptop GPU (Ada Lovelace, compute capability 8.9 / sm_89)** will be used later.
sm_89 is already covered by the installed cu128 wheels (arch list includes sm_80/sm_86/sm_90; sm_89 runs the sm_86 kernels
natively by binary compatibility within major version 8, and verification on that machine will confirm it). Add a new
dated entry for it when work moves there.

### Machine-switch checklist

1. Recreate the venv from scratch; **never copy `.venv` between machines.** `py -3.12 -m venv .venv`.
2. `pip install -r requirements-torch.txt` FIRST (it uses `--index-url` for cu128 only, so pip cannot fall back to a
   CPU-only torch), then `pip install -r requirements.txt` (no torch, no index directives).
3. `python scripts/verify_environment.py`; the CUDA matmul check must PASS. Add a dated entry above.
4. Reinstall the privacy pre-commit hook: `cp scripts/pre-commit-hook.sh .git/hooks/pre-commit`. Git hooks live in
   `.git/hooks`, which is **not** versioned and does **not** travel with a clone. Confirm it runs on a test commit.

Key library versions (full pins in `requirements.txt`): numpy 2.5.4, pandas 3.1.2, pyarrow 26.0.1, scipy 1.18.1,
scikit-learn 1.9.1, scikit-image 0.26.0, opencv-python 5.1.0.95, pillow 13.0.0, matplotlib 3.11.2, seaborn 0.13.2,
statsmodels 0.15.0, timm 1.0.31, tqdm 4.70.1, pyyaml 6.0.4, huggingface_hub 2.6.0, datasets 5.2.0, psutil 7.2.2,
pytest 9.2.0.

## Repository layout

```
CLAUDE.md  README.md  requirements-torch.txt  requirements.txt  .gitignore  .env.example
data/raw/{cp_anemic,sewa}  data/interim  data/processed      (git-ignored; never commit)
data/raw/CP-AnemiC dataset/             dropped dataset, kept untracked as audit evidence only
src/pallorshift/config.py               paths, RANDOM_SEED, ensure_dirs(), get_device()
src/pallorshift/utils/hardware.py       describe_hardware()
src/pallorshift/utils/figures.py        save_figure(): the only way to save a figure
src/pallorshift/data/hb_audit.py        describe_hb(), near_threshold(), granularity(): aggregate Hb audit (reuse for SEWA)
scripts/phase1_cp_anemic_audit.py, scripts/phase1b_cp_anemic_hb_audit.py   CP-AnemiC audit record (dataset dropped)
src/pallorshift/features/chromatic.py   Phase 2 (stub)
src/pallorshift/features/structural.py  Phase 3 (stub)
src/pallorshift/models/                 Phase 2+ (stub)
src/pallorshift/evaluation/synthetic.py      Phase 4: generators with known calibration ground truth
src/pallorshift/evaluation/calibration.py    Phase 4: calibration + discrimination metrics (MetricResult)
src/pallorshift/evaluation/bootstrap.py      Phase 4: bootstrap_ci, paired_bootstrap_difference (stratified option)
src/pallorshift/evaluation/recalibration.py  Phase 4: PlattScaling, TemperatureScaling, IsotonicCalibration
scripts/phase4_calibration_demo.py           Phase 4 figures + results/tables/phase4_*.csv (synthetic only)
src/pallorshift/evaluation/shift.py          Phase 5: regimes, transfer, attribution, net benefit, label noise, confounding, power
scripts/phase5_shift_demo.py                 Phase 5 figures + results/tables/phase5_*.csv incl. phase5_power.csv (synthetic only)
scripts/verify_environment.py           hardware + package + CUDA matmul check
scripts/check_no_private_data.py        pre-commit privacy guard (staged files only)
scripts/pre-commit-hook.sh              versioned copy of .git/hooks/pre-commit
results/{figures,tables,metrics}        aggregate outputs (committed)
results/figures_private                 patient-imagery figures (git-ignored; only .gitkeep tracked)
logs/  notebooks/  tests/  docs/phase_reports/
```

Scripts import the package via `sys.path` insertion of `src/` (no package install step yet).

## Project risk register

| # | Risk | Status | Mitigation |
|---|---|---|---|
| R3 (2026-12-05, Phase 5) | **Hb instrument confounded with stratum.** If capillary/venous HemoCue availability or type differs by device, collection place, field group, pregnancy or age, then capture-context shift and label-instrument shift are confounded and the Claim 3 comparison is contaminated at source. | Open | **Day one of SEWA access, before any modelling,** run `shift.confounding_check(df, stratum_cols, instrument_cols)` with stratum_cols = `survey_device_modal`, `survey_data_collection_place` (missing = field group), `survey_light_intensity` (quartile-banded), `survey_skin_tone_l` and `survey_skin_tone_b` (banded), `survey_gender`, `survey_pregnancy_status`, an age band from `survey_age`, and the indoor/outdoor repeat-capture flag; and instrument_cols = availability of `survey_hemocue_capillary_blood`, `survey_hemocue_venus_blood` and `cbc_hgb_g_dl` (missing = not measured), plus the paired differences capillary − lab and venous − lab (numeric: Kruskal-Wallis across strata). Publish only the aggregate summary (cells < 10 suppressed). Any pair flagged CONFOUNDED (p < 0.05 and Cramer's V >= 0.1) blocks attribution on that axis until the R2 bound is computed. |
| R2 (2026-12-05, Phase 4) | **Label-instrument error masquerades as model degradation.** On synthetic data, label measurement noise alone (sd 0.8, bias +0.5 on the label threshold) lowered AUROC from 0.801 to 0.776 and moved the calibration slope to 0.89 and the intercept to +0.45 with the model unchanged. In SEWA, strata measured with different Hb instruments (capillary vs venous HemoCue vs lab) would show apparent "shift" that is really label noise. | Open | Phase 5 evaluates against the lab-analyser label (`cbc_hgb_g_dl`) wherever it exists and never mixes instruments across the domains being compared. The Phase 6 label-instrument decomposition must be run before any degradation is attributed to covariate shift. `make_shift_pair(label_noise_sd, label_bias)` lets Phase 5 calibrate the expected size of this artefact. **Phase 5:** `shift.label_noise_attribution` (gold mode, lab Hb as gold) bounds it; synthetic capillary-like noise (bias +0.4, sd 0.8) alone cost 0.026 AUROC, +0.27 intercept and −0.13 slope. |
| R1 (2026-12-05) | The project depends on a single gated dataset (SEWA) whose access request is pending. There is no external arm since CP-AnemiC was dropped. | Open | All three claims are testable **within SEWA alone** across six measured shift axes: device (3 phones), lighting (measured intensity, plus indoor/outdoor repeat captures of the same person), skin tone (measured CIE L*/b*), capture context (collection place vs field), haemoglobin instrument (capillary HemoCue vs venous HemoCue vs Sysmex lab analyser), and demographics (age, sex, pregnancy). Phases 4 and 5 are built on synthetic data meanwhile, so no work is blocked. The IEEE DataPort set is the tier-2 external arm if its access resolves. If SEWA is refused, stop and re-plan with the author. |

## Calibration framework (Phase 4; `src/pallorshift/evaluation/`)

**The basis of Claim 1 (proven in `tests/test_calibration.py::test_monotone_distortion_invisible_to_auroc_but_not_to_calibration`).**
AUROC depends only on the ORDER of the scores, so it is exactly invariant under any strictly increasing transformation.
Calibration depends on score VALUES. A shift acting monotonically on scores (lighting or white balance on a colour
score) therefore leaves AUROC exactly unchanged while degrading calibration arbitrarily. On synthetic data: AUROC change
0.0 (bit-identical) across 3 distortion kinds x 3 strengths, while ECE rose from 0.004 to as much as 0.205 and the
slope fell from 1.0 to as low as 0.51.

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

**Caveat.** `paired_calibration_difference_test` conditions on the fitted models. With a 4,000-row source its size
reached 0.19 at target n = 800, so on real data refit both blocks on source bootstrap resamples (or use the
within-stratum reference) before reading Claim 3 evidence from it.

**Required order on real data:**
1. R3 confounding check (day one).
2. R2 label-noise bound in gold mode, with all metrics evaluated against lab Hb.
3. `attribute_shift` with per-stratum curves.
4. Claim 3 block comparison with source uncertainty propagated.
5. Net benefit alongside AUROC, restricted to adequately powered strata.

## Phase roadmap

**Reordered 2026-12-05 (Phase 1b).** Phases 4 and 5 (the calibration framework and the shift-evaluation protocols) are
built and unit-tested against **synthetic data with known ground truth** BEFORE any real dataset arrives. The reason is
that a calibration metric's correctness cannot be verified on real data, where the true calibration is unknown.
Phases 2 and 3 (chromatic and structural feature extraction) move to after SEWA access is granted. The order of work is
now 0, 1, 1b, 4, 5, then (SEWA access) 2, 3, 6, 7, 8. Phase numbers are kept as labels.


- **Phase 0 (DONE 2026-12-05):** project scaffolding, environment, CLAUDE.md. No data.
- **Phase 1 + 1b (DONE 2026-12-05): CP-AnemiC ingestion, audit and close-out. Result: dataset DROPPED**, so no split
  protocol was built for it. The general rule still stands for every dataset: split by participant first, and only ever
  augment within the training fold. (The CP-AnemiC authors augmented before splitting, which leaked copies of the same
  child across the split.)
- **NEXT: blocked on SEWA access.** On access: run the R3 confounding check first, then Phases 2 and 3. If access stays pending, the only remaining synthetic work is the Claim 3 test with source-model uncertainty propagated (refit both blocks on bootstrap resamples of the source), which Phase 5 identified as required.
- **Phase 2 (after SEWA access):** chromatic feature extraction module and baseline chromatic models.
- **Phase 3 (after SEWA access):** structural and morphological feature extraction module. Candidate features include conjunctival and nailfold
  vessel density and tortuosity, nail curvature as a koilonychia proxy, tongue papillary texture as an atrophic-glossitis
  proxy, and scleral structure. To be specified in that phase.
- **Phase 4 (DONE 2026-12-05, synthetic; see "Calibration framework" above):** calibration evaluation framework. Reliability curves, Brier score, scaled Brier score, expected and maximum
  calibration error, and calibration transfer measured as the degradation when a model calibrated on one stratum is
  applied to another without recalibration.
- **Phase 5 (DONE 2026-12-05 on synthetic data; see "Shift framework" above; applied to SEWA once access is granted, starting with the R3 day-one check):** shift evaluation framework. Leave-one-out protocols over each available shift axis: device, lighting,
  skin-tone band, capture context, haemoglobin instrument, age band, sex and pregnancy status.
- **Phase 6:** label-instrument decomposition on SEWA, using the three paired haemoglobin measurements to separate
  measurement error from model error.
- **Phase 7:** synthesis, figures, tables, manuscript.
- **Phase 8 (explicitly deferred; do not design until Phases 1 to 7 are complete):** a recommended screening pipeline
  derived from whatever the research actually found, framed as a usable protocol for a screening programme.

## Working protocol

- The project is built phase by phase in Claude Code, one phase per session.
- Each Claude Code session is cleared between phases, so every phase prompt is self-contained and CLAUDE.md is the only
  carried context.
- CLAUDE.md must be updated at the end of every phase with what was done, what was found, what changed, and anything that
  invalidates an earlier assumption. Phase reports go in `docs/phase_reports/`.
- Keep a dated changelog section at the bottom of CLAUDE.md.
- Random seed 42 everywhere. Record library versions for anything that affects numerical results.
- Git: remote `origin` = `https://github.com/ItsTheDemiGod/PallorShift.git` (added Phase 0.1 at the author's request).
  Everything pushed there is effectively public and permanent: the pre-commit guard must be installed before committing.

## Changelog

### 2026-12-05: Phase 0 (scaffolding and environment)

- Created project at `C:\PallorShift` with the folder structure above; module stubs carry docstrings only (no feature,
  model or metric logic).
- Implemented `config.py` (paths derived from file location, `RANDOM_SEED=42`, `ensure_dirs()`, `get_device()`) and
  `utils/hardware.py` (`describe_hardware()`; verified it works with the GPU hidden, `CUDA_VISIBLE_DEVICES=-1` gives CPU
  device and empty GPU list).
- Wrote privacy-first `.gitignore`, `.env.example` (HF_TOKEN), README, this file.
- Created `.venv` (Python 3.12.4). Installed `torch 2.11.0+cu128` / `torchvision 0.26.0+cu128` (cu128 index, first choice,
  succeeded). CUDA matmul verification PASSED on RTX 5070 Laptop GPU (sm_120). Full pins in `requirements.txt`, which
  carries `--extra-index-url` for the cu128 wheels.
- Added `scripts/verify_environment.py`; output saved to `logs/phase0_environment.txt`.
- Initialised local git repository with one initial commit. No remote.
- No dataset downloaded or processed.

### 2026-12-05: Phase 0.1 (hardening patch and GitHub remote)

- Hardware record: checked every value against detection (`logs/phase0_environment.txt`); they already matched. Recorded
  Python as run through the `py` launcher, made the OS string simpler, and added notes on the planned RTX 4060 (sm_89)
  machine and a machine-switch checklist (rebuild the venv each time, never copy it).
- Private figures: added `results/figures_private/` (git-ignored, only `.gitkeep` tracked) and `config.FIGURES_PRIVATE`,
  which is also in `ensure_dirs()`. Added `utils/figures.py` with `save_figure(..., contains_imagery)`, now the only allowed
  way to save a figure. It routes imagery to the private directory and logs each save to `logs/figure_saves.log`.
- Pre-commit guard: added `scripts/check_no_private_data.py` and installed it as `.git/hooks/pre-commit`, which runs the
  venv Python explicitly; a versioned copy lives at `scripts/pre-commit-hook.sh`. Tested both ways: a staged text file
  passed, and a force-staged `results/figures_private/test_dummy.png` was blocked. **Reinstall the hook on every machine;
  it does not travel with a clone.** The guard blocks PNG everywhere, so any aggregate figure that is committed has to be
  SVG or PDF.
- Requirements split: `requirements-torch.txt` holds torch/torchvision +cu128 behind `--index-url`, and
  `requirements.txt` holds everything else with no index directives. Install order: torch file, then requirements, then
  `verify_environment.py`.
- Git remote `origin` added (https://github.com/ItsTheDemiGod/PallorShift.git) and `main` pushed with upstream tracking.
  This replaces the earlier "no remote" rule.

### 2026-12-05: Phase 1 (CP-AnemiC ingestion and audit)

- Task 0 fixes: `save_figure` now defaults to svg+pdf for non-imagery figures and refuses png for them; `*.gif` and `*.GIF`
  added to `.gitignore`.
- Added `config.CP_ANEMIC_RAW` (the data was extracted to `data/raw/CP-AnemiC dataset/`) and
  `scripts/phase1_cp_anemic_audit.py`. Added `openpyxl==3.1.5` and `et_xmlfile==2.0.0` to `requirements.txt` (pandas
  needs them to read the xlsx).
- Raw was verified unmodified: the fingerprint was identical before and after the run.
- Findings (see the CP-AnemiC section and `docs/phase_reports/phase1_report.md`): the dataset has been withdrawn by its
  authors; the images are ROI crops; there are 485 distinct images for 710 IDs because images are duplicated across
  children with different Hb, sex and hospital; an explicit hospital column exists; there is no EXIF or ICC data.
- **Invalidated assumptions:** "CP-AnemiC is open access" (it is withdrawn); "full images allow structural features"
  (crops only); "EXIF can proxy device or session" (no EXIF); "710 independent participant images" (485 distinct).
- No model, no feature extraction, no augmentation. The split protocol is deferred until the author decides whether
  CP-AnemiC stays in the project.

### 2026-12-05: Phase 1b (CP-AnemiC close-out)

- **Decision: CP-AnemiC DROPPED** (withdrawn by its depositors; image-to-Hb link broken by cross-participant duplicates;
  background-removed crops with no EXIF). Record: `docs/phase_reports/phase1_cp_anemic_closeout.md`.
- Sanitised tracked outputs before their first commit. The participant rows were removed from `phase1_raw_inventory.txt`
  (structure only now). ID lists were removed from `logs/phase1_audit_summary.json`. Clinical statistics for strata
  under 10 are suppressed in the site and mtime tables, and resolutions are binned. The audit script now produces only
  aggregate tracked outputs. Added the small-cell rule as hard constraint 5.
- Hb and label audit (`scripts/phase1b_cp_anemic_hb_audit.py`, reusable helpers in `src/pallorshift/data/hb_audit.py`,
  tests in `tests/test_hb_audit.py`). Full cohort: n=710, prevalence 59.7%, 94 (13.2%) within 0.5 g/dL of 11. Hb is
  recorded at 0.1 g/dL with no 0.5 heaping. Deduplicated (n=398): prevalence 43.0% (-16.8 pp); 40% of anaemic and 79%
  of non-anaemic records retained.
- The SHA-256 manifest of the raw copy is in `data/interim/` (untracked); its digest is in the close-out report.
- CLAUDE.md: CP-AnemiC section rewritten as DROPPED; SEWA is the sole dataset; IEEE DataPort is the tier-2 external arm;
  added the risk register (R1); reordered the roadmap so Phases 4 and 5 come next on synthetic data. Hard constraint 3
  now says cite SEWA only.
- No model, feature extraction, augmentation or split protocol.

### 2026-12-05: Phase 4 (calibration framework on synthetic data)

- Task 0 record fixes:
  - CP-AnemiC provenance updated: obtained during the HemoSight project while the record was live, exact download date
    not recorded, copied into the project on 2026-12-05 at 17:37, later withdrawn.
  - The third-party duplicate audit is now marked verified by the author.
  - The Hb audit module's real path is `src/pallorshift/data/hb_audit.py` (tracked, not under the top-level `data/`);
    nothing moved.
- Added `config.MIN_CELL = 10` and `evaluation/{synthetic,calibration,bootstrap,recalibration}.py`. Tests:
  `tests/test_synthetic.py` and `tests/test_calibration.py`; all 81 project tests pass. No new packages.
- Proved the Claim 1 basis (AUROC exactly invariant, calibration degraded) and recovered the injected intercept and slope
  within 0.62 SE (n = 50,000). The Wald CIs reach nominal coverage.
- **Findings that refine the brief:**
  - Equal-mass ECE is not uniformly better than equal-width.
  - ACE is redundant with equal-mass ECE for binary outcomes.
  - Binned signed error telescopes to mean(p) - mean(y).
  - The slope-fixed intercept and O/E are prevalence-dependent under slope error, whereas the joint (a, b) pair is
    invariant. This makes (a, b) the primary cross-domain metric.
  - Label measurement noise alone lowers AUROC and miscalibrates (new risk R2).
- Figures (`results/figures/phase4_*.svg|pdf`, all synthetic) and tables (`results/tables/phase4_*.csv`). Figure 2 is
  drawn as small multiples instead of a dual axis.

### 2026-12-05: Phase 5 (shift evaluation framework on synthetic data)

- `synthetic.py`:
  - Added `StratumSpec`, `fragile_transform`, `make_stratified_cohort` and `make_confounded_cohort`.
  - Class resampling moved into `_resample_by_class`; `make_shift_pair` output is byte-identical (hash checked).
- `evaluation/shift.py` (replaced the stub): the regimes, transfer (A/B/C), attribution, net benefit, label-noise,
  confounding and power API recorded in the "Shift framework" section above.
- Tests: `tests/test_shift.py` (19); the full suite of 100 passes. No new packages; joblib (a scikit-learn dependency)
  parallelises the power grid.
- Figures: `results/figures/phase5_{regimes,calibration_curves,decision_curves,attribution,power}.svg|pdf`.
  Tables: `results/tables/phase5_*.csv`, including `phase5_power.csv` and `phase5_power_min_n.csv`. All synthetic.
- **Findings that change the plan:**
  - The pooled split hides calibration failure through aggregation of opposite per-stratum errors, not through the
    split itself.
  - A pure slope error costs about zero net benefit near the source mean risk, so the intercept (prevalence or label)
    component dominates screening harm.
  - The fixed-model paired block test is anti-conservative with a realistic source size: Claim 3 needs source-refit
    uncertainty.
  - High-frequency non-linear distortion is averaged away by feature noise.
  - At least 10 events per class are needed for valid calibration tests.
  - SEWA must be analysed one axis at a time; crossed cells are underpowered.
- New risk R3 (instrument-by-stratum confounding) with the exact day-one cross-tabulations; R2 updated.
