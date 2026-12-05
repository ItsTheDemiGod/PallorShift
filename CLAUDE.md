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

### PRIMARY: SEWA Rural anaemia survey (access requested, under manual review as of 2026-12-05)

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

### EXTERNAL ARM: CP-AnemiC (open access, no gate)

- Mendeley Data, DOI `10.17632/m53vz6b7fx` (version 2 published 2026-09-10; version 1 2023-03-02).
- 710 children aged 6 to 59 months from 10 hospitals in Ghana (7 district, 2 regional, 1 tertiary), collected January to
  June 2022.
- 424 anaemic and 286 non-anaemic at the WHO threshold of Hb < 11 g/dL. 306 female, 404 male; mean age about 31.6 months.
- Captured on Samsung Galaxy Tab A7 tablets at 12 MP in ambient natural light with flash disabled, via Kobo Collect.
- Includes Hb, age and gender.
- Related Mendeley datasets from the same group: palpable palm (DOI `10.17632/ccr8cm22vz`) and fingernails
  (DOI `10.17632/2xx4j3kjg2`).

### FALLBACK if SEWA access is refused (tier 2 only)

An Indian multimodal set on IEEE DataPort: 1,485 participants with left and right conjunctiva, left and right palm, and up
to 10 nail-bed images, lab Hb from 6.0 to 18.7 g/dL, 166 anaemic and 1,318 non-anaemic. IEEE DataPort access is currently
a problem, so this is tier 2 only.

## Hard constraints

1. **Existing datasets only.** No real-world or field data collection of any kind.
2. **SEWA images are identifiable patient photographs.** They must never be redistributed, re-uploaded, pasted into any
   chat, or committed to version control. All image processing stays local to the current machine. Only aggregate
   statistics, metrics and figures leave the project. (Treat CP-AnemiC images the same way.) Never display or describe
   individual images in a Claude session; work with aggregates.
3. Published outputs must cite both datasets and their associated publications.
4. The project is developed across multiple machines. No code may assume a specific GPU, VRAM size, RAM size, or absolute
   path.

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
  formats=("png",))`; direct `savefig` calls are not permitted. `contains_imagery` is required (no default). True routes to
  `results/figures_private/` (`config.FIGURES_PRIVATE`, git-ignored, only `.gitkeep` tracked): use it for anything with
  patient image content (crops, segmentation overlays, vessel maps, heatmaps/attention maps over images, montages).
  False routes to `results/figures/`. Every save is logged to `logs/figure_saves.log` (timestamp, path, flag).
- **Pre-commit guard:** `scripts/check_no_private_data.py` inspects the STAGED files and blocks the commit if any is under
  `data/` or `results/figures_private/` (except `.gitkeep`), has an image/video/DICOM extension (jpg jpeg png tif tiff bmp
  webp gif mp4 avi mov dcm), an array/table/weight extension (parquet arrow h5 hdf5 npz npy pkl pt pth ckpt safetensors),
  case-insensitive, or is named `.env`. Installed as `.git/hooks/pre-commit` (calls the venv Python explicitly); a
  versioned copy is `scripts/pre-commit-hook.sh`. The hook does not travel with a clone: reinstall on every machine.
  **Consequence:** the guard blocks PNG everywhere, including `results/figures/`. Aggregate figures meant for git must be
  saved as `formats=("svg",)` or `("pdf",)`; PNGs stay local. Do not bypass with `--no-verify`.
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
src/pallorshift/config.py               paths, RANDOM_SEED, ensure_dirs(), get_device()
src/pallorshift/utils/hardware.py       describe_hardware()
src/pallorshift/utils/figures.py        save_figure(): the only way to save a figure
src/pallorshift/data/                   ingestion, audit, splits (Phase 1+)
src/pallorshift/features/chromatic.py   Phase 2 (stub)
src/pallorshift/features/structural.py  Phase 3 (stub)
src/pallorshift/models/                 Phase 2+ (stub)
src/pallorshift/evaluation/calibration.py  Phase 4 (stub)
src/pallorshift/evaluation/shift.py        Phase 5 (stub)
scripts/verify_environment.py           hardware + package + CUDA matmul check
scripts/check_no_private_data.py        pre-commit privacy guard (staged files only)
scripts/pre-commit-hook.sh              versioned copy of .git/hooks/pre-commit
results/{figures,tables,metrics}        aggregate outputs (committed)
results/figures_private                 patient-imagery figures (git-ignored; only .gitkeep tracked)
logs/  notebooks/  tests/  docs/phase_reports/
```

Scripts import the package via `sys.path` insertion of `src/` (no package install step yet).

## Phase roadmap

- **Phase 0 (DONE 2026-12-05):** project scaffolding, environment, CLAUDE.md. No data.
- **Phase 1: CP-AnemiC ingestion and audit.** Download, verify integrity, build a tidy participant-level table, document
  what site/hospital identifiers are actually present, and establish a leakage-free split protocol. **Critical:** the
  original CP-AnemiC authors augmented images BEFORE splitting train/test, which leaks augmented copies of the same child
  across the split and is why they report 99.12% accuracy. This project must split by participant first and only ever
  augment within the training fold.
- **Phase 2:** chromatic feature extraction module and baseline chromatic models.
- **Phase 3:** structural and morphological feature extraction module. Candidate features include conjunctival and nailfold
  vessel density and tortuosity, nail curvature as a koilonychia proxy, tongue papillary texture as an atrophic-glossitis
  proxy, and scleral structure. To be specified in that phase.
- **Phase 4:** calibration evaluation framework. Reliability curves, Brier score, scaled Brier score, expected and maximum
  calibration error, and calibration transfer measured as the degradation when a model calibrated on one stratum is
  applied to another without recalibration.
- **Phase 5:** shift evaluation framework. Leave-one-out protocols over each available shift axis: device, lighting,
  skin-tone band, capture context, age band, sex, pregnancy status, and hospital for CP-AnemiC.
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
