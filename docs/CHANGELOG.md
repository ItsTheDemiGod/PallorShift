<!-- The dated project changelog. -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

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
    uncertainty. **RESOLVED in Phase 5b** (bootstrap-refit test of record); the size first reported (0.19) was one
    source draw, and the average is about 0.07-0.09.
  - High-frequency non-linear distortion is averaged away by feature noise.
  - At least 10 events per class are needed for valid calibration tests.
  - SEWA must be analysed one axis at a time; crossed cells are underpowered.
- New risk R3 (instrument-by-stratum confounding) with the exact day-one cross-tabulations; R2 updated.

### 2026-12-06: Phase 5b (Claim 3 test correction; analysis plan v1)

- Synthetic only; no dataset read. Record: `docs/phase_reports/phase5b_test_correction.md`. Plan:
  `docs/analysis_plan_v1.md`, completed and committed before any SEWA data was seen.
- Code:
  - `shift.py`: `GroupSampler` (stratified participant-level bootstrap), `block_robustness_test` (both blocks
    refitted per resample; target resampled; held-out participants excluded from training), `block_test_replicate`,
    and `fdr_bh`. `BLOCK_STATS` also carries the evaluated candidates `d_slope_sq_departure`, `d_ici` and `d_wald`.
  - `synthetic.StratumSpec` gained `distort_robust` and `robust_scale`, for the Null B and Null C cohorts.
- Scripts: `phase5b_block_test_validation.py`, `phase5b_statistic_comparison.py` (resumable) and
  `phase5b_sewa_size_power.py` (8 workers, incremental writes).
- Tables: `results/tables/phase5b_*.csv`. Figures: `results/figures/phase5b_statistic_size`,
  `phase5b_statistic_power` and `phase5b_power_vs_target_size` (svg+pdf).
- Tests: `tests/test_block_test.py`, with thresholds from binomial 0.1% tails of the study rates: Null A ≤ 0.03/100,
  Null B ≤ 0.115/200, power ≥ 0.445/200. Plus the squared-identity test. Suite: 112 pass (100 earlier + 12 in `test_block_test.py`: the 8 functions
  of the earlier draft became 10, the size test having been split into Null A and Null B and the squared-identity test
  added, and the BH test has 3 parametrised cases).
- **Findings and corrections:**
  - The Phase 5 "size 0.19" was ONE source draw. The average is 0.092 (prevalence 0.3) and 0.074 (0.5): the old test
    roughly doubles the nominal rate. Its error rate also depends on which source was drawn. Corrected in the Phase 5
    report, the docstrings and this file.
  - Test of record: the |b − 1| difference, unchanged after comparison with (b − 1)² (identical by construction), the
    ICI difference (no gain) and the joint Wald difference (disqualified: direction-biased).
  - Null A conservatism is a coin-flip sign, not a kink effect (corrected diagnosis).
  - Power: slope 0.7 is detectable at about 0.75-0.79 in the largest SEWA strata. Slope 0.85 is not detectable in
    SEWA, and with 4,000 training rows not at any target size. A non-significant Claim 3 is pre-declared INCONCLUSIVE
    (new risk R4).
- **Invalidated:** "the fixed-model test has size 0.19" (it is about 0.07-0.09 on average); "Null A conservatism comes
  from the non-differentiable |·|"; "SEWA supports slope-departure tests down to 0.7" for Claim 3 block DIFFERENCES
  (that Phase 5 statement concerned single-model slope departures; the block difference needs about 1,900 rows for
  about 0.79 power).

### 2026-12-08: Phase 2 (multi-dataset redesign; inclusion protocol; Eyes-Defy and Girija audit)

- **Redesign recorded.** PallorShift is now a multi-dataset transportability benchmark with calibration as the primary
  endpoint; leave-one-dataset-out on the unchanged Phase 5 harness. Claims revised (Project section; plan v2 section 2).
- **Task 1:** `docs/dataset_inclusion_protocol_v1.md` written and committed (`7a00aeb`, 22:20) BEFORE the audit first
  touched the data (22:26). The file was found deleted from the working tree at the start of the audit session
  (cause unknown) and was restored from that commit unchanged. Part B (screening outcome) was added after the audit; Part A untouched.
- **Task 2 audit** (`scripts/phase2_dual_dataset_audit.py`; raw fingerprint identical before and after):
  - Eyes-Defy: live, CC BY 4.0; 218 intact 12 MP eye photos (Samsung S6 + magnifier + LED, full EXIF); 3 mask kinds,
    pixel-exact cut-outs (30 participants with a misaligned mask; 187 PNGs with a corrupt iCCP CRC, decodable); no
    cross-participant duplicates; Hb 0.1 g/dL resolution, WHO prevalence 41.9% (India 71.6%, Italy 18.9%).
  - Girija: metadata = `id`, `HbValue`, class only (no age, sex, device: no within-dataset axis); NO prediction
    columns exist; 1,479 participants (IDs 1-1,482 with 3 gaps; not 1,485); class = Hb < 12.5 (donor cut); 71% of Hb
    exactly 13.0; 355 groups of byte-identical photos shared across 72 participants (25 conflicting class); conjunctiva
    images pre-cropped (median 504x273, 42% black fill), no EXIF; 19 zero-byte files; record page "Access denied".
- **Task 3:** conjunctiva is the only common site. JPEG re-encoding and resampling move colour statistics ≤ 0.04
  between-image SD; crop fill, illumination hardware and pixel scale are the real threats (new risk R5).
- **Task 4:** participant tables, issues lists, combined harness-shaped table (`stratum`, `y_gold`, `participant_id`)
  and 5-fold participant-grouped splits in `data/processed/` (git-ignored). Augmentation only within training folds.
- **Task 5:** power at real sizes (`scripts/phase2_power_real_sizes.py`): Claim 3 untestable everywhere (best 0.268 at
  slope 0.7); Claim 1 powered for large effects (R4 updated).
- **Task 6 verdicts:** Eyes-Defy INCLUDED WITH RESTRICTIONS; Girija EXCLUDED (criteria 1, 3; 4 unverified). Plan v2
  (`docs/analysis_plan_v2.md`) with a deviations log vs v1. New risks R5 (harmonisation) and R6 (public-dataset
  integrity); R1 revised.
- **Invalidated:** "Girija is a 1,485-participant external arm with lab Hb" (1,479; Hb heaped; duplicates);
  "Girija's metadata may provide internal strata" (it has none); "Girija's automated predictions allow a third-party
  calibration check" (none exist); "the 1,900-at-prevalence-0.3 Claim 3 power transfers" (it does not).
- Not done: `docs/phase_reports/phase5c_efficiency.md`, listed in the phase prompt, does not exist in the repository;
  nothing from it was used. (Phase 5c was planned but never run; it is parked. Confirmed Phase 3.) Montages were saved privately but not viewed (hard constraint 2).

### 2026-12-09: Phase 3 (repairs, chromatic feature extractor, three Girija diagnostics)

- **Task 1:** read Islomova, Nishanova and Qodirov's public records (Zenodo 24528767 incl. the code zip, and
  24628403). AUROC-centred; no calibration anywhere; null simulation is discrimination-only; Eyes-Defy used with
  pooled vs within-site CV, no transfer. New section "Related work and positioning": Claim 1's calibration statement
  is not pre-empted, but it is so far synthetic; the site/batch shortcut and the Italy 1-31 batch are theirs first.
- **Task 2:** `src/pallorshift/data/repairs.py`, `scripts/phase3_repairs.py`, `docs/repair_log.md`. Raw fingerprint
  unchanged. Eyes-Defy: 187 iCCP files decoded, 644/644 pixel-identical to OpenCV (3 masks are 16-bit); 0 masks
  excluded (the Phase 2 "30 misaligned" are an edge-blending artefact of the Italy 1-31 white-background batch);
  1 missing Hb. Girija: 19 zero-byte files; 72 duplicate IDs dropped (1,428 → 1,366 with conjunctiva; prevalence
  +0.39 pp); fill mask validated on all 2,845 images; labels at 12.0/12.5/13.0.
- **Task 3:** `src/pallorshift/features/chromatic.py` (191 features; mask required; family map). Extracted for
  Eyes-Defy (3 mask kinds, photo pixels) and Girija (tissue and fill). No model on Eyes-Defy.
- **Tasks 4-6** (`scripts/phase3_girija_diagnostics.py`; tables `results/tables/phase3_exp*.csv`; figures
  `phase3_girija_prevalence_cliff`, `phase3_girija_diagnostics`): see "Phase 3 findings".
- Tests: `tests/test_chromatic.py` (8, incl. 4 parametrised mask cases) and `tests/test_repairs.py` (9).
- **Invalidated:** "30 Eyes-Defy participants have misaligned masks" (metric artefact; all align); "Girija
  deduplication will bias prevalence like CP-AnemiC" (+0.39 pp); "within Italy, Eyes-Defy labels are independent of
  capture batch" (they are not: R7); "Eyes-Defy cut-out pixels can stand in for the photo" (one participant's 16-bit
  cut-outs are ~67 grey levels off).
- New risk R7; R5 updated with the shortcut evidence. Phase 5c remains parked.

### 2026-12-09: Phase 4 (perturbation) (commitments, amendment v2.1, Claim 1 perturbation experiment, transfer pilot)

- Name clash: this is "Phase 4 (perturbation)", not the 2026-12-05 Phase 4 calibration framework.
- **Task 1:** `docs/PROJECT_COMMITMENTS.md` (author-supplied text, verbatim) and an adherence log. The working protocol
  now requires every phase report to end with an adherence section.
- **Task 2:** `docs/analysis_plan_v2.1_amendment.md`: chromatic freeze at `3a8b87e`; Italy pooled plus a sensitivity
  analysis at the observed discontinuity (Islomova cited); the transfer framed as mechanism only; the perturbation and
  pilot designs pre-specified with decision rules.
- **Commits:** TWO, by the author's approval. `01acce1` (13:15) holds the commitments, the amendment and the
  label-blind magnitude calibration, before the first model fit (13:32). The second commit holds everything else.
- **Task 3:** `features/perturbations.py` (8 perturbations, identity at 0, deterministic, masks transformed with the
  geometric controls); `tests/test_perturbations.py` (25).
  - Magnitudes are calibrated from tissue-masked Phase 3 statistics. Phase 2's whole-image ones are fill-dominated:
    a declared deviation.
  - Melanin is calibrated on L* because ITA is unstable on conjunctiva.
- **Tasks 4-5:** see "Phase 4 (perturbation) findings".
- Tables: `results/tables/phase4p_*.csv`. Figures: `results/figures/phase4p_*.svg|pdf`.
- **Invalidated:**
  - "Lighting and white balance act monotonically on a colour score, so AUROC is blind to them" (false for strong
    image-level shift with this feature set);
  - "The India → Italy pilot can test whether discrimination holds" (the source model has none at n = 95);
  - "Geometric controls are colour-neutral" (not on tight pre-cropped data).
- **Bugs fixed and declared:** the calibration bracket at full clipping; the Spearman 0.9 floating-point verdict bug
  (no verdict changed); the pilot MDE first taken from a degenerate joint intercept.
- **Open:** the Claim 1 decision (C1) and the A4 literature search.

### 2026-12-09: Commitments Amendment 1 (documentation only)

- `docs/PROJECT_COMMITMENTS.md`: added **A8** (scope is the three claims; side questions go to "Parked questions"),
  **B10** (analysis proceeds on the data available), **B11** (dataset limitations stated adjacent to each result,
  with direction or "unknown"), **B12** (a limitation does not substitute for a result the data cannot support), on
  instruction of the principal investigator. Existing items unchanged; revision line added.
- CLAUDE.md: new "Parked questions" section (Phase 5c efficiency; Girija record correspondence), cross-referenced from
  the roadmap; commitment pointers updated to A1-A8, B1-B12. No analysis run; nothing under results/, data/ or src/
  touched.

### 2026-12-09: Phase 6 (prior art search; A4 discharge; Claim 1b registered)

- Documentation only: no model fitted; `data/` and `results/` untouched. Record: `docs/prior_art_v1.md` (search
  record S1, 46 verified citations + 34 further PubMed-verified anaemia records in the S2c screen, 12 UNVERIFIED /
  DO NOT CITE, F1-F10 verdicts, novelty per claim, consequences, venues, adherence).
- **Verdicts:** ESTABLISHED F1 (AUROC monotone invariance), F2 (ECE prevalence dependence), F3 (pooled calibration
  hides opposite subgroup errors), F7 (strong shift breaks ranking and calibration), F9 (images encode acquisition
  better than pathology). PARTIALLY ESTABLISHED F4 (leakage: the calibration half not found), F5, F6 (prior
  correction established; natural cross-site imaging decomposition not found), F8 (both regimes published; boundary
  not mapped). NOVEL AS FAR AS SEARCHED F10 (Claim 3; untested).
- **Claim 1's contribution has shrunk:** its framing is standard clinical-prediction validation (ABCD); the novel part
  is the measurement in surface-image anaemia screening, where 0 of 26 full-text studies screened assess probability
  calibration (agrees with Ghahroudi et al. 2026, now verified).
- **C1 decision recorded** (Claim 1 unchanged; Claim 1b added, registered, untested, data-derived). Roadmap: Phase 7
  = Claim 1b; Phase 8 = structural extractor + Claim 3; the former Phases 6-8 are renamed by content.
- **Corrections (A7):** Desai et al. 2026 UNVERIFIED (no primary record found); the Liao 2026 "separately on each
  validation set" wording is unconfirmed; Garcia-Casal 2023 and the HemoCue/survey figures in "Measurement
  background" are unverified (U4, U5). Locks 2024 figures and Hong et al. (Biophotonics Discovery 2025, no
  calibration) confirmed. Islomova et al.: still under review; a v1.0.0 Zenodo record (10.5281/zenodo.24330157,
  18 Nov 2026) exists alongside v2/v3.
- **A4:** discharged for claim-writing in the searched areas; residuals: U2/U3 unretrieved, V30/V46 not read,
  IEEE/ACM/Scopus/WoS not searched directly; reopened for every new claim.

### 2026-12-09: Phase 7 (targeted prior art on the score-displacement decomposition; Claim 1b registered; Phases 7-13 sequenced)

- Documentation only: no model fitted; `data/` and `results/` untouched. Record: `docs/prior_art_v2_decomposition.md`
  (8 areas; 43 verified citations; 9 unverified / DO NOT CITE; Desai not re-attempted on PI instruction).
- **Gate verdict: ADJACENT, close to TAKEN on the quantitative core.** Jung et al. 2017 (Thm 4.1) already gives AUC
  under added score noise as a function of the noise / within-class variance ratio; Vergouwe 2010 and Nieboer 2016
  already split linear-predictor validation into case mix vs coefficients; label-free estimators exist for accuracy,
  confusion counts and calibration error, and label-free calibration repair exists in medical imaging (Roschewitz
  2023), but no surveyed family distinguishes ranking failure from calibration failure. Ours: the paired per-image
  decomposition used to classify a shift in advance and to predict ΔAUROC and (a, b) jointly.
- **Limitation found (A3):** the predictor needs paired clean/perturbed images of the same subject, so it is a
  pre-deployment stress test, not a deployment monitor; natural-shift validation is distribution-level only.
- Smaller ideas: 5a ECE identifiability ADJACENT (estimator bias and consistency theory exist; inversion from a reported
  ECE not found); 5b site-vs-pathology score variance ADJACENT bordering TAKEN (use Spisak's partial confounder test);
  5c structural invariance classes ADJACENT (colour-invariance theory; topological features less
  perturbation-sensitive than texture in MRI, Kim 2019).
- **PI decision recorded:** five lines of enquiry approved as Phases 7-13 (see roadmap) with the claim mapping. Claim
  1b placeholder replaced by the registered wording (data-derived, untested; confirmatory test Phase 10, out-of-battery
  perturbations). The Phase 6 Spearman-rho candidate is superseded (A7: replaced, not an error).
- A4 discharged for Claim 1b; residuals: v1 U2/U3 unretrieved; IEEE/ACM/Scopus/OpenReview not searched directly.

### 2026-12-09: Phase 7.1 (source verification; Jung theorem; persistent homology correction; record corrections)

- Documentation only: no model fitted, no statistic computed on project data; `data/` and `results/` untouched.
  Record: `docs/source_verification_v1.md`. pypdf 7.3.1 installed and pinned (PDF extraction now works).
- **Jung et al. 2017 Thm 4.1 read in full: APPLIES WITH CONDITIONS.** Exact population result under binormal,
  equal-variance clean scores and Gaussian, zero-mean, additive noise independent of score, class and instance (the
  three independences are implicit in the proof). Phase 8 checks C1-C9. **Erratum:** the registered P1 must use
  γ_eff = γ̂/(1+β)²; P2 made precise (b = 1/((1+β)(1+γ_eff)), a = μ̄·γ_eff/(1+γ_eff) − α·b).
- Full text read: Vergouwe 2010 (its case-mix-corrected c is a label-free predicted c under "model still correct":
  the closest precedent to P1), Nieboer 2016, Spisak 2022 (exact procedure recorded), Roschewitz 2023 (UPA assumes
  AUROC is preserved and tests nothing about it), ATC/DoC/AoL/AutoEval (accuracy only), Popordanoska/Park
  (calibration only), Kim 2019 (perturbations geometric/noise, NOT photometric), Geusebroek 2001 and Gevers 1999
  (H/C/W/N/E and rgb/c/l/m classes, each conditional on opaque dichromatic materials and linear sensors), Ovadia 2019
  (Phase 6 record confirmed), Hendrycks & Dietterich 2019 (no calibration metric; probabilities avoided explicitly).
- **Moved to verified (5):** Calibration Transfer Gap (Research Square preprint, 10.21203/rs.3.rs-11014477/v1);
  Rahat et al. 2026 retinal calibration (Discover AI 6:1549, 10.1007/s44163-026-02520-5: external AUC fell 0.997 ->
  0.665, so BOTH ranking and calibration failed; the earlier snippet claiming AUROC held was false and was never
  cited); TCE (PMLR v216); Hendrycks body; LaSCal (NeurIPS 37). Garcia-Casal still unverified. Desai not attempted.
- **Persistent homology:** proved that a strictly increasing map of the filtration function preserves pairing and
  threshold-free counts but not lifetimes, fixed-threshold counts, or anything after resampling, smoothing,
  quantisation or channel combination. Claim 3 stratification now three tiers (Claim 3 section).
- **Record corrections (Part 5):** (1) Phase 9 no longer "doubles as validation" of the decomposition (PI
  retraction; Phase 10 alone confirmatory); (2) hard constraint 6, paired images / stress test, never a monitor;
  (3) attribution of Jung, Vergouwe/Nieboer, textbook AUROC invariance; (4) 5b method of record = Spisak; (5) 5a
  scoped to an audit tool.

### 2026-12-09: Phase 8 (decomposition module; formula gate; Jung conditions on Phase 4 data)

- Diagnostic only, not confirmatory. No dose-response fit and no Spisak test (both are Phase 8b). No image opened.
  Record: `docs/phase_reports/phase8_decomposition.md`.
- **Part 0:** per-image clean and perturbed predictions exist for both datasets (`data/processed/phase4p_oof_*.csv`, 33
  conditions), so nothing was recomputed. Gap found: the stored `p` is censored by Phase 4's 1e-12 clip on `p_raw`.
  The uncensored logit is recovered exactly per fold; rows with p_raw exactly 0/1 are lost (Eyes-Defy 500, Girija
  1,822, perturbed conditions only).
- **Part 1 gate PASSED** on both seeds (AUROC 0.0012, slope 0.0061, intercept 0.0187 against 0.002 / 0.010 / 0.020).
  Both negative controls fail as required (0.057 > 0.03; 0.68 > 0.3). The P2 derivation (source_verification S1.4)
  is confirmed under its assumptions.
- **Part 2:** C1, C3, C4, C5 and C9 FAIL widely; C2 and C7 hold; C6 fails at the beyond-scale colour levels. The P1
  closed form does not apply to Phase 4 data; the MC fallback is admissible in 5 Eyes-Defy conditions only.
- **Part 3:** the MC fallback agrees with the Gaussian truth (max 0.0013).
- Tests: `tests/test_decomposition.py` (11 collected: 10 functions, one parametrised over 2 seeds; "12" corrected in Phase 8.3; incl. the acceptance criteria and both negative controls as assertions).
- **Invalidated:** "Jung's binormal assumptions are plausible for this model's logits" (C1 and C3 fail);
  "Phase 4's Girija clean baseline is a +0.35, b 1.24" (that is the clipped score's value; one row moves it).

### 2026-12-09: Phase 8.1 (generalised decomposition, pre-registered; repairs)

- Commit 1 `47453ca`: registration `docs/claim1b_registration_v2.md` plus code and tests, pushed before any real-data
  load. The repairs were moved after the commit so that they too were pre-specified (A3).
- **Part 2 FAILED** (a hold-by-construction case flagged by D1 through spline misfit). Parts 3 and 4 not run; Part 4
  verdict NOT EVALUATED; Claim 1b does not proceed on this evidence. The failing acceptance test is a strict xfail with
  unchanged thresholds.
- Repairs: censoring recovered (reproduction check made precision-aware near p = 1; declared); frozen model fitted
  (apparent AUROC 0.978 / 0.849; fails D4; sigma2_w differs from the held-out value in opposite directions by
  dataset).
- **Invalidated:** "Phase 4's slopes and intercepts in strong perturbations are unbiased" (the clipping moved them);
  "an optimistic apparent score inflates sigma2_w" (true on Girija, false on Eyes-Defy); "the registered 4-knot spline
  with a 0.2 SD D1 bound holds under curved monotone shift at low prevalence" (false).

### 2026-12-09: Phase 8.2 (record consolidation; documentation only)

- No analysis ran. No model, no statistic on project data, `data/` and `results/` untouched. Record:
  `docs/phase_reports/phase8_2_record_consolidation.md`. New handoff: `docs/PROJECT_STATE.md`.
- **Part 1:** new "Foundational papers: the eleven" catalogue, every citation read from the local PDF (11/11).
  Garcia-Casal 2023 moved from UNVERIFIED to VERIFIED, together with the HemoCue/survey figures (same paper). A7: Phases
  6 and 7.1 searched the web while the PDF was local. Liao 2026 found locally; main text verified; the supplement is
  still unread (outstanding). Ghahroudi: 58 records but PROBAST tallies to 61; "46%" = 28/61, analysis domain.
- **Part 2:** Desai entry rewritten: ABSENT from the eleven, DO NOT CITE, removed from the "re-examines" framing. New
  evidence: the figures first appear in a secondary "literature analysis" document (8 Dec 2026). The real Desai item is
  the April 2025 SEWA protocol (no results). The PI's check of one further PDF is outstanding.
- **Part 3:** decisions D1-D5 recorded (Claim 3 first; tongue dropped; Claim 2 three axes with the Locks simulation
  label rule; Claim 1b v3 allowed, no v4; power ceiling as hard constraint 7).
- **Part 4:** registry and exclusion log (protocol B.4): Girija SCOPED (label-free under B6; licence CC BY verified by
  the PI; palm and nail unaudited); Blood_Dataset(HH) and Sabir et al. DECLINED; three leads for Phase 8.5.
- **Part 5:** CP-AnemiC still used in 2025 papers (arXiv 2507.15151; iJOE 54439). Use AFTER withdrawal is NOT shown.
  Ramos-Soto et al. 2025 (Sci Rep 15:44142) verified from full text: it is the scarcity corroboration, and it also
  augments before splitting on Eyes-Defy. Islomova Zenodo v1.0.0 24330157 logged in Related work.
- **Invalidated:** "Garcia-Casal 2023 is unverifiable" (it is one of the eleven); "the project re-examines two
  published claims" (one was Desai); "Locks measured capillary and venous at one timepoint" (venous within 1 week);
  "the CP-AnemiC papers postdate the withdrawal" (not shown); "Girija is fully excluded" (scoped).

### 2026-12-09: Phase 8.3 (decision ledger and record hygiene; documentation and docstrings only)

- No analysis, no data loaded, no computation or result file changed. Record:
  `docs/phase_reports/phase8_3_decision_ledger.md`.
- **Commitment A9** (decision ledger) added to `docs/PROJECT_COMMITMENTS.md` (Amendment 2) with an adherence-log row.
- **New top sections:** STATUS BOARD, LEDGER PROTOCOL, PHASE CHECKLIST, DECISION LEDGER (D-001 to D-061; 21 seeded
  by the PI and verified, 40 backfilled with evidence) and an "Unsourced — PI to confirm" list.
- **Archive:** 15 roadmap blocks (7 "Superseded NEXT", the 2026-12-05 reorder paragraph, 7 legacy or out-of-order
  phase entries) moved verbatim to "ARCHIVE — superseded plans"; a pointer line marks each original location.
- **Record fixes:** registry "Current reality" line (Girija scoped; old line kept as Earlier); R1 "tier-2 external
  arm" (Earlier note; B10 conflict flagged); Wemyss 2025 added as competing work and Rahat 2026 as contrary evidence;
  `test_decomposition.py` count 12 → 11; commitment count 23 → 24; docstrings of `features/structural.py` (tongue
  and "Phase 3" removed), `models/__init__.py`, `data/__init__.py`; protocol R-ED5 correction line; pointer stubs
  for Phases 6, 7 and 7.1 in `docs/phase_reports/`.
- **Verified, nothing to change:** no wrong paper year (Xu 2023, Brehm 2023, Esfahani 2025) anywhere in CLAUDE.md,
  README.md or docs/; Eyes-Defy loaders already exclude `__MACOSX`, `.DS_Store` and `._*` files (D-018).
- **Invalidated:** commit `19d7aa9`'s message ("validated and applied, claim 1b verdict"): validation failed, not
  applied, verdict not evaluated (D-017); "`test_decomposition.py` has 12 tests" (11).

### 2026-12-09: Phase 8.3 addendum (Girija archive and record; Liao 2026; dataset leads; documentation only)

- No data opened, no computation. Ledger: D-062 to D-067 added; D-045 ⛔ (superseded by D-065); D-047 ✅ (D-064);
  D-013, D-020 and D-046 annotated with dated lines; the "Unsourced" label-definition item is now sourced (D-062).
- **Girija archive:** `Dataset.7z` NOT found under `data/raw` (or the repo, or Downloads) despite the PI's statement;
  D-020 stays 🔒. Disk-copy file dates (2026-07-03 to 2026-08-20) all precede the record's 11/11/2026 update.
- **Girija record** (D-062): CC BY; abstract states 1,485 participants, WHO Hb < 12 and automated predictions, all at
  odds with the disk audit (Phase 8.5, D-063). Screenshot kept local (PNG).
- **Liao 2026** = the "further PDF"; catalogued as paper 12 (out of domain); recalibration claim now PARTIALLY
  SUPPORTED (D-065); used as supporting evidence for Claim 1 (D-066).
- **Invalidated:** "the further PDF may be the SEWA protocol copy" (it is Liao); "the Girija stated label definition is
  unknown" (WHO Hb < 12, stated in the abstract).

### 2026-12-10: Phase 8.5 (Girija site audit; resolution gate for Claim 3; dataset leads)

- Step 0: `b2a26f0` pushed. Step 1 (ledger first): D-068 Claim 3 test redesigned (supersedes D-024); D-069 order of
  work (supersedes D-002; checklist rewritten); D-070 one paper; D-071 every phase produces a research result
  (working protocol); D-072 D-020 resolved (archive not retained); D-073 PI's DataPort survey; D-012 dated line.
- Resolution gate written into `docs/phase_reports/phase8_5_girija_site_audit.md` §1 before any image was decoded. Code: `src/pallorshift/data/site_audit.py`,
  `scripts/phase8_5_girija_site_audit.py`, declared post hoc `scripts/phase8_5_posthoc_controls.py`; tests
  `tests/test_site_audit.py` (5). Tables `results/tables/phase8_5_*.csv`; figure `results/figures/phase8_5_resolution_gate`.
  Raw fingerprint unchanged; all 18,481 hashes and sizes equal Phase 2's.
- **Findings:** gate palm 1,061 px and Eyes-Defy 1,329 px FEASIBLE, Girija eye 273 FEASIBLE (thickness 130: marginal),
  nail 127 INFEASIBLE (D-074); no same-tissue repeats anywhere, pre-specified eye shared-pixel result withdrawn as a
  fill-edge artefact, a minority of nail files are crops of one photograph (D-075); 1,479 participants, 6 absent vs
  the abstract, 5 of them non-anaemic (D-076); class = Hb < 12.5 at every site, 53 differ from the stated Hb < 12
  (D-077); palm and nail carry no crop fill; crop shape carries little class signal there (palm height AUROC 0.545).
- Leads: the 250-fingernail set is Yakimov 2024 (CANDIDATE, licence unverified); Kaggle Bangladesh and Collings
  EXCLUDED; ImageHB PENDING; AI Hub skin EXCLUDED (protocol B.5). OPEN: D-078 (PI chooses Claim 3 sites).
- **Invalidated:** "Girija offers within-participant repeat captures as a noise floor" (it has none); "the Girija
  archive was never characterised" (Phase 2 recorded its size and hash; A7, report §10); "palm and nail crops carry
  the eye's fill artefact" (they carry none).

### 2026-12-10: Phase 8.6 (Yakimov audit; Girija deferral-label test; palm/eye exclusions; Collings; radiomics prior art)

- Step 1 (ledger first): D-078 closed by D-079 (Claim 3 sites: Eyes-Defy conjunctiva and Girija palm primary, Girija
  eye secondary, Girija nails out, Yakimov candidate; families compared within site only); D-080 conditional Girija
  label use (narrows D-007); D-081 primary analysis = perturbation chains with ICC (Zwanenburg 2019); D-082
  replication slot; D-083 ⏳ ImageHB/Hong requests; D-084 Yakimov acquired; D-085 Wemyss V46 read by the PI
  (motivation, not competing; D-016 closed); D-086 Collings and prior-art checks approved.
- Pre-specified rules written into `docs/phase_reports/phase8_6_inputs_for_claim3.md` §1 before computing. Code:
  `src/pallorshift/data/yakimov.py`, helpers in `hb_audit.py` and `site_audit.py`, `scripts/phase8_6_audit.py`; tests
  `tests/test_phase8_6.py` (3). Raw fingerprints unchanged; Girija and Eyes-Defy re-hashed, 0 mismatches.
- **Findings:** Yakimov INCLUDED WITH RESTRICTIONS but gate INFEASIBLE (nail 48 / skin 47 px; files are PNG; licence
  CC0; no repeats) (D-087, D-088); H-DEF SUPPORTED (P1 90.6% vs 37.9% whole numbers; P3 weak) (D-089); palm 1,434 →
  1,368 participants, eye 1,432 → 1,370 (D-090); Collings CC0, tabular, paired device EI, verdict unchanged (D-091); no
  SAME QUESTION prior art, novelty narrowed to the crossed design (D-092). OPEN: D-093.
- **Invalidated:** "Yakimov nails can be a labelled Claim 3 site" (gate INFEASIBLE); "Yakimov may hold repeat captures"
  (one image each); "Yakimov images are JPEG" (PNG); "Collings is unreadable / CC0 unverified" (CC0, paired device
  EI); "the CDSCO FAQ mentions the copper-sulphate test" (it gives only Hb ≥ 12.5 g/dL).

### 2026-12-10: Phase 9 (Claim 3 v2 registration, frozen; Collings paired-device analysis)

- Step 1 (ledger first): D-093 closed; D-094 sites (Eyes-Defy conjunctiva and Girija palm primary, Girija eye
  secondary, Yakimov out); D-095 Girija class for the relative check with a verbatim caveat; D-096 Collings as
  supporting evidence; D-097 Yakimov to Claim 2's definition axis; D-098 A7 (H-DEF P2 tautological; dated line on
  D-089).
- Step 2 (synthetic only): `scripts/phase9_precision.py`; MDE80 of Δ median ICC ≈ 0.05-0.08 at n = 217, 0.02-0.04 at
  n = 1,368 (ρ 0.5-0.9). ICC helpers `src/pallorshift/evaluation/device_agreement.py` (reproduce Shrout & Fleiss 1979).
- Steps 3-4: `docs/claim3_registration_v2.md` frozen at `ccca847`, tag `claim3-v2-registration`, pushed before any
  Claim 3 feature on a real image. Structural family 73 (Tier 1 24, Tier 2 20, Tier 3 29) on sRGB green; crossover
  decision rule at the strong level on both primary sites; §11 synthetic instrument validation first.
- Step 5: `scripts/phase9_collings.py` (after the freeze): AUROC unchanged across devices (0.82), calibration and
  threshold broken (a +1.71, b 0.46; sensitivity 0.68 → 0.13); r = 1.636 is the photometric anchor (D-100).
- **Invalidated:** "factor 8 matches the Eyes-Defy / Girija-eye tissue scale" (ratio 4.9); "q75 matches Girija palm and
  eye compression" (they are q95; q75 is the nails); "LBP is order-based, so Tier 1" (skimage interpolates: Tier 2);
  "white balance perturbs every channel" (G gain is 1 in `perturbations.white_balance`).

### 2026-12-10: CLAUDE.md split (PI decision; D-102)

- CLAUDE.md (247,051 characters, 3,020 lines) split losslessly: ledger → `docs/DECISION_LEDGER.md`, changelog → this
  file, archive → `docs/ARCHIVE_superseded_plans.md`, other sections → `docs/project_record/` (verbatim, tag
  `claude-md-pre-split`). Check: 2,730 original non-blank lines, 0 missing. CLAUDE.md ≤ 40,000 characters
  (`tests/test_claude_md_size.py`). A9 amendment line in `docs/PROJECT_COMMITMENTS.md`. Commit `0aa81cc`.

### 2026-12-10: Phase 10 (Claim 3 build; §11 synthetic instrument validation FAILED; anchor not calibrated)

- Step 1: registration §14 "Clarification before real data" K1-K18 (D-103), commit `8fce77b`, before any data.
- Step 2: gudhi 3.13.0 pinned (D-104). Steps 3-4: `features/structural.py` (73 features, tier asserts),
  `perturbations.gaussian_blur`, `downsample`, `floor_allowed`, `claim3_levels`; `synthetic.vessel_phantom`.
- Step 5 (synthetic only): (a) FAILED for gamma (Tier 1 share ≥ 0.99: 0.917 / 0.667 / 0.375; 8-bit level merging,
  homogeneous phantoms); (b) passed; (c) FAILED for Frangi density (rises under blur/downsampling: vessels widen);
  (d) passed. One fix NOT used: a declared post hoc noise diagnostic shows no single change fixes either (D-105).
- Step 6 not run (no real image opened); `scripts/phase10_anchor.py` written, never executed. Step 7: ≈ 86 h serial
  for the real run (Eyes-Defy 10.1, Girija palm 72.3, eye 4.1). PI decision D-106.
- **Invalidated:** "Tier 1 features are invariant (ICC ≥ 0.99) to the registered gamma maps on 8-bit images" (level
  merging breaks it on noisy phantoms); "blur and downsampling lower Frangi vessel density" (they raise it).

### 2026-12-10: Phase 10.1 (post-failure §11 amendment, VALIDATED; anchor; prior art; run-readiness)

- PI decision D-106 (option 2): one-shot post-failure amendment of §11, consuming the one fix; written as a §14 entry
  and committed before execution (`c65840a`). D-107 (A7, brief): §11(a) and the Frangi half of (c) mis-specified;
  D-108 stability-theorem basis; D-109-D-111 recorded for later (WB emulator limitation, within-subject CV, Godau
  workflow).
- Amended validation (synthetic; `scripts/phase10_1_validation.py`): VALIDATED. (a′) max abs Δ = 0 over 27,600; (a″)
  0 / 2,300 violations; (b), (c)-H1, (d) pass; (c′) Frangi known-answer ρ = 0.957 (MAE 0.147, bias −0.147). (a‴) 8-bit
  cost confined to compressive maps. Execution deviation before any result (`14a46aa`): gudhi default e, 8 workers.
- Anchor (`aafe6be` clarification: valid range where the EI is defined for all 212): white balance −3505.8 K and gamma
  log2 0.7148 anchored to r = 1.636; exposure fallback +0.4413 EV; `config/claim3_perturbation_levels.json`; (a′) passes
  at anchored levels; 64 px floor: Girija eye only k = 2 evaluable.
- Prior art: Godau already V6 (not missed); F1, F2, F6, F8 re-grades unchanged; V50-V54 added; TRIPOD+AI 12e quoted.
- `scripts/phase11_claim3_run.py`: resumable runner, synthetic end-to-end test with simulated interruption; orphaned-
  worker defect fixed (A7). D-116 ⏳ Claim 3 real-data run (Phase 11).


### 2026-12-11: Phase 11a (Claim 3 analysis code before any real feature; dry run of the real loaders)

- Step 0: tree not clean (uncommitted runner edit `--only` / `--synthetic-n` from an interrupted attempt); kept by PI
  decision (D-120), reviewed, tested and committed with the analysis code.
- Ledger first: D-117 analysis-before-data rule; D-118 Girija palm near-duplicate pairs stay in (limitation); D-119
  pre-run notes (one-direction photometric shifts; exposure may push Δ_photo against the prediction; Girija eye
  resolution arm effectively k = 2); D-120 runner edit; D-121 the phase.
- `src/pallorshift/evaluation/claim3_analysis.py`, `scripts/phase11_analyse.py`: registration §6-§10 with K1-K18 and
  the new §14 "Analysis clarification before real data" AC1-AC23 (D-122; AC21 = declared gap: §4.1 mask-scale
  chromatic sensitivity not built). `tests/test_claim3_analysis.py`: 18 synthetic known-answer tests (CONFIRMED /
  PARTIAL / NOT CONFIRMED + INCONCLUSIVE / structural dominance, planted Δ recovered, undefined ICC excluded, eligible
  sets, no CV leakage, Girija caveat, runner options, end to end). Full suite 239 passed, 1 strict xfail. Committed
  and pushed as `9997ebc` before any real-image Claim 3 feature existed.
- Dry run (`scripts/phase11a_dryrun.py`; 9 images by seed 42, no label): 171/171 units, 0 failed, 264 features + pixel
  count per unit, 0 non-finite, 0 range violations, files / masks / short sides / floor all exact. No ICC, Δ, AUROC or
  verdict computed. Finding (D-123): 8 / 12 workers exhaust RAM; real images 3-6× slower than the phantom estimate;
  recommended Eyes-Defy 4, palm 6, eye 12 workers, ≈ 52 h. A7: range-checker false positives (skew / kurtosis) and two
  test-generator errors, all fixed. D-124 ⏳ Phase 11b on PI instruction.

### 2026-12-11: Phase 11c (Claim 1 results package, results/claim_1/)

- Ledger first: D-125 🔄 (PI request). Claim 3 untouched.
- `scripts/phase11c_claim1.py` (steps transfer, dose, collings, figures, markdown, readme). The India → Italy
  predictions were never saved in Phase 4; regenerated and reproduced exactly (9/9 checks, max diff 0.0). Dose refit
  reproduces Phase 8.1 repaired values to 3.8e-15.
- Tables T1-T6 (CSV + Markdown), figures F1-F8 (SVG + PDF; PNG refused by `save_figure` and the guard), README with
  every number footnoted to a table cell. `save_figure` gained `directory=` (aggregate figures under results/ only).
- Headline: India → Italy has no home discrimination (0.505 → 0.204); prior component −2.38 vs observed −2.21; prior
  correction removes 72% of ICI; 113 / 213 net TP per 1,000 forgone at 0.2 / 0.3. Italy → India (first run): AUROC
  change INCONCLUSIVE (MDE 0.19), calibration failed (ICI 0.545). Collings: AUROC held, calibration broke. Repaired
  dose-response CIs, ICI and benefit forgone (D-057 part); D-010 verdict unchanged; fold-repeat not run.
- `tests/test_phase11c_claim1.py` (5 known-answer tests). Report: `docs/phase_reports/phase11c_claim1_results.md`.


### 2026-12-12: Phase 12 (Claim 1 v2: registration frozen before analysis, then run)

- Ledger first: D-126 (order of work, supersedes D-069), D-127 (Claim 1b negative write-up; D-012 decided), D-128 🚫
  (reproductions dropped), D-129 (A7: India → Italy pilot uninformative; benefit forgone withdrawn), D-130 (design),
  D-131 (prior art), D-132 (run); later D-133 (cross-claim exposure) and D-134 ⏳ (next: Claim 3 staged run).
- Precision check on counts only (`scripts/phase12_precision.py`): equivalence within ±0.05 not attainable for A or B,
  attainable for C. Registration `docs/claim1_registration_v2.md` frozen at `3f458fa`, tag `claim1-v2-registration`.
- Code before data (`025a256`): `evaluation/claim1_v2.py` (gate, ΔAUROC bootstraps, equivalence, regimes, EM prior,
  cross-fitted alignment, out-of-sample Youden, oracle check, §7 rule), `scripts/phase12_claim1_v2.py`; 17 tests.
- First STEP 5 attempt stopped for low memory (two jobs concurrently; A7); PI checkpoint `3a7c777`; RAM guard
  `063cf2c`; sequential restart with 2 workers.
- Results (`results/claim_1/v2/`, README v2 section): verdict **PARTIALLY SUPPORTED**. A-primary Eyes-Defy → Girija eye
  R2 (AUROC 0.889 → 0.507; calibration fails; EM ineffective); A-secondary R4 (within-India target AUROC 0.504);
  Collings R4 as predicted (Δ −0.007, CI −0.072 to +0.057; calibration fails; alignment recovers 87-97% of ICI);
  C fold-repeat (20 seeds): no R1; colour perturbations R2, JPEG/rotation/translation R3 (D-057 fold-repeat closed).
- Prior art: Roschewitz 2023 already listed (no gap); V55 Young et al. 2021 added. Report:
  `docs/phase_reports/phase12_claim1_v2.md`.
