<!-- CLAUDE.md section "Repository layout". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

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
src/pallorshift/features/chromatic.py   Phase 3: chromatic feature extractor (see "Chromatic features")
src/pallorshift/features/structural.py  structural phase (stub)
src/pallorshift/data/repairs.py         Phase 3: recorded, reversible repairs (see "Repairs")
scripts/phase3_repairs.py               Phase 3 Task 2 + feature extraction (Eyes-Defy, Girija)
scripts/phase3_girija_diagnostics.py    Phase 3 Tasks 4-6 (Girija diagnostics; not screening claims)
src/pallorshift/features/perturbations.py  Phase 4 (perturbation): controlled image perturbations
scripts/phase4p_perturbation.py         Phase 4 (perturbation): calibrate | features | experiment | pilot | figures
docs/prior_art_v1.md                    Phase 6 prior art search (A4): verified / unverified citations, F1-F10 verdicts
docs/prior_art_v2_decomposition.md      Phase 7 targeted prior art (score decomposition; Claim 1b wording of record)
src/pallorshift/evaluation/decomposition.py  Phase 8: Claim 1b formulas, MC fallback, formula gate grid; Phase 8.1
                                        generalised block (spline g, D1-D3 tests, stratified MC, generalised gate)
docs/claim1b_registration_v2.md         Phase 8.1 registration (generalised method, D1-D4, success threshold)
scripts/phase8_1_repairs.py             Phase 8.1 repairs (censoring refit; frozen model + held-out sensitivity)
scripts/phase8_decomposition.py         Phase 8: gate | assumptions (C1-C9 on Phase 4 data)
docs/claim3_registration_v2.md          Phase 9: Claim 3 v2 registration (frozen at ccca847, tag claim3-v2-registration)
src/pallorshift/evaluation/device_agreement.py  Phase 9: ICC(A,1)/(C,1), Bland-Altman, Youden threshold transfer
scripts/phase9_precision.py, scripts/phase9_collings.py   Phase 9: precision simulation (synthetic); Collings analysis
docs/source_verification_v1.md          Phase 7.1 full-text source verification (Jung Thm 4.1 verdict, PH proof, three tiers)
docs/PROJECT_COMMITMENTS.md             standing commitments A1-A8, B1-B12, C1-C3 + adherence log
docs/PROJECT_STATE.md                   Phase 8.2 handoff: self-contained project state; read at session start, update every phase
docs/phase_reports/phase8_2_record_consolidation.md   Phase 8.2 record (documentation only)
docs/analysis_plan_v2.1_amendment.md    amendment v2.1 (chromatic freeze, Italy rule, pre-specified designs)
docs/repair_log.md                      every repair decision, its rationale, counts, reversal
docs/phase_reports/phase3_repairs_and_diagnostics.md   Phase 3 record
src/pallorshift/models/                 Phase 2+ (stub)
src/pallorshift/evaluation/synthetic.py      Phase 4: generators with known calibration ground truth
src/pallorshift/evaluation/calibration.py    Phase 4: calibration + discrimination metrics (MetricResult)
src/pallorshift/evaluation/bootstrap.py      Phase 4: bootstrap_ci, paired_bootstrap_difference (stratified option)
src/pallorshift/evaluation/recalibration.py  Phase 4: PlattScaling, TemperatureScaling, IsotonicCalibration
scripts/phase4_calibration_demo.py           Phase 4 figures + results/tables/phase4_*.csv (synthetic only)
src/pallorshift/evaluation/shift.py          Phase 5: regimes, transfer, attribution, net benefit, label noise, confounding, power
scripts/phase5_shift_demo.py                 Phase 5 figures + results/tables/phase5_*.csv incl. phase5_power.csv (synthetic only)
scripts/phase5b_block_test_validation.py     Phase 5b: old vs bootstrap-refit block test, demo re-run (synthetic)
scripts/phase5b_statistic_comparison.py      Phase 5b: four Claim 3 statistics compared (synthetic; resumable)
scripts/phase5b_sewa_size_power.py           Phase 5b: test of record at SEWA stratum sizes, MDE, required n (synthetic)
docs/analysis_plan_v1.md                     pre-registered analysis plan (committed before any SEWA data; superseded)
docs/analysis_plan_v2.md                     plan of record from 2026-12-08 (multi-dataset; deviations log vs v1)
docs/dataset_inclusion_protocol_v1.md        pre-registered criteria (Part A) + screening outcome (Part B)
docs/phase_reports/phase2_dual_dataset_audit.md   Phase 2 record
scripts/phase2_dual_dataset_audit.py         Phase 2 audit, harmonisation measurement, participant tables, splits
scripts/phase2_power_real_sizes.py           Phase 2 power at real sizes (synthetic; --cohorts for India/Italy)
data/processed/{eyes_defy,girija}_participants.csv, combined_participants.csv, splits/   (git-ignored)
scripts/verify_environment.py           hardware + package + CUDA matmul check
scripts/check_no_private_data.py        pre-commit privacy guard (staged files only)
scripts/pre-commit-hook.sh              versioned copy of .git/hooks/pre-commit
results/{figures,tables,metrics}        aggregate outputs (committed)
results/figures_private                 patient-imagery figures (git-ignored; only .gitkeep tracked)
logs/  notebooks/  tests/  docs/phase_reports/
```

Scripts import the package via `sys.path` insertion of `src/` (no package install step yet).
