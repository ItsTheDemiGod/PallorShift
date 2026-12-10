# CLAUDE.md: PallorShift project memory

## STATUS BOARD (update every phase)

- **Current phase:** 9 (Claim 3 v2 registration + Collings paired-device analysis): ✅ COMPLETE (2026-12-10).
  Registration frozen at `ccca847` (tag `claim3-v2-registration`).
- **Last commit:** the commit "phase 9: Collings paired-device analysis" (hash in `git log`). Before it: `ccca847`
  "phase 9: Claim 3 v2 registration (frozen)".
- **Next action:** Claim 3 build: structural extractor, perturbation levels (anchor r = 1.636), §11 synthetic
  instrument validation BEFORE any real image (D-101).
- **Open PI decisions:** D-012 (Claim 1b, deferred until after Claim 3 and the Claim 1 finish);
  D-053 (precision-aware reproduction check, Phase 8.1).
- **Open follow-ups (not PI decisions):** D-005 (Locks simulation); D-046 (Liao supplement unread); D-057 (outstanding
  repairs, now in "Claim 1 finish"); D-063 ("Dataset_zip" contents unknown); D-083 (ImageHB and Hong data requests,
  awaiting reply).
- **Blocked items:** none (D-020 resolved by D-072).
- **Dataset candidates awaiting action:** ImageHB and Hong et al. 2025 (requested 2026-12-10, D-083). Yakimov 2024
  audited: INCLUDED WITH RESTRICTIONS, not a Claim 3 site (D-087).
- **Last updated:** 2026-12-10, Phase 9.

## LEDGER PROTOCOL

- Status marks: ⏳ OPEN · 🔄 IN PROGRESS · ✅ DONE · ❌ FAILED (attempted, did not work — a result, reported at full
  weight per A5) · 🚫 REJECTED (considered and decided against) · ⛔ SUPERSEDED (replaced by a later decision) · 🔒
  BLOCKED (waiting on something external).
- Entries are never deleted. Wording of a closed entry is never edited; corrections are appended as a dated line.
- A change of position is a NEW entry whose "Supersedes" names the old one; the old one gets ⛔ and "Superseded by".
- Each phase: at start, add new decisions as ⏳/🔄; at end, update statuses, tick the phase checklist, update the status
  board, then commit.
- Every entry needs an Evidence line (file:line, commit hash, or "PI decision in planning chat, <date>"). No entry
  without a source.

(Governing commitment: A9, `docs/PROJECT_COMMITMENTS.md`. CLAUDE.md line numbers in Evidence lines refer to this file
as committed in Phase 8.3; later phases that insert text above them shift them, so each Evidence line also names the
section or quotes the anchor where that matters.)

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
- [ ] ⏳ Claim 3 build — structural extractor (73 features, three tiers), perturbation levels, §11 instrument
  validation on synthetic phantoms (D-101)
- [ ] ⏳ Claim 3 run — 2×2 feature family × shift family with the crossover prediction; informativeness; real shifts
- [ ] ⏳ Claim 1 finish — recompute bootstrap CIs, ICI, benefit-forgone on censoring-repaired numbers; fold-repeat
  Phase 4 dose-response; re-run Phase 8 C3–C5 on uncensored rows (D-057); ECE evidential bounds
- [ ] ⏳ Claim 2 — definition axis (incl. Girija stated-vs-implemented label); Spisak partial confounder test
  (mlconfound); CP-AnemiC audit write-up; Locks 2024 instrument simulation (labelled simulation)
- [ ] ⏳ Claim 1b decision — v3 registration or negative write-up (PI decision D-012)
- [ ] ⏳ Reproductions of published pipelines on Eyes-Defy (scope not yet decided; all attempts reported)
- [ ] ⏳ Synthesis, figures, manuscript (one paper, D-070)
- [ ] ⏳ Screening pipeline DERIVED from the research results

## DECISION LEDGER

Mapping to the Phase 8.2 decision labels (section "Decisions recorded 2026-12-09", kept unchanged): D1 = D-002,
D2 = D-006, D3 = D-003 and D-005, D4 = D-012, D5 = D-048. Entries D-001 to D-021 were seeded by the PI in the Phase 8.3
prompt and verified against the repository; D-022 onward were backfilled from the repository in Phase 8.3.

### D-001 ✅ DONE — Claim 1b ADDED alongside Claim 1, not substituted
- Decided: 2026-12-09 · By: PI · Phase: 6
- Earlier: Phase 4 (perturbation) proposed a narrower score-monotone Claim 1 for the PI's decision (not adopted)
- Now: Claim 1 stands as pre-registered and is reported as tested (prior-shift axis confirmed, strong-chromatic-shift
  prediction failed); Claim 1b (regime boundary) is added, registered as data-derived
- Why: changing Claim 1 after its prediction failed would be post hoc; the regime boundary is a separate, testable claim
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:796; commit `ff280ec`
- Outcome: Claim 1b registered in Phase 7 (D-038); untested
- Status history: 2026-12-09 ✅ Phase 6

### D-002 ⛔ SUPERSEDED — Claim 3 moved ahead of further Claim 1b work; agreed sequence as in the Phase Checklist
- Decided: 2026-12-09 · By: PI · Phase: 8.2 (decision D1)
- Earlier: Phases 7-13 sequence with Claim 1b (Phases 8-10) before the structural extractor (Phase 11) (D-039)
- Now: Phase 8.5, then Claim 3, then Claim 2's testable halves, then Claim 1b (D-012), then reproduction, ECE bounds,
  synthesis, pipeline
- Why: Claim 3 is the only clean novelty (F10) and the best-resourced experiment; Claim 1b failed its validation
- Supersedes: D-039 (in part) · Superseded by: D-069
- Evidence: CLAUDE.md:1838; CLAUDE.md:1817; commit `e8fd3be`
- Outcome: sequence adopted; Phase 8.5 is next
- Status history: 2026-12-09 ✅ Phase 8.2; 2026-12-10 ⛔ Phase 8.5 (order of work replaced by D-069)

### D-003 ✅ DONE — Claim 2 split into three axes: definition (testable now), covariate (testable now), instrument (needs SEWA, or Locks 2024 simulation)
- Decided: 2026-12-09 · By: PI · Phase: 8.2 (decision D3)
- Earlier: Claim 2 as one label-instrument decomposition on SEWA's paired Hb measurements (archived roadmap entry
  "SEWA label-instrument decomposition")
- Now: three axes, two testable on current data
- Why: SEWA is pending; B10 forbids waiting on it
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1844; commit `e8fd3be`
- Outcome: definition axis partly shown (Phase 3 Exp. 3); covariate and instrument axes not yet run
- Status history: 2026-12-09 ✅ Phase 8.2

### D-004 ✅ DONE — Spisak's partial confounder test (GigaScience 2022, mlconfound) is the method of record for Claim 2's covariate axis
- Decided: 2026-12-09 · By: PI on Claude Code finding · Phase: 7 (recorded as correction 4 in Phase 7.1)
- Earlier: idea 5b proposed a new statistic for "share of score variance due to site"
- Now: Spisak's test, H0 ŷ ⊥ c | y; its R² reported as Spisak's test statistic, never as "share of score variance due
  to site". No invented statistic
- Why: prior art (Phase 7 verdict ADJACENT bordering TAKEN) already provides a valid test
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:848; commits `43c1142`, `7d854c6`
- Outcome: not yet run (Claim 2 phase)
- Status history: 2026-12-09 ✅ Phase 7.1

### D-005 ⏳ OPEN — Locks 2024 paired capillary/venous shift (51.1% vs 37.5%) propagated as a labelled simulation for the instrument axis
- Decided: 2026-12-09 · By: PI · Phase: 8.2 (decision D3)
- Earlier: —
- Now: simulation route approved; it MUST be labelled a simulation grounded in published measurement, never this
  project's own measurement
- Why: the instrument axis cannot be measured without SEWA's paired Hb
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1844 (instrument bullet); commit `e8fd3be`
- Outcome: pending (Claim 2 phase)
- Status history: 2026-12-09 ⏳ Phase 8.2

### D-006 ✅ DONE — Tongue dropped as a site; sites are conjunctiva, palm, nail bed
- Decided: 2026-12-09 · By: PI · Phase: 8.2 (decision D2)
- Earlier: structural feature list included tongue ("papillary texture")
- Now: conjunctiva, palm, nail bed; SEWA's tongue images still exist but are not a planned site
- Why: no tongue dataset exists on IEEE DataPort or elsewhere
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1840; commit `e8fd3be`
- Outcome: `src/pallorshift/features/structural.py` docstring corrected in Phase 8.3 (it still named papillary texture)
- Status history: 2026-12-09 ✅ Phase 8.2

### D-007 ✅ DONE — Girija INCLUDED for label-free analysis, EXCLUDED for label-dependent analysis
- Decided: 2026-12-09 · By: PI · Phase: 8.2
- Earlier: Girija EXCLUDED outright (D-029)
- Now: SCOPED. Label-dependent: excluded (71% of Hb exactly 13.0; class = 12.5 g/dL donor cut; criterion 1 not
  repairable under B4). Label-free (feature stability, structural invariance): included under B6. Licence CC BY verified
  by the PI. Palm and nail images not yet audited (B1)
- Why: B6, a dataset too broken for a screening claim can still serve label-free analysis
- Supersedes: D-029 · Superseded by: —
- Evidence: CLAUDE.md:1257;
  docs/dataset_inclusion_protocol_v1.md:168; commit `e8fd3be`
- Outcome: palm and nail audit scheduled in Phase 8.5
- Status history: 2026-12-09 ✅ Phase 8.2
- 2026-12-10 (Phase 8.6): NARROWED by D-080: the binary class may be used for a RELATIVE informativeness check
  (chromatic vs structural) on Girija palm and eye, only if the Phase 8.6 deferral-label test supports H-DEF, with the
  limitation stated adjacent (B11). Continuous Girija Hb remains unusable.

### D-008 ✅ DONE — CP-AnemiC dropped
- Decided: 2026-12-05 · By: PI on Claude Code finding · Phase: 1b
- Earlier: CP-AnemiC was the first dataset to be ingested
- Now: DROPPED; kept untracked as audit evidence only; never modelled, never cited as a data source
- Why: withdrawn by its depositors; 303 byte-identical files in 91 groups with conflicting Hb, age, sex or hospital;
  background-removed crops with no EXIF
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1212; commit `4fea4a0`;
  `docs/phase_reports/phase1_cp_anemic_closeout.md`
- Outcome: dropped; continued 2025 use by others recorded (D-060)
- Status history: 2026-12-05 ✅ Phase 1b

### D-009 ✅ DONE — Italy treated as a single (pooled) cohort with a reported sensitivity analysis
- Decided: 2026-12-09 · By: PI (amendment v2.1, authored by the PI) · Phase: 4 (perturbation)
- Earlier: Phase 3 recorded Italy as "two batches" (R7 original wording)
- Now: primary analyses pool Italy as distributed (n = 122 with Hb); a sensitivity analysis stratified at the observed
  prevalence discontinuity (Italy 1-31 vs 32-123) accompanies every Italian result; no batch cause asserted
- Why: pooling a known heterogeneity without disclosure would commit the error the paper identifies
- Supersedes: — · Superseded by: —
- Evidence: docs/analysis_plan_v2.1_amendment.md:60; commit `01acce1`;
  CLAUDE.md:1430
- Outcome: applied in the India → Italy pilot (Italy 1-31 inconclusive; Italy 32-123 not computable, 2 events)
- Status history: 2026-12-09 ✅ Phase 4 (perturbation)

### D-010 ❌ FAILED — Pre-registered prediction "colour shifts leave ranking intact"
- Decided: 2026-12-09 (prediction registered in amendment v2.1 before the first fit) · By: PI · Phase: 4 (perturbation)
- Earlier: Claim 1's real-image premise that lighting and white balance act monotonically on a colour score
- Now: FAILED on both datasets for every colour perturbation. Registered wording: "under colour perturbations AUROC
  stays approximately unchanged while the calibration slope and intercept move". Eyes-Defy ΔAUROC at dataset scale:
  white balance −0.133, illuminant −0.309, exposure −0.152, melanin −0.105 (gamma −0.027 the exception). Beyond that
  scale the ranking inverted: white balance 2×/3× Eyes-Defy AUROC 0.187/0.171 after the censoring repair (0.264/0.324
  before)
- Why: image-level colour shift is not a score-monotone transformation for a 191-feature linear model
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase4_perturbation.md:168;
  docs/phase_reports/phase8_1_generalised.md:66; commits `167e706`,
  `19d7aa9`
- Outcome: reported at full weight (A5); led to D-001 (Claim 1 not reformulated; Claim 1b added)
- Status history: 2026-12-09 ❌ Phase 4 (perturbation); 2026-12-09 numbers repaired Phase 8.1 (verdict unchanged)

### D-011 ❌ FAILED — Phase 8.1 generalised decomposition failed its registered synthetic validation
- Decided: 2026-12-09 · By: Claude Code, declared (registered rule applied) · Phase: 8.1
- Earlier: registration v2 claimed the curved_monotone case holds by construction
- Now: D1 returns FAILS (false positive) on curved_monotone at prevalence 0.15, both seeds (tercile-median range
  0.24/0.23 > 0.2). Diagnosis: 4 knots at pooled quantiles of s sit mostly in the majority class, so the spline
  under-fits the minority class. Thresholds NOT changed after seeing the failure; the test is kept as a strict xfail.
  Method not applied to real data; Part 4 verdict NOT EVALUATED
- Why: registered rule (registration section 6): a failed validation means the method is not applied
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_1_generalised.md:30;
  docs/phase_reports/phase8_1_generalised.md:33;
  tests/test_decomposition_generalised.py:42; commits `47453ca`, `19d7aa9`
- Outcome: FAILED; continuation is D-012
- Status history: 2026-12-09 ❌ Phase 8.1

### D-012 ⏳ OPEN — Claim 1b: attempt a one-shot v3 registration, or take the negative result (PI)
- Decided: — (open) · By: PI · Phase: 8.2 (decision D4)
- Earlier: Claim 1b to proceed to the Phase 10 confirmatory test (D-039)
- Now: open. A v3 registration is legitimate (the failure was synthetic; no real-data result was seen). If v3 passes
  synthetic validation, runs on real data and fails, there is no v4. Even a passing v3 cannot demonstrate the blind
  regime on current cohorts (power ceiling, D-048)
- Why: v3 candidates (5 knots or class-balanced knots; D1 bound calibrated on synthetic misfit; cross-fitted score)
  would be assumption-shopping without a PI decision
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1854; docs/phase_reports/phase8_1_generalised.md:147
- Outcome: pending
- Status history: 2026-12-09 ⏳ Phase 8.2
- PI 2026-12-10: not closed; decision deferred until after Claim 3 and the Claim 1 finish.

### D-013 ✅ DONE — "Desai et al. 2026" withdrawn
- Decided: 2026-12-09 · By: PI · Phase: 8.2
- Earlier: one of two published claims this project re-examined
- Now: withdrawn; DO NOT CITE. Absent from the eleven uploaded papers, PubMed, exact-title and medRxiv-targeted search;
  probable citation error (PI: probable origin Claude). The real Desai item is the 2025 SEWA protocol (no results)
- Why: unverifiable citation (A7; catalogue rule)
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1085; CLAUDE.md:1074; commit `e8fd3be`
- Outcome: removed from the framing; one further PDF check outstanding (D-047)
- Status history: 2026-12-09 ⏳ Phase 6 (UNVERIFIED); 2026-12-09 ✅ Phase 8.2
- 2026-12-09 (Phase 8.3 addendum): the further PDF is Liao 2026 (PI); checked, no Desai text in it; D-047 closed by
  D-064. Nothing outstanding on this entry.

### D-014 ✅ DONE — Venue: medical informatics / digital health, not an ML venue
- Decided: 2026-12-09 · By: PI · Phase: planning chat before Phase 8.3
- Earlier: `docs/prior_art_v1.md` S7 lists candidate venues as "recorded, not decided"
- Now: medical informatics / digital health venue
- Why: PI decision (reason not recorded in the repository)
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-09; earlier position docs/prior_art_v1.md:358
- Outcome: no specific journal chosen
- Status history: 2026-12-09 ✅ Phase 8.3 (recorded)

### D-015 ✅ DONE — Paper years follow the PDFs, not the planning-chat handoff: Xu 2024, Brehm 2024, Esfahani 2026
- Decided: 2026-12-09 · By: PI on Claude Code finding · Phase: 8.2 (catalogue), recorded 8.3
- Earlier: planning-chat handoff gave Xu 2023, Brehm 2023, Esfahani 2025
- Now: Xu 2024 (accepted 2023), Brehm 2024 (online 2023), Riazi Esfahani 2026 (accepted Nov 2025), read from the PDFs
- Why: the issue year on the PDF is the citable year
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:927; CLAUDE.md:928; CLAUDE.md:931; commit `e8fd3be`
- Outcome: Phase 8.3 searched CLAUDE.md, README.md and docs/ for the three wrong years: no occurrence found, nothing
  changed
- Status history: 2026-12-09 ✅ Phase 8.2; verified 2026-12-09 Phase 8.3

### D-016 ✅ DONE — Rahat et al. 2026 recorded as CONTRARY EVIDENCE to Claim 1's strong form; Wemyss 2025 as COMPETING/ADJACENT work, not read
- Decided: 2026-12-09 · By: PI · Phase: 8.3
- Earlier: Rahat listed only among verified prior art (Phase 7.1); Wemyss listed as V45/V46, metadata only
- Now: Rahat (Discover AI 6:1549, doi 10.1007/s44163-026-02520-5; external AUC 0.997 → 0.665, so ranking broke with
  calibration) is contrary evidence, not competing work. Wemyss 2025 is competing/adjacent work, status "not read —
  must be read before Claim 3 is written". The repo holds TWO Wemyss 2025 records: V45 (Physiol Meas, pregnant women)
  and V46 (EMBC, "Pitfalls in Using Pallor of the Eye…"); V46 is the one bearing on Claim 3
- Why: positioning must separate evidence against a claim from competing claims
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:2188; docs/prior_art_v1.md:154;
  docs/prior_art_v1.md:153
- Outcome: both added to "Related work and positioning" (Phase 8.3)
- Status history: 2026-12-09 ✅ Phase 8.3
- 2026-12-10 (Phase 8.6): Wemyss V46 READ by the PI and reclassified as MOTIVATION for Claim 3, not competing work
  (D-085). The "must be read before Claim 3 is written" requirement is closed. V45 still not read.

### D-017 ✅ DONE — Erratum (A7): commit 19d7aa9's message overstates Phase 8.1
- Decided: 2026-12-09 · By: PI on Claude Code finding · Phase: 8.3
- Earlier: commit `19d7aa9` message "feat: phase 8.1 generalised decomposition validated and applied, claim 1b verdict"
- Now: the truth is validation FAILED, the method was NOT applied to real data, and the verdict is NOT EVALUATED.
  History is not rewritten; this entry is the correction
- Why: A7, own errors reported, not quietly fixed
- Supersedes: — · Superseded by: —
- Evidence: commit `19d7aa9`; docs/phase_reports/phase8_1_generalised.md:1
- Outcome: recorded
- Status history: 2026-12-09 ✅ Phase 8.3

### D-018 ✅ DONE — Eyes-Defy raw junk (__MACOSX tree, .DS_Store, two "._95" files) is not deleted; loaders must exclude it
- Decided: 2026-12-09 · By: PI · Phase: 8.3
- Earlier: —
- Now: raw is immutable (B3). Phase 8.3 listing (read-only): `__MACOSX/` tree; 194 `.DS_Store` files; the two "_95"
  files are AppleDouble files `__MACOSX/dataset anemia/{India,Italy}/._95`. Outside `__MACOSX` every file is jpg (218),
  png (644), xlsx (2) or docx (1)
- Why: B3
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-09; loaders read (no change):
  src/pallorshift/data/repairs.py:163,
  src/pallorshift/data/repairs.py:93,
  scripts/phase3_repairs.py:33,
  scripts/phase2_dual_dataset_audit.py:62
- Outcome: loaders ALREADY exclude the junk: they read from `dataset anemia/` (never `__MACOSX/`), take only `.jpg`
  photos and `.png` masks, skip names starting `._`, and iterate numeric participant folders only. The Phase 2 audit
  inventories every file on purpose and flags junk with `is_junk`. No follow-up needed
- Status history: 2026-12-09 ✅ Phase 8.3

### D-019 ✅ DONE — mlconfound is added to requirements at the start of the Claim 2 phase, not now
- Decided: 2026-12-09 · By: PI · Phase: 8.3
- Earlier: —
- Now: not installed; `requirements.txt` has no mlconfound (checked Phase 8.3)
- Why: no dependency before the phase that uses it
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-09; `requirements.txt` (no entry)
- Outcome: deferred to the Claim 2 phase
- Status history: 2026-12-09 ✅ Phase 8.3

### D-020 ⛔ SUPERSEDED — Girija archive-vs-disk count verification
- Decided: 2026-12-09 · By: PI · Phase: 8.3
- Earlier: —
- Now: `Dataset.7z` is not on disk (Phase 8.3: no .7z or .zip under `data/raw/`; `data/raw/girija/Dataset/` holds
  Eye, Nail Beds, Palm and Patient_Info.csv). Phase 8.5 reports disk counts; the archive check stays blocked
- Why: needs the archive, which only the PI can supply or re-download
- Supersedes: — · Superseded by: D-072
- Evidence: PI decision in planning chat, 2026-12-09; disk listing, Phase 8.3
- Outcome: pending the PI
- Status history: 2026-12-09 🔒 Phase 8.3; 2026-12-09 🔒 Phase 8.3 addendum (re-searched, still not found);
  2026-12-10 ⛔ Phase 8.5 (resolved by D-072: archive not retained, verification not possible)
- 2026-12-09 (Phase 8.3 addendum): the PI stated `Dataset.7z` is in `data\raw\girija`. Searched with
  `Get-ChildItem -Recurse -Force -Include *.7z,*.zip,*.rar` over `data\raw\girija` and all of `data\raw`: no archive.
  Also searched the whole repo (only a `.venv` test-fixture zip) and `Downloads` recursively for `Dataset*.7z|zip`:
  none. `data\raw\girija` holds only the extracted `Dataset\` folder (Eye, Nail Beds, Palm, Patient_Info.csv; 18,482
  files, created on disk 2026-12-08 22:12-22:13; file modified times 2026-07-03 to 2026-08-20, all before the
  record's "Last updated 11/11/2026", which suggests, but cannot show, that our copy predates that update). Not an A7
  error: the Phase 8.3 "not on disk" finding stands. Stays 🔒 until the PI places the archive. A `.7z` there would be
  git-ignored (`.gitignore:3 data/**`, checked with `git check-ignore`).

### D-021 ✅ DONE — Decision ledger, status board and phase checklist adopted (commitment A9)
- Decided: 2026-12-09 · By: PI · Phase: 8.3
- Earlier: decisions scattered across CLAUDE.md sections, the changelog and phase reports; roadmap mixed current and
  superseded plans
- Now: this ledger, status board and checklist; superseded roadmap text moved verbatim to the ARCHIVE
- Why: earlier and current positions must never be mixed
- Supersedes: — · Superseded by: —
- Evidence: docs/PROJECT_COMMITMENTS.md:55; `docs/phase_reports/phase8_3_decision_ledger.md`
- Outcome: done. Record fixes in Phase 8.3: registry "Current reality" line; R1 "tier-2 external arm" (and its B10 conflict flagged); Wemyss and
  Rahat in Related work; three stub docstrings; `test_decomposition.py` count 12 → 11; protocol R-ED5 correction line;
  pointer stubs for Phases 6, 7, 7.1 in `docs/phase_reports/`; 15 roadmap blocks archived
- Status history: 2026-12-09 ✅ Phase 8.3

### D-022 ✅ DONE — Phase 2 "30 misaligned Eyes-Defy masks" flag withdrawn
- Decided: 2026-12-09 · By: Claude Code, declared · Phase: 3
- Earlier: Phase 2: 30 participants have a mask not aligned with the photo (restriction R-ED5)
- Now: an edge-blending artefact of the Italy 1-31 white-background batch in the check itself; eroded r ≥ 0.985
  everywhere; 0 masks excluded
- Why: A7
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1620; commit `3a8b87e`
- Outcome: withdrawn. 2026-12-09 (Phase 8.3): protocol B.1 R-ED5 still carried the flag; a dated correction line was
  appended there
- Status history: 2026-12-09 ✅ Phase 3

### D-023 ✅ DONE — Phase 5 "size 0.19" of the fixed-model block test was overstated
- Decided: 2026-12-06 · By: Claude Code, declared · Phase: 5b
- Earlier: Phase 5: the fixed-model paired test has size 0.19
- Now: 0.19 was one source draw; the average is 0.092 (prevalence 0.3) and 0.074 (0.5), about double nominal; the
  test is replaced for Claim 3 (D-024)
- Why: A7
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:2027; commit `63bbf80`
- Outcome: corrected in the Phase 5 report, docstrings and CLAUDE.md
- Status history: 2026-12-06 ✅ Phase 5b

### D-024 ⛔ SUPERSEDED — Claim 3 test of record: `d_slope_departure`, bootstrap refit with the target resampled
- Decided: 2026-12-06 · By: Claude Code, declared (plan v1 committed before any SEWA data) · Phase: 5b
- Earlier: Phase 5 `paired_calibration_difference_test` (fixed model)
- Now: |b_chrom − 1| − |b_struct − 1|, bootstrap refit, BH q = 0.05 per axis. ICI difference dropped (no gain); joint
  Wald difference disqualified (direction-biased); squared deviation identical by construction
- Why: size under Null B near nominal; the alternatives were no better or biased
- Supersedes: — · Superseded by: D-068
- Evidence: CLAUDE.md:1563; commit `63bbf80`; `docs/analysis_plan_v1.md`
- Outcome: test of record; label-dependent Claim 3 underpowered at real sizes (R4)
- Status history: 2026-12-06 ✅ Phase 5b; 2026-12-10 ⛔ Phase 8.5 (Claim 3 test redesigned by the PI, D-068)

### D-025 ✅ DONE — Claim 1b P1 must use γ_eff = γ̂/(1+β)², not γ̂ (erratum)
- Decided: 2026-12-09 · By: Claude Code, declared · Phase: 7.1
- Earlier: registered P1 evaluated Jung's relation at γ̂
- Now: γ_eff = γ̂/(1+β)²; P2 b = 1/((1+β)(1+γ_eff)), a = μ̄·γ_eff/(1+γ_eff) − α·b. Registered wording left as
  registered; amendment goes into the next registration
- Why: Jung's theorem applies only after rescaling s' = α + (1+β)s + ε
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:834; commit `7d854c6`
- Outcome: validated in the Phase 8 gate (negative control: γ̂ gives AUROC error 0.057)
- Status history: 2026-12-09 ✅ Phase 7.1

### D-026 ✅ DONE — σ²_w under the frozen model moves in a dataset-dependent direction (prompt premise contradicted on Eyes-Defy)
- Decided: 2026-12-09 · By: Claude Code, declared · Phase: 8.1
- Earlier: Phase 8.1 prompt premise: optimism inflates σ²_w (and so deflates γ)
- Now: apparent σ²_w is 5.3× SMALLER than the held-out value on Eyes-Defy and 2.3× LARGER on Girija
- Why: measured
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_1_generalised.md:88; commit `19d7aa9`
- Outcome: frozen-model design also fails D4 (apparent b 8.6 / 3.6); input to D-012
- Status history: 2026-12-09 ✅ Phase 8.1

### D-027 ✅ DONE — Phase 9 "doubles as real-shift validation of the decomposition" retracted
- Decided: 2026-12-09 · By: PI · Phase: 7.1 (correction 1)
- Earlier: Phase 9 (Girija → Eyes-Defy transfer) doubles as real-shift validation of Claim 1b
- Now: no paired images there, so only distribution-level tests; Phase 10 alone carries the confirmatory load
- Why: Claim 1b needs paired clean/perturbed images
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1790; commit `7d854c6`
- Outcome: retracted
- Status history: 2026-12-09 ✅ Phase 7.1

### D-028 ⛔ SUPERSEDED — The IEEE DataPort (Girija) set as the tier-2 external arm
- Decided: 2026-12-05 · By: PI · Phase: 1b
- Earlier: —
- Now: (as decided then) SEWA primary; the IEEE DataPort set the tier-2 external arm if its access resolved
- Why: CP-AnemiC dropped
- Supersedes: — · Superseded by: D-029
- Evidence: CLAUDE.md:1958 (changelog, Phase 1b); commit `4fea4a0`
- Outcome: superseded when the Phase 2 audit excluded Girija
- Status history: 2026-12-05 ✅ Phase 1b; 2026-12-08 ⛔ Phase 2

### D-029 ⛔ SUPERSEDED — Girija EXCLUDED (criteria 1, 3; 4 unverified)
- Decided: 2026-12-08 · By: PI on Claude Code finding · Phase: 2
- Earlier: tier-2 external arm (D-028)
- Now: (as decided then) excluded from modelling; kept as audit evidence
- Why: Hb heap, donor-cut class, cross-participant duplicates, licence page "Access denied"
- Supersedes: D-028 · Superseded by: D-007
- Evidence: docs/dataset_inclusion_protocol_v1.md:119; CLAUDE.md:1252;
  commit `8fc1838`
- Outcome: superseded by the scoped status
- Status history: 2026-12-08 ✅ Phase 2; 2026-12-09 ⛔ Phase 8.2

### D-030 ⛔ SUPERSEDED — SEWA as the sole dataset
- Decided: 2026-12-05 · By: PI · Phase: 1b
- Earlier: CP-AnemiC plus SEWA
- Now: (as decided then) SEWA the sole dataset; all three claims within SEWA alone (R1)
- Why: CP-AnemiC dropped
- Supersedes: — · Superseded by: D-031
- Evidence: CLAUDE.md:1958 (changelog, Phase 1b); commit `4fea4a0`
- Outcome: superseded by the multi-dataset redesign
- Status history: 2026-12-05 ✅ Phase 1b; 2026-12-08 ⛔ Phase 2

### D-031 ✅ DONE — Project reframed as a multi-dataset transportability benchmark, calibration the primary endpoint
- Decided: 2026-12-08 · By: PI · Phase: 2
- Earlier: SEWA-only study (D-030); analysis plan v1
- Now: leave-one-dataset-out on the Phase 5 harness across every dataset passing the inclusion protocol; plan of
  record `docs/analysis_plan_v2.md`
- Why: SEWA pending; dependence on one dataset
- Supersedes: D-030 · Superseded by: —
- Evidence: CLAUDE.md:774; commit `8fc1838`
- Outcome: only one dataset passes for label-dependent analysis, so LODO cannot yet run
- Status history: 2026-12-08 ✅ Phase 2

### D-032 ✅ DONE — Phases 4 and 5 built on synthetic data with known truth before any real dataset
- Decided: 2026-12-05 · By: PI · Phase: 1b
- Earlier: order 0-8 as numbered
- Now: 0, 1, 1b, 4, 5 first (the later order in that paragraph is superseded by D-002)
- Why: a calibration metric's correctness cannot be verified on real data
- Supersedes: — · Superseded by: — (later ordering: D-002)
- Evidence: CLAUDE.md:2277 (ARCHIVE); commits `fac54cf`, `83c7011`
- Outcome: both frameworks verified on synthetic data
- Status history: 2026-12-05 ✅ Phase 1b

### D-033 ✅ DONE — Primary cross-domain calibration metric is the joint logistic recalibration pair (a, b)
- Decided: 2026-12-05 · By: Claude Code, declared (evidence table) · Phase: 4 (calibration framework)
- Earlier: brief listed ECE, Brier and MCE as calibration measures
- Now: joint (a, b) with CIs primary; ICI, equal-mass ECE, O/E secondary within domain; Brier, raw AUPRC,
  equal-width ECE, MCE never compared raw across domains
- Why: the only measure found base-rate invariant (under logit-linear miscalibration), binning-free and
  direction-preserving
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1481; commit `fac54cf`
- Outcome: in force
- Status history: 2026-12-05 ✅ Phase 4 (calibration)

### D-034 ✅ DONE — Chromatic feature set frozen (amendment v2.1)
- Decided: 2026-12-09 · By: PI · Phase: 4 (perturbation)
- Earlier: definitions editable
- Now: frozen at `3a8b87e` (191 features); changes only by a further dated amendment
- Why: pre-specification before the first model fit on Eyes-Defy
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1640; commit `01acce1`
- Outcome: in force
- Status history: 2026-12-09 ✅ Phase 4 (perturbation)

### D-035 ✅ DONE — Masking mandatory; colour read from the source photo inside the repaired mask, never from cut-outs
- Decided: 2026-12-09 · By: Claude Code, declared; made commitment B8 by the PI · Phase: 3
- Earlier: Phase 2 considered unmasked colour statistics; cut-out pixels as a stand-in for the photo
- Now: masked tissue pixels only; Eyes-Defy colour from the EXIF-oriented photo inside the repaired mask
- Why: Girija fill-only features reach AUROC 0.654; one participant's 16-bit cut-outs are about 67 grey levels off
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1637; docs/PROJECT_COMMITMENTS.md:115;
  commit `3a8b87e`
- Outcome: in force
- Status history: 2026-12-09 ✅ Phase 3

### D-036 ✅ DONE — Novelty verdicts F1-F10 (grouped)
- Decided: 2026-12-09 · By: Claude Code, declared; accepted by the PI · Phase: 6
- Earlier: the project's findings presented as its own contributions
- Now: ESTABLISHED F1, F2, F3, F7, F9; PARTIALLY ESTABLISHED F4, F5, F6, F8; NOVEL AS FAR AS SEARCHED F10 (Claim 3).
  Claim 1's contribution shrinks to the first measurement in surface-image anaemia screening
- Why: A4 prior art search
- Supersedes: — · Superseded by: —
- Evidence: docs/prior_art_v1.md:241; commit `ff280ec`
- Outcome: in force; A4 reopens for every new claim
- Status history: 2026-12-09 ✅ Phase 6

### D-037 ⛔ SUPERSEDED — Phase 6 Claim 1b placeholder (Spearman-rho candidate)
- Decided: 2026-12-09 · By: PI · Phase: 6
- Earlier: —
- Now: (as decided then) Claim 1b as a placeholder regime-boundary claim with a Spearman-rho candidate test
- Why: C1 decision (D-001)
- Supersedes: — · Superseded by: D-038
- Evidence: CLAUDE.md:828; commit `ff280ec`
- Outcome: replaced, not an error (A7 note in Phase 7)
- Status history: 2026-12-09 ✅ Phase 6; 2026-12-09 ⛔ Phase 7

### D-038 ✅ DONE — Claim 1b wording of record registered (score-displacement decomposition)
- Decided: 2026-12-09 · By: PI · Phase: 7
- Earlier: Phase 6 placeholder (D-037)
- Now: wording of record in "The three claims under test"; data-derived, untested; confirmatory test only on
  out-of-battery perturbations. Prior art ADJACENT, close to TAKEN (Jung 2017 Thm 4.1; Vergouwe 2010; Nieboer 2016)
- Why: the paired per-image decomposition is the only part not already published
- Supersedes: D-037 · Superseded by: —
- Evidence: CLAUDE.md:808; commit `43c1142`
- Outcome: generalised method failed validation (D-011); next step D-012
- Status history: 2026-12-09 ✅ Phase 7

### D-039 ⛔ SUPERSEDED (in part) — Phases 7-13 sequence (five lines of enquiry)
- Decided: 2026-12-09 · By: PI · Phase: 7
- Earlier: Phase 7 = Claim 1b; Phase 8 = structural extractor and Claim 3
- Now: (as decided then) 7 prior art; 8 decomposition; 9 F6 repair; 10 Claim 1b confirmatory; 11 structural
  extractor (Claim 3); 12 reproduction; 13 ECE bounds and synthesis. The claim mapping (A8) still stands
- Why: approval of five lines of enquiry
- Supersedes: — · Superseded by: D-002 (ordering)
- Evidence: CLAUDE.md:1786; commit `43c1142`
- Outcome: ordering superseded; the content of Phases 12 and 13 survives in the checklist
- Status history: 2026-12-09 ✅ Phase 7; 2026-12-09 ⛔ Phase 8.2

### D-040 ✅ DONE — Idea 5a (ECE evidential bounds) scoped down to an audit tool for published anaemia ECE claims
- Decided: 2026-12-09 · By: PI · Phase: 7.1 (correction 5)
- Earlier: a contribution to calibration-error theory
- Now: an audit tool only; bias and consistency results are prior art
- Why: Kumar 2019, Roelofs 2022, Błasiok 2023, TCE 2023, Berta 2026
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:804; commit `7d854c6`
- Outcome: in force (ECE bounds phase pending)
- Status history: 2026-12-09 ✅ Phase 7.1

### D-041 ✅ DONE — Claim 3 invariance stratification in three tiers, each feature's tier pre-specified before computing
- Decided: 2026-12-09 · By: Claude Code, declared (proof in `docs/source_verification_v1.md` S4) · Phase: 7.1
- Earlier: Phase 7 idea 5c: structural/persistence features treated as invariance classes, property unproved (v2 U8)
- Now: Tier 1 order-based topology and geometry; Tier 2 persistence-valued and ratio features (sub-group invariance);
  Tier 3 grayscale texture (not invariant). Lifetimes are not invariant to monotone maps
- Why: proof that a strictly increasing filtration map preserves pairing but not lifetimes
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:870; commit `7d854c6`
- Outcome: in force for the Claim 3 phase
- Status history: 2026-12-09 ✅ Phase 7.1

### D-042 ✅ DONE — Score of record is the uncensored deployed logit; rows with p_raw exactly 0/1 lost without a refit
- Decided: 2026-12-09 · By: PI on Claude Code finding · Phase: 8
- Earlier: Phase 4 stored `p` clipped at 1e-12
- Now: uncensored logit recovered per fold; rows with p_raw exactly 0/1 (Eyes-Defy 500, Girija 1,822, perturbed
  conditions only) lost without a model refit (PI decision); recovered in Phase 8.1 by the fold refit
- Why: the clipped score biases slopes and intercepts
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1694; commits `3085a91`, `19d7aa9`
- Outcome: repaired point estimates in D-043
- Status history: 2026-12-09 ✅ Phase 8

### D-043 ✅ DONE — Phase 4 clipped estimates corrected; AUROC verdicts unaffected
- Decided: 2026-12-09 · By: Claude Code, declared · Phase: 8 / 8.1
- Earlier: Girija clean baseline (a, b) = (0.351, 1.243); strong-perturbation slopes as reported in Phase 4
- Now: Girija baseline (0.003, 1.016); strong-perturbation slopes nearer 0; dataset-scale AUROCs move ≤ 0.01
- Why: censoring at the 1e-12 clip; one row moved the Girija baseline
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1698; commit `19d7aa9`
- Outcome: point estimates only; CIs, ICI and benefit-forgone not recomputed (D-057)
- Status history: 2026-12-09 ✅ Phase 8.1

### D-044 ✅ DONE — Garcia-Casal 2023 UNVERIFIED → VERIFIED; rule: check the local catalogue before the web
- Decided: 2026-12-09 · By: PI on Claude Code finding · Phase: 8.2
- Earlier: Phases 6 and 7.1 marked it UNVERIFIED (U4, U5) after web searches
- Now: verified from the local PDF (one of the eleven), with the HemoCue and survey figures
- Why: A7: the local PDF was never checked
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:944; commit `e8fd3be`
- Outcome: rule added to the working protocol
- Status history: 2026-12-09 ✅ Phase 8.2

### D-045 ⛔ SUPERSEDED — Liao 2026 "recalibrated separately on each validation set" downgraded to unconfirmed
- Decided: 2026-12-09 · By: Claude Code, declared · Phase: 6 (main text checked Phase 8.2)
- Earlier: Liao recalibrates separately on each validation set, so never tests transfer
- Now: compatible with the main text but not established by it; methods are in the unread supplement
- Why: A7, unsupported wording
- Supersedes: — · Superseded by: D-065
- Evidence: CLAUDE.md:905; commit `ff280ec`
- Outcome: neither resolved nor withdrawn; reading in D-046
- Status history: 2026-12-09 ✅ Phase 6; 2026-12-09 ⛔ Phase 8.3 addendum (D-065: "partially supported")

### D-046 ⏳ OPEN — Read Liao 2026 Supplementary Material 1
- Decided: 2026-12-09 · By: Claude Code, declared · Phase: 8.2
- Earlier: —
- Now: outstanding
- Why: settles D-045
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:912
- Outcome: pending
- Status history: 2026-12-09 ⏳ Phase 8.2
- 2026-12-09 (Phase 8.3 addendum): the PI asked for a new ⏳ entry "Obtain and read Liao 2026 Supplementary Material 1
  to settle how and on what data recalibration was fitted". That is this entry, so it is not duplicated; it now
  settles D-065 (which supersedes D-045). The supplement is not in the local paper folder; the PDF (p15) says it is
  available at doi:10.1186/s13040-026-00588-4.

### D-047 ✅ DONE — PI check of the one further uploaded PDF (Desai)
- Decided: — · By: PI · Phase: 8.2
- Earlier: —
- Now: outstanding; the local SEWA protocol copy (saved 9 Dec 2026) may be that PDF, for the PI to confirm
- Why: closes D-013 completely
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1089
- Outcome: pending
- Status history: 2026-12-09 ⏳ Phase 8.2; 2026-12-09 ✅ Phase 8.3 addendum (D-064)
- 2026-12-09 (Phase 8.3 addendum): the PI identified the further PDF as Liao 2026, not the SEWA protocol; checked
  (D-064). Liao contains no Desai item.

### D-048 ✅ DONE — Power ceiling on current cohorts is a standing hard constraint (7)
- Decided: 2026-12-09 · By: PI · Phase: 8.2 (decision D5)
- Earlier: blind-regime results read as Phase 4 exploratory findings
- Now: at n = 217 / 1,366 no blind-regime effect is distinguishable from zero; proposals to demonstrate it on these
  cohorts are refused
- Why: ΔAUROC −0.027 / −0.020 / +0.006 against MDE80 0.072 / 0.040 / 0.049
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1858; CLAUDE.md:1283
- Outcome: in force
- Status history: 2026-12-09 ✅ Phase 8.2

### D-049 ✅ DONE — Claim 1b needs paired images: a pre-deployment stress test, never a deployment monitor (hard constraint 6)
- Decided: 2026-12-09 · By: PI · Phase: 7.1 (correction 2)
- Earlier: decomposition framed as also usable on natural shift
- Now: paired images only; natural shift supports distribution-level implications only
- Why: Phase 7 limitation finding (A3)
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1279; commit `7d854c6`
- Outcome: in force
- Status history: 2026-12-09 ✅ Phase 7.1

### D-050 ✅ DONE — Kim 2019 TDA robustness narrowed to geometric and noise perturbations
- Decided: 2026-12-09 · By: Claude Code, declared · Phase: 7.1
- Earlier: Kim 2019 cited as showing topological features robust to perturbation generally
- Now: geometric and noise perturbations only, not photometric
- Why: full-text reading
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:887; commit `7d854c6`
- Outcome: in force
- Status history: 2026-12-09 ✅ Phase 7.1

### D-051 ✅ DONE — Geography released: datasets from any country are in scope (commitment C2)
- Decided: 2026-12-09 · By: PI · Phase: 4 (perturbation)
- Earlier: India-specific framing
- Now: any country; India-relevant material kept where genuine
- Why: insufficient public Indian data
- Supersedes: — · Superseded by: —
- Evidence: docs/PROJECT_COMMITMENTS.md:159; commit `01acce1`
- Outcome: in force
- Status history: 2026-12-09 ✅ Phase 4 (perturbation)

### D-052 ✅ DONE — Standing commitments adopted (A1-A7, B1-B9, C1-C3) and extended by Amendment 1 (A8, B10-B12)
- Decided: 2026-12-09 · By: PI · Phase: 4 (perturbation); Amendment 1
- Earlier: no written commitments
- Now: `docs/PROJECT_COMMITMENTS.md`; every phase report ends with an adherence section. Amendment 2 (A9) is D-021
- Why: research conduct and dataset policy
- Supersedes: — · Superseded by: —
- Evidence: docs/PROJECT_COMMITMENTS.md:7; commits `01acce1`, `7c25940`
- Outcome: in force
- Status history: 2026-12-09 ✅ Phase 4 (perturbation); 2026-12-09 ✅ Amendment 1

### D-053 ⏳ OPEN — PI review: Phase 8.1 repair-1 reproduction check applied in precision-aware form
- Decided: 2026-12-09 (applied) · By: Claude Code, declared; flagged for PI review · Phase: 8.1
- Earlier: registered check "within 1e-6 on all unclipped rows"
- Now: 1e-6 + 4 eps/(1 − p), because stored logit(p_raw) near p = 1 carries float64 rounding up to 7.7e-5
- Why: the registered check could not pass as written on 36 Eyes-Defy and 58 Girija rows
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_1_generalised.md:52; commit `19d7aa9`
- Outcome: pending PI review
- Status history: 2026-12-09 ⏳ Phase 8.1

### D-054 ✅ DONE — Phase 8 gate clean-calibration check moved from a fixed 0.02 to ≤ 4 Wald SE
- Decided: 2026-12-09 · By: Claude Code, declared · Phase: 8
- Earlier: fixed tolerance 0.02
- Now: ≤ 4 Wald SE, after a 0.0203 (about 2 SE) observation
- Why: a fixed tolerance ignored sampling error
- Supersedes: — · Superseded by: —
- Evidence: docs/PROJECT_COMMITMENTS.md:225; commit `3085a91`
- Outcome: declared under A3
- Status history: 2026-12-09 ✅ Phase 8

### D-055 ✅ DONE — Perturbation magnitudes calibrated from tissue-masked statistics; melanin calibrated on L* (ITA dropped)
- Decided: 2026-12-09 · By: Claude Code, declared · Phase: 4 (perturbation)
- Earlier: Phase 2 whole-image statistics; ITA as the skin-tone statistic
- Now: tissue-masked Phase 3 statistics; L* for melanin
- Why: Phase 2 statistics are fill-dominated; ITA unstable near L* 50 (Eyes-Defy SD 72 degrees)
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:2105; CLAUDE.md:1660; commit `167e706`
- Outcome: in force
- Status history: 2026-12-09 ✅ Phase 4 (perturbation)

### D-056 ✅ DONE — Phase 5c (test efficiency) and Girija depositor correspondence parked (A8)
- Decided: 2026-12-09 · By: PI · Phase: Amendment 1
- Earlier: Phase 5c planned 2026-12-06; Girija record resolution on the 2026-12-08 NEXT list
- Now: parked; not pursued unless they come to bear on a claim
- Why: A8 scope
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1862; commit `7c25940`
- Outcome: parked
- Status history: 2026-12-09 ✅ Amendment 1

### D-057 ⏳ OPEN — Outstanding repairs on the censoring-repaired Phase 4 numbers
- Decided: 2026-12-09 · By: Claude Code, declared · Phase: 8.1
- Earlier: —
- Now: recompute bootstrap CIs, ICI and benefit-forgone on the repaired numbers; re-run Phase 8 C3-C5 on uncensored
  rows; fold-repeat Phase 4 dose-response (this last item first appears in the Phase 8.3 prompt; see Unsourced)
- Why: Phase 8.1 updated point estimates only
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_1_generalised.md:145
- Outcome: pending
- Status history: 2026-12-09 ⏳ Phase 8.1

### D-058 ✅ DONE — Split by participant first; augment only within the training fold
- Decided: 2026-12-05 · By: PI · Phase: 1 + 1b
- Earlier: —
- Now: general rule for every dataset
- Why: CP-AnemiC's authors augmented before splitting; Phase 3 measured the leak at +0.069 AUROC on Girija
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1769; commit `4fea4a0`
- Outcome: in force
- Status history: 2026-12-05 ✅ Phase 1 + 1b

### D-059 ✅ DONE — Phase 8.1 repairs executed after the registration commit, not first
- Decided: 2026-12-09 · By: Claude Code, declared · Phase: 8.1
- Earlier: phase prompt placed the repairs (Part 0) first
- Now: repairs fixed in the registration and run after Commit 1 `47453ca`
- Why: the repairs load Phase 4 real data, which the registration commit had to precede
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_1_generalised.md:12; commit `47453ca`
- Outcome: declared under A3
- Status history: 2026-12-09 ✅ Phase 8.1

### D-060 ✅ DONE — "CP-AnemiC used after withdrawal" not shown; recorded as continued use without integrity caveats
- Decided: 2026-12-09 · By: Claude Code, declared · Phase: 8.2
- Earlier: PI framing: papers continue to use CP-AnemiC despite withdrawal
- Now: both papers are from 2025 and the withdrawal date is unknown; date it before writing "after withdrawal"
- Why: A2
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1247; commit `e8fd3be`
- Outcome: in force
- Status history: 2026-12-09 ✅ Phase 8.2

### D-061 ✅ DONE — Phase 3 repair decisions: Eyes-Defy 1 participant without Hb excluded from label-dependent analyses; Girija 19 zero-byte files and 72 duplicate-group IDs dropped
- Decided: 2026-12-09 · By: Claude Code, declared (B2/B3) · Phase: 3
- Earlier: —
- Now: repairs flag, never delete; reversible; Girija conjunctiva set 1,428 → 1,366 (prevalence +0.39 pp)
- Why: B2, B3
- Supersedes: — · Superseded by: —
- Evidence: CLAUDE.md:1620; `docs/repair_log.md`; commit `3a8b87e`
- Outcome: in force
- Status history: 2026-12-09 ✅ Phase 3

### D-062 ✅ DONE — Girija licence verified from live DataPort record: Creative Commons Attribution
- Decided: 2026-12-09 · By: PI · Phase: 8.3 addendum
- Earlier: licence page "Access denied" (Phase 2, criterion 4 NOT VERIFIED); then "CC BY, read by the PI" (D-007)
  without a saved record
- Now: record snapshot, as stated on the page on 2026-12-09: DOI 10.21227/n7km-nr64; title "Dataset for
  Non-Invasive Anemia Screening Using Conjunctiva, Palm, and Nail-Bed Images"; authors R Girija, Manpreet Kaur, Dogga
  Pavan Sekhar (Manav Rachna); date created 08/19/2026; last updated 11/11/2026; data format *.7z; file Dataset.7z
  1018.69 MB; a "Dataset_zip" folder also listed. Abstract: 1,485 participants, 166 anaemic and 1,318 non-anaemic
  (these sum to 1,484: the off-by-one is in the authors' abstract); Hb range 6.0-18.7 g/dL; "WHO definition Hb < 12
  g/dL"; claims "participant metadata, and automated screening predictions". Metadata CSV columns stated: Patient ID,
  Laboratory Hemoglobin (Hb), Class. Licence: Creative Commons Attribution
- Why: B1/B5 need the licence and record on file, not only a statement
- Supersedes: — · Superseded by: —
- Evidence: PI screenshot `docs/evidence/girija_dataport_2026-12-09.png.png` (781,985 bytes; note the doubled
  extension). It is LOCAL ONLY: `.gitignore:27 *.PNG` ignores it and the pre-commit guard blocks PNG everywhere, so it
  is not committed. Every fact above was checked against the screenshot (a public web page, no patient imagery
  beyond the depositors' own structure thumbnail). The page also says data came from "a voluntarily organized blood
  donation camp" at Manav Rachna Educational Institutions, Faridabad, which fits the donor-cut class
- Outcome: recorded. Conflicts with the disk audit, to settle in Phase 8.5: stated 1,485 participants vs 1,479 rows
  (Phase 2); stated WHO Hb < 12 vs implemented class Hb < 12.5 (protocol B.2); claimed predictions vs none found
  (Phase 2 audit section D)
- Status history: 2026-12-09 ✅ Phase 8.3 addendum

### D-063 ⏳ OPEN — Phase 8.5: check the claimed "automated screening predictions" and the "Dataset_zip" folder
- Decided: 2026-12-09 · By: PI · Phase: 8.3 addendum
- Earlier: Phase 2 found no prediction columns in the extracted files (`docs/phase_reports/phase2_dual_dataset_audit.md`
  section D)
- Now: check whether the deposit (archive or "Dataset_zip") holds the predictions the abstract claims and what
  "Dataset_zip" contains. If per-participant probabilities exist, their calibration is assessable directly
  (reproductions roadmap item)
- Why: the abstract claims an artefact the disk copy lacks
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-09; D-062
- Outcome: pending (depends partly on D-020)
- Status history: 2026-12-09 ⏳ Phase 8.3 addendum
- 2026-12-10 (Phase 8.5): the extracted `Dataset.7z` holds 18,481 JPEG + `Patient_Info.csv` (id, Hb, class) and nothing
  else (re-listed; 0 names outside the naming rule), so the archive part is answered: no predictions in it. The
  "Dataset_zip" folder was never downloaded (D-072) and stays unknown; still ⏳ for that part (docs/phase_reports/phase8_5_girija_site_audit.md §2).

### D-064 ✅ DONE — The unchecked further PDF is Liao 2026; checked
- Decided: 2026-12-09 · By: PI (identification); Claude Code (check) · Phase: 8.3 addendum
- Earlier: D-047: one further PDF unchecked, possibly the SEWA protocol copy
- Now: it is Liao H-C et al., BioData Min 2026;19:74 (`<user Downloads>/Anemia Super 11/s13040-026-00588-4.pdf`, 17
  pp). Read pp 1, 9, 10, 14, 15 (pypdf text). It contains no "Desai" or "SEWA" text. Added to the paper catalogue as
  paper 12 (out of domain)
- Why: closes D-047 and the last open item of D-013
- Supersedes: — · Superseded by: —
- Evidence: local PDF pp 1, 9-10, 14-15; PI decision in planning chat, 2026-12-09
- Outcome: D-047 ✅; D-013 annotated
- Status history: 2026-12-09 ✅ Phase 8.3 addendum

### D-065 ✅ DONE — Liao 2026 recalibration: PARTIALLY SUPPORTED by the main text
- Decided: 2026-12-09 · By: PI on Claude Code check · Phase: 8.3 addendum
- Earlier: "recalibrated separately on each validation set" (Phase 6 and before), then "unconfirmed" (D-045)
- Now: PARTIALLY SUPPORTED. p10: calibration "was further evaluated and optimized across the independent testing
  cohorts. Following post-hoc recalibration..."; only post-recalibration Brier (0.06306 internal, 0.06326 external)
  and scaled Brier (0.21283, 0.22516) are reported; pre-recalibration calibration is not reported. (The "21.28% and
  22.52% reduction" on p10 is the scaled Brier itself, i.e. against a prevalence-only reference, not a before/after
  comparison.) The recalibration data and whether a separate fit was made per set are in Supplementary Material 1,
  unread
- Why: the main text was read for exactly these statements
- Supersedes: D-045 · Superseded by: —
- Evidence: local PDF p10; settled by D-046
- Outcome: wording corrected in CLAUDE.md ("Why this is novel", catalogue note), `docs/PROJECT_STATE.md` (sources
  table, E3), dated lines appended in `docs/prior_art_v1.md` and `docs/source_verification_v1.md`; historical records
  (changelog, adherence log, Phase 6 A7 row, Phase 8.2 report) left as written
- Status history: 2026-12-09 ✅ Phase 8.3 addendum

### D-066 ✅ DONE — How Liao 2026 is used: supporting evidence for Claim 1 (out of domain)
- Decided: 2026-12-09 · By: PI · Phase: 8.3 addendum
- Earlier: "the one anaemia imaging study that reports calibration"
- Now: cited as supporting evidence for Claim 1 on three points: (a) calibration is reported only after post-hoc
  recalibration on the evaluation cohorts (p10), which hides any transfer miscalibration; (b) the limitations section
  (p15) states the net-benefit advantage "is conditional on the current cohort prevalence (~9%) and would expectedly
  shrink in a lower-prevalence community screening setting"; (c) in the disease-free subgroup AUROC stays 0.81 while
  PPV falls to 0.16 internal / 0.12 external (p9 Table 2, p14). Its "external" validation is a different branch
  (Jingjhou) of the same hospital system (Tri-Service General Hospital) with near-identical prevalence (8.8% vs 9.0%,
  p4 Table 1, p10), so it does not test prior shift. Anaemia is Hb ≤ 10 g/dL (p1, p5): an example of cutoff
  heterogeneity for Claim 2's definition axis. Chest X-ray, not a surface photo: not part of the 26-study photo-based
  audit
- Why: positioning (A4) with the limits stated (A2)
- Supersedes: — · Superseded by: —
- Evidence: local PDF pp 1, 4, 5, 9, 10, 14, 15
- Outcome: in force
- Status history: 2026-12-09 ✅ Phase 8.3 addendum

### D-067 ✅ DONE — Phase 8.5: locate the two unidentified dataset leads, or log them "not locatable"
- Decided: 2026-12-09 · By: PI · Phase: 8.3 addendum
- Earlier: registry lists both as "LEAD, UNVERIFIED"
- Now: Phase 8.5 tries to locate by web search (a) the ~250-fingernail-image set with clinical Hb (~27% anaemic at
  Hb < 12) and (b) the Kaggle set of 104 conjunctiva images from three Bangladeshi hospitals. A lead that cannot be
  pinned to a stable identifier (DOI, repository URL or dataset page) goes into the exclusion log as "not locatable",
  with the searches tried. Collings 2015 (Harvard Dataverse, CC0) is identifiable and is screened normally
- Why: the scarcity claim rests on a complete exclusion log
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-09
- Outcome: pending
- Status history: 2026-12-09 ⏳ Phase 8.3 addendum; 2026-12-10 ✅ Phase 8.5
- 2026-12-10 (Phase 8.5): all three located. (a) = Yakimov et al. 2024 Sci Data (doi:10.1038/s41597-024-03895-9;
  250 patients, venous CBC, Hb < 120 g/L 27.6%): CANDIDATE, licence NOT VERIFIED (figshare 403), not downloaded.
  (b) = Kaggle nahiyan1402/anemiadataset: CSV of pixel percentages only, licence "Unknown": EXCLUDED (2, 4, 6).
  Collings: tabular only per the paper: EXCLUDED (2). Also ImageHB PENDING (on request) and AI Hub skin EXCLUDED (1).
  12 searches. Evidence: docs/phase_reports/phase8_5_girija_site_audit.md §9; protocol B.5

### D-068 ✅ DONE — Claim 3 test REDESIGNED: 2×2 feature family × shift family, pre-registered crossover, informativeness check, real shifts
- Decided: 2026-12-10 · By: PI (approved under C1) · Phase: 8.5 (recorded at phase start)
- Earlier: (PI's wording) stability of chromatic vs structural features under magnitude-matched (mainly photometric)
  perturbation, label-free only; the formal test of record on file was D-024 (`d_slope_departure`, label-dependent)
- Now: Claim 3 wording unchanged ("chromatic and structural features differ in stability under acquisition shift").
  Test design: (1) a 2×2, feature family (chromatic vs structural) × shift family (photometric: white balance,
  exposure, gamma, colour temperature; vs resolution/compression: blur, downsampling, JPEG re-compression,
  resampling); (2) a pre-registered CROSSOVER prediction: structural more stable under photometric shift, chromatic
  more stable under resolution/compression shift; (3) an informativeness check: every stability result reported
  beside the discriminative signal each family carries on Eyes-Defy (labelled), i.e. stability at matched
  information, never stability alone; (4) real shifts besides synthetic ones: within-participant repeats in Girija,
  India vs Italy in Eyes-Defy. The formal Claim 3 v2 registration is written in the NEXT phase
- Why: Tier 1 invariance under monotone colour maps is proven (D-041), so a photometric-only test would confirm a
  theorem; stability without informativeness is uninterpretable
- Supersedes: D-024 · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: registration pending (next phase)
- Status history: 2026-12-10 ✅ Phase 8.5

### D-069 ✅ DONE — Order of work (replaces D-002)
- Decided: 2026-12-10 · By: PI · Phase: 8.5
- Earlier: D-002: Phase 8.5, Claim 3, Claim 2's testable halves, Claim 1b, reproduction, ECE bounds, synthesis, pipeline
- Now: Phase 8.5 → Claim 3 v2 registration → Claim 3 build and run → Claim 1 finish (repaired CIs/ICI/benefit-forgone,
  fold-repeat dose-response, ECE bounds) → Claim 2 (definition axis, Spisak test, Locks 2024 labelled simulation) →
  Claim 1b decision → reproductions (scope unchanged, not yet decided) → synthesis and manuscript → screening pipeline
  DERIVED from the research results
- Why: PI decision
- Supersedes: D-002 · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: PHASE CHECKLIST planned lines rewritten in this order (completed lines untouched)
- Status history: 2026-12-10 ✅ Phase 8.5

### D-070 ✅ DONE — ONE paper (not split into two)
- Decided: 2026-12-10 · By: PI · Phase: 8.5
- Earlier: — (a split was discussed in planning; no repo record)
- Now: all three claims go into one paper
- Why: PI decision
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: in force
- Status history: 2026-12-10 ✅ Phase 8.5

### D-071 ✅ DONE — Working rule: every phase produces a research result; record updates happen inside research phases
- Decided: 2026-12-10 · By: PI · Phase: 8.5
- Earlier: standalone record phases (8.2, 8.3, 8.3 addendum)
- Now: no standalone record phases; ledger and record updates are done inside research phases
- Why: PI decision
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: in force (added to the Working protocol)
- Status history: 2026-12-10 ✅ Phase 8.5

### D-072 ✅ DONE — D-020 resolved: Girija archive not retained; archive-vs-disk verification not possible
- Decided: 2026-12-10 · By: PI · Phase: 8.5
- Earlier: D-020 🔒 (archive not on disk; PI said it was in `data\raw\girija`)
- Now: the PI downloaded `Dataset.7z` (not the "Dataset_zip" folder) and extracted it into `data\raw\girija`; the
  archive was not retained, so the extracted folder is the record. Archive-vs-disk verification is not possible. Our
  copy's file dates (2026-07-03 to 2026-08-20) precede the record's "Last updated 11/11/2026", so it probably predates
  that update: unverified. The contents of the "Dataset_zip" folder are unknown
- Why: PI statement
- Supersedes: D-020 · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: closed. Phase 8.5 note: the Phase 2 report (`docs/phase_reports/phase2_dual_dataset_audit.md` section A)
  recorded the archive then in Downloads: `Dataset.7z`, 1,068,173,272 B, SHA-256 `1bb13480…68d2`. 1,068,173,272 B =
  1018.69 MiB, the size the live record lists (D-062). This size match is consistent with our archive being the file
  listed on 2026-12-09, but cannot show its contents were unchanged by the 11/11 update. Phases 8.3 and the addendum
  did not use this record (A7, declared in the Phase 8.5 report)
- Status history: 2026-12-10 ✅ Phase 8.5

### D-073 ✅ DONE — PI's IEEE DataPort survey (2026-12-10) finds only the four anaemia datasets already in the registry
- Decided: 2026-12-10 · By: PI · Phase: 8.5
- Earlier: registry built from the PI's 2026-12-09 screening
- Now: an independent survey of IEEE DataPort found the same four anaemia datasets (Girija, Eyes-Defy,
  Blood_Dataset(HH), Sabir fingertip video): corroborates the scarcity of public data. The Blood_Dataset(HH) author's
  third DataPort entry ("bbb") reports no files uploaded (noted in the registry row). No inclusion verdict changes
- Why: scarcity evidence for the exclusion log
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: registry row and protocol B.4 annotated
- Status history: 2026-12-10 ✅ Phase 8.5

### D-074 ✅ DONE — Resolution gate (pre-specified) result: palm and Eyes-Defy FEASIBLE, Girija eye FEASIBLE by the box rule (marginal by thickness), nail INFEASIBLE
- Decided: 2026-12-10 · By: Claude Code, declared (rule written into the phase report before any image was decoded) · Phase: 8.5
- Earlier: Claim 3 sites assumed to be conjunctiva, palm, nail bed (D-006) with no resolution check
- Now: median tissue short side: Girija eye 273 px (p10 175; 5.3% < 128) FEASIBLE; Girija palm 1,061 (p10 823; 0%)
  FEASIBLE; Girija nail 127 (p10 89; 50.9% < 128) INFEASIBLE; Eyes-Defy conjunctiva 1,329 native photo px (356 at
  mask scale) FEASIBLE. Post hoc (declared): the Girija eye box is half fill; tissue thickness median 130 px would
  read MARGINAL. Nails are also pre-compressed (JPEG q≈75)
- Why: a structural family and a downsampling arm need ≥ 256 px (4× headroom)
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_5_girija_site_audit.md §1, §8; `results/tables/phase8_5_resolution_gate.csv`, `phase8_5_posthoc_eye_thickness.csv`
- Outcome: recommendation to the PI (D-078); nail bed not recommended for Claim 3
- Status history: 2026-12-10 ✅ Phase 8.5

### D-075 ✅ DONE — Girija has NO same-tissue repeat captures at any site; the pre-specified eye shared-pixel result is an artefact (withdrawn)
- Decided: 2026-12-10 · By: Claude Code, declared · Phase: 8.5
- Earlier: "within-participant repeats as noise floor" (Unsourced list) and D-068 element (4) "within-participant
  repeats in Girija"
- Now: at most one file per eye, palm and nail folder per participant; 16 within-participant exact groups are file
  copies, not captures. So only between-side / between-finger floors exist. Pre-specified shared-pixel test: eye L/R
  168/1,227 hits, but the post hoc control gives 9.6% BETWEEN participants and 0/708 with fill-free patches: artefact
  of fill edges, withdrawn. Palm L/R 2/455 (between 0/455). Nails: shared pixels 0.36% within vs 0.006% between
  pairs, 92 of 1,352 participants: in that minority several nail files are crops of ONE photograph. For the rest,
  separate capture vs one photograph is NOT determinable (no EXIF; non-overlapping crops share no pixels)
- Why: decides whether Claim 3 has a same-tissue noise floor in Girija (it does not)
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_5_girija_site_audit.md §7; `results/tables/phase8_5_repeats.csv`, `phase8_5_posthoc_shared_pixel_controls.csv`
- Outcome: input to the Claim 3 v2 registration; D-068 element (4) cannot use Girija for same-tissue repeats
- Status history: 2026-12-10 ✅ Phase 8.5

### D-076 ✅ DONE — Girija participant reconciliation: 1,479 in the release; 6 absent vs the abstract, all 5 class-countable ones non-anaemic
- Decided: 2026-12-10 · By: Claude Code, declared · Phase: 8.5
- Earlier: D-062 conflict "stated 1,485 participants vs 1,479 rows"
- Now: 1,479 CSV rows = 1,479 image IDs (0 orphans either way); IDs 1-1,482 with gaps 422, 502, 503; eye 1,432 (1,428
  readable), palm 1,434, nail 1,362, all three 1,320. 1,485 − 1,479 = 6 absent (3 gap IDs + 3 never in the ID range);
  vs the abstract's class counts (166 + 1,318 = 1,484), the 166 anaemic (Hb < 12) match exactly and the 5 missing are
  non-anaemic; 1,485 vs 1,484 is the abstract's own arithmetic. Which participants are absent: not determinable
- Why: D-062, D-063
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_5_girija_site_audit.md §3; `results/tables/phase8_5_participant_reconciliation.csv`
- Outcome: in force; Girija n for label-free use: 1,320 with all three sites
- Status history: 2026-12-10 ✅ Phase 8.5

### D-077 ✅ DONE — Girija label consistency: implemented class is exactly Hb < 12.5 at every site; stated rule is Hb < 12; 53 participants differ
- Decided: 2026-12-10 · By: Claude Code, declared · Phase: 8.5
- Earlier: Phase 2 / 8.3: class = Hb < 12.5 (eye audit); D-062: abstract states "WHO definition Hb < 12 g/dL"
- Now: folder class = CSV class for 18,481/18,481 images; no participant's class differs between sites; class =
  (Hb < 12.5) for 1,479/1,479; vs Hb < 12, 53 disagree (all "Anemia" with Hb 12.0-12.4; eye 52, palm 51, nail 42)
- Why: Phase 8.5 step 3.4
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_5_girija_site_audit.md §4; `results/tables/phase8_5_label_consistency.csv`
- Outcome: confirmed; a Claim 2 definition-axis item (stated vs implemented label)
- Status history: 2026-12-10 ✅ Phase 8.5

### D-078 ✅ DONE — PI to choose Claim 3 sites from the resolution-gate recommendation
- Decided: — (open) · By: PI · Phase: 8.5
- Earlier: sites conjunctiva, palm, nail bed (D-006)
- Now: recommendation (D-074): Girija palm and Eyes-Defy conjunctiva; Girija eye marginal (box FEASIBLE, thickness
  MARGINAL); Girija nail not recommended. Design point for the PI: the D-068 informativeness check runs on Eyes-Defy
  (conjunctiva only), so palm features would have no labelled informativeness check on any included dataset
- Why: the gate output is a recommendation; the choice is the PI's
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_5_girija_site_audit.md §8
- Outcome: pending; needed before the Claim 3 v2 registration
- Status history: 2026-12-10 ⏳ Phase 8.5; 2026-12-10 ✅ Phase 8.6 (chosen by the PI: D-079)

### D-079 ✅ DONE — Claim 3 sites chosen; feature families compared WITHIN each site, never site against site
- Decided: 2026-12-10 · By: PI · Phase: 8.6
- Earlier: D-078 open (recommendation D-074)
- Now: primary = Eyes-Defy conjunctiva and Girija palm; Yakimov nails and finger skin = CANDIDATE labelled site,
  pending the Phase 8.6 audit; Girija eye = secondary; Girija nails = excluded from Claim 3 (resolution gate
  INFEASIBLE). Rule: chromatic vs structural is compared within each site, never site against site (site and dataset
  are confounded)
- Why: resolution gate (D-074); site and dataset confounded
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: in force; Yakimov's status set by the Phase 8.6 audit
- Status history: 2026-12-10 ✅ Phase 8.6

### D-080 ✅ DONE — Girija binary class allowed for a RELATIVE informativeness check, conditional on the deferral-label test
- Decided: 2026-12-10 · By: PI · Phase: 8.6
- Earlier: D-007: Girija label-free only
- Now: the binary class may be used for a RELATIVE informativeness check (chromatic vs structural) on Girija palm and
  eye ONLY IF the Phase 8.6 deferral-label test (H-DEF) is SUPPORTED; the limitation is stated adjacent to every such
  result (B11). Continuous Girija Hb remains unusable. Narrows D-007 (dated line there)
- Why: the D-068 informativeness check otherwise has no labelled palm data (D-078 design point)
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: conditional; see the H-DEF entry
- Status history: 2026-12-10 ✅ Phase 8.6

### D-081 ✅ DONE — Claim 3 primary analysis = synthetic perturbation chains, robustness by ICC with CIs (Zwanenburg 2019); real shifts supporting
- Decided: 2026-12-10 · By: PI · Phase: 8.6
- Earlier: D-068 listed synthetic and real shifts without ranking them
- Now: primary = synthetic perturbation chains in the 2×2 (chromatic vs structural × photometric vs
  resolution/compression), robustness by ICC with confidence intervals, following Zwanenburg et al. 2019 (Sci Rep 9:614,
  doi 10.1038/s41598-018-36938-4), who validated perturbation chains as an alternative to test-retest imaging. Real
  shifts (Eyes-Defy India vs Italy; Girija left vs right palm; Collings paired devices if usable; Yakimov repeats if
  any) are SUPPORTING evidence
- Why: no dataset has same-tissue repeat captures (D-075); perturbation chains are a validated substitute
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: to be written into the Claim 3 v2 registration
- Status history: 2026-12-10 ✅ Phase 8.6

### D-082 ✅ DONE — Replication slot: ImageHB or Hong et al. multi-device data, if they arrive, run the frozen Claim 3 analysis unchanged
- Decided: 2026-12-10 · By: PI · Phase: 8.6
- Earlier: —
- Now: pre-registered replication; written formally into the registration next phase
- Why: replication on data not seen at registration
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: pending the data (D-083)
- Status history: 2026-12-10 ✅ Phase 8.6

### D-083 ⏳ OPEN — Data requests sent 2026-12-10, awaiting reply: ImageHB; Hong et al. 2025 (Prof. Young L. Kim, Purdue)
- Decided: 2026-12-10 · By: PI · Phase: 8.6
- Earlier: ImageHB PENDING (on request, protocol B.5)
- Now: (i) ImageHB (Panjab University, https://bdtd.github.io/ImageHB; 27,259 images of conjunctiva, palm, tongue,
  nail bed from 4,430 paediatric subjects; access by request, licence unstated); (ii) Hong et al. 2025 (Biophotonics
  Discovery, doi 10.1117/1.BIOS.2.2.022303; >24,000 conjunctiva images, 565 children, three Android phone models)
- Why: replication slot (D-082)
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: awaiting reply
- Status history: 2026-12-10 ⏳ Phase 8.6

### D-084 ✅ DONE — Yakimov et al. 2024 acquired by the PI; inclusion verdict from the Phase 8.6 audit
- Decided: 2026-12-10 · By: PI · Phase: 8.6
- Earlier: CANDIDATE, licence NOT VERIFIED, not downloaded (D-067, protocol B.5)
- Now: Sci Data 11:1070, doi 10.1038/s41597-024-03895-9; figshare deposit in `data/raw/yakimov/`; licence screenshot
  `docs/evidence/yakimov_figshare_licence_2026-12-10.png.png` (local only)
- Why: candidate labelled nail/skin site (D-079)
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: audited in Phase 8.6 (verdict entry below)
- Status history: 2026-12-10 ✅ Phase 8.6

### D-085 ✅ DONE — Wemyss, Rajendram, Leung (EMBC 2025, V46) READ by the PI: MOTIVATION for Claim 3, not competing work
- Decided: 2026-12-10 · By: PI · Phase: 8.6
- Earlier: D-016: competing/adjacent, not read, must be read before Claim 3 is written
- Now: Monte Carlo light-transport simulation of scleral vessels; redness (r-chromaticity) depends on Hb, vessel
  diameter, density, depth and scleral melanin; identical mean r-chromaticity (0.400) reached at Hb 2.35 and 15 g/dL by
  varying structure. Physiological confounding, not acquisition-shift stability: Claim 3 novelty unaffected. Carry into
  the registration: vessel depth alters colour and contrast without altering visible geometry, so intensity-derived
  structural features (Tier 2, e.g. persistence lifetimes) are not independent of the same optics: state explicitly.
  Optional SECONDARY analysis to register: whether chromatic features become more informative when structural features
  are added. Citation limits: simulation only; sclera, not palpebral conjunctiva (authors expect similar effects);
  vessels without walls; order-of-magnitude intent
- Why: closes the D-016 reading requirement
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10 (PI's reading; not re-read by Claude Code)
- Outcome: D-016 annotated; "Related work and positioning" annotated
- Status history: 2026-12-10 ✅ Phase 8.6

### D-086 ✅ DONE — Collings re-check and radiomics-robustness prior-art check approved for Phase 8.6
- Decided: 2026-12-10 · By: PI · Phase: 8.6
- Earlier: Collings EXCLUDED as tabular (protocol B.5), Dataverse page unread
- Now: re-check the Dataverse record for paired per-device values; time-boxed (≤ 12 searches) prior-art check on
  chromatic vs structural feature robustness
- Why: Collings could be a real device-shift source for chromatic features; A4 reopens for Claim 3's redesigned test
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: done in Phase 8.6 (entries below)
- Status history: 2026-12-10 ✅ Phase 8.6

### D-087 ✅ DONE — Yakimov 2024 INCLUDED WITH RESTRICTIONS; resolution gate INFEASIBLE (nail 48 px, skin 47 px): NOT a Claim 3 site
- Decided: 2026-12-10 · By: Claude Code, declared (gate rule pre-specified, Phase 8.5 rule unchanged) · Phase: 8.6
- Earlier: CANDIDATE, licence unverified (D-067); D-079: CANDIDATE labelled site pending this audit
- Now: Part A criteria 1-6 all MET (licence CC0 from the PI's figshare screenshot); integrity audit clean (250 IDs, 0
  duplicates, 0 corrupt; one orphan image excluded; files are PNG despite `.jpg` names; no EXIF). Hb 4.4-16.9 g/dL;
  prevalence < 12.0 / 12.5 / 13.0 = 27.6% / 36.8% / 47.2%. Gate on native 800×600 images: nail-box median short side
  48 px, skin 47 px, 100% < 128: INFEASIBLE for both. Restrictions R-Y1 (no structural family or downsampling arm),
  R-Y2 (no sex or age, so no WHO sex-specific label), R-Y3 (one fixed capture system), R-Y4 (site differs from
  Eyes-Defy, so transfer between them confounds site with dataset), R-Y5 (orphan image; PNG)
- Why: B1 audit before use; the gate decides structural feasibility
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_6_inputs_for_claim3.md §2; `results/tables/phase8_6_yakimov_*.csv`
- Outcome: second dataset passing for label-dependent analysis (chromatic only at nail/skin); removed from the Claim 3
  site list unless the PI decides otherwise (D-093)
- Status history: 2026-12-10 ✅ Phase 8.6

### D-088 ✅ DONE — Yakimov has NO repeat captures (one image per patient); the project still has no same-tissue repeats
- Decided: 2026-12-10 · By: Claude Code, declared · Phase: 8.6
- Earlier: D-081 listed "Yakimov repeats if any" as a supporting real shift
- Now: 250 IDs on one row each, one image each; the paper says 2-3 photos were taken and the best one kept. 20
  MEASUREMENT_DATE hashes (session labels; median 12.5 patients each). Index/middle/ring are different tissues
  (a between-finger floor only)
- Why: Step 2.6
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_6_inputs_for_claim3.md §2.6
- Outcome: D-081's real-shift arm cannot use Yakimov repeats
- Status history: 2026-12-10 ✅ Phase 8.6

### D-089 ✅ DONE — H-DEF (Girija class is a donor-deferral label) SUPPORTED by the pre-specified rule; D-080 conditional use applies
- Decided: 2026-12-10 · By: Claude Code, declared (rule and predictions pre-specified) · Phase: 8.6
- Earlier: D-077: class = Hb < 12.5 exactly; cause not tested
- Now: P1 whole-number share HIGH 90.6% (88.8-92.0) vs LOW 37.9% (31.7-44.5), Wilson CIs disjoint: holds. P2 1,050
  values at 13.0, all HIGH: holds (by arithmetic, non-diagnostic). P3 distinct values per g/dL 5.54 vs 5.08: holds
  narrowly; the equal-width-window companion shows EQUAL resolution (10.0 vs 10.0), so P3 is weak. P4 (descriptive):
  53 vs 66, with 53 of the 66 at exactly 12.5 and < 10 at each of 12.6-12.9. CDSCO FAQ p2 verified: "Hb- >or
  =12.5g/dL"; copper sulphate is NOT mentioned there (prompt premise unverified)
- Why: decides D-080
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_6_inputs_for_claim3.md §3; `results/tables/phase8_6_hdef_*.csv`
- Outcome: Girija binary class usable for a RELATIVE chromatic-vs-structural informativeness check on palm and eye,
  limitation adjacent (donor pass/fail at 12.5; values ≥ 12.5 largely placeholders); continuous Hb unusable
- Status history: 2026-12-10 ✅ Phase 8.6
- 2026-12-10 (Phase 9, A7, D-098): P2 ("all 13.0 values lie in the ≥ 12.5 group") was tautological by arithmetic and
  could not have failed; the error originated in the planning-chat brief, not in Claude Code (Phase 8.6 §1.3 already
  flagged it as non-diagnostic). H-DEF support rests mainly on P1; P3 held only narrowly and the pre-specified
  equal-width comparison showed no difference. Verdict wording unchanged; this line is the qualification.

### D-090 ✅ DONE — Girija palm and eye exclusion manifests (pre-specified rule)
- Decided: 2026-12-10 · By: Claude Code, declared · Phase: 8.6
- Earlier: Phase 3 dropped 72 duplicate-group IDs (eye only); palm duplicates counted in Phase 8.5 (53 groups)
- Now: palm 2,818 → 2,680 images (132 cross-participant in 53 groups, 6 within-participant copies), participants
  1,434 → 1,368 (Anaemia 200 → 197; Non-anaemia 1,234 → 1,171), 1,312 with both palms. Eye 2,864 → 2,728 (116
  cross-participant in 50 groups, 1 copy, 19 unreadable), participants 1,432 → 1,370 (214 / 1,156). Palm AND eye:
  195 / 1,131. dHash candidates for PI review (not excluded): palm 14 pairs / 20 participants; eye 9,770 pairs (the
  fill-outline artefact, not reviewable pair by pair)
- Why: ownership of cross-participant byte duplicates cannot be determined
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_6_inputs_for_claim3.md §4; `results/tables/phase8_6_girija_exclusions.csv`; manifests in `data/interim/phase8_6_*` (git-ignored)
- Outcome: in force for Claim 3
- Status history: 2026-12-10 ✅ Phase 8.6

### D-091 ✅ DONE — Collings re-check: CC0 verified, tabular only, paired device EI per patient; verdict unchanged (EXCLUDED, criterion 2)
- Decided: 2026-12-10 · By: Claude Code, declared · Phase: 8.6
- Earlier: EXCLUDED (criterion 2), Dataverse page unreadable, CC0 not verified (protocol B.5)
- Now: Dataverse API read: CC0 1.0; two xlsx files (about 57 KB), downloaded to `data/raw/collings/`; no images. 94
  patients with palpebral erythema index from a Panasonic DMC-LX5 AND an iPhone 5S (paired, 94/94), venous Hb (g/L);
  EI mean 18.8 vs 30.7, Spearman 0.75 between devices. A reproducibility sheet: 3 volunteers × 3 lights × 5 repeats
  (structure only; n < 10). Proposed role for the PI: SUPPORTING published tabular evidence for Claim 3's real-shift
  arm, CHROMATIC side only, labelled as published measurement
- Why: D-086
- Supersedes: — · Superseded by: — (verdict unchanged, so no ⛔/✅ pair)
- Evidence: docs/phase_reports/phase8_6_inputs_for_claim3.md §5; `results/tables/phase8_6_collings_summary.csv`
- Outcome: role awaiting the PI (D-093)
- Status history: 2026-12-10 ✅ Phase 8.6

### D-092 ✅ DONE — Radiomics-robustness prior art: no SAME QUESTION; Claim 3 novelty narrowed
- Decided: 2026-12-10 · By: Claude Code, declared · Phase: 8.6
- Earlier: F10 NOVEL AS FAR AS SEARCHED (Phase 6)
- Now: 12 searches; ADJACENT: Zwanenburg 2019 (v2-V40), PLoS One 2025 PET phantom (V47), Mäenpää & Pietikäinen 2004
  (V48, closest: colour adds accuracy under static but not varying illumination, natural textures); NOT RELEVANT:
  Andrade 2025 (V49). Narrowed statement: no published work found measures, on clinical photographs of a pallor site,
  chromatic vs structural feature stability under BOTH photometric and resolution/compression perturbations in a
  crossed design, beside each family's discriminative signal. Colour's illumination fragility is prior art
- Why: A4 for the redesigned test (D-068)
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_6_inputs_for_claim3.md §7; docs/prior_art_v1.md (Phase 8.6 addition)
- Outcome: no C1 trigger
- Status history: 2026-12-10 ✅ Phase 8.6

### D-093 ✅ DONE — PI to confirm the Claim 3 site list and label use in light of Phase 8.6, then the Claim 3 v2 registration
- Decided: — (open) · By: PI · Phase: 8.6
- Earlier: D-079 (sites), D-080 (label use)
- Now: Yakimov fails the gate (D-087), so the labelled-site candidate falls away; H-DEF SUPPORTED (D-089), so a
  relative informativeness check on Girija palm/eye is allowed. Points for the PI: keep Yakimov out of Claim 3 (or
  chromatic-only)?; Collings as supporting chromatic evidence (D-091)?; eye near-duplicate review needs the fill-free
  control
- Why: the inputs changed the site picture
- Supersedes: — · Superseded by: —
- Evidence: docs/phase_reports/phase8_6_inputs_for_claim3.md §6
- Outcome: closed by D-094 to D-097 (Phase 9)
- Status history: 2026-12-10 ⏳ Phase 8.6; 2026-12-10 ✅ Phase 9 (PI confirmed sites and label use: D-094 to D-097)

### D-094 ✅ DONE — Claim 3 sites confirmed: PRIMARY Eyes-Defy conjunctiva and Girija palm; SECONDARY Girija eye; Yakimov not a Claim 3 site
- Decided: 2026-12-10 · By: PI · Phase: 9
- Earlier: D-079 (sites, Yakimov candidate); D-093 open
- Now: PRIMARY = Eyes-Defy conjunctiva (Hb labels of record) and Girija palm (relative check with the binary
  deferral label); SECONDARY = Girija eye. Yakimov is not a Claim 3 site (resolution gate INFEASIBLE, D-087)
- Why: Phase 8.6 inputs (D-087, D-089)
- Supersedes: — (refines D-079, which stays ✅) · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: written into `docs/claim3_registration_v2.md` §3
- Status history: 2026-12-10 ✅ Phase 9

### D-095 ✅ DONE — Girija binary class approved for the RELATIVE informativeness check on palm and eye, with a mandatory adjacent caveat
- Decided: 2026-12-10 · By: PI · Phase: 9
- Earlier: D-080 (conditional on H-DEF); D-089 (H-DEF SUPPORTED)
- Now: approved. Mandatory caveat beside every such result, verbatim: "H-DEF supported by the pre-registered rule, but
  resting mainly on P1 (whole-number heaping); class = probable donor-deferral label at Hb <12.5; continuous Hb
  unusable."
- Why: D-080's condition met; D-098 qualifies the strength of the support
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: in the registration (§3, §6)
- Status history: 2026-12-10 ✅ Phase 9

### D-096 ✅ DONE — Collings 2016 used as SUPPORTING real-device evidence (chromatic side of Claim 3; Claim 1 mechanism); image-dataset status stays EXCLUDED
- Decided: 2026-12-10 · By: PI · Phase: 9
- Earlier: D-091 (role proposed)
- Now: CC0, paired LX5 / iPhone 5S palpebral erythema index, n = 94, venous Hb. Supporting published-measurement
  evidence only; still EXCLUDED as an image dataset (criterion 2, no images)
- Why: the only real paired-device chromatic data available
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: analysis plan in registration §10; run after the freeze (D-100)
- Status history: 2026-12-10 ✅ Phase 9

### D-097 ✅ DONE — Yakimov assigned to Claim 2's definition axis (cutoffs 12.0 / 12.5 / 13.0 on venous Hb), optionally a colour-only calibration check; not used in Claim 3
- Decided: 2026-12-10 · By: PI · Phase: 9
- Earlier: D-087 (INCLUDED WITH RESTRICTIONS, not a Claim 3 site)
- Now: definition axis with single cutoffs (no sex column, so WHO sex-specific cutoffs cannot be built, R-Y2);
  optional colour-only calibration check within Yakimov
- Why: gate INFEASIBLE for structural features; clean venous Hb
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: for the Claim 2 phase
- Status history: 2026-12-10 ✅ Phase 9

### D-098 ✅ DONE — A7: Phase 8.6 H-DEF prediction P2 was tautological; support rests mainly on P1
- Decided: 2026-12-10 · By: PI (declared) · Phase: 9
- Earlier: D-089 listed P2 as holding
- Now: P2 could not have failed (13.0 ≥ 12.5 by arithmetic). The error originated in the planning-chat brief, not in
  Claude Code. P3 held only narrowly; the pre-specified equal-width comparison showed no difference
- Why: A7
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10; docs/phase_reports/phase8_6_inputs_for_claim3.md §1.3, §3
- Outcome: dated line appended to D-089
- Status history: 2026-12-10 ✅ Phase 9

### D-099 ✅ DONE — Claim 3 v2 registration (D-068 design, D-081 primary analysis) written and frozen before any real-data feature
- Decided: 2026-12-10 · By: PI (design); Claude Code (document) · Phase: 9
- Earlier: D-024 (⛔, superseded by D-068); D-068 design; D-081 primary analysis
- Now: `docs/claim3_registration_v2.md`, with the synthetic precision simulation (§8)
- Why: pre-registration before any Claim 3 feature is computed on real images
- Supersedes: — (D-024 already ⛔ by D-068; no Claim 3 test of record remains active) · Superseded by: —
- Evidence: docs/claim3_registration_v2.md
- Outcome: Claim 3 v2 registration frozen at the commit tagged `claim3-v2-registration` ("phase 9: Claim 3 v2
  registration (frozen)"; hash recorded in the Phase 9 close-out line below). Structural family 73 features (Tier 1
  24, Tier 2 20, Tier 3 29); MDE80 Δ ≈ 0.05-0.08 (Eyes-Defy), 0.02-0.04 (Girija palm). D-068 and D-081 stay ✅
  (implemented here); no Claim 3 test-of-record entry was still active to supersede (D-024 ⛔ since Phase 8.5)
- Status history: 2026-12-10 🔄 Phase 9; 2026-12-10 ✅ Phase 9 (frozen)
- 2026-12-10 (Phase 9 close-out): Claim 3 v2 registration frozen at `ccca847`, tag `claim3-v2-registration`
  (pushed). Post-freeze notes go only to its §14 deviations log.

### D-100 ✅ DONE — Collings paired-device analysis per registration §10, run after the freeze
- Decided: 2026-12-10 · By: PI · Phase: 9
- Earlier: Phase 8.6 descriptive aggregates (post hoc, declared)
- Now: device agreement, threshold transfer, model transfer; device-mean ratio = §5 photometric anchor
- Why: D-096
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10; docs/phase_reports/phase9_claim3_registration.md §4;
  `results/tables/phase9_collings_*.csv`
- Outcome: n = 94, anaemia Hb < 110 g/L (38). ICC(A,1) 0.205 (0.156-0.257), ICC(C,1) 0.524 (0.440-0.600), Spearman
  0.749; Bland-Altman bias iPhone − LX5 +11.94 (10.59-13.30), LoA −0.99 to +24.87. **Device-mean ratio r = 1.636
  (1.573-1.703) = the registration §5.1 photometric anchor.** LX5 Youden threshold 17.95 transferred to iPhone:
  sensitivity 0.684 → 0.132 (5/38), specificity 0.839 → 1.000. LX5 logistic model on iPhone: AUROC 0.819 → 0.817,
  joint a +1.71 (1.03-2.66), b 0.46 (0.28-0.71). The Claim 1 signature (calibration and threshold fail, AUROC holds)
  on a real paired device shift; supporting published measurement only (B11: n 94, haemato-oncology, 2013-era
  devices, EI only, whole-pipeline shift)
- Status history: 2026-12-10 🔄 Phase 9; 2026-12-10 ✅ Phase 9

### D-101 ⏳ OPEN — Claim 3 build: structural extractor, perturbation levels (anchor r = 1.636), §11 instrument validation
- Decided: 2026-12-10 · By: PI (D-069 order) · Phase: 9 (recorded); next phase
- Earlier: —
- Now: implement exactly the frozen registration (§4 features, §5 levels calibrated on Eyes-Defy clean tissue, §11
  synthetic validation BEFORE any real image); install and pin gudhi
- Why: next step of D-069
- Supersedes: — · Superseded by: —
- Evidence: docs/claim3_registration_v2.md §4, §5, §11
- Outcome: pending
- Status history: 2026-12-10 ⏳ Phase 9

### Unsourced — PI to confirm

Items that look like decisions but have no earlier source in the repository. They first appear in the Phase 8.3 prompt
(the PI's plan) and are not entered in the ledger proper until the PI confirms them.
- "Fold-repeat Phase 4 dose-response" as an outstanding repair. The repo only has the superseded Phase 8b
  "retrospective dose-response fit" (ARCHIVE), not a fold-repeat.
- Phase 8.5 "stated-vs-implemented label definition" and Claim 2 "Girija label discrepancy". The repo records the
  implemented class rule (Hb < 12.5 donor cut, protocol B.2) but no stated definition to compare it with.
  2026-12-09 (Phase 8.3 addendum): a stated definition now exists: the DataPort abstract says "WHO definition, Hb <
  12 g/dL" (D-062), against the implemented 12.5 cut. The item is now sourced; still awaiting PI confirmation as a task.
  2026-12-10 (Phase 8.5): measured, D-077 (53 participants differ). Listed under Claim 2 in the checklist (D-069).
- Claim 3 "within-participant repeats as noise floor". The repo plans within-person feature stability for SEWA's
  indoor/outdoor repeats (plan v1 section 5.3); no source names Girija's multiple nail images or any repeat as a noise
  floor.
  2026-12-10 (Phase 8.5): Girija has no same-tissue repeats at any site (D-075); only between-side / between-finger.
- Reproduction phase "pre-stated AUROC tolerance gate". The repo has the reproduction phase (Phase 12) but no gate.
- "Deliverable phase 2" as a label for the screening-pipeline phase (the repo calls it "Screening pipeline").


This is the only context carried between sessions. Read it fully before doing anything. Update it at the end of every phase.

## Project

- **Name:** PallorShift
- **Author:** Demian Sharwin Xaxa, B.Tech Artificial Intelligence and Machine Learning, Karunya Institute of Technology and
  Sciences, Coimbatore, India
- **Goal:** a journal publication.
- **Framing (since 2026-12-08, Phase 2):** a MULTI-DATASET TRANSPORTABILITY BENCHMARK FOR IMAGE-BASED ANAEMIA SCREENING,
  WITH CALIBRATION AS THE PRIMARY ENDPOINT. Train on one dataset, test on another, across every dataset that passes
  `docs/dataset_inclusion_protocol_v1.md`; measure whether discrimination and calibration survive and decompose the
  failure. Leave-one-dataset-out = the Phase 5 leave-one-stratum-out harness with the dataset ID as the stratum column;
  no new measurement machinery. Plan of record: `docs/analysis_plan_v2.md` (v1 kept as the SEWA-only record).
  Claim 1 is the spine (strengthened: real transfer evidence). Claim 2 is in its weaker between-dataset form
  (attribution intercept), upgradeable with SEWA. Claim 3 is measurable cross-dataset but its MECHANISM is not
  isolable there (everything shifts at once); say so wherever it is reported.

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
  *PI decision on C1 (recorded 2026-12-09, Phase 6), verbatim:* "Claim 1 is NOT reformulated. It stands as
  pre-registered and is reported as tested, with the prior-shift axis confirmed and the strong-chromatic-shift
  prediction failed. A new Claim 1b is ADDED alongside it (regime boundary), to be registered as data-derived and
  tested on perturbation types outside the frozen Phase 4 battery."
  *Prior art (Phase 6, `docs/prior_art_v1.md`):* the general proposition is ESTABLISHED in clinical prediction
  (Davis 2017 JAMIA; Steyerberg & Vergouwe 2014 ABCD; Van Calster 2016/2019) and was restated for medical imaging in
  2026 (arXiv 2609.05140, 2608.22059). Claim 1's remaining novelty is the first measurement of calibration under
  transfer in surface-image anaemia screening (0 of 26 full-text studies screened assess it), not the concept.
  *Idea 5a scope (recorded 2026-12-09, Phase 7.1; correction 5):* the ECE evidential-bounds work (Phase 13) is
  SCOPED DOWN to an audit tool for published anaemia ECE claims (what true miscalibration a reported ECE, n, binning
  and prevalence are consistent with). It is not a general contribution to calibration-error theory, whose bias and
  consistency results are prior art (Kumar 2019, Roelofs 2022, Błasiok 2023, TCE UAI 2023, Berta 2026).
- **Claim 1b: score-displacement decomposition predicts which metric fails (REGISTERED 2026-12-09, Phase 7;
  UNTESTED; DATA-DERIVED).** Wording of record (`docs/prior_art_v2_decomposition.md` S7):
  > For a frozen linear model applied to paired clean and perturbed versions of the same images, write the per-image
  > logit displacement as Δ = α + β·s + ε (least squares on the clean logit s, computed without outcome labels), and let
  > γ̂ = Var(ε) / σ²_w, where σ²_w is the pooled within-class variance of s on the labelled clean set. Then, for
  > perturbation types and magnitudes not used to derive this claim: (P1) the change in AUROC is predicted by the
  > binormal noise relation of Jung et al. (Theorem 4.1) evaluated at the clean AUROC and γ̂; (P2) the post-shift
  > calibration slope and intercept (joint logistic recalibration) are predicted by b ≈ 1/(1 + β), attenuated by γ̂,
  > and a ≈ −α/(1 + β); (P3) a perturbation is classified in advance as calibration-only (γ̂ below a pre-registered
  > threshold, with 1 + β > 0) or ranking-degrading (γ̂ above it), and the classification agrees with the observed
  > paired-bootstrap ΔAUROC CI (containing 0 vs excluding 0) at a pre-registered rate.
  **The regime boundary was derived from Phase 4 (perturbation) data, post hoc: Phase 4 results and any retrospective
  fit to them (Phase 8) are NOT confirmatory evidence.** Confirmatory test = Phase 10, on Eyes-Defy, perturbation types
  OUTSIDE the frozen Phase 4 battery, with thresholds, tolerances and types fixed in a registration document before any
  out-of-battery computation (Girija diagnostic replication only, B6). Needs PAIRED images: a stress-test tool, not a
  deployment monitor; natural-shift data (Phase 9) can test only distribution-level implications.
  Prior art (Phase 7 verdict ADJACENT, close to TAKEN on its quantitative core): the AUROC mapping is Jung et al. 2017
  Thm 4.1 (arXiv 1702.04690); case-mix vs coefficients is Vergouwe 2010 / Nieboer 2016; both regimes are Ovadia 2019 /
  CRS-Bench 2026; label-free calibration-only repair is Roschewitz 2023. What is ours is the paired per-image
  decomposition used to classify a shift in advance and predict ΔAUROC and (a, b) jointly. (Supersedes the Phase 6
  placeholder, whose Spearman-rho candidate is dropped.)
  **Attribution (recorded 2026-12-09, Phase 7.1; correction 3):** the mapping from residual-to-signal ratio to AUROC
  change is Jung et al. 2017, Theorem 4.1 (arXiv 1702.04690): CITED, NOT CLAIMED. The case-mix versus coefficient
  framing is Vergouwe et al. 2010 and Nieboer et al. 2016: cited, not claimed. AUROC invariance to strictly monotone
  score maps is textbook: cited, not claimed. Our delta is only the paired per-image decomposition that classifies a
  shift in advance and predicts ΔAUROC, calibration intercept and calibration slope jointly.
  **Erratum (Phase 7.1, before any test; A7):** Jung's theorem applies to s' = α + (1+β)s + ε only after rescaling,
  so P1 must be evaluated at γ_eff = γ̂/(1+β)², not γ̂ (identical only when β = 0). Under the same binormal assumptions
  P2 becomes b = 1/((1+β)(1+γ_eff)) and a = μ̄·γ_eff/(1+γ_eff) − α·b, with μ̄ the mean of the class-conditional clean
  logit means. The registered wording above is left as registered; the amended wording goes into the Phase 10
  registration document for PI approval. Jung verdict: APPLIES WITH CONDITIONS C1-C9
  (`docs/source_verification_v1.md` S1.5), all checked by Phase 8 on derivation data. Open question for the PI: in a
  paired stress test the perturbed images carry the clean labels, so "label-free" buys mechanism and variance
  reduction, not access to an unobservable quantity.
- **Claim 2: the label instrument is part of the domain.** Shift in anaemia screening decomposes into three components that
  the literature treats as one:
  - *covariate shift*: skin tone, device, lighting, operator;
  - *label shift*: capillary HemoCue vs venous HemoCue vs venous lab analyser;
  - *concept shift*: aetiology mix, altitude, and whether an imported haemoglobin threshold means the same thing in this
    population.
  *Method of record for idea 5b (recorded 2026-12-09, Phase 7.1; correction 4):* site/batch confounding of the score is
  tested with Spisak's partial confounder test (GigaScience 2022, doi 10.1093/gigascience/giac082; `mlconfound`):
  H0 ŷ ⊥ c | y, statistic R² between model output and confounder, conditional permutations from Q(c|y) (mnlogit for a
  categorical c, saturated for binary y and categorical site). NOT a statistic of our own, and its R² is reported as
  Spisak's test statistic, never relabelled as a "share of score variance due to site".
- **Claim 3: chromatic features carry the shift; structural features carry the physiology.** Testable by building matched
  chromatic-only, structural-only and combined models and comparing their degradation across shift axes.
  *Revised framing (Phase 5b):* Hong et al. argued from principle that structural features are more robust than
  chromatic ones to lighting, device and format, and never measured it. This project measures it, using data with
  recorded skin tone, three device models, logged light intensity, and within-person indoor and outdoor repeat
  captures. Additionally, the component structural features protect (the calibration slope) is the less clinically
  costly one at screening thresholds, while the intercept component driven by local prevalence and label definition
  dominates the harm. Note that Hong et al. excluded shape features, so geometric and morphological features remain
  entirely unexamined in this literature.
  *2026-12-10 (Phase 9, D-099): the test of record is now `docs/claim3_registration_v2.md`, frozen at `ccca847`
  (tag `claim3-v2-registration`).*
  *2026-12-10 (D-068): the test design below is SUPERSEDED by the PI's redesign (2×2 feature family × shift family,
  crossover prediction, informativeness check, real shifts); the v2 registration is the next phase. Kept as the record.*
  *Test of record (settled Phase 5b):* the difference in |slope − 1| between the blocks, `d_slope_departure` =
  |b_chrom − 1| − |b_struct − 1|, from `shift.block_robustness_test(..., group_col=participant, resample_target=True,
  n_boot=1000)` (both blocks refitted on participant-level resamples of the training strata, target resampled too).
  Benjamini-Hochberg q = 0.05 per shift axis, across that axis's tested strata. See "Claim 3 test of record" below and
  `docs/analysis_plan_v1.md`. The Phase 5 fixed-model `paired_calibration_difference_test` must NOT be used as Claim 3
  evidence. Phase 5b caveat: the within-
  person indoor/outdoor repeats are few (5,869 rows for 5,782 people, i.e. about 87 extra captures), far too few for a
  calibration test; they support a label-free within-person FEATURE-stability analysis instead (analysis plan v1).
  *Invariance stratification (recorded 2026-12-09, Phase 7.1; THREE tiers; proof in
  `docs/source_verification_v1.md` S4):*
  - **Tier 1:** order-based topological features (total pair counts, essential-class counts, rank-indexed Betti
    curves, pairing/location) on a SINGLE channel, on unsmoothed, unresampled pixels; plus purely geometric mask
    features. Invariant to strictly increasing per-channel maps (gain, exposure, per-channel gamma), up to
    quantisation and clipping.
  - **Tier 2:** persistence-valued features (lifetimes, total persistence, entropy, landscapes) and normalised or ratio
    representations (normalised lifetimes, chromaticity, neighbour colour ratios). Partially invariant: only to a
    sub-group (affine maps; common intensity scaling; diagonal gains in linear RGB), otherwise drift bounded by the
    bottleneck stability theorem.
  - **Tier 3:** grayscale intensity texture (GLCM etc.) and any feature computed after a colour-weighted channel
    combination, or after smoothing or resampling of a non-affinely mapped image. Not invariant.
  - Persistence LIFETIMES are not invariant to monotone maps (a lifetime is a difference of filtration values);
    counts at a fixed intensity or above a fixed persistence are not invariant either.
  - **The tier of every structural feature, and the perturbation group it is claimed invariant to, must be
    pre-specified before Phase 11 computes anything.** Colour-invariance theory (Geusebroek 2001; Gevers & Smeulders
    1999, read in full) is a prior, not a guarantee: its conditions (opaque material, linear sensor response,
    narrow-band sensors) are not met by conjunctival phone JPEGs. Kim 2019's TDA robustness concerned geometric and
    noise perturbations only, not photometric ones.

## Why this is novel

A 2026 systematic review of 58 machine-learning studies on non-invasive anaemia diagnosis (Ghahroudi et al., *Health
Science Reports*) found that roughly 46% carry high risk of bias in the analysis domain, that only a limited subset
performed external validation, and that calibration is essentially never evaluated. It names device variation, lighting,
camera quality, imaging angle and skin tone as the open confounds. Every reviewed study reduces its images to colour
features.

*Phase 8.2 check against the local PDF (`hsr2.73219`):* 58 records were included (abstract, p4). The PROBAST tallies on
p16 add up to 61 papers (28 low, 30 high, 3 unclear overall; analysis domain 31 low / 2 unclear / 28 high). The "46%"
on p21 is 28/61, i.e. high risk of bias IN THE ANALYSIS DOMAIN, "primarily stemmed from the absence of optimism
adjustment". This 58-vs-61 inconsistency is in the source. The calibration statement is on p20: "calibration not being
efficiently utilized".

The one large well-run study that does report calibration (Liao et al. 2026, *BioData Mining*, chest X-ray based anaemia
detection in Taiwan, n=305,793) recalibrates post hoc. *Phase 6 correction (A7):* the earlier wording "separately on
each validation set, so it never tests whether calibration transfers" is NOT supported by the main text (methods are in
an unread supplement); whether the recaliber was fitted on the external set is unconfirmed.
*Phase 8.2:* Liao IS available locally (`s13040-026-00588-4.pdf`, BioData Min 2026;19:74,
doi:10.1186/s13040-026-00588-4), so its main text is now verified from the PDF. p10 reads: "The global calibration of
the model was further evaluated and optimized across the independent testing cohorts. Following post-hoc
recalibration...", with curves in Supplementary Figure 1 and methods "in the Supplementary material". The wording is
compatible with recalibration fitted on the testing cohorts but does not establish it. **OUTSTANDING: the supplement
(Supplementary Material 1) has not been read.**
*Phase 8.3 addendum (D-065, D-066):* the claim is PARTIALLY SUPPORTED by the main text. Calibration was recalibrated
post hoc and "evaluated and optimized across the independent testing cohorts"; only post-recalibration Brier (0.06306
internal, 0.06326 external) and scaled Brier (0.21283, 0.22516) are reported, and no pre-recalibration calibration.
What data the recalibration was fitted on, and whether each set got its own fit, is in the unread supplement (D-046).
Its "external" set is another branch of the same hospital system at near-identical prevalence (8.8% vs 9.0%), so it
does not test prior shift. Liao is paper 12 in the catalogue (out of domain) and supports Claim 1 (D-066).

## Foundational papers: the eleven (catalogue added 2026-12-09, Phase 8.2)

The PI built the project on these eleven papers, uploaded at its start. Local copies are at
`<user Downloads>/Anemia Super 11/` (outside the repo; never commit them), plus annotated duplicates of ten in its
`Anemia/` subfolder. Every citation below was read from the PDF's own first pages (journal line and DOI), not from the
web. The file names carry online-first years; where the issue year differs, the issue year is given.
**This catalogue protects against fabricated citations.** A paper that is neither here nor verified in
`docs/prior_art_v1.md` / `docs/prior_art_v2_decomposition.md` / `docs/source_verification_v1.md` is not cited.

| # | Citation (verified from local PDF) | Role in this project |
|---|---|---|
| 1 | Kato S, Chagi K, Takagi Y, Hidaka M, Inoue S, Sekiguchi M, Adachi N, Sato K, Kawai H, Kato M. Machine/deep learning-assisted hemoglobin level prediction using palpebral conjunctival images. *Br J Haematol.* 2024;205:1590-1598. doi:10.1111/bjh.19621 | conjunctival image model (screening literature) |
| 2 | Xu L, Chen Y, Lu S, Zhong K, Li Y, Yi B. A self-supervised causal feature reinforcement learning method for non-invasive hemoglobin prediction. *IET Image Process.* 2024;18:22-33 (accepted 2023). doi:10.1049/ipr2.12930 | Hb-from-image model (screening literature) |
| 3 | Riazi Esfahani P, Nguyen TB, Reddy A, Yong A, Ward J, Tak N, Farasat V, Rezaei K, Gill E, Sridhar J. Advancing anemia detection with deep neural networks: a comparative analysis of training strategies using conjunctival images (correspondence). *Am J Hematol.* 2026;101:361-364 (accepted Nov 2025). doi:10.1002/ajh.70143 | full-eye vs inner-eyelid training (screening literature) |
| 4 | Asare JW, Appiahene P, Donkoh ET, Dimauro G. Iron deficiency anemia detection using machine learning models: a comparative study of fingernails, palm and conjunctiva of the eye images. *Eng Rep.* 2023;5:e12667. doi:10.1002/eng2.12667 | three body sites (the CP-AnemiC / Asare palm-nail group) |
| 5 | Garcia-Casal MN, Dary O, Jefferds ME, Pasricha S-R. Diagnosing anemia: challenges selecting methods, addressing underlying causes, and implementing actions at the public health level. *Ann NY Acad Sci.* 2023;1524:37-50. doi:10.1111/nyas.14996 | Claim 2: WHO cutoff history, HemoCue error, survey gaps |
| 6 | Brehm R, South A, George EC. Use of point-of-care haemoglobin tests to diagnose childhood anaemia in low- and middle-income countries: a systematic review. *Trop Med Int Health.* 2024;29:73-87 (online 2023). doi:10.1111/tmi.13957 | Claim 2: point-of-care label instruments |
| 7 | Locks LM, Bhaise S, Dhurde V, Gugel A, Lauer J, Shah M, Goghari A, Hibberd PL, Patel A. The prevalence of anemia during pregnancy and its correlates vary by trimester and hemoglobin assessment method in Eastern Maharashtra, India. *Matern Child Nutr.* 2024;20:e13684. doi:10.1111/mcn.13684 | Claim 2: capillary vs venous prevalence swing |
| 8 | Vinkenoog M, van Leeuwen M, Janssen MP. Explainable haemoglobin deferral predictions using machine learning models: interpretation and consequences for the blood supply. *Vox Sang.* 2022;117:1262-1270. doi:10.1111/vox.13350 | Hb prediction outside imaging (deferral) |
| 9 | Vinkenoog M, Toivonen J, Brits T, de Clippel D, Compernolle V, Karki S, Welvaert M, Meulenbeld A, van den Hurk K, van Rosmalen J, Lesaffre E, Arvas M, Janssen M. An international comparison of haemoglobin deferral prediction models for blood banking. *Vox Sang.* 2023;118:430-439. doi:10.1111/vox.13426 | cross-country transport of Hb models |
| 10 | Meulenbeld A, Toivonen J, Vinkenoog M, Brits T, Swanevelder R, de Clippel D, Compernolle V, Karki S, Welvaert M, van den Hurk K, van Rosmalen J, Lesaffre E, Janssen M, Arvas M. Predicting haemoglobin deferral using machine learning models: can we use the same prediction model across countries? *Vox Sang.* 2024;119:758-763. doi:10.1111/vox.13643 | cross-country transport (short report) |
| 11 | Ghahroudi MH, Mohammadzadeh N, Ghadiri Bidhendi H. Applications of machine learning in noninvasive anemia diagnosis: a systematic review based on Cross-Industry Standard Process for Data Mining. *Health Sci Rep.* 2026;9:e73219. doi:10.1002/hsr2.73219 | field review: calibration unused, analysis-domain bias |

**Additional paper (added 2026-12-09, Phase 8.3 addendum; D-064, D-066).** Out of domain (chest X-ray, not
photo-based): not part of the 26-study photo-based audit.

| # | Citation (verified from local PDF) | Role in this project |
|---|---|---|
| 12 | Liao H-C, Tsai D-J, Chang S-Y, Lin C, Lin S-H, Fang W-H. Chest-X-ray based deep feature-driven framework for anemia detection insights from a large hospital cohort. *BioData Min.* 2026;19:74. doi:10.1186/s13040-026-00588-4 (licence CC BY-NC-ND 4.0, p1) | supporting evidence for Claim 1 (calibration shown only after recalibration on the evaluation cohorts; prevalence-conditional net benefit; PPV collapse at stable AUROC); Hb ≤ 10 g/dL cutoff (Claim 2 definition axis) |

All eleven verified from the local PDF (11/11). Content claims checked against the PDFs this phase: Garcia-Casal (1968
expert group, five studies, predominantly Caucasian, p2; venous HemoCue CI width < 3 g/L, capillary >= 12 g/L, device
bias up to 4 g/L, p6; survey gap median 16 pp, range 1-31, BRINDA vs DHS, p7), Locks (n = 200; 51.1% vs 37.5%, p1, p2,
p5), Ghahroudi (above). **Desai et al. 2026 is NOT among the eleven** (searched by text in all eleven and in Liao: zero
hits).

**A7 correction (Garcia-Casal).** Phase 6 (`prior_art_v1.md` U4) and Phase 7.1 (`source_verification_v1.md`, v1-U4)
marked Garcia-Casal 2023 UNVERIFIED, because PubMed and Crossref searches did not find it. The paper had been on the
PI's disk all along as one of the eleven. Both phases searched the web and never checked the local foundational PDFs,
and that was the error. Garcia-Casal is now VERIFIED from the local PDF, and so are the U5 HemoCue and survey figures,
which come from the same paper. Rule from now on: **check the local catalogue before the web.**

**Other local PDFs (not among the eleven), recorded so they are not mistaken for sources:** Liao 2026 (now paper 12
above, out of domain);
Haggenmüller et al. 2023 *Commun Med* (doi:10.1038/s43856-023-00267-z; Sanguina fingernail app, Bihar); Chen et al.
2018 *Med Biol Eng Comput* (doi:10.1007/s11517-018-1927-8; retinal OCT); a 2014 *J Am Geriatr Soc* item (Hammer,
doi:10.1111/jgs.12623); Desai S et al., SEWA Rural **protocol**, medRxiv 10.1101/2025.04.10.25325591 (posted 10 Apr
2025; a protocol with no results). There is also a 23-page "Anemia Screening Literature Analysis" document dated
8 Dec 2026. It is NOT a primary source: it states that its summaries come "from abstracts or publisher pages", and it is
where the Desai figures appear (see the Desai entry). Only the first two are relevant here; none was read in full this
phase.

Hong et al. (see "Related work") is an exception to "colour only": it uses grayscale texture radiomics. Whether it is
among the review's 58 studies is not recorded here.

## Related work (read in full)

**Hong et al., "Radiomic identification of anemia features in monochromatic conjunctiva photographs in school-age
children" (PMC12176424).** Recorded as read; change nothing here without re-reading the paper.
- Single-centre cross-sectional study, Gakoma District Hospital, Gisagara District, Rwanda. 565 children aged 5-15,
  mean age 10.48, 53.1% male. Anaemia prevalence about 56%, mean Hb 10.28 g/dL.
- Ground truth: venous blood, Sysmex XS-500i certified analyser, WHO cutoffs.
- Palpebral conjunctiva 12,441 photos and bulbar conjunctiva 12,375 photos, segmented with Mask R-CNN (Dice 0.92 and
  0.91).
- Features: first-order intensity statistics, texture (GLCM, GLRLM, GLSZM, GLDM), wavelet and Laplacian-of-Gaussian.
  **Shape features were excluded.** 1,078 features extracted; 20 selected per region by random-forest importance on
  the training set only.
- Images converted to grayscale, brightness standardised, features z-scored. Estimated spatial resolution 110-172
  microns across three phones; the authors state this may be insufficient to measure microvessels directly.
- Model: fully connected neural network, 20 inputs, two hidden layers of 50, ReLU, ADAM, SMOTE for class imbalance.
- Validation: ONE stratified random 70/30 split by participant (395 train, 170 test). No cross-validation of the
  classifier, no external validation, no hold-out site.
- Metrics: AUC only. Palpebral 0.77 (0.76-0.79), bulbar 0.79 (0.78-0.81), DeLong p = 0.40. No sensitivity,
  specificity, accuracy, PPV/NPV or confusion matrix. **Calibration not assessed in any form.**
- AUCs appear to be computed on photos rather than participants despite multiple photos per child, which would make
  the confidence intervals too narrow; the paper does not discuss this.
- Subgroups:
  - sex: AUC higher in females (0.82 palpebral, 0.84 bulbar) than males (0.70, 0.75), p < 0.001 and p = 0.004;
    subgroup sample sizes not reported;
  - smartphone model: compared by Kruskal-Wallis with no significant difference (the same p-value, 0.368, reported for
    both regions);
  - left versus right eye: no difference;
  - age: not stratified for performance;
  - **skin tone, pigmentation, ethnicity, lighting and site: not analysed** (single site).
- **They performed NO direct comparison of colour features against radiomic features in the same models.** The
  advantage over colour is argued from principle, not shown experimentally. Their stated ongoing work plans to combine
  colour with radiomic features, develop colour correction and white balancing, and expand the haemoglobin range.

## Related work and positioning (Phase 3, 2026-12-09; read from the public records, not the manuscript)

**Islomova, Nishanova and Qodirov, "Beyond Pooled Accuracy: Hospital-Level Validation of Smartphone Image-Based
Anaemia Screening in Pregnant Women" / "Does smartphone AI see anaemia or the hospital? Validation in pregnant women in
Uzbekistan" (manuscript under review).** Analysis plan and code: Zenodo 10.5281/zenodo.24528767 (v2, 25 Nov 2026;
code zip, two-hospital plan v2 with amendments 9.1-9.13, Eyes-Defy plan, code and output) and 10.5281/zenodo.24628403
(v3, 28 Nov 2026; four further two-hospital scripts). MIT code, CC BY 4.0 plan. Read in full on 2026-12-09, including
the zip; the manuscript itself is not public. Detail: `docs/phase_reports/phase3_repairs_and_diagnostics.md` section 0.
- **Study:** two Tashkent hospitals, pregnant women (site 1 n = 150, site 2 n = 74); models M0 (site only) to M4
  (history + colour) predicting Hb; primary metric AUROC (pooled, within each site), plus site-recognition AUROC and
  train-on-one-site/test-on-the-other as a supplementary analysis.
- **Metrics:** AUROC throughout; PR-AUC, sensitivity, specificity, PPV, NPV; Hb-regression MAE, RMSE, bias and limits
  of agreement. **Calibration of a risk score is not assessed in any form, in any file.** ("Kalibrovka" in their files
  means the colour calibration sheet.)
- **Null simulation (`69_simulyatsiya.py`):** 25 Gaussian features; site shifts feature 1 (site-recognition AUROC
  0.60-0.95), anaemia shifts feature 2 (true within-site AUROC 0.50-0.70), independently; prevalence gap 0-0.5. It
  measures pooled minus mean within-site AUROC, with and without per-site standardisation. Discrimination only.
- **Eyes-Defy use:** both cohorts, palpebral-mask colour features read FROM THE CUT-OUT PIXELS, WHO sex-specific
  label, repeated stratified 5-fold CV pooled and within site; no train-on-one-country/test-on-the-other. Site
  recognised from colour at AUROC 0.998; site label alone predicts anaemia at 0.766; pooled 0.867 vs within-Italy
  0.915 and within-India 0.651. Post hoc (labelled): Italy 1-31 is a separate batch holding 21 of 23 Italian anaemic
  patients (this project confirmed it independently in Phase 3).
- **Commitments:** pre-specified interpretation rules (site AUROC ≥ 0.80 and pooled clearly above within-site means
  the site-shortcut mechanism is confirmed); everything else in their code is labelled exploratory/post hoc. Their
  Eyes-Defy plan is dated 24 Nov 2026 but was deposited after the analysis (they say its date cannot be verified).

**Zenodo records of Islomova et al. (all three logged, Phase 8.2):** v1.0.0 10.5281/zenodo.24330157 (18 Nov 2026,
earlier record, first noted in the Phase 6 changelog but missing from this section until now); v2
10.5281/zenodo.24528767 (25 Nov 2026); v3 10.5281/zenodo.24628403 (28 Nov 2026). The manuscript is still under review.

**Ramos-Soto O, Ramos-Frutos J, Perez-Zarate E, Oliva D, Mousavirad SJ, Balderas-Mata SE. Non-invasive anemia
detection from conjunctiva and sclera images using vision transformer with attention map explainability. *Sci Rep.*
2025;15:44142. doi:10.1038/s41598-025-32343-w** (PubMed 41419564; full text read from PMC12717107, 2026-12-09).
- Data: Eyes-Defy, 217 images (126 no anaemia / 91 anaemia, which matches this project's 41.9%), Italy and India
  merged.
- **They augment BEFORE splitting.** Horizontal and vertical flips expand the set to 651, and 20% of the augmented set
  (55 + 76 = 131) is the test set. That is the augment-then-split design this project measured at +0.069 AUROC for
  a linear colour model on Girija (Phase 3 Exp. 2). The size does not transfer to their ViT, which can memorise more.
  Their reported accuracy is 98.47%.
- No calibration.
- Their limitations section states that no other public conjunctiva-sclera dataset with clinical Hb exists, which
  corroborates our scarcity claim (dataset registry).

**Wemyss TA et al. 2025 (COMPETING / ADJACENT work; NOT READ; D-016).** Two records, both verified as metadata only in
`docs/prior_art_v1.md`: V45, "Diagnosing anaemia via smartphone colorimetry of the eye in a population of pregnant
women", *Physiol Meas* 2025, doi:10.1088/1361-6579/adab4d; V46, "Pitfalls in Using Pallor of the Eye to Detect Anaemia
with Digital Cameras", *Annu Int Conf IEEE EMBS* 2025, doi:10.1109/EMBC58623.2025.11253991. V46 bears directly on the
chromatic half of Claim 3. **Must be read before any Claim 3 text is written.**
*2026-12-10 (Phase 8.6, D-085):* V46 READ by the PI; reclassified as MOTIVATION for Claim 3 (physiological confounding
of redness by vessel structure, Monte Carlo simulation, sclera), not competing work. Requirement closed. V45 not read.

**Contrary evidence (not competing work; D-016).**
- Rahat SRUI, Shaikh MH, Sorna IJ, Mahajan M. Calibration failure and limited-label recalibration of retinal image
  classifiers under dataset shift. *Discover Artificial Intelligence* 2026;6:1549. doi:10.1007/s44163-026-02520-5 (full
  text read, Phase 7.1, `docs/source_verification_v1.md`). Internal AUC 0.997 fell to 0.665 externally: ranking broke
  together with calibration. This is evidence against Claim 1's strong form (calibration fails while discrimination
  holds), consistent with this project's own failed prediction (D-010). Retinal, not anaemia, so not competing work.

**Positioning, stated honestly.**
- **They show** that pooled multi-site AUROC is inflated by site signatures plus prevalence differences and conceals
  near-chance within-site discrimination. That is the "pooled accuracy conceals site-level failure" point, and it is
  theirs, on real data. This project's Phase 5 observation that pooled evaluation hides per-stratum failure by
  aggregation is the same genre (for calibration), and must cite them.
- **This project's Claim 1 is different and, in one specific sense, stronger:** discrimination metrics are
  structurally blind to calibration failure EVEN WHEN COMPUTED PER SITE, because AUROC is invariant to any strictly
  increasing transformation of the scores (Phase 4: bit-identical AUROC under monotone distortion while ECE rose to
  0.205). A per-site AUROC analysis like theirs cannot see an intercept or slope failure under transfer, which is what
  determines triage at a threshold. They report no calibration, so nothing they show contradicts or pre-empts Claim 1.
- **But the stronger statement is, today, mathematical and synthetic.** (Update, Phase 4 (perturbation): the first
  real-data results exist, and they WEAKEN it. On real images, strong colour shift broke AUROC too; the India → Italy
  pilot recovered the prior-shift intercept but had no source discrimination.) Phase 3 wording follows: this project
  had NO calibration result on real data yet. Until the India ↔ Italy pilot (or LODO) is run, the overlap is: same public dataset, same
  colour-feature family, same India/Italy split, and the same Italy batch problem, found by them first.
- **Not novel here:** dataset-artefact shortcut demonstrations (theirs: site and batch; this project's Phase 3: crop
  fill) and the Italy 1-31 batch. **Novel here:** calibration under transfer, the attribution decomposition
  (prior/intercept vs slope vs residual), the label-definition audit (Claim 2), and the protocol-leakage measurement.
- Any manuscript must cite them for the site-shortcut and batch findings, and differentiate on calibration and
  transfer.

## The specific published claims this project re-examines

**Corrected 2026-12-09 (Phase 8.2).** This section used to say the project re-examines "TWO published claims", one of
them Desai et al. 2026. That is withdrawn. The project re-examines:
1. **Hong et al. (Biophotonics Discovery 2025)**: the one published device-robustness claim, a Kruskal-Wallis test
   across three smartphone models with no significant difference (p = 0.368), resting on discrimination alone, no
   calibration (see "Related work").
2. **The field's reporting practice, not a single paper.** Ghahroudi et al. 2026 (one of the eleven) report that
   calibration is "not being efficiently utilized" across 58 records, and 0 of 26 full-text anaemia image studies
   screened in Phase 6 assess it. Claim 1 is tested against that practice.
3. **Robustness and generalisability statements on Eyes-Defy specifically** (Islomova et al.: site shortcut; Ramos-Soto
   et al. 2025: "proof-of-concept" on augmented Eyes-Defy, see "Related work and positioning").

**Desai et al. 2026: verified ABSENT (recorded 2026-12-09, Phase 8.2; PI statement, verbatim in substance).**
Desai et al. 2026 has been verified ABSENT from the eleven PDFs the principal investigator uploaded at the start of the
project. It is not among them. It could not be found in PubMed or by exact-title search. Its probable origin is Claude,
not the source literature. It remains **DO NOT CITE** and must be removed from any framing that describes what this
project re-examines. One further PDF, uploaded separately, has not yet been checked by the principal investigator; that
check is outstanding.
*2026-12-09, Phase 8.3 addendum:* the further PDF is Liao 2026 (PI); checked, no Desai text (D-064). Not outstanding.

*Evidence found this phase, recorded under A7 without overriding the PI's statement:*
- The earliest local occurrence of the Desai figures (MAE 1.12 g/dL; sensitivity and specificity 70%) is the
  "Anemia Screening Literature Analysis" document dated 8 Dec 2026 (Downloads, 23 pp). It is a secondary summary. It
  says its summaries come "from abstracts or publisher pages", and the tool or author that produced it is not recorded
  here. It cites "Desai et al., medRxiv preprint, Oct 2026" (SEWA Rural, 5,176 patients).
- A 2026-12-09 web search (SEWA Rural, medRxiv 2026, MAE 1.12) found no such preprint. Together with the Phase 6
  PubMed and exact-title searches, three searches have now failed.
- A REAL Desai item exists: Desai S, Jesalpura K, Kakarmath S, et al., "Screening for anemia using multi-modal machine
  learning models on smartphones: protocol for a comparative accuracy study in rural India", medRxiv,
  doi:10.1101/2025.04.10.25325591, posted 10 Apr 2025. It is a PROTOCOL: target n 2,322, subgroup accuracy planned by
  skin tone, no results. A local copy (Downloads, saved 9 Dec 2026 20:59) may be the "further PDF" the PI mentions.
  That is for the PI to confirm. It can be cited only as a protocol and is the SEWA dataset's documentation.
- Conclusion: the protocol is real; the results paper with these numbers is unverified anywhere. Nothing in this
  project's framing rests on it any longer.

## Measurement background that motivates Claim 2

*Status (Phase 8.2, supersedes Phase 6):* ALL figures below are now VERIFIED from local PDFs (two of the eleven).
Garcia-Casal 2023 (doi:10.1111/nyas.14996) is the source of the 1968 cutoff history (p2), the HemoCue figures (p6) and
the survey gap (p7; BRINDA vs DHS, 17,719 children and 21,594 women, four countries). Locks 2024
(doi:10.1111/mcn.13684) is the source of the pregnancy figures. The Phase 6 "UNVERIFIED" verdict (U4, U5) was wrong; see
the A7 note in the catalogue. Not checked: the "slightly modified in 2001" clause. Locks precision: the cutoff is
Hb < 11.0 g/dL. Mean Hb is capillary 10.9 vs venous 11.3 in the abstract, 11.4 in the results text. Venous blood was
drawn at enrolment OR at a return visit within 1 week (p4), so the pair is near-simultaneous, not strictly one
timepoint.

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

### Dataset registry (updated 2026-12-09, Phase 8.2). Inclusion protocol: `docs/dataset_inclusion_protocol_v1.md` (exclusion log: Part B.4)

**Why the exclusion log matters:** the manuscript will claim that usable public data in this field is scarce. The
evidence for that claim is a log of every candidate evaluated, each with its specific reason. Independent corroboration:
Ramos-Soto et al. 2025 (Sci Rep 15:44142, doi:10.1038/s41598-025-32343-w; full text read via PMC12717107) state in
print that "no additional publicly available conjunctiva-sclera datasets with clinical hemoglobin ground truth
currently exist". Cite it in the limitations section.

| Dataset | Status | Key facts |
|---|---|---|
| Eyes-Defy-Anemia (IEEE DataPort, doi:10.21227/t5s2-4j73, CC BY 4.0) | **INCLUDED WITH RESTRICTIONS** (R-ED1-5) | 218 participants (217 with lab Hb), one intact 12 MP eye photo each (Samsung S6 + magnifier + own LED), 3 hand masks; India 95 / Italy 123; WHO prevalence 41.9% (India 71.6%, Italy 18.9%); ages 19-88. Local `data/raw/eyes_defy/`. **Phase 3:** all 642 masks usable after repair; Italy 1-31 is a white-background mask batch AND an anaemia-rich recruitment batch (67.7% vs 2.2% in Italy 32-123). |
| Girija, Kaur, Sekhar (IEEE DataPort, doi:10.21227/n7km-nr64) | **SCOPED (from 2026-12-09):** EXCLUDED for label-dependent analysis (Hb heap; criterion 1), INCLUDED for label-free analysis under B6 | **Licence now VERIFIED: Creative Commons Attribution, read by the PI from the live DataPort record (2026-12-09).** Evidence: PI screenshot `docs/evidence/girija_dataport_2026-12-09.png.png` (local only; PNG is git-ignored and blocked by the guard) and record snapshot in D-062 (stated: 1,485 participants, WHO Hb < 12, "automated screening predictions"; all three conflict with the disk audit; to settle in Phase 8.5, D-063). That closes the Phase 2 criterion-4 gap ("Access denied"). The deposit holds conjunctiva, both palms and up to 10 nail-bed images per participant. **Phase 8.5 audited palm and nail (B1 done):** palm 2,818 images / 1,434 participants, median 1145×1304, q95, no crop fill, 0 corrupt, 53 cross-participant exact-duplicate groups; nail 12,799 / 1,362, median 138×146, q≈75 (pre-compressed), no fill, 0 corrupt, 260 cross-participant groups; all three sites 1,320 participants; class = Hb < 12.5 at every site (D-077); no same-tissue repeats, some nail files are crops of one photograph (D-075); resolution gate palm FEASIBLE, eye FEASIBLE/marginal, nail INFEASIBLE (D-074). Defects (unchanged): 1,479 rows (not 1,485); metadata = id, Hb, class only; 71% of Hb exactly 13.0; class = Hb < 12.5 donor cut; 72 participants share byte-identical photos (25 groups with conflicting class; duplicates found in all three sites); conjunctiva = pre-cropped regions, no EXIF. Local `data/raw/girija/` untracked. |
| CP-AnemiC (Mendeley, doi:10.17632/m53vz6b7fx) | **EXCLUDED / DROPPED** (2026-12-05) | see below; still used in 2025 publications (see the CP-AnemiC section) |
| SEWA Rural (Hugging Face, gated) | **PENDING** | requested 2026-12-05; maintainers emailed 2026-12-08. Protocol: medRxiv 10.1101/2025.04.10.25325591 |
| NiADA (NRS Medical College, Cureus 2025) | **PENDING** (release not established) | 2,476 participants reported |
| Blood_Dataset / Blood_Dataset(HH) (IEEE DataPort, doi:10.21227/gxve-m143, 10.21227/v2xc-4626) | **DECLINED** (2026-12-09) | Fingertip PPG video, n = 108. Wrong modality: a temporal signal sharing no feature space with the pipeline, serving none of the three claims, and smaller than Eyes-Defy. PI caution: the same author has a third entry with NO files uploaded, so confirm file presence before relying on any entry. *2026-12-10 (D-073):* that third entry is titled "bbb"; its page reports no files uploaded. The PI's independent DataPort survey found no anaemia dataset beyond Girija, Eyes-Defy, this one and Sabir. |
| Sabir et al., Fingertip Video Dataset (IEEE Access 2024) | **DECLINED** (2026-12-09) | PPG. Hb range 4.3-12.4 g/dL against a WHO cutoff of 12.0, so prevalence is above roughly 90%: not a screening population, and calibration cannot be meaningfully assessed with almost no non-anaemic range. |
| Yakimov et al. 2024, skin and fingernails (Sci Data 11:1070, doi:10.1038/s41597-024-03895-9; figshare doi:10.6084/m9.figshare.c.6760179 / item 10.6084/m9.figshare.25867432) (= the former "250-fingernail" lead) | **INCLUDED WITH RESTRICTIONS** (Phase 8.6, D-087; licence CC0; R-Y1-5: gate INFEASIBLE, nail 48 / skin 47 px, so NOT a Claim 3 site; no sex/age; fixed capture; site differs from Eyes-Defy). *Earlier (Phase 8.5):* CANDIDATE, licence NOT VERIFIED, figshare 403 | 250 patients, one hand photo each (webcam in a closed LED box), venous CBC Hb; Hb < 120 g/L 69/250 = 27.6%; Moscow. Passes criteria 1, 2, 3, 5, 6 at record level. Not downloaded; needs licence + B1 audit. Protocol B.5 |
| Collings et al. 2016 (PLoS ONE), Harvard Dataverse doi:10.7910/DVN/L4MDKC | **EXCLUDED** (Phase 8.5; criterion 2; re-checked Phase 8.6, D-091: CC0 verified, 94 patients with PAIRED LX5/iPhone palpebral erythema index + venous Hb, no images; proposed SUPPORTING chromatic tabular evidence, PI to confirm; local `data/raw/collings/`) | tabular only per the paper's data statement (Hb, erythema index, reproducibility, clinician values); Dataverse page unreadable, CC0 not verified. Protocol B.5 |
| Kaggle nahiyan1402/anemiadataset (104 conjunctiva images, three Bangladeshi hospitals) | **EXCLUDED** (Phase 8.5; criteria 2, 4, 6) | release is one 4.4 KB CSV of RGB pixel percentages, no images; licence "Unknown"; Hb method not stated. Protocol B.5 |
| ImageHB (Panjab University / PGIMER, bdtd.github.io/ImageHB) | **PENDING (on request)** (Phase 8.5) | 4,430 paediatric subjects, 27,259 images: conjunctiva, palm, tongue, nail bed; lab Hb; no licence, no DOI, low-reliability page. Protocol B.5 |
| Korean Skin Condition Measurement (AI Hub) | **EXCLUDED** (criterion 1, no Hb) | same 965 subjects on DSLR, tablet, phone (facial skin); restricted access; label-free Claim 3 use only by PI decision. Protocol B.5 |
| Asare palm/nail; Peru multimodal; PPG-only sets; Kaggle aggregations; AnaDetect | EXCLUDED at record level | reasons in the protocol, Part A.2 |

Provenance of the 2026-12-09 entries: the Girija licence and site content, both declines and all three leads were
supplied by the PI from their own screening. This phase did not re-fetch those records; the DOIs are as the PI gave
them.

*2026-12-10 (Phase 8.6):* TWO datasets now pass for label-dependent analysis: Eyes-Defy (conjunctiva) and Yakimov
(nail/finger skin, D-087). They differ in body site, so transfer between them confounds site with dataset. Girija's
binary class is allowed for a relative informativeness check only (D-080, D-089).
**Current reality (2026-12-09, Phase 8.3; D-007):** ONE dataset is included for label-dependent analysis (Eyes-Defy),
so leave-one-dataset-out cannot yet run. Girija is SCOPED: included for label-free analysis only (B6), excluded
from every label-dependent analysis. The interim transfer experiment is India ↔ Italy inside Eyes-Defy (tiny). Phase 2
record: `docs/phase_reports/phase2_dual_dataset_audit.md`.
*Earlier (2026-12-08):* "ONE dataset is included (Eyes-Defy), so leave-one-dataset-out cannot yet run; the interim
transfer experiment is India ↔ Italy inside Eyes-Defy (tiny)."

### PENDING: SEWA Rural anaemia survey (access requested 2026-12-05; maintainers emailed 2026-12-08)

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

**Still being published on (recorded 2026-12-09, Phase 8.2; a Claim 2 contribution that needs no new data).** The
dataset has been withdrawn (the Mendeley v2 page, fetched 2026-12-09, reads "Version 2 of the dataset has been removed",
reason "Requested by author"). Its contamination is documented: 303 of 710 files are byte-identical, and deduplication
moves prevalence from 59.7% to 43.0%. Papers still use it as a public benchmark:
- Cruz Romero SA, Lugo Beauchamp WE. Performance analysis of post-training quantization for CNN-based conjunctival
  pallor anemia detection. arXiv:2507.15151 (2025; accepted at ISICN 2025). The abstract says it uses "the CP-AnemiC
  dataset, which includes 710 images", with augmentation and cross-validation.
- Fuentes-Beingolea JH, et al. Illumination-robust conjunctival image preprocessing for accurate segmentation and
  anemia detection using deep learning. *iJOE* 2025;21(07):106-124. doi:10.3991/ijoe.v21i07.54439. Tested "on the
  CP-AnemiC (Ghana) and Eyes-defy-anemia (India) datasets".
Neither abstract mentions duplicates or withdrawal; only the abstract and landing pages were read. **Limit (A2):** both
papers are from 2025 and the withdrawal date is not recorded, so "used AFTER withdrawal" is NOT shown. What is shown is
continued use as a benchmark without any integrity caveat. Before the manuscript says "after withdrawal", date the
withdrawal and search for 2026 uses.

### The former "tier-2 fallback" (Girija et al., IEEE DataPort): audited and EXCLUDED 2026-12-08

See the registry above and the protocol Part B. It must not be used for modelling and must not be cited as a data
source unless re-screened (conditions in protocol B.2). Its splits, if ever used, must merge cross-participant duplicate
groups into one split unit.
**Superseded in part 2026-12-09 (Phase 8.2; protocol B.4):** the status is now SCOPED. Girija stays EXCLUDED for any
label-dependent analysis (the Hb heap; criterion 1 not repairable under B4). It is INCLUDED for label-free analysis
under B6, for example within-image feature stability and structural-feature invariance for Claim 3. The licence is
verified as CC BY, which closes criterion 4. Where Girija is used, it is cited as a data source, with its role stated
as label-free.

## Hard constraints

1. **Existing datasets only.** No real-world or field data collection of any kind.
2. **SEWA images are identifiable patient photographs.** They must never be redistributed, re-uploaded, pasted into any
   chat, or committed to version control. All image processing stays local to the current machine. Only aggregate
   statistics, metrics and figures leave the project. (The same applies to every dataset's images: Eyes-Defy, Girija, CP-AnemiC and any later one.) Never display or describe
   individual images in a Claude session; work with aggregates.
3. Published outputs must cite every dataset actually used and its associated publication: currently Eyes-Defy-Anemia
   (Dimauro et al., IEEE DataPort doi:10.21227/t5s2-4j73, plus the papers the depositors ask to be cited), and SEWA if
   it is used. CP-AnemiC is NOT cited as a data source (excluded). Girija et al. (doi:10.21227/n7km-nr64) is cited as
   a data source ONLY for the label-free analyses its scoped status permits (amended 2026-12-09, Phase 8.2).
4. The project is developed across multiple machines. No code may assume a specific GPU, VRAM size, RAM size, or absolute
   path.
5. Tracked outputs (`docs/`, `results/`, `logs/`) are aggregate-only: no participant identifiers, no per-participant
   rows. Statistics for any stratum with fewer than 10 participants are suppressed. Participant-level tables live only in
   `data/` (git-ignored).
6. **The score-displacement decomposition (Claim 1b) requires PAIRED images:** the same image in clean and perturbed
   form. It is therefore a PRE-DEPLOYMENT STRESS TEST and NEVER a deployment monitor; on unpaired natural shift it can
   be tested only at the level of the whole score distribution. Any manuscript text describing it must say so
   explicitly. (Added 2026-12-09, Phase 7.1; correction 2.)
7. **Power ceiling on the current cohorts (standing constraint, recorded 2026-12-09, Phase 8.2; not a phase finding).**
   At n = 217 (Eyes-Defy) and n = 1,366 (Girija), none of the blind-regime effects can be told apart from zero:
   Eyes-Defy gamma ΔAUROC −0.027 against MDE80 0.072; Girija exposure −0.020 against 0.040; JPEG +0.006 against 0.049.
   All their CIs contain 0. **"Calibration moved while AUROC held" cannot be demonstrated on this data by any
   method.** P3 of Claim 1b cannot be tested here. Any future phase that proposes to demonstrate the blind regime on
   these cohorts MUST BE REFUSED on this basis. Only a larger dataset (SEWA, NiADA or a Phase 8.5 lead) or a design
   whose MDE is shown in advance to be below the effect lifts this constraint.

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
pytest 9.2.0, pypdf 7.3.1 (added 2026-12-09, Phase 7.1, for PDF text extraction in source verification).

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

## Project risk register

| # | Risk | Status | Mitigation |
|---|---|---|---|
| R7 (2026-12-09, Phase 3; reworded by amendment v2.1) | **Eyes-Defy Italy has a prevalence discontinuity** (amendment v2.1: no batch CAUSE is asserted; the discontinuity is measured; primary analyses pool Italy as distributed, with a sensitivity analysis stratified at it). Phase 3 wording, kept: **Eyes-Defy Italy is two batches.** Italy 1-31 (white-background masks; median age 70; 21/31 WHO-anaemic) vs Italy 32-123 (transparent masks; median age 45; 2/91 anaemic). Within Italy, label ≈ batch; any batch-specific property (mask format, capture days, age) is a shortcut. Found first by Islomova et al. (post hoc). | Open | Colour is read from the PHOTO inside the repaired mask, never from cut-out pixels. `italy_batch` recorded in the repaired table. India ↔ Italy pilot reported with the batch stated, plus a sensitivity excluding Italy 1-31 (Italy then has 2 cases: not analysable as a held-out set, and said so). |
| R6 (2026-12-08, Phase 2) | **Public anaemia image datasets fail integrity audits.** Two of the three audited (CP-AnemiC, Girija) share photographs across participant IDs with conflicting labels; Girija's Hb is heaped (71% exactly 13.0) and its class is a donor cut. | Open | Every dataset gets the full Phase 2 audit (exact + dihedral near-duplicate check, cross-participant label conflicts, Hb granularity, label rule recovery) before use, per the inclusion protocol. |
| R5 (2026-12-08, Phase 2) | **Harmonisation artefacts masquerading as chromatic fragility.** Datasets differ in framing (whole eye vs pre-cropped with 42% black fill), pixel scale (~60x), capture hardware (magnifier + LED vs unknown), EXIF (present vs stripped), mask rules. Unmasked colour statistics would measure crop fill (which differs by class in Girija), not biology. JPEG re-encoding/resampling is NOT a material driver (≤ 0.04 between-image SD). | Open | Fixed standardised preprocessing (plan v2 section 6) before features: masked tissue pixels only, common pixel scale, CIELAB + illumination-invariant ratios; sensitivity analyses (i)-(vi). Every cross-dataset Claim 3 result reported with them. **Phase 3 evidence:** on Girija, fill-only features (no tissue pixel) reach AUROC 0.654 [0.614, 0.693]; crop geometry alone 0.609. Masking is mandatory, not optional. |
| R4 (2026-12-06, Phase 5b; updated 2026-12-08) | **Phase 2 update: at the REAL dataset sizes Claim 3 is untestable** (power at slope 0.7: 0.080 with Eyes-Defy held out, 0.268 with Girija held out, ≤ 0.014 for India/Italy; Null B size 0.002-0.016). Claim 1 is powered: slope 0.7 detected at 0.73 (Eyes-Defy, 217) and 0.99 (a 1,428 set). Original SEWA statement follows. **Claim 3 is likely to be underpowered in SEWA.** The test of record reaches 0.75-0.79 power at slope 0.7 at SEWA's largest strata (1,681-1,900) and at most 0.23 at slope 0.85. A null result is the most probable single outcome for moderate effects. | Open | Pre-registered in `docs/analysis_plan_v1.md`: power re-simulated per stratum (test only at ≥ 0.70 for slope 0.7); non-significance is reported as INCONCLUSIVE with achieved power and minimum detectable effect; the contingency contribution is the minimum detectable effect plus the required study size (about 8,100 per held-out stratum, about 24,000 per three-level axis, for slope 0.85). The label-free within-person feature-stability analysis (plan section 5.3) is the secondary, outcome-free route. |
| R3 (2026-12-05, Phase 5) | **Hb instrument confounded with stratum.** If capillary/venous HemoCue availability or type differs by device, collection place, field group, pregnancy or age, then capture-context shift and label-instrument shift are confounded and the Claim 3 comparison is contaminated at source. | Open | **Day one of SEWA access, before any modelling,** run `shift.confounding_check(df, stratum_cols, instrument_cols)` with stratum_cols = `survey_device_modal`, `survey_data_collection_place` (missing = field group), `survey_light_intensity` (quartile-banded), `survey_skin_tone_l` and `survey_skin_tone_b` (banded), `survey_gender`, `survey_pregnancy_status`, an age band from `survey_age`, and the indoor/outdoor repeat-capture flag; and instrument_cols = availability of `survey_hemocue_capillary_blood`, `survey_hemocue_venus_blood` and `cbc_hgb_g_dl` (missing = not measured), plus the paired differences capillary − lab and venous − lab (numeric: Kruskal-Wallis across strata). Publish only the aggregate summary (cells < 10 suppressed). Any pair flagged CONFOUNDED (p < 0.05 and Cramer's V >= 0.1) blocks attribution on that axis until the R2 bound is computed. |
| R2 (2026-12-05, Phase 4) | **Label-instrument error masquerades as model degradation.** On synthetic data, label measurement noise alone (sd 0.8, bias +0.5 on the label threshold) lowered AUROC from 0.801 to 0.776 and moved the calibration slope to 0.89 and the intercept to +0.45 with the model unchanged. In SEWA, strata measured with different Hb instruments (capillary vs venous HemoCue vs lab) would show apparent "shift" that is really label noise. | Open | Phase 5 evaluates against the lab-analyser label (`cbc_hgb_g_dl`) wherever it exists and never mixes instruments across the domains being compared. The Phase 6 label-instrument decomposition must be run before any degradation is attributed to covariate shift. `make_shift_pair(label_noise_sd, label_bias)` lets Phase 5 calibrate the expected size of this artefact. **Phase 5:** `shift.label_noise_attribution` (gold mode, lab Hb as gold) bounds it; synthetic capillary-like noise (bias +0.4, sd 0.8) alone cost 0.026 AUROC, +0.27 intercept and −0.13 slope. |
| R1 (2026-12-05; revised 2026-12-08) | ~~Depends on SEWA alone.~~ Now: only ONE dataset (Eyes-Defy, 217 labelled) passes the inclusion protocol for label-dependent analysis (Girija is SCOPED, label-free only: D-007), so leave-one-dataset-out cannot run; the interim India ↔ Italy transfer is severely underpowered (Phase 2 power). SEWA and NiADA remain pending. | Open | All three claims are testable **within SEWA alone** across six measured shift axes: device (3 phones), lighting (measured intensity, plus indoor/outdoor repeat captures of the same person), skin tone (measured CIE L*/b*), capture context (collection place vs field), haemoglobin instrument (capillary HemoCue vs venous HemoCue vs Sysmex lab analyser), and demographics (age, sex, pregnancy). Phases 4 and 5 are built on synthetic data meanwhile, so no work is blocked. Girija (IEEE DataPort) is SCOPED: label-free analysis only (D-007, 2026-12-09). *Earlier (Phase 1b):* "The IEEE DataPort set is the tier-2 external arm if its access resolves." If SEWA is refused, stop and re-plan with the author. *(2026-12-09, Phase 8.3: this last sentence conflicts with commitment B10, under which analysis proceeds on the data available and the project never halts for want of a dataset; B10 governs.)* |

## Calibration framework (Phase 4; `src/pallorshift/evaluation/`)

**The basis of Claim 1 (proven in `tests/test_calibration.py::test_monotone_distortion_invisible_to_auroc_but_not_to_calibration`).**
AUROC depends only on the ORDER of the scores, so it is exactly invariant under any strictly increasing transformation.
Calibration depends on score VALUES. A shift acting monotonically on scores (lighting or white balance on a colour
score) therefore leaves AUROC exactly unchanged while degrading calibration arbitrarily. On synthetic data: AUROC change
0.0 (bit-identical) across 3 distortion kinds x 3 strengths, while ECE rose from 0.004 to as much as 0.205 and the
slope fell from 1.0 to as low as 0.51.

**Real-image caveat (Phase 4 (perturbation), 2026-12-09; A7).** The sentence above assumed that lighting or white
balance acts monotonically on the SCORE. On real images, with the 191 frozen chromatic features and a linear model,
it does not: colour perturbations of between-dataset size moved AUROC by −0.10 to −0.31 on Eyes-Defy (gamma the
exception), and the pre-registered Claim 1 prediction FAILED. The theorem still holds for score-monotone shift (prior
shift; mild tone changes behaved that way), but Claim 1 as stated is not supported for strong chromatic shift. See
"Phase 4 (perturbation) findings".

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

**Caveat (RESOLVED in Phase 5b).** `paired_calibration_difference_test` conditions on the fitted models. **Corrected
magnitude:** with a 4,000-row source and an 800-row target its size is 0.092 at prevalence 0.3 and 0.074 at 0.5,
averaged over source draws. That is about DOUBLE the nominal 5%, not the 0.19 first reported: 0.19 reproduces only for
one source draw (seed 42, prevalence 0.5). It also depends on which source was drawn (0.06-0.18 across single
sources), a second defect. Replaced for Claim 3 by the bootstrap-refit test (next section).

## Claim 3 test of record (Phase 5b; `docs/phase_reports/phase5b_test_correction.md`)

- **Test of record:** `d_slope_departure`, the |b − 1| difference (chromatic minus structural), from the bootstrap
  refit with the target resampled. Plan of record: `docs/analysis_plan_v1.md` (committed 2026-12-06, before any SEWA
  data was seen).
- **Two nulls.**
  - Null A: neither block shifted. The test rejects 0/500 there. It is conservative, and that is harmless because no
    claim can be made wrongly.
  - Null B: both blocks equally shifted. This is the null that could yield a false Claim 3, so size under Null B is
    the criterion. The test gives 0.058 / 0.062 at 4,000 training and 800 target rows (about 0.060 pooled over 1,000
    replicates, about 1.5 SE above 0.05: nominal to within sampling error, possibly marginally liberal), and 0.054-0.058
    at 1,681-1,900 rows.
- **Null A diagnosis (corrected).** Both blocks are near-perfectly calibrated, so across bootstrap replicates the sign
  of the block difference is essentially a coin flip, the p-value sits near 1, and the test does not reject. (The
  earlier "non-differentiable kink inflates bootstrap variance" explanation was wrong and is withdrawn.)
- **Alternatives evaluated:**
  - The squared deviation is identical by construction: x² − y² = (|x| − |y|)(|x| + |y|), so the signs agree.
  - ICI difference: dropped. No power gain (0.520 vs 0.506, McNemar p = 0.57), weaker at slope 0.85, in the mirror and
    at smaller targets, and tilted by direction. It is a descriptive secondary; comparing two blocks on the same rows
    does not breach the Phase 4 cross-stratum ICI rule.
  - Joint Wald difference: DISQUALIFIED. It blames whichever block has b < 1 (37/0 and 2/41 rejections by direction
    under equal-magnitude nulls), and its power gain at chromatic slope 0.7 (0.796 vs 0.506) vanishes when mirrored
    (0.510 vs 0.594). Direction-dependent sensitivity is bias.
  - Plain slope difference: a descriptive quantity only. It tests direction, not magnitude (demo stratum E: p = 0.002
    against 0.969).
- **Power limitation** (4,000 training rows, prevalence 0.3):
  - Power at slope 0.7: 0.788 at 1,900 rows (device, light and skin-tone tertiles), 0.746 at 1,681 (pregnancy),
    0.272 at 429 (field).
  - Power at slope 0.85: 0.228 / 0.210 / 0.026.
  - Minimum detectable slope at 80% power (extrapolated): 0.70 / 0.68 / about 0.54.
  - **No SEWA stratum, and with 4,000 training rows no stratum of any size, reaches 80% power at slope 0.85.**
    Settling slope 0.85 needs about 8,100 per held-out stratum plus about 16,000 in training (about 24,000 per
    three-level axis; model-based extrapolation).
  - Plan rule: re-simulate power at each stratum's observed size and prevalence. Below 0.70 at slope 0.7 the stratum
    is NOT tested. **A non-significant Claim 3 result is reported as INCONCLUSIVE with the achieved power and minimum
    detectable effect, never as equal robustness.** If Claim 3 is inconclusive, the contribution becomes the minimum
    detectable effect and the required sample size, framed against Hong et al.'s unmeasured claim.
- **Multiplicity:** `shift.fdr_bh`, BH q = 0.05. One family = the tested held-out strata of one shift axis for one
  claim's test. Suppressed or untested strata are not members. No correction across axes.

**Required order on real data:**
1. R3 confounding check (day one).
2. R2 label-noise bound in gold mode, with all metrics evaluated against lab Hb.
3. `attribute_shift` with per-stratum curves.
4. Claim 3 block comparison with the test of record (bootstrap refit, Phase 5b), on strata passing the power rule.
5. Net benefit alongside AUROC, restricted to adequately powered strata.

## Repairs (Phase 3; `src/pallorshift/data/repairs.py`; record `docs/repair_log.md`)

Repairs FLAG, never delete: repaired tables keep every row plus `excl_<repair>` columns and `repair_reason`;
`analysis_set(table, [repairs])` applies flags; `reverse(table)` restores the input exactly. data/raw is never written.
- `decode_tolerant(raw)` / `verify_decode(raw)` (vs OpenCV; 16-bit compared at 8 bits): 644/644 Eyes-Defy masks
  pixel-identical. `mask_kind(name)` tolerates the release's misspellings and `(1)` copies.
- `cutout_tissue(mask_img)` (alpha, or flattened white/black background; eroded `ERODE_PX` = 3), `photo_at(photo,
  size)`, `alignment(...)` (eroded-interior r; correlation-maximising shift ±6 px), `mask_usable` (r ≥ 0.9 at (0, 0)),
  `eyes_defy_folder_masks`, `load_eyes_defy_mask` (raises if missing). Masks: `data/interim/phase3_masks_eyes_defy/`.
- `cross_participant_duplicate_ids(images)`, `girija_labels(hb)` (12.0/12.5/13.0), `prevalence_curve(hb)`,
  `crop_fill(rgb)` (border-connected max(RGB) ≤ `FILL_MAX` = 10), `girija_tissue_mask(rgb)` (eroded 2 px),
  `fill_geometry(fill)`, `validate_fill_mask(rgb)`.
- **Decisions:** Eyes-Defy: 0 masks excluded (the Phase 2 "30 misaligned" were an edge-blending artefact of the
  Italy 1-31 white-background batch; eroded r ≥ 0.985 everywhere); 1 participant without Hb excluded from
  label-dependent analyses. Girija: 19 zero-byte files dropped; 72 IDs in cross-participant duplicate groups dropped
  (conjunctiva set 1,428 → 1,366; Hb < 12.5 prevalence 15.20% → 15.59%, +0.39 pp, unlike CP-AnemiC's −16.8).
- Processed tables (git-ignored): `eyes_defy_repaired_participants.csv`, `girija_repaired_participants.csv`,
  `phase3_eyes_defy_masks.csv`, `phase3_eyes_defy_chromatic_<kind>.csv`, `phase3_girija_conjunctiva_images.csv`.

## Chromatic features (Phase 3; `src/pallorshift/features/chromatic.py`)

- `extract(rgb_uint8, mask_bool, bins=16, red_threshold=20, exclude_extremes=True, min_pixels=50) -> dict`. Raises
  on a None, mis-shaped, non-boolean or too-small mask (never a whole-image fallback). Excludes exactly-black and
  clipped (any channel 255) pixels unless `exclude_extremes=False`.
- 191 model features + `chr_n_pixels`: `chr_{rgb,hsv,lab}_<channel>_<stat>` (mean, sd, median, skew, kurt, p05,
  p25, p75, p95; HSV hue shifted by 0.5 as `hshift`), `chr_idx_*` (r/g/b chroma, erythema = log10 R − log10 G,
  a_over_L, chroma_ab, hue_ab, red_frac), `chr_hist_<ch>_bKKofNN` (channels r, g, b, L, a, bb) and `chr_ent_<ch>`.
- `extract_many(items)` tidy frame; `feature_families(columns)` (rgb_stats, hsv_stats, lab_stats, index, histogram,
  entropy, meta; NaN for non-chromatic); `chromatic_columns(columns, families=None)` (model inputs, meta excluded).
- Eyes-Defy: colour is read from the EXIF-oriented PHOTO box-resampled to the mask size, inside the repaired mask
  (never from the cut-out). Tests: analytic values on constant and two-colour images (bit-exact for integer-valued
  statistics; 1e-12 relative for ratio means).
- **FROZEN by amendment v2.1** (2026-12-09) at commit `3a8b87e` (blob `e3f14a0`; column-list SHA-256 `72f18271...`).
  No feature may be added, removed or redefined without a further dated amendment. The first models on Eyes-Defy
  were fitted in Phase 4 (perturbation), after the freeze was committed (`01acce1`).

## Perturbations (Phase 4 (perturbation); `src/pallorshift/features/perturbations.py`)

- Every perturbation is `f(img_uint8, magnitude, mask=None, seed=RANDOM_SEED) -> (img, mask, params)`; `apply(name,
  ...)`; registry `PERTURBATIONS`; groups `COLOUR`, `ENCODING`, `CONTROLS`. Magnitude 0 returns a pixel-identical copy
  (short-circuit). Deterministic given the seed; the input is never modified.
- Colour operations work in linear sRGB and re-encode with rounding and clipping:
  - `white_balance` (kelvin shift from 6504 K; Planckian locus by the Kim 2002 cubic; von Kries gains);
  - `illuminant_change` (fraction of the xy distance D65 -> F11; Bradford adaptation, not diagonal);
  - `exposure` (EV);
  - `gamma` (log2 of the exponent on encoded values);
  - `melanin` (optical density at red; channel weights from the eumelanin power law lambda^-3.46 at 610/545/465 nm;
    an approximation, not skin optics).
- `jpeg` (magnitude = 100 - quality, 4:2:0).
- Controls `rotation` (degrees, sign from the seed; bilinear image, nearest mask) and `translation` (pixels, direction
  from the seed) transform the mask identically.
- `colour_statistics(pixels)` gives log B/R, log G/sqrt(RB) and L*, the magnitude-calibration statistics (`CAL_STAT`).
  ITA was dropped: conjunctival L* sits near 50, where ITA is unstable (Eyes-Defy SD 72 degrees).
- Magnitudes (amendment v2.1 section 4.3; `results/tables/phase4p_magnitude_calibration.csv`) are matched to the
  within-Eyes-Defy SD and the Eyes-Defy -> Girija median difference of tissue-masked statistics, then 2x and 3x.
  Unreachable targets are set to the physical bound (white balance at 25,000 K; exposure +1.25 EV).
- Tests: `tests/test_perturbations.py` (25).

## Claim 1b decomposition: validated formulas and C1-C9 verdicts (Phase 8; `src/pallorshift/evaluation/decomposition.py`)

Record: `docs/phase_reports/phase8_decomposition.md`. **Diagnostic only; Phase 4 data is derivation data.** Phase 10's
registration depends on this section.
- **Validated formula set** (gate `tests/test_decomposition.py`, synthetic binormal, N = 2e6, 36 cells x seeds 42 and
  7, all from ESTIMATED quantities): `fit_displacement(s_clean, s_perturbed)` (no label argument, enforced by test);
  `gamma_hat` = Var(eps)/sigma2_w (pooled within-class); `gamma_eff` = gamma_hat/(1+beta)^2; `predict_auroc` =
  Phi(Phi^-1(AUROC)/sqrt(1+gamma_eff)); `predict_slope` = 1/((1+beta)(1+gamma_eff)); `predict_intercept` =
  mu_bar gamma_eff/(1+gamma_eff) - alpha b. **mu_bar is the UNWEIGHTED mean of the two class-conditional means of s,
  never mean(s).** Max errors achieved: AUROC 0.0012 (<= 0.002), slope 0.0061 (<= 0.010), intercept 0.0187
  (<= 0.020; narrow, but seed noise: r = -0.06 across seeds). Negative controls fail as required: gamma_hat for
  gamma_eff gives AUROC error 0.057 (> 0.03); mean(s) for mu_bar gives intercept error 0.68 (> 0.3).
  `predict_auroc_mc` (Monte Carlo fallback; relaxes C1 and C3 only, still needs C4, C5 and C6): max error 0.0013 on
  the grid.
- **C1-C9 on Phase 4 data** (Eyes-Defy | Girija; per-condition counts are FAILS out of 32):
  - C1 binormal clean scores: **FAILS | FAILS** (binormal AUROC 0.736 vs 0.786; 0.591 vs 0.736; heavy tails);
  - C2 equal variance: HOLDS | HOLDS (Brown-Forsythe p 0.77 / 0.64; bootstrap CIs uninformative);
  - C3 Gaussian residual: **FAILS 30 (2 MARGINAL) | FAILS 32**;
  - C4 residual independent of class (critical): **FAILS 18 | 20**; several Eyes-Defy HOLDS have large undetectable
    effects (illuminant at dataset scale -1.43 relative separation, p 0.66);
  - C5 residual independent of s: **FAILS 12 | 31**;
  - C6 1+beta > 0: FAILS 5 | 1 (the beyond-scale colour levels);
  - C7 clean calibrated: HOLDS | HOLDS (a 0.023, b 1.05; a 0.003, b 1.02; Cox p 0.96 / 0.95);
  - C8 noise floor: clean AUROC CI width 0.123 | 0.074; Phase 4 median paired dAUROC MDE80 0.106 | 0.043;
  - C9 independence: **FAILS 17 | 25**, driven by pooling the five fold models (fold Kruskal-Wallis).
  - Consequence: the P1 closed form applies to NO Phase 4 condition. The MC fallback is admissible (C4, C5 and C6 all
    HOLD) in 5 Eyes-Defy conditions and 0 Girija conditions. P2 in its derived form is not applicable. P3 is
    computable but unjustified where C4 or C5 fail.
- **Score of record and a Phase 4 gap (A7):** Phase 4 stored `p` after clipping `p_raw` at 1e-12, so it is censored.
  Phase 8 recovers the uncensored deployed logit exactly per fold (s = a_k + b_k logit p_raw). Rows with p_raw exactly
  0/1 (Eyes-Defy 500, Girija 1,822, perturbed conditions only) are lost without a model refit (PI decision). The
  Girija clean baseline "a +0.35, b 1.24" is the clipped value; uncensored it is (0.003, 1.02), because of one row.
- **Repaired Phase 4 numbers (Phase 8.1, A7; `results/tables/phase8_1_phase4_repaired.csv`, point estimates only):**
  the fold refit reproduces Phase 4 to 7e-11, and uncensored logits replace the clipped ones.
  - Girija clean (a, b) (0.351, 1.243) -> (0.003, 1.016).
  - Girija white balance AUROC 2x/3x 0.529 / 0.513 -> 0.579 / 0.571.
  - Eyes-Defy white balance AUROC 2x/3x 0.264 / 0.324 -> 0.187 / 0.171.
  - Slopes in strong perturbations move toward 0 (Eyes-Defy melanin at dataset scale 0.251 -> 0.014; Girija exposure
    at dataset scale 0.81 -> 0.54).
  - Dataset-scale AUROCs move <= 0.01. The Eyes-Defy baseline and the blind-regime conditions are unchanged.
- **Recommendations for Phase 10 (PI decides):** register the MC fallback for P1; register C4, C5 and C6 as
  per-perturbation preconditions; fix the score (pooled folds vs a single frozen model, because of C9) and the
  censoring repair before registration.

## Phase 3 findings (Girija diagnostics: about a dataset and about protocols, NOT about screening accuracy)

Record: `docs/phase_reports/phase3_repairs_and_diagnostics.md`. Model: standardised logistic regression; CIs
participant-cluster bootstrap (B = 1,000); chance = refit permutation null (200).
- **Shortcut (Exp. 1):** n = 1,366, Hb < 12.5. Tissue-only AUROC 0.730 [0.694, 0.768]; **fill-only (no tissue
  pixel) 0.654 [0.614, 0.693]**, permutation p = 0.005 (null 95th percentile 0.544); fill geometry alone 0.609
  [0.568, 0.653]; fill pixel values 0.647, but 82% of non-zero fill pixels lie within 8 px of tissue (JPEG chroma
  bleed), so the geometry figure is the artefact-only lower bound. Anaemic crops are larger (width AUROC 0.62) with
  more fill (0.59).
- **Leakage (Exp. 2):** augment-then-split 0.801 vs participant split 0.732: **augmentation leakage +0.069 [0.058,
  0.081] AUROC** (pre-split augmentation +0.058; eye-pair +0.011). **Duplicate leakage +0.001 [−0.012, 0.015]: none
  detectable** (only 62 of 1,428 participants). Leakage also faked calibration (slope 0.91 vs 0.54). Accuracy
  (0.84-0.86) never left the no-information rate (0.847). Flips leave colour features exactly unchanged. A linear model
  is a lower bound; a CNN would memorise more.
- **Label (Exp. 3):** prevalence Hb < 13.0 = 20.2%, Hb < 13.1 = **89.9% (+69.7 pp in one 0.1 g/dL step)**; next
  largest step 3.7 pp. Same model, labels 12.0/12.5/13.0: AUROC 0.697/0.730/0.710; accuracy 0.861/0.829/0.782;
  sensitivity 0.086/0.174/0.232; joint intercept −1.13/−0.78/−0.69. Label choice moves accuracy by 8 points and
  sensitivity nearly 3-fold while AUROC moves ≤ 0.03 (Claim 2: the label definition is part of the domain).

## Phase 4 (perturbation) findings (2026-12-09; mechanism experiments, NOT screening accuracy)

Record: `docs/phase_reports/phase4_perturbation.md`.
- **Design:** the model is trained and Platt-calibrated on unperturbed folds, then applied to perturbed held-out
  images without recalibration; paired participant bootstrap (2,000). Eyes-Defy n = 217 (WHO label); Girija
  n = 1,366 (donor cut; mechanism only).
- **Baselines:** Eyes-Defy AUROC 0.786, a +0.02, b 1.05, ICI 0.071. Girija AUROC 0.736, a +0.35, b 1.24, ICI 0.050.
- **The pre-registered Claim 1 prediction FAILED on both datasets for every colour perturbation.**
  - Eyes-Defy ΔAUROC at the Eyes-Defy → Girija magnitude: white balance −0.133, illuminant −0.309, exposure −0.152,
    melanin −0.105; gamma −0.027 [−0.076, +0.024] was the exception.
  - Beyond that scale the ranking inverted (AUROC < 0.5).
  - Calibration also collapsed: slope → about 0; ICI up to +0.49.
  - Image-level colour shift is NOT a score-monotone transformation for a 191-feature linear model.
- **Exploratory (post hoc):** the Claim 1 signature (calibration moved, AUROC CI contains 0) appeared only at MILD
  magnitudes: Eyes-Defy gamma, Girija exposure, Eyes-Defy JPEG, Girija crop truncation. This is a hypothesis for a
  pre-specified test, not a finding.
- **Calibration-only harm** (net benefit forgone at 0.2, ranking held fixed), Eyes-Defy: up to 338 [291, 378] net
  true positives per 1,000 (white balance 2×); 224 [185, 259] for illuminant at dataset scale.
- **Controls:**
  - Eyes-Defy rotation and translation held (changes ≤ 0.05).
  - Girija translation FAILED: the intercept moved −0.03 to −0.52 with AUROC unchanged. Tight crops lose tissue
    (0.86 retained at 50 px); the explanation is incomplete, since rotation loses similar tissue without a detectable
    change.
  - Geometric controls on pre-cropped data must pad the crop.
- **India → Italy pilot (mechanism only):**
  - the India model has no discrimination (out-of-fold AUROC 0.505); deployed predictions span 0.67-0.75;
  - observed intercept displacement −2.21 [−2.88, −1.54] against a predicted prior component of −2.38: remainder
    +0.18, not detectable; the prior correction removes 72% of ICI;
  - benefit forgone 113 / 213 per 1,000 at 0.2 / 0.3;
  - Italy 1-31 inconclusive (n = 31); Italy 32-123 not computable (2 events);
  - the raw Italy AUROC of 0.796 is inverted to 0.204 by a noise-fitted negative Platt slope.

## Phase roadmap

Moved to ARCHIVE (superseded by D-002), 2026-12-09: [Reordered 2026-12-05 (Phase 1b).]


- **Phase 0 (DONE 2026-12-05):** project scaffolding, environment, CLAUDE.md. No data.
- **Phase 1 + 1b (DONE 2026-12-05): CP-AnemiC ingestion, audit and close-out. Result: dataset DROPPED**, so no split
  protocol was built for it. The general rule still stands for every dataset: split by participant first, and only ever
  augment within the training fold. (The CP-AnemiC authors augmented before splitting, which leaked copies of the same
  child across the split.)
- **Phase 5b (DONE 2026-12-06, synthetic):** Claim 3 test corrected and its test of record selected; analysis plan v1
  completed and committed before any SEWA data. See "Claim 3 test of record" above.
- **Phase 2 (DONE 2026-12-08): multi-dataset redesign, inclusion protocol, dual-dataset audit.** Eyes-Defy INCLUDED
  WITH RESTRICTIONS; Girija EXCLUDED. Plan v2 written. Record: `docs/phase_reports/phase2_dual_dataset_audit.md`.
  (Feature extraction, formerly "Phase 2", now follows as Phase 2b/3.)
- **Phase 3 (DONE 2026-12-09): repairs, chromatic extractor, Girija diagnostics; competing study read.** (The phase
  prompt numbered this "Phase 3"; the structural-feature phase listed below as "Phase 3" keeps its content and is now
  called the structural phase.) Phase 5c (efficiency) was planned but never run and remains PARKED; no report exists (see "Parked questions").
- **Phase 4 (perturbation) (DONE 2026-12-09):** standing commitments, amendment v2.1, perturbation module, Claim 1
  perturbation experiment (prediction FAILED), India → Italy pilot. Record: `docs/phase_reports/phase4_perturbation.md`.
- **Phase 6 (DONE 2026-12-09): prior art search (A4 discharged for the searched areas).** Record:
  `docs/prior_art_v1.md`. C1 decided (Claim 1 unchanged; Claim 1b added). (Phase numbers renumbered by the PI: the
  former "Phase 6/7/8" below are now named by content.)
- **Phase 7 (DONE 2026-12-09): targeted prior art on the score decomposition.** Record:
  `docs/prior_art_v2_decomposition.md`. Verdict ADJACENT (close to TAKEN on the AUROC mapping); Claim 1b registered.
- **PI decision (2026-12-09): all five lines of enquiry approved, sequenced as Phases 7-13:**
  - 7 targeted prior art (DONE);
  - 8 decomposition machinery, retrospective fit to Phase 4, score variance decomposition;
  - 9 F6 repair: Girija as transfer source, plus reduced-model India → Italy. **Correction (2026-12-09, Phase 7.1;
    PI retraction; correction 1):** this line previously said Phase 9 "doubles as real-shift validation of the
    decomposition". That was too strong and is RETRACTED. Girija → Eyes-Defy provides no paired clean and perturbed
    images, so Phase 9 can test the decomposition only at the level of the whole score distribution, which is not
    validation of Claim 1b. Phase 9's purpose is the F6 repair; **Phase 10 alone carries the confirmatory load for
    Claim 1b**;
  - 10 pre-registered out-of-sample perturbation test (Claim 1b confirmatory);
  - 11 structural extractor with invariance-class stratification, Claim 3;
  - 12 reproduction of published pipelines on Eyes-Defy;
  - 13 ECE evidential bounds, then synthesis.
  **Claim mapping (A8, on the record):** ideas 1 (decomposition), 4 and 5a (ECE bounds) serve Claim 1 and 1b; idea
  5b (score variance site vs pathology) serves Claim 2; idea 3 (structural invariance classes) serves Claim 3.
  Methods of record from Phase 7: 5b uses Spisak's partial confounder test (`mlconfound`, GigaScience 2022) rather
  than a new statistic; 5c must source or prove the persistence-invariance property (v2 U8) before use.
- **Phase 7.1 (DONE 2026-12-09): source verification.** Record: `docs/source_verification_v1.md`. Jung Thm 4.1
  APPLIES WITH CONDITIONS; P1 mapping erratum; persistent-homology three-tier correction; five record corrections.
- **Phase 8 (DONE 2026-12-09): decomposition module, formula gate PASSED, C1-C9 checked on Phase 4 data
  (diagnostic).** See "Claim 1b decomposition" above. C1, C3, C4, C5 and C9 fail widely.
- **Phase 8.1 (DONE 2026-12-09): generalised decomposition, pre-registered** in `docs/claim1b_registration_v2.md`
  (Commit 1 `47453ca`, before any real-data load). **Part 4 verdict NOT EVALUATED: the method FAILED its own
  registered synthetic validation** (D1 false FAILS on curved_monotone at prevalence 0.15, both seeds: spline misfit,
  tercile-median range 0.24 > 0.2). It was not applied to real data, and **Claim 1b does not proceed to Phase 10 on
  this evidence.** The affine-Gaussian reproduction passed (0.0011 / 0.0056 / 0.0187), and D1/D2 detected every
  violation case. The frozen-model design also fails D4 at baseline (apparent b 8.6 / 3.6), and its sigma2_w differs
  from the held-out value 5.3x (Eyes-Defy, deflated) and 2.3x (Girija, inflated). Record:
  `docs/phase_reports/phase8_1_generalised.md`.
- **Phase 8.2 (DONE 2026-12-09): record consolidation** (documentation only). Paper catalogue, Desai finding, five
  decisions D1-D5, dataset registry and exclusion log, `docs/PROJECT_STATE.md` handoff.
- **NEXT (agreed 2026-12-09; see "Decisions" D1-D5 and `docs/PROJECT_STATE.md` section 8):** Phase 8.5 = screen the
  three dataset leads and audit Girija's palm and nail images (label-free use only); then Claim 3 (structural
  extractor, conjunctiva/palm/nail) BEFORE further Claim 1b work; Claim 2 definition and covariate axes (Spisak);
  Claim 2 instrument-axis simulation from Locks 2024; a Claim 1b v3 registration only if the PI chooses it (no v4).
- Moved to ARCHIVE (superseded by D-002), 2026-12-09: [Superseded NEXT (after Phase 8.1)]
- Moved to ARCHIVE (superseded by D-002), 2026-12-09: [Superseded NEXT (Phase 8b pending]
- Moved to ARCHIVE (superseded by D-002), 2026-12-09: [Superseded NEXT (after Phase 7.1)]
- Moved to ARCHIVE (superseded by D-002), 2026-12-09: [Superseded NEXT (after Phase 6)]
- Moved to ARCHIVE (superseded by D-002), 2026-12-09: [Superseded NEXT (after Phase 4 (perturbation))]
- Moved to ARCHIVE (superseded by D-002), 2026-12-09: [Superseded NEXT (after Phase 3)]
- Moved to ARCHIVE (superseded by D-002), 2026-12-09: [Superseded NEXT (2026-12-08)]
- Moved to ARCHIVE (superseded by D-021), 2026-12-09: [Phase 2b (after v2.1)]
- Moved to ARCHIVE (superseded by D-002), 2026-12-09: [Structural phase (formerly]
- Moved to ARCHIVE (superseded by D-021), 2026-12-09: [Phase 4 (DONE 2026-12-05, synthetic]
- Moved to ARCHIVE (superseded by D-021), 2026-12-09: [Phase 5 (DONE 2026-12-05 on synthetic]
- Moved to ARCHIVE (superseded by D-003), 2026-12-09: [SEWA label-instrument decomposition]
- Moved to ARCHIVE (superseded by D-021), 2026-12-09: [Synthesis (formerly]
- Moved to ARCHIVE (superseded by D-021), 2026-12-09: [Screening pipeline (formerly]

## Decisions recorded 2026-12-09 (Phase 8.2; taken in conversation between phases, written here so they survive)

- **D1. Claim 3 moves UP.** It is the project's only clean novelty (F10, NOVEL AS FAR AS SEARCHED) and is now its
  best-resourced experiment. It runs BEFORE further Claim 1b work.
- **D2. Claim 3 sites: conjunctiva, palm and nail bed. TONGUE IS DROPPED**: no tongue dataset exists on IEEE DataPort
  or elsewhere. It is removed from the planned feature list, not left as an unmet promise. (SEWA still contains tongue
  images; dropping the site does not change the data description.) Palm and nail data today = Girija (label-free use
  only, palm and nail not yet audited).
- **D3. Claim 2 splits three ways.**
  - *Definition axis*: testable now (cutoff variation; partly done, Phase 3 Exp. 3: AUROC moves ≤ 0.03 while
    sensitivity nearly triples).
  - *Covariate axis*: testable now (Spisak's partial confounder test, method of record).
  - *Instrument axis*: needs SEWA's paired measurements, OR a simulation. Simulation route: Locks et al. 2024 (one of
    the eleven) measured 200 pregnant women in Eastern Maharashtra with paired capillary (HemoCue Hb 201+) and venous
    (cyanmethemoglobin) Hb in the first trimester, giving 51.1% vs 37.5% anaemia prevalence (Hb < 11.0 g/dL), a 13.6
    percentage-point swing from the instrument alone. (Venous was drawn at enrolment or within 1 week.) That published
    shift can be propagated through the calibration machinery. **It MUST be labelled a simulation grounded in
    published measurement and never presented as this project's own measurement.**
- **D4. Claim 1b status.** The generalised method failed its own pre-registered synthetic validation (Phase 8.1) and
  was never applied to real data. A v3 registration would be legitimate, not assumption-shopping, because the failure
  happened in a synthetic grid where the truth is known and no real-data result had been seen. **Constraint: if v3
  passes synthetic validation, runs on real data and fails, THERE IS NO V4.**
- **D5. Power ceiling = standing constraint** (hard constraint 7). Blind-regime effects are indistinguishable from
  zero at n = 217 / 1,366. "Calibration moved while AUROC held" cannot be demonstrated here by any method. P3 of Claim
  1b cannot be tested here. Proposals to demonstrate the blind regime on these cohorts are refused.

## Parked questions

Side questions recorded under commitment A8: not pursued unless they come to bear directly on one of the three
claims. Each entry names where it arose; the original mention stays where it is and points here.
- **Phase 5c: efficiency of the Claim 3 test** (power gain from a more efficient block statistic or resampling
  scheme). Planned 2026-12-06, never run, no report. Parked since Phase 3 (roadmap and 2026-12-08/12-09 changelog).
- **Girija record and depositor correspondence** (licence page "Access denied"; whether to write to the depositors
  about the Hb heap and the duplicates). Girija is excluded and used only as diagnostic evidence (B6); resolving its
  record does not bear on a claim. From the superseded 2026-12-08 NEXT list.

Not parked (they bear on the claims), recorded here only to prevent double entry: SEWA Rural and NiADA access
(PENDING in the dataset registry) bear on Claims 1-3, but under B10 their absence never suspends the project.

## Working protocol

- The project is built phase by phase in Claude Code, one phase per session.
- Each Claude Code session is cleared between phases, so every phase prompt is self-contained and CLAUDE.md is the only
  carried context.
- CLAUDE.md must be updated at the end of every phase with what was done, what was found, what changed, and anything that
  invalidates an earlier assumption. Phase reports go in `docs/phase_reports/`.
- Keep a dated changelog section at the bottom of CLAUDE.md.
- **Decision ledger (A9, from 2026-12-09, Phase 8.3):** at the start of each phase add its decisions to the DECISION
  LEDGER (top of this file) as ⏳/🔄; at its end update their statuses, tick the PHASE CHECKLIST and update the STATUS
  BOARD, then commit. Follow the LEDGER PROTOCOL; never delete or silently edit an entry.
- **Every phase produces a research result (D-071, 2026-12-10):** no standalone record phases; ledger and record
  updates are done inside research phases.
- **Session start (from 2026-12-09, Phase 8.2):** read `docs/PROJECT_STATE.md` after this file. It is the self-contained handoff, and every phase updates it.
- **Citations:** check the local catalogue of the eleven foundational papers (and the verified lists in the prior-art docs) BEFORE any web search. A citation found in neither is not used.
- **Standing commitments (from 2026-12-09):** `docs/PROJECT_COMMITMENTS.md` (A1-A9 research conduct, B1-B12 dataset correctness, C1-C3 scope; 24 items since Amendment 2 (A9), 2026-12-09; 23 after Amendment 1). **Every phase report must end with an adherence section** that checks each commitment and declares any breach with its resolution; the phase also appends an entry to the commitments document's adherence log. A phase that breaches a commitment without declaring it is defective.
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

## ARCHIVE — superseded plans (verbatim, do not act on)

Moved here from "Phase roadmap" on 2026-12-09 (Phase 8.3, D-021). Each block is byte-identical to its original text;
the current plan is the PHASE CHECKLIST and the DECISION LEDGER at the top of this file.

**Reordered 2026-12-05 (Phase 1b).** Phases 4 and 5 (the calibration framework and the shift-evaluation protocols) are
built and unit-tested against **synthetic data with known ground truth** BEFORE any real dataset arrives. The reason is
that a calibration metric's correctness cannot be verified on real data, where the true calibration is unknown.
Phases 2 and 3 (chromatic and structural feature extraction) move to after SEWA access is granted. The order of work is
now 0, 1, 1b, 4, 5, then (SEWA access) 2, 3, 6, 7, 8. Phase numbers are kept as labels.

- **Superseded NEXT (after Phase 8.1): PI decision** on a v3 registration (knots / D1 bound / cross-fitted score) or on reshaping Claim 1b.
  Power (C8): the blind-regime effects (Eyes-Defy gamma -0.027, Girija exposure -0.020, JPEG +0.006) are all below
  their MDE80 (0.072, 0.040, 0.049) with CIs containing 0, so they are INCONCLUSIVE on AUROC, not null.

- **Superseded NEXT (Phase 8b pending the PI decision above): Phase 8b = the retrospective dose-response fit (predicted vs observed per Phase 4 condition; non-confirmatory)
  plus Spisak's partial confounder test (idea 5b).** First the PI decides the score (censoring repair; pooled vs
  single model) in light of the Phase 8 verdicts.

- **Superseded NEXT (after Phase 7.1): Phase 8** (decomposition machinery; retrospective, non-confirmatory fit to Phase 4; score variance
  decomposition). Phase 8 must check Jung conditions C1-C9 (`docs/source_verification_v1.md` S1.5) on the Phase 4
  derivation data and use γ_eff = γ̂/(1+β)²; the 5b part uses Spisak's test. Keep pursuing SEWA and NiADA. Still unretrieved: v1 U2/U3 (retinal calibration preprint;
  "Calibration Transfer Gap").

- **Superseded NEXT (after Phase 6):** Phase 7 = Claim 1b registration and test; Phase 8 = structural extractor and
  Claim 3 (read Wemyss et al. 2025 EMBC "Pitfalls…" and Hong in full first; this reading requirement carries to
  Phase 11).

- **Superseded NEXT (after Phase 4 (perturbation)):** (a) **author decision on Claim 1 (C1)**: keep it as stated, or adopt the
  narrower score-monotone form, then pre-specify a test of the dose-dependent account; (b) literature search on
  corruption-based calibration testing (A4) before any perturbation claim is written; (c) the structural extractor,
  then Part 2 (chromatic vs structural response to the same perturbations, controls with padded crops); (d) keep
  pursuing SEWA and NiADA; a credible transfer test needs a larger source or a lower-dimensional pre-specified model.

- **Superseded NEXT (after Phase 3):** (a) amendment v2.1: freeze the harmonisation pipeline and the chromatic definitions above,
  add the R7 batch rule and the Islomova citation; (b) then the India ↔ Italy Claim 1 calibration pilot on Eyes-Defy,
  with the batch sensitivity analysis; (c) keep pursuing SEWA and NiADA; (d) the structural extractor.

- **Superseded NEXT (2026-12-08):** (a) the author resolves the Girija record (licence page "Access denied") and may write to the depositors
  about the Hb heap and the duplicates; (b) keep pursuing SEWA and screen NiADA; (c) amendment v2.1: freeze the
  harmonisation pipeline (plan v2 section 6) and label-blind chromatic + structural feature definitions, then extract
  features for Eyes-Defy. The interim India ↔ Italy transfer is a Claim 1 pilot; Claim 3 is not testable at current sizes.

- **Phase 2b (after v2.1):** chromatic feature extraction module and baseline chromatic models.

- **Structural phase (formerly "Phase 3"; now Phase 11, MOVED UP by decision D1 of 2026-12-09):** structural and morphological feature extraction module. Sites: **conjunctiva, palm,
  nail bed** (D2). Candidate features include conjunctival and nailfold vessel density and tortuosity, nail curvature as
  a koilonychia proxy, palmar crease and scleral structure. **Tongue is DROPPED** (no tongue dataset exists on IEEE
  DataPort or elsewhere). To be specified in that phase, with invariance tiers fixed beforehand.

- **Phase 4 (DONE 2026-12-05, synthetic; see "Calibration framework" above):** calibration evaluation framework. Reliability curves, Brier score, scaled Brier score, expected and maximum
  calibration error, and calibration transfer measured as the degradation when a model calibrated on one stratum is
  applied to another without recalibration.

- **Phase 5 (DONE 2026-12-05 on synthetic data; see "Shift framework" above; applied to SEWA once access is granted, starting with the R3 day-one check):** shift evaluation framework. Leave-one-out protocols over each available shift axis: device, lighting,
  skin-tone band, capture context, haemoglobin instrument, age band, sex and pregnancy status.

- **SEWA label-instrument decomposition (formerly "Phase 6"):** label-instrument decomposition on SEWA, using the three paired haemoglobin measurements to separate
  measurement error from model error.

- **Synthesis (formerly "Phase 7"):** synthesis, figures, tables, manuscript.

- **Screening pipeline (formerly "Phase 8"; explicitly deferred; do not design until the claims are tested):** a recommended screening pipeline
  derived from whatever the research actually found, framed as a usable protocol for a screening programme.
