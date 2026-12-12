# CLAUDE.md: PallorShift project memory

PallorShift is a journal-paper project (author and PI: Demian Sharwin Xaxa, B.Tech AI & ML, Karunya Institute of
Technology and Sciences, Coimbatore). It is a **multi-dataset transportability benchmark for image-based anaemia
screening, with calibration as the primary endpoint**: train on one dataset, test on another, measure whether
discrimination and calibration survive, and decompose the failure. Thesis: pallor (colour) is the wrong channel,
because melanin, lighting and camera white balance corrupt colour; structural and morphological features should carry
the physiology more robustly. One paper (D-070). This file is the compact working memory; since 2026-12-10 (D-102) the
full record lives in `docs/` (index below). The full pre-split file is at tag `claude-md-pre-split`.

**Reading rule for every phase:** read CLAUDE.md in full; then read only the `docs/DECISION_LEDGER.md` entries and the
`docs/` files relevant to the phase. Then `docs/PROJECT_STATE.md` (handoff).

## The claims (current wording; full text `docs/project_record/the_three_claims_under_test.md`)

- **Claim 1: calibration transfers worse than discrimination**, and the field's AUROC-centred metrics are blind to it;
  never measured in surface-image anaemia screening (0 of 26 full-text studies). Status: evidence rebuilt as **Claim 1
  v2** (`docs/claim1_registration_v2.md`, FROZEN at `3f458fa`, tag `claim1-v2-registration`; D-130): **PARTIALLY
  SUPPORTED** (A-primary Eyes-Defy → Girija eye R2: AUROC and calibration both fail); India → Italy pilot
  UNINFORMATIVE, its benefit-forgone withdrawn (D-129); strong-chromatic-shift prediction FAILED (D-010); results in
  `results/claim_1/v2/` (D-132).
- **Claim 1b: a paired per-image score-displacement decomposition** (Δ = α + β·s + ε; γ_eff = γ̂/(1+β)²) predicts in
  advance whether a shift is calibration-only or ranking-degrading, and predicts ΔAUROC and (a, b). Data-derived,
  untested; paired images only (stress test, never a monitor). Status: generalised method FAILED its synthetic
  validation (D-011); PI decision: documented NEGATIVE write-up during synthesis, no v3 (D-127).
- **Claim 2: the label instrument is part of the domain**: covariate, label (instrument) and concept/definition shift
  are distinct. Status: definition axis partly shown (Phase 3 Exp. 3; Girija stated 12 vs implemented 12.5, D-077);
  covariate axis (Spisak test, D-004) and instrument axis (Locks 2024 labelled simulation, D-005) not run.
- **Claim 3: chromatic features carry the shift; structural features carry the physiology.** Test of record:
  `docs/claim3_registration_v2.md`, FROZEN at `ccca847` (tag `claim3-v2-registration`): 2×2 feature family ×
  shift family, crossover prediction, ICC robustness beside informativeness. Status: built (Phase 10); registered §11
  FAILED (D-105); one-shot post-failure amendment (D-106, D-112) VALIDATED in Phase 10.1; anchor calibrated (D-113);
  real-data run (Phase 11) next, D-116.

## STATUS BOARD (update every phase)

- **Current phase:** 12 (Claim 1 v2, D-130, D-132): ✅ (2026-12-12). Registration frozen first (`3f458fa`), code
  before data (`025a256`). Verdict by §7: **PARTIALLY SUPPORTED**. Gates pass for Eyes-Defy (0.889), Girija eye
  (0.754), Collings LX5 (0.811), C (20/20 seeds); India → Italy fails (0.505, cautionary only). A-primary Eyes-Defy →
  Girija eye: AUROC 0.889 → 0.507 (Δ −0.383, 90% CI −0.434 to −0.331), calibration fails: R2; EM prevalence
  correction ineffective. A-secondary R4 (within-India target AUROC 0.504: region signal). Collings R4 as §6
  predicted (Δ −0.007, CI −0.072 to +0.057), calibration fails, out-of-sample threshold sensitivity −0.53; label-free
  alignment recovers 87-97% of ICI. C (fold-repeat, 20 seeds): no condition R1; colour perturbations R2; JPEG /
  rotation / translation R3. D-057 fold-repeat part closed.
- **Previous phase:** 11c (Claim 1 results package v1, D-125): ✅ (2026-12-11).
- **Last commit:** "phase 12: Claim 1 v2 results". Before it: `063cf2c` (RAM guard), `3a7c777` (checkpoint, B
  results), `025a256` (code), `3f458fa` (registration, tag `claim1-v2-registration`).
- **Next action:** Claim 3 staged run ON PI INSTRUCTION (D-134, D-124): build and commit the §4.1 mask-scale
  chromatic sensitivity (AC21) first, PI overlay check, then 4 / 6 / 12 workers, then `scripts/phase11_analyse.py`
  unchanged. The Claim 3 report must cite D-133 (cross-claim exposure).
- **Open PI decisions:** D-124 / D-134 (Claim 3 staged run: overlay check); D-053 (precision-aware reproduction check,
  Phase 8.1); placement of the remaining Claim 1 items (Phase 8 C3-C5, ECE evidential bounds), not in the D-126 order.
- **Open follow-ups (not PI decisions):** D-005 (Locks simulation); D-046 (Liao supplement unread); D-057 (Phase 8
  C3-C5 remain); D-063 ("Dataset_zip" contents unknown); D-083 (ImageHB and Hong data requests, awaiting reply); D-109
  (WB emulator check, exploratory, after the primary run); D-110 (within-subject CV, descriptive); D-111 (Godau
  workflow as pipeline start).
- **Blocked items:** none.
- **Dataset candidates awaiting action:** ImageHB and Hong et al. 2025 (requested 2026-12-10, D-083). Yakimov 2024
  audited: INCLUDED WITH RESTRICTIONS, not a Claim 3 site (D-087).
- **Last updated:** 2026-12-12, Phase 12.

## LEDGER PROTOCOL (short form; full text in `docs/DECISION_LEDGER.md`; commitment A9)

- The DECISION LEDGER lives in **`docs/DECISION_LEDGER.md`** (moved from this file 2026-12-10, D-102). Every phase
  adds its decisions there at its start (⏳/🔄) and updates their statuses at its end, before its commit.
- Marks: ⏳ OPEN · 🔄 IN PROGRESS · ✅ DONE · ❌ FAILED (a result, full weight, A5) · 🚫 REJECTED · ⛔ SUPERSEDED ·
  🔒 BLOCKED. Entries are never deleted; closed wording is never edited (append dated lines); a change of position is a
  new entry with "Supersedes", the old one gets ⛔ and "Superseded by". Every entry has an Evidence line.
- Every phase also updates, in THIS file: the STATUS BOARD, the OPEN/BLOCKED list and the PHASE CHECKLIST; the
  changelog entry goes to `docs/CHANGELOG.md`. CLAUDE.md must stay ≤ 40,000 characters (`tests/test_claude_md_size.py`).

## OPEN and BLOCKED decisions (detail in `docs/DECISION_LEDGER.md`)

- D-005 ⏳ Locks 2024 capillary/venous shift as a labelled simulation (Claim 2 instrument axis).
- D-046 ⏳ Read Liao 2026 Supplementary Material 1 (settles D-065).
- D-053 ⏳ PI review of the precision-aware Phase 8.1 reproduction check.
- D-057 ⏳ Outstanding repairs on censoring-repaired Phase 4 numbers (CIs, ICI, benefit-forgone DONE in 11c;
  fold-repeat DONE in 12; Phase 8 C3-C5 remain).
- D-063 ⏳ Girija "Dataset_zip" folder contents unknown (archive part answered: no predictions).
- D-083 ⏳ ImageHB and Hong et al. 2025 data requests, awaiting reply.
- D-109 ⏳ LIMITATION: registered WB acts on the finished sRGB image; optional exploratory emulator check after Phase 11.
- D-110 ⏳ Within-subject CV reported descriptively beside ICC (Phase 11).
- D-111 ⏳ Godau prevalence-aware workflow as the screening-pipeline starting point.
- D-116 ⏳ Claim 3 real-data run (Phase 11; 11a done, 11b pending).
- D-124 ⏳ Phase 11b: full extraction run and frozen analysis, on PI instruction (worker counts; AC21).
- D-134 ⏳ Next: Claim 3 staged run (AC21 built first; PI overlay check; 4 / 6 / 12 workers; cite D-133).
- BLOCKED: none.

## PHASE CHECKLIST

- [x] ✅ Phase 0 — scaffolding, environment, CUDA matmul verified (`9996776`)
- [x] ✅ Phase 0.1 — privacy hardening, pre-commit guard, requirements split, GitHub remote (`024ca84`)
- [x] ✅ Phase 1 + 1b — CP-AnemiC audited and DROPPED (D-008) (`4fea4a0`)
- [x] ✅ Phase 4 (calibration framework) — metrics verified on synthetic data; joint (a, b) primary (D-033) (`fac54cf`)
- [x] ✅ Phase 5 — shift framework verified on synthetic data (`83c7011`)
- [x] ✅ Phase 5b — Claim 3 test corrected, test of record selected (D-024), analysis plan v1 (`63bbf80`)
- [x] ✅ Phase 2 — inclusion protocol pre-registered (`7a00aeb`); dual-dataset audit: Eyes-Defy included with
  restrictions, Girija excluded (D-029); plan v2, multi-dataset reframing (D-031) (`8fc1838`)
- [x] ✅ Phase 3 — repairs, chromatic extractor, Girija diagnostics (`3a8b87e`)
- [x] ✅ Phase 4 (perturbation) — commitments and amendment v2.1 frozen before the first fit (`01acce1`); perturbation
  experiment and India → Italy pilot (`167e706`)
  - ❌ pre-registered prediction "colour shifts leave ranking intact" FAILED (D-010)
- [x] ✅ Commitments Amendment 1 — A8, B10-B12 (`7c25940`)
- [x] ✅ Phase 6 — prior art search; F1-F10 verdicts (D-036); Claim 1b added (D-001) (`ff280ec`)
- [x] ✅ Phase 7 — targeted prior art on the decomposition; Claim 1b registered (D-038) (`43c1142`)
- [x] ✅ Phase 7.1 — source verification; Jung Thm 4.1 applies with conditions; γ_eff erratum (D-025) (`7d854c6`)
- [x] ✅ Phase 8 — decomposition module; formula gate PASSED; C1-C9 on Phase 4 data: C1, C3, C4, C5, C9 fail
  (`3085a91`)
- [x] ❌ Phase 8.1 — FAILED: generalised decomposition failed its registered synthetic validation; not applied to real
  data; verdict NOT EVALUATED (D-011, D-017) (registration `47453ca`; results `19d7aa9`)
- [x] ✅ Phase 8.2 — record consolidation, paper catalogue, dataset registry, PROJECT_STATE handoff (`e8fd3be`)
- [x] ✅ Phase 8.3 — decision ledger, status board, phase checklist, record hygiene (D-021) (`5f1bffd`)
- [x] ✅ Phase 8.3 addendum — Girija archive search (still 🔒) and record snapshot; Liao 2026 as paper 12; dataset
  leads (D-062 to D-067) (commit "docs: phase 8.3 addendum")
- [x] ✅ Phase 8.5 — Girija palm and nail-bed audit; resolution gate for Claim 3; dataset leads (D-067); exclusion log
  (D-074 to D-078; commit "phase 8.5: …")
- [x] ✅ Phase 8.6 — Yakimov audit (INCLUDED WITH RESTRICTIONS, gate INFEASIBLE); H-DEF SUPPORTED; Girija palm/eye
  exclusion manifests; Collings re-check; radiomics prior art (D-079 to D-093; commit "phase 8.6: …")
- [x] ✅ Phase 9 — Claim 3 v2 registration frozen (`ccca847`, tag `claim3-v2-registration`); precision simulation;
  Collings paired-device analysis (D-094 to D-101; commit "phase 9: Collings paired-device analysis")
- [x] ✅ CLAUDE.md split into compact memory + `docs/` (D-102; tag `claude-md-pre-split`)
- [x] ❌ Phase 10 — Claim 3 build: extractor (73) + perturbations built; §11 synthetic validation FAILED ((a) gamma,
  (c) Frangi density); fix unused; anchor not run (D-101, D-103 to D-106; commits `8fce77b`, "phase 10: …")
- [x] ✅ Phase 10.1 — post-failure §11 amendment (one-shot, committed before execution `c65840a`) VALIDATED; anchor
  calibrated (WB, gamma anchored; exposure fallback); prior-art update; resumable runner (D-106 to D-116)
- [x] ✅ Phase 11a — Claim 3 analysis code committed before any real feature (`9997ebc`, D-117, §14 AC1-AC23);
  dry run of the real loaders on 9 images PASSED, no outcome computed; RAM / timing finding (D-117 to D-123)
- [x] ✅ Phase 11c — Claim 1 results package `results/claim_1/` (T1-T6, F1-F8, README); repaired CIs/ICI/benefit
  forgone (D-125, D-057 part)
- [x] ✅ Phase 12 — Claim 1 v2: registration frozen (`3f458fa`, tag `claim1-v2-registration`), code before data
  (`025a256`); verdict PARTIALLY SUPPORTED (A-primary R2); fold-repeat dose-response done (D-126 to D-134)
- [ ] ⏳ Claim 3 staged run (D-134, D-124, D-116) — §4.1 mask-scale sensitivity first; PI overlay check; 4/6/12 workers
- [ ] ⏳ Claim 3 frozen analysis (`scripts/phase11_analyse.py` unchanged; cite D-133)
- [ ] ⏳ Claim 2 — definition axis (Yakimov; Girija 12 vs 12.5 case); Spisak partial confounder test (mlconfound);
  CP-AnemiC audit write-up; Locks 2024 instrument simulation (labelled simulation)
- [ ] ⏳ Claim 1b — documented NEGATIVE write-up (D-127; during synthesis)
- [ ] ⏳ Synthesis, figures, manuscript (one paper, D-070)
- [ ] ⏳ Screening pipeline DERIVED from the research results
- [ ] ⏳ Unplaced by D-126 (PI to place): Phase 8 C3-C5 on uncensored rows (D-057); ECE evidential bounds (D-040)
- [x] 🚫 Reproductions of published pipelines on Eyes-Defy — DROPPED (D-128)

## Working protocol and standing rules (full text `docs/project_record/working_protocol.md`)

- One phase per Claude Code session; sessions are cleared, so CLAUDE.md + `docs/` are the only carried context. Each
  phase writes `docs/phase_reports/<phase>.md` ending with an adherence section (every commitment checked, breaches
  declared) and appends to the adherence log in `docs/PROJECT_COMMITMENTS.md`.
- **Every phase produces a research result (D-071):** no standalone record phases.
- Each phase: ledger entries first; at the end update ledger, STATUS BOARD, OPEN list, PHASE CHECKLIST,
  `docs/CHANGELOG.md`, `docs/PROJECT_STATE.md`; then commit and push.
- **Citations:** check the local catalogue of the eleven foundational papers (`docs/project_record/foundational_papers.md`)
  and the verified lists in `docs/prior_art_v1.md`, `docs/prior_art_v2_decomposition.md`,
  `docs/source_verification_v1.md` BEFORE any web search. A citation in none of them is not used. Desai et al. 2026:
  DO NOT CITE (D-013).
- Pre-registration: registrations are frozen at a tagged commit before real data; clarifications/deviations go to the
  registration's deviations log and the ledger, never into the frozen body.
- Random seed 42 everywhere. Record library versions for anything that affects numerical results.
- Hard constraints (full text `docs/project_record/hard_constraints.md`): (1) existing datasets only; (2) patient
  images are never redistributed, committed, pasted into a chat, displayed or described individually: aggregates
  only; (3) cite every dataset used (Eyes-Defy; Girija only for its scoped uses; never CP-AnemiC); (4) no assumed GPU,
  RAM or absolute path; (5) tracked outputs aggregate-only, strata < 10 suppressed; (6) Claim 1b needs paired images:
  a stress test, never a deployment monitor; (7) power ceiling: blind-regime effects cannot be demonstrated at
  n = 217 / 1,366; such proposals are refused (D-048).
- Git remote `origin` = https://github.com/ItsTheDemiGod/PallorShift.git (public, permanent).
- Parked (A8): Phase 5c test efficiency; Girija depositor correspondence (`docs/project_record/parked_questions.md`).

## Commitments (full text `docs/PROJECT_COMMITMENTS.md`)

- A1 No claim without power (underpowered = INCONCLUSIVE + MDE).
- A2 No result without its limitation adjacent to it.
- A3 No quiet drift.
- A4 Prior art is checked before a claim is written, not after.
- A5 Negative results are reported as findings.
- A6 The pipeline is derived, not assumed.
- A7 Our own errors are reported, not quietly fixed.
- A8 Scope is the three claims (side questions are parked).
- A9 Decision ledger (now `docs/DECISION_LEDGER.md`); phase not complete until ledger, checklist, status board current.
- B1 Audit before build, always.
- B2 Classify every defect as repairable or not, explicitly.
- B3 Repair the repairable, then re-test (raw data immutable).
- B4 Never impute the outcome variable.
- B5 Selection on the outcome must be declared and quantified.
- B6 A dataset excluded from analysis may still serve as evidence.
- B7 Report the defect's cost, not only its existence.
- B8 Masking is mandatory for any cropped dataset.
- B9 Limitations are stated and the findings still lead.
- B10 Analysis proceeds on the data available.
- B11 Dataset quality is reported as a limitation adjacent to each result.
- B12 A limitation does not substitute for a result the data cannot support.
- C1 The three claims do not change without explicit agreement.
- C2 Geography: datasets from any country are in scope.
- C3 The deliverable: the paper, then a screening pipeline derived from the results.

## Datasets (full registry `docs/project_record/datasets.md`; protocol `docs/dataset_inclusion_protocol_v1.md`)

- **Eyes-Defy-Anemia** (doi:10.21227/t5s2-4j73, CC BY 4.0): INCLUDED WITH RESTRICTIONS; 218 participants (217 with
  Hb), India 95 / Italy 123; Claim 3 primary site (conjunctiva). Italy 1-31 prevalence discontinuity (R7).
- **Girija** (doi:10.21227/n7km-nr64, CC BY): SCOPED; label-free only, plus binary class for a RELATIVE
  informativeness check with mandatory caveat (D-095); Hb heaped (71% at 13.0), class = Hb < 12.5 donor cut; palm =
  Claim 3 primary, eye secondary, nail excluded (gate INFEASIBLE).
- **Yakimov 2024** (doi:10.1038/s41597-024-03895-9, CC0): INCLUDED WITH RESTRICTIONS; 250 patients, venous Hb; gate
  INFEASIBLE (nail 48 / skin 47 px): not a Claim 3 site; Claim 2 definition axis (D-097).
- **Collings 2016** (Dataverse doi:10.7910/DVN/L4MDKC, CC0): EXCLUDED as image dataset (tabular); supporting paired
  LX5/iPhone erythema-index evidence, n = 94 (D-096, D-100; anchor r = 1.636).
- **CP-AnemiC**: DROPPED (withdrawn; duplicates with conflicting labels); audit evidence only, never cited as data.
- **SEWA Rural**: PENDING (gated HF). **NiADA**: PENDING. **ImageHB**, **Hong et al. 2025**: requested (D-083).
- Declined/excluded: Blood_Dataset(HH), Sabir (PPG); Kaggle Bangladesh (CSV only); AI Hub skin (no Hb); others in
  protocol Part A.2/B.4-B.5.

## Code layout and conventions (full `docs/project_record/repository_layout.md`)

- Package `src/pallorshift/` (scripts add `src/` to `sys.path`): `config.py` (all paths via `PROJECT_ROOT` from
  `Path(__file__)`; `RANDOM_SEED = 42`; `MIN_CELL = 10`; `get_device()`), `data/` (repairs, hb_audit, site_audit,
  yakimov), `features/` (chromatic [FROZEN, 191 features, amendment v2.1], perturbations, structural),
  `evaluation/` (calibration, bootstrap, recalibration, synthetic, shift, decomposition, device_agreement [ICC]),
  `utils/` (hardware, figures). Scripts `scripts/phase*_*.py`.
- `data/` is git-ignored; **`data/raw` is immutable** (B3); repairs flag, never delete.
- Figures only via `pallorshift.utils.figures.save_figure(fig, name, contains_imagery=...)`; imagery →
  `results/figures_private/` (ignored); non-imagery → svg+pdf in `results/figures/` (PNG refused).
- Privacy guard `scripts/check_no_private_data.py` as `.git/hooks/pre-commit` (copy `scripts/pre-commit-hook.sh`;
  reinstall per machine). Blocks staged images, arrays, `data/`, `.env`. Never `--no-verify`.
- Tests: `.venv/Scripts/python -m pytest -q`. `tests/test_decomposition_generalised.py:42` is a **strict xfail** that
  records the Phase 8.1 registered validation failure (D-011): thresholds must not change, so it must keep xfailing.
- Environment: Python 3.12 venv `.venv`; install `requirements-torch.txt` (cu128) then `requirements.txt`; run
  `scripts/verify_environment.py` on each machine (`docs/project_record/environment_and_hardware.md`).

## Where to find things

- `docs/DECISION_LEDGER.md` — ledger protocol + every D-entry (D-001 onward, incl. superseded).
- `docs/CHANGELOG.md` — dated changelog of every phase.
- `docs/ARCHIVE_superseded_plans.md` — superseded roadmap blocks (do not act on).
- `docs/PROJECT_STATE.md` — self-contained handoff, updated every phase.
- `docs/PROJECT_COMMITMENTS.md` — commitments A1-A9, B1-B12, C1-C3 + adherence log.
- `docs/claim3_registration_v2.md` — Claim 3 v2 registration, FROZEN (tag `claim3-v2-registration`; §14 deviations log).
- `docs/claim1_registration_v2.md` — Claim 1 v2 registration, FROZEN (tag `claim1-v2-registration`; §9 deviations log).
- `docs/claim1b_registration_v2.md` — Claim 1b generalised registration (Phase 8.1; failed validation).
- `docs/analysis_plan_v1.md` (SEWA-only, superseded), `docs/analysis_plan_v2.md` (plan of record),
  `docs/analysis_plan_v2.1_amendment.md` (chromatic freeze, Italy rule).
- `docs/dataset_inclusion_protocol_v1.md` — inclusion criteria, screening outcome, exclusion log.
- `docs/repair_log.md` — every repair decision.
- `docs/prior_art_v1.md`, `docs/prior_art_v2_decomposition.md`, `docs/source_verification_v1.md` — prior art,
  verified citations, Jung Thm 4.1 verdict, persistent-homology proof (three tiers).
- `docs/phase_reports/` — one report per phase (latest `phase12_claim1_v2.md`); `docs/evidence/` — local-only screenshots.
- `docs/project_record/` (moved verbatim from CLAUDE.md at the split):
  - `project.md`, `research_thesis.md` — project framing and thesis;
  - `the_three_claims_under_test.md` — full claim wording, Claim 1b registration text, invariance tiers;
  - `why_this_is_novel.md`, `the_specific_published_claims_this_project_re_examines.md` — novelty, Desai finding;
  - `foundational_papers.md` — the eleven (+ Liao) verified citations;
  - `related_work.md` (Hong et al.), `related_work_and_positioning.md` (Islomova, Ramos-Soto, Wemyss, Rahat);
  - `measurement_background_that_motivates_claim_2.md` — Garcia-Casal, Locks figures;
  - `datasets.md` — dataset registry, SEWA columns, CP-AnemiC record;
  - `hard_constraints.md` — full hard constraints and code conventions;
  - `environment_and_hardware.md` — machine entries, machine-switch checklist, library versions;
  - `repository_layout.md` — file-by-file layout;
  - `project_risk_register.md` — R1-R7;
  - `calibration_framework.md`, `shift_framework.md`, `claim_3_test_of_record.md` (Phase 5b, superseded),
    `repairs.md`, `chromatic_features.md`, `perturbations.md`, `claim_1b_decomposition.md` — module APIs and results;
  - `phase_3_findings.md`, `phase_4_perturbation_findings.md` — key real-data findings;
  - `phase_roadmap.md`, `decisions_recorded_2026_12_09.md` — historical roadmap and Phase 8.2 decisions D1-D5;
  - `parked_questions.md`, `working_protocol.md` — full text;
  - `status_at_split.md` — status board and checklist as at the split.
