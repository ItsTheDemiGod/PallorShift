<!-- The project decision ledger (all D-entries, incl. superseded) and the ledger protocol (copied). -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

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

### D-012 ✅ DONE — Claim 1b: attempt a one-shot v3 registration, or take the negative result (PI)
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
- 2026-12-12 (Phase 12): DECIDED by D-127: no v3; Claim 1b is written up as a documented NEGATIVE result during
  synthesis (outcome pending the write-up). Status ⏳ → ✅.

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
- 2026-12-11 (Phase 11c, D-125): bootstrap CIs, ICI and benefit forgone recomputed on the uncensored logit for both
  datasets (results/claim_1/tables/T6_dose_response.csv): DONE. Still ⏳: fold-repeat of the dose-response; Phase 8
  C3-C5 on uncensored rows
- 2026-12-12 (Phase 12, D-130 analysis C): fold-repeat of the dose-response DONE (20 fold seeds, Eyes-Defy;
  results/claim_1/v2/tables/T5_dose_response_fold_repeat.csv). Still ⏳: Phase 8 C3-C5 on uncensored rows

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

### D-069 ⛔ SUPERSEDED — Order of work (replaces D-002)
- Decided: 2026-12-10 · By: PI · Phase: 8.5
- Earlier: D-002: Phase 8.5, Claim 3, Claim 2's testable halves, Claim 1b, reproduction, ECE bounds, synthesis, pipeline
- Now: Phase 8.5 → Claim 3 v2 registration → Claim 3 build and run → Claim 1 finish (repaired CIs/ICI/benefit-forgone,
  fold-repeat dose-response, ECE bounds) → Claim 2 (definition axis, Spisak test, Locks 2024 labelled simulation) →
  Claim 1b decision → reproductions (scope unchanged, not yet decided) → synthesis and manuscript → screening pipeline
  DERIVED from the research results
- Why: PI decision
- Supersedes: D-002 · Superseded by: D-126
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: PHASE CHECKLIST planned lines rewritten in this order (completed lines untouched)
- Status history: 2026-12-10 ✅ Phase 8.5; 2026-12-12 ⛔ Phase 12 (order of work replaced by D-126)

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

### D-101 ❌ FAILED — Claim 3 build: structural extractor, perturbation levels (anchor r = 1.636), §11 instrument validation
- Decided: 2026-12-10 · By: PI (D-069 order) · Phase: 9 (recorded); next phase
- Earlier: —
- Now: implement exactly the frozen registration (§4 features, §5 levels calibrated on Eyes-Defy clean tissue, §11
  synthetic validation BEFORE any real image); install and pin gudhi
- Why: next step of D-069
- Supersedes: — · Superseded by: —
- Evidence: docs/claim3_registration_v2.md §4, §5, §11
- Outcome: pending
- Status history: 2026-12-10 ⏳ Phase 9; 2026-12-10 ❌ Phase 10 (validation gate failed, D-105)
- 2026-12-10 (Phase 10): built: `features/structural.py` (73 features, tier asserts), `perturbations.gaussian_blur`,
  `downsample`, `floor_allowed`, `claim3_levels`; §11 validation FAILED (D-105); anchor not calibrated; PI decision
  D-106. Status ❌ (the build's validation gate failed).
- 2026-12-10 (Phase 10.1): status stays ❌ (the registered §11 failed as written). The post-failure amendment (D-106,
  D-112) VALIDATED the instrument and the anchor was calibrated (D-113); see those entries.

### D-102 ✅ DONE — CLAUDE.md split into a compact working memory plus docs/ files, lossless (tag claude-md-pre-split); size limit 40,000 characters enforced by test
- Decided: 2026-12-10 · By: PI · Phase: 10 (addendum, run before Step 0)
- Earlier: the ledger, changelog, archive and full record lived in CLAUDE.md (247,051 characters, 3,020 lines)
- Now: ledger → `docs/DECISION_LEDGER.md`; changelog → `docs/CHANGELOG.md`; archive →
  `docs/ARCHIVE_superseded_plans.md`; every other section → `docs/project_record/<section>.md`, moved verbatim;
  CLAUDE.md rewritten as a compact working memory (≤ 40,000 characters, `tests/test_claude_md_size.py`)
- Why: CLAUDE.md exceeded the context limit (~250k against ~150k)
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10; tag `claude-md-pre-split`; `scripts/check_claude_md_split.py`
  (2,730 original non-blank lines, 0 missing); A9 amendment line in `docs/PROJECT_COMMITMENTS.md`
- Outcome: done; the historical Phase 8.3 report still says "top of CLAUDE.md" and is left as written
- Status history: 2026-12-10 ✅ Phase 10 (addendum)

### D-103 ✅ DONE — Claim 3 v2 registration: clarifications before real data (§14 K1-K18)
- Decided: 2026-12-10 · By: Claude Code, declared (rule set by the PI: most literal reading, then the more
  conservative) · Phase: 10 (Step 1)
- Earlier: frozen registration body (`ccca847`, tag `claim3-v2-registration`)
- Now: 18 points audited; UNAMBIGUOUS (detail fixed): K1 Δ formation, K2 both sites, K3 eligible sets, K4 fallback
  values, K5 anchored EI, K7 Girija eye fill, K8 bootstrap, K11 pairs/Betti, K15 luminance, K16 resolution
  implementation; AMBIGUOUS (reading adopted): K6 NaN/undefined ICC (never set to 1), K9 64 px floor scope
  (downsampling only), K10 mid-rank ECDF, K12 LBP neighbourhood, K13 GLCM, K14 Frangi on R's box + 40 px, K17
  validation (a) run at fallback AND re-run at anchored levels, K18 phantom details. Recorded in the registration's
  §14 as "Clarification before real data"; the body is unchanged
- Why: the build must not make silent choices that could move a result (A3)
- Supersedes: — · Superseded by: —
- Evidence: docs/claim3_registration_v2.md §14 (Phase 10 Step 1 entry); commit "phase 10: registration
  clarifications before real data"
- Outcome: in force. Declared (A3): the structural-extractor and perturbation code was drafted in the working tree
  while this entry was being written, before its commit; no data of any kind was opened
- Status history: 2026-12-10 ✅ Phase 10

### D-104 ✅ DONE — Claim 3 build dependencies installed and pinned
- Decided: 2026-12-10 · By: Claude Code, declared (registration §4.2 names the libraries) · Phase: 10
- Earlier: gudhi not installed ("installed and pinned in the build phase")
- Now: gudhi 3.13.0 installed and pinned in `requirements.txt`; already pinned: scikit-image 0.26.0, scipy 1.18.1,
  pillow 13.0.0; `scripts/verify_environment.py` re-run (CUDA matmul PASSED)
- Why: registration §4.2
- Supersedes: — · Superseded by: —
- Evidence: `requirements.txt`; `logs/phase0_environment.txt`
- Outcome: in force
- Status history: 2026-12-10 ✅ Phase 10

### D-105 ❌ FAILED — Claim 3 §11 synthetic instrument validation
- Decided: 2026-12-10 · By: Claude Code, declared (registered rule applied) · Phase: 10
- Earlier: registration §11 required (a)-(d) to pass before any real image
- Now: (a) FAILED for gamma (share of Tier 1 ICC(A,1) ≥ 0.99: 0.917 / 0.667 / 0.375 vs ≥ 0.95; white balance and
  exposure 1.000); (b) PASSED (ρ = 1.0, 50/50); (c) FAILED for `st3_frangi_density` (rises in 100% of phantoms under
  k = 8 and σ = 3.5; `st1_h1_npairs` falls in 100%); (d) PASSED. Thresholds not changed. The one allowed fix was NOT
  used: a declared post hoc diagnostic shows no single phantom-noise change fixes either failure, and the Frangi
  expectation is physically wrong (blur widens vessels), not a bug
- Why: registered rule (§11): no real data until the instrument passes
- Supersedes: — · Superseded by: —
- Evidence: docs/claim3_registration_v2.md §14 (Phase 10 Step 5 entry); `results/tables/phase10_validation_*.csv`;
  `logs/phase10_validation_provisional.json`; `results/tables/phase10_posthoc_noise_diagnostic.csv`;
  docs/phase_reports/phase10_claim3_build.md
- Outcome: Step 6 (anchor calibration) NOT run; no real image opened in Phase 10; decision D-106
- Status history: 2026-12-10 ❌ Phase 10
- 2026-12-10 (Phase 10.1): the failure stands as a result (A5). Amended criteria (one fix consumed) in D-112.

### D-106 ✅ DONE — PI decision after the §11 instrument failure: option 2, a one-shot post-failure amendment of §11 before real data
- Decided: — (open) · By: PI · Phase: 10
- Earlier: D-101 (build) expected to end with anchored levels and a validated instrument
- Now: options for the PI: (1) spend the one registered fix on one cause, knowing the other check still fails; (2) a
  PI-approved amendment (C1/A3) of the (a) criterion for compressive gamma (8-bit level merging) and/or of the (c)
  expectation for Frangi density, declared as post-failure; (3) report Claim 3 with the instrument failure (A5), no
  real-data verdict. Information for the decision: synthetic compute estimate for the real run ≈ 86 h serial
  (Eyes-Defy 10.1 h, Girija palm 72.3 h, Girija eye 4.1 h; 32 logical cores, parallel workers available)
- Why: §11 and the phase rule give the decision to the PI
- Supersedes: — · Superseded by: —
- Evidence: D-105; docs/phase_reports/phase10_claim3_build.md §5, §7
- Outcome: pending
- Status history: 2026-12-10 ⏳ Phase 10; 2026-12-10 ✅ Phase 10.1 (decided)
- 2026-12-10 (Phase 10.1, decision): **option 2.** A post-failure amendment to §11, made BEFORE any real data, label
  or real-image feature, recorded as a dated §14 entry ("Post-failure amendment to §11"); it CONSUMES the one allowed
  fix; it is ONE-SHOT: if the amended validation fails, option 3 applies (Claim 3 reported with the instrument
  failure, no real-data verdict), the anchor is not run and nothing is amended again. Amended criteria are committed
  before they are executed. Evidence: PI decision in planning chat, 2026-12-10.

### D-107 ✅ DONE — A7: two §11 criteria were mis-specified (gamma (a) conflated an implementation test with a data property; Frangi-density (c) direction physically wrong)
- Decided: 2026-12-10 · By: PI (declaration); error attributed to the planning-chat brief that specified §11, not to
  Claude Code · Phase: 10.1
- Earlier: §11(a) required ICC(A,1) ≥ 0.99 for ≥ 95% of Tier 1 features under every §5.1 member and level on 8-bit
  phantoms; §11(c) required `st3_frangi_density` to fall under k = 8 and σ = 3.5
- Now: (i) §11(a) conflated an implementation test with a data property that §7 (H3-T1) had already designated a
  FINDING to report: under 8-bit rounding a compressive gamma map is not strictly increasing on the occupied levels
  (grey levels merge), which is exactly the break condition in `docs/source_verification_v1.md` S4.4 ("Non-strict
  maps"). (ii) §11(c) stated that blur reduces Frangi vessel density, which is physically wrong: blur widens vessels,
  so their area share rises. The instrument behaved correctly in both cases (Phase 10 report §4)
- Why: A7 (our own errors are reported, not quietly fixed)
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10; D-105; docs/phase_reports/phase10_claim3_build.md §4
- Outcome: the amendment (D-112) replaces (a) by (a′)/(a″) and the Frangi half of (c) by (c′); (a) at 8 bit is kept
  as a reported measurement (a‴)
- Status history: 2026-12-10 ✅ Phase 10.1

### D-108 ✅ DONE — Theoretical basis of the 8-bit shortfall: persistence stability theorem
- Decided: 2026-12-10 · By: PI (brief); Claude Code (record) · Phase: 10.1
- Earlier: S4.4 of `docs/source_verification_v1.md` listed quantisation as a break condition without bounding it
- Now: Cohen-Steiner, Edelsbrunner & Harer, "Stability of Persistence Diagrams", Discrete & Computational Geometry
  37:103-120 (2007), doi 10.1007/s00454-006-1276-5 (already verified, author copy read, Phase 7.1): the bottleneck
  distance between persistence diagrams is bounded by the sup-norm difference of the filtration functions. 8-bit
  rounding after a map moves each pixel by at most half a grey level (one level between the clean and the rounded
  mapped image, as the brief states it), so only pairs with persistence at that scale can appear or vanish; the
  threshold-free Tier 1 counts include those pairs. This explains the 8-bit shortfall of D-105; it is checked as
  (a″) and measured as (a‴)
- Why: a mechanism, not only a number, for the failure
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10; docs/source_verification_v1.md S4.4 item 4 and line 424
- Outcome: in force
- Status history: 2026-12-10 ✅ Phase 10.1

### D-109 ⏳ OPEN — LIMITATION: the registered white-balance perturbation is applied to the finished sRGB image; optional exploratory check with a realistic in-camera WB emulator AFTER the primary Claim 3 run
- Decided: 2026-12-10 · By: PI · Phase: 10.1 (recorded; nothing run)
- Earlier: registration §5.1 white balance = von Kries gains in linear sRGB applied to the delivered image
- Now: in-camera white balance is a diagonal matrix applied to raw sensor values BEFORE the colour conversion and tone
  curve; Afifi & Brown (ICCV 2019, arXiv 1912.06960) released a realistic WB emulator. Recorded as a limitation of
  the registered member; an optional EXPLORATORY check with that emulator may run after the primary run, labelled
  outside the verdict. The registration is not changed
- Why: B11 (limitation adjacent to the result); A8 (exploratory, outside the verdict)
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: pending
- Status history: 2026-12-10 ⏳ Phase 10.1

### D-110 ⏳ OPEN — Within-subject coefficient of variation reported as DESCRIPTIVE only beside ICC in the Claim 3 run
- Decided: 2026-12-10 · By: PI · Phase: 10.1 (recorded; nothing run)
- Earlier: registration §6.1: ICC(A,1) primary, ICC(C,1) secondary
- Now: within-subject CV per feature (clean vs perturbed) reported descriptively; the paper explains that ICC depends
  on the between-participant spread (a homogeneous site lowers ICC at fixed measurement error). Not part of any
  decision rule
- Why: B11; reader interpretation of ICC across sites with different spreads
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10
- Outcome: pending (Phase 11)
- Status history: 2026-12-10 ⏳ Phase 10.1

### D-111 ⏳ OPEN — Screening pipeline starting point: Godau et al.'s prevalence-aware workflow
- Decided: 2026-12-10 · By: PI · Phase: 10.1 (recorded; nothing run)
- Earlier: C3 (pipeline derived from the results); no design recorded
- Now: the workflow estimate deployment prevalence → recalibrate → set the decision rule, without deployment labels
  (Godau et al., prior_art_v1 V6), recorded as the starting point for the screening pipeline (deliverable phase 2)
- Why: C3, A6 (derived, not assumed: a starting point to be tested, not a design)
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10; docs/prior_art_v1.md V6
- Outcome: pending
- Status history: 2026-12-10 ⏳ Phase 10.1

### D-112 ✅ DONE — Post-failure amendment to §11 (one-shot; consumes the one fix) and its execution
- Decided: 2026-12-10 · By: PI (criteria, thresholds); Claude Code (implementation) · Phase: 10.1
- Earlier: §11 (a)-(d), FAILED (D-105)
- Now: (a′) implementation invariance on unquantised float phantoms under strictly increasing maps without clipping
  (|Δ| ≤ 1e-9 for 100% of Tier 1 × phantoms × maps); (a″) stability-theorem check (bottleneck ≤ ‖f − g‖∞ + 1e-9 in
  100% of cases); (a‴) 8-bit shortfall REPORTED, not a criterion; (b), (c)-H1, (d) unchanged; (c′) Frangi known-answer
  (Spearman ρ ≥ 0.90 between measured density and true area fraction over 50 phantoms). VALIDATED only if (a′), (a″),
  (b), (c)-H1, (c′), (d) all pass; otherwise option 3 (D-106)
- Why: D-106, D-107
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10; docs/claim3_registration_v2.md §14 (Phase 10.1 entry)
- Outcome: **VALIDATED.** Amendment committed before execution at `c65840a`; execution deviation (gudhi default e,
  8 workers; two runs stopped before any check) committed at `14a46aa` before any result; run at `14a46aa` (46 min).
  (a′) max |Δ| = 0 over 27,600 Tier 1 comparisons (50 phantoms × 23 maps × 24), PASS; (a″) 0 violations in 2,300
  cases (max bottleneck − sup = 1.8e-15), PASS; (b) ρ ≥ 0.9 in 100%, PASS; (c)-H1 below clean in 100% at k = 8 and
  σ = 3.5, PASS; (c′) Spearman ρ = 0.957 (≥ 0.90), PASS (MAE 0.147, bias −0.147: Otsu under-segments; true fraction
  0.052-0.401); (d) PASS. (a‴, reported): Tier 1 share ICC(A,1) ≥ 0.99 at 8 bit = 1.00 for every white-balance map,
  positive exposure and gamma exponent ≥ 1.25; 0.958 at exponent 2; 0.917 / 0.667 / 0.375 at the gamma fallback
  levels; 0.125-0.625 for compressive maps (exponent ≤ 0.875, exposure −0.5 / −1 EV). Lost pairs always lie inside the
  pool with persistence ≤ 2δ (δ ≈ 0.5 grey level; e.g. gamma fallback strong: −498.5 H0 pairs of 2,652.5 with
  persistence ≤ 2δ, medians); none with persistence ≤ δ. Frangi density under blur / downsampling rises in 100% of
  phantoms at every level (median ratio 1.10 / 1.53 / 1.88 for σ 0.5 / 1.5 / 3.5; 1.31 / 1.35 / 1.48 for k 2 / 4 / 8),
  descriptive. K17 re-run at the anchored levels: (a′) max |Δ| = 0, PASS; (a″) 0 violations; (a‴) all Tier 1 ICC(A,1)
  = 1.000 at all nine anchored levels. Evidence: `results/tables/phase10_1_*.csv`, `logs/phase10_1_validation_*.json`
- Status history: 2026-12-10 🔄 Phase 10.1; 2026-12-10 ✅ Phase 10.1 (VALIDATED)
- 2026-12-10 (close-out): Phase 10.1 close-out was interrupted during the full test run on 2026-12-10; completed in a resumed session without re-running validation or anchor; the aafe6be message says results were committed at close-out — they are committed in the commit that follows it.

### D-113 ✅ DONE — Anchor calibration on Eyes-Defy clean tissue (registration §5.1), only if D-112 validates
- Decided: 2026-12-10 · By: PI (D-069 order; §5.1) · Phase: 10.1
- Earlier: `scripts/phase10_anchor.py` written in Phase 10, never executed
- Now: run exactly per §5.1 and §14 K4, K5, K9, K17; then (a′) re-run at the anchored levels; levels file
  `config/claim3_perturbation_levels.json`
- Why: §5.1; K17
- Supersedes: — · Superseded by: —
- Evidence: docs/claim3_registration_v2.md §5.1, §14 K17; `config/claim3_perturbation_levels.json`;
  `logs/phase10_anchor.json`; `results/tables/phase10_anchor_bisection.csv`, `phase10_floor_check.csv`
- Outcome: run at `aafe6be` after a §14 clarification (the white-balance range end 1667 K left one participant with 26
  valid pixels, so the EI is undefined there; valid range restricted to where all 212 EIs are defined: white balance
  ≥ −4079.4 K, exposure ≤ +1.404 EV; committed before any anchored value). Clean mean `chr_idx_erythema` 0.25206
  (212 participants); r = 1.6356. **White balance ANCHORED:** strong −3505.8 K (2998 K), moderate −2882.3, mild
  −1880.8 (achieved EI ratio 1.643 / 1.375 / 1.184). **Gamma ANCHORED:** log2 exponent 0.7148 / 0.4766 / 0.2383
  (exponent 1.641 / 1.391 / 1.180; ratio 1.643 / 1.393 / 1.177). **Exposure FALLBACK** (r not reachable: ratio 0.987
  at +0.44 EV, as expected): +0.4413 / 0.2942 / 0.1471 EV. Resolution levels as registered. 64 px floor (downsampling
  only): Eyes-Defy 0/212 blocked at k 2/4/8; Girija palm 0 / 0 / 23 of 2,680 (0.9%; all evaluated); Girija eye 147
  (5.4%) / 1,311 (48.1%) / 2,709 (99.3%) of 2,728: only k = 2 evaluated, as declared in §5.2. No label or label
  column was loaded; no structural feature, ICC, Δ or AUROC computed
- Status history: 2026-12-10 ⏳ Phase 10.1; 2026-12-10 ✅ Phase 10.1

### D-114 ✅ DONE — Prior-art update: Godau 2023/2025 re-check and F-verdict re-grades; adjacent prior art (Turkeš 2021, stability theorem, Afifi & Brown 2019); TRIPOD+AI item 12e
- Decided: 2026-12-10 · By: PI · Phase: 10.1
- Earlier: prior_art_v1 (Phase 6), prior_art_v2 (Phase 7), source_verification_v1 (Phase 7.1)
- Now: at most 10 web searches, every query listed; re-grades appended as dated lines, old verdicts untouched
- Why: A4
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10; docs/prior_art_v1.md (S4 dated lines; "Phase 10.1 addition")
- Outcome: 0 web-search queries, 16 URL fetches (listed). **Godau was NOT missed:** it is V6 of prior_art_v1 (Phase 6,
  full arXiv text) and reused in prior_art_v2, so the brief's premise was wrong and no A7 entry is made. Re-grades
  (appended, old verdicts untouched): F1 ESTABLISHED, F2 ESTABLISHED, F6 PARTIALLY ESTABLISHED, F8 PARTIALLY
  ESTABLISHED, all unchanged with reasons. What remains of Claim 1: the first measurement of calibration transfer
  beside discrimination in surface-image anaemia screening, on natural cross-site and real paired-device shifts where
  acquisition and prior shift act together (the case Godau sets aside). Adjacent prior art added: V50 Turkeš 2021
  (PLoS ONE 16(9):e0257215), V51 Cohen-Steiner 2007 (DCG 37(1):103-120), V52 Afifi & Brown ICCV 2019 (doi
  10.1109/ICCV.2019.00033, abstract only). TRIPOD+AI (V53) item 12e quoted from the checklist PDF; audit framing
  recorded with the caveat that 12e names calibration as an example. Riley 2024 (V54): full text unreachable, not used
- Status history: 2026-12-10 🔄 Phase 10.1; 2026-12-10 ✅ Phase 10.1

### D-115 ✅ DONE — Run-readiness: resumable Claim 3 runner (synthetic end-to-end test only), only if D-112 validates
- Decided: 2026-12-10 · By: PI · Phase: 10.1
- Earlier: Phase 10 compute estimate ≈ 86 h serial
- Now: `scripts/phase11_claim3_run.py`: per-unit atomic outputs, skip-done, failure log, N workers with RAM guard,
  environment and commit hash per unit; tested on synthetic phantoms with a simulated interruption; NOT run on real data
- Why: a long run must survive interruption without changing any result
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-10; `scripts/phase11_claim3_run.py`; `tests/test_phase11_runner.py`
- Outcome: runner written; units (site, image, setting) = 19 settings × (212 + 2,680 + 2,728) images = 106,780; one
  JSON per unit (os.replace), skip-done, failures.jsonl, N workers (default 12) with a RAM guard, commit + library
  versions per unit, 64 px floor units written as "blocked". Synthetic end-to-end test: hard stop after 10 units →
  restart completes the remaining units, nothing recomputed, no stale tmp files, third start finds 0 units; 73 + 191
  (+ `chr_n_pixels`) features per unit. **Defect found and fixed in the test (A7, own error):** a hard-stopped driver
  left its worker processes running (orphans held the console pipes); workers now exit within ~2 s of the parent's
  death (initializer watchdog). Expected output ≈ 1.0 GB (9.5 KB per unit). Expected time ≈ 86 h serial (Phase 10
  synthetic timing) ≈ 7-9 h wall at 8-12 workers; Eyes-Defy perturbations hold 12 MP float buffers, so 8 workers is
  the safer setting on this 15 GB machine. NOT run on real data
- Status history: 2026-12-10 ⏳ Phase 10.1; 2026-12-10 ✅ Phase 10.1

### D-116 ⏳ OPEN — Claim 3 real-data run (Phase 11): features on all three sites at the frozen levels, then the registered ICC / Δ analysis
- Decided: 2026-12-10 · By: PI (D-106: real data only if the amended validation passes) · Phase: 10.1 (recorded)
- Earlier: blocked on D-106 (Phase 10)
- Now: run `scripts/phase11_claim3_run.py` on Eyes-Defy conjunctiva, Girija palm, Girija eye with
  `config/claim3_perturbation_levels.json`; then §6-§7 of the registration unchanged; H3-T1 on real data carries the
  (a‴) quantisation finding; D-109 (exploratory) and D-110 (descriptive) beside it
- Why: D-112 VALIDATED; D-113 levels frozen
- Supersedes: — · Superseded by: —
- Evidence: D-112, D-113, D-115
- Outcome: pending
- Status history: 2026-12-10 ⏳ Phase 10.1
- 2026-12-11 (Phase 11a): split into 11a (analysis code first, `9997ebc`, D-117; dry run D-123) and 11b (full run
  and frozen analysis, D-124 ⏳). Stays ⏳ until 11b.

### D-117 ✅ DONE — Analysis-before-data rule: the complete Claim 3 analysis code is committed and pushed before any real-image feature is computed
- Decided: 2026-12-11 · By: PI · Phase: 11a
- Earlier: registration §6-§10 written (frozen `ccca847`); no analysis code existed; the runner computes features only
- Now: `src/pallorshift/evaluation/claim3_analysis.py` and `scripts/phase11_analyse.py` (registration §6-§10 with every
  §14 clarification), tested on synthetic features only, are committed AND pushed before any real-image feature is
  computed (the Phase 11a dry run included). The commit time is the evidence
- Why: the analysis cannot be shaped by the data if it exists, frozen and public, before the data
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-11
- Outcome: in force (commit hash and push time recorded below at the Step 3 commit)
- Status history: 2026-12-11 ✅ Phase 11a
- 2026-12-11 (Phase 11a Step 3): analysis code committed as `9997ebc` ("phase 11a: Claim 3 analysis code (committed
  before any real feature exists)") at 2026-12-11T02:33:20+05:30 and pushed to origin by 02:33:23 (`git ls-remote`
  confirmed `9997ebcd`). No `data/processed/phase11*` directory existed at that moment; the dry run started after it.

### D-118 ✅ DONE — Girija palm near-duplicate pairs (Phase 8.6: 14 pairs among 20 participants) stay IN; declared as a limitation
- Decided: 2026-12-11 · By: PI · Phase: 11a
- Earlier: D-090: dHash near-duplicate candidates listed for PI review, not excluded
- Now: the frozen registration §3 applies the Phase 8.6 manifest, which excludes byte-identical duplicates only; the
  14 dHash near-duplicate pairs (20 participants) therefore stay in the Claim 3 analysis. LIMITATION (B11): if some
  are the same palm under two IDs, those participants are not independent, which narrows the bootstrap CIs slightly
  (20 of 1,368 participants, 1.5%)
- Why: the registration is frozen; a post hoc exclusion would be a change made with the data in view
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-11
- Outcome: stated beside every Girija palm result
- Status history: 2026-12-11 ✅ Phase 11a

### D-119 ✅ DONE — PRE-RUN NOTES, recorded before any Claim 3 result so they cannot be post hoc explanations
- Decided: 2026-12-11 · By: PI · Phase: 11a
- Earlier: D-113 (anchored levels), registration §5.1-§5.2
- Now: (i) the anchored photometric shifts go in ONE direction only (warmer white balance, gamma exponent above 1:
  the direction of the Collings iPhone shift); paler/cooler shifts are untested: a stated limitation. (ii) Exposure
  could not reach r (achieved 0.987) because the erythema index is ratio-based; ratio-type chromatic features may be
  near-invariant to exposure while structural lifetimes scale with brightness, so the exposure member may push
  Δ_photo AGAINST the predicted direction. This is an expected possibility, not a flaw, and the verdict rule is
  unchanged. (iii) Girija eye's resolution arm is effectively k = 2 only (the 64 px floor blocks 48% at k = 4 and 99%
  at k = 8), as declared in §5.2
- Why: A3; a note written after the result would read as an excuse
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-11
- Outcome: in force; repeated in the Phase 11b report beside the results
- Status history: 2026-12-11 ✅ Phase 11a

### D-120 ✅ DONE — Pre-existing uncommitted runner edit (`--only`, `--synthetic-n`) kept
- Decided: 2026-12-11 · By: PI · Phase: 11a (Step 0)
- Earlier: `scripts/phase11_claim3_run.py` as committed at `29b80de`
- Now: pre-existing uncommitted edit from an interrupted earlier attempt at Phase 11a, saved 2026-12-11 00:26; no
  real-image feature computed; kept by PI decision. The edit adds `--only <file.json>` (restrict the run to named
  images per site; raises on an ID not in the site's list) and the test-only `--synthetic-n` (default 4, IDs
  1000-1003 as before). Reviewed before commit (Phase 11a report §2): with no new flag the runner's behaviour and unit
  output format are unchanged; tests added for both options. Committed with the analysis code, before any real image
- Why: Step 0 found the tree not clean; the PI chose to keep the edit (the dry run needs `--only`)
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-11; `git diff` quoted in docs/phase_reports/phase11a_analysis_code_and_dry_run.md
- Outcome: in force
- Status history: 2026-12-11 ✅ Phase 11a

### D-121 ✅ DONE — Phase 11a: Claim 3 analysis code (registration §6-§10), synthetic known-answer tests, then a 9-image dry run of the real loaders (no outcome computed)
- Decided: 2026-12-11 · By: PI · Phase: 11a
- Earlier: D-116 (real-data run, open)
- Now: analysis module + script; tests with planted answers; commit and push; then a dry run on 3 Eyes-Defy, 3 Girija
  palm and 3 Girija eye participants (fixed seed, no labels) into `data/processed/phase11_dryrun/`, checks of files,
  masks, feature counts, finiteness, timing, memory and the 64 px floor; no ICC, Δ, AUROC or verdict on it
- Why: D-117; the full run should start only on verified loaders
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-11
- Outcome: analysis code `9997ebc` (pushed before any real-image feature); 18 synthetic known-answer tests pass (full
  suite 239 passed, 1 strict xfail); dry run D-123
- Status history: 2026-12-11 🔄 Phase 11a; 2026-12-11 ✅ Phase 11a

### D-122 ✅ DONE — Claim 3 registration: analysis clarifications before real data (§14 AC1-AC23)
- Decided: 2026-12-11 · By: Claude Code, declared (rule set by the PI: most literal reading, then the more
  conservative) · Phase: 11a (Step 2)
- Earlier: §14 K1-K18 (D-103) fixed the build; §6-§10 left computational details of the analysis open
- Now: 23 points fixed with the analysis code, before its commit. Main ones: AC2 a failed unit counts as NaN for every
  feature in the §3 rule; AC4 undefined ICC (constant / < 2 pairs / zero denominator) never 1, full-data-undefined
  features out of every resample; AC9 "one half on both sites" = the same half (diagonal = NOT CONFIRMED); AC10 MDE =
  §8 upper ends (Eyes-Defy 0.083, Girija palm and eye 0.041); AC11 undefined Tier 1 ICC counts as failing H3-T1;
  AC13 inner CV grouped by participant; AC19 every Eyes-Defy result repeated in the Italy strata with the site-level
  drops and floor; AC21 GAP: the §4.1 mask-scale chromatic sensitivity needs an extraction the runner does not make,
  not implemented, put to the PI before Phase 11b; AC23 the analysis script refuses dry-run output
- Why: the analysis must not make silent choices that could move a result (A3)
- Supersedes: — · Superseded by: —
- Evidence: docs/claim3_registration_v2.md §14 (Phase 11a entry); `src/pallorshift/evaluation/claim3_analysis.py`
- Outcome: in force
- Status history: 2026-12-11 ✅ Phase 11a

### D-123 ✅ DONE — Phase 11a dry run of the real loaders: PASSED on every loader check; FINDING: the prescribed worker counts exhaust RAM and real images run 3-6× slower than the Phase 10 estimate
- Decided: 2026-12-11 · By: Claude Code, declared (checks pre-specified in `scripts/phase11a_dryrun.py`, committed
  in `9997ebc` before it ran) · Phase: 11a (Step 4)
- Earlier: D-115 (runner tested on phantoms only); Phase 10 timing ≈ 86 h serial, ≈ 7-9 h wall at 8-12 workers
- Now: 9 images chosen by seed 42 from the post-exclusion lists, no label read (Eyes-Defy ED-India-26, ED-Italy-29,
  ED-Italy-52; Girija palm P559, P708, P1111; Girija eye P569, P715, P1109; one image per Girija participant), 19
  settings each into `data/processed/phase11_dryrun/` (Eyes-Defy 8 workers, Girija 12). Results: 171/171 units
  written, 0 failed, 0 unit/path mismatches; 166 ok + 5 floor-blocked (all Girija eye, k = 4 / 8); every ok unit has
  191 chromatic + 73 structural + `chr_n_pixels`; 0 non-finite values; 0 plausible-range violations; Eyes-Defy photo
  folders match IDs (1 photo each), combined-mask aspect 0.7498 vs photo 0.75, Phase 3 alignment r ≥ 0.9996; Girija
  file names, sides and tissue short sides match the manifests and the Phase 8.5 table exactly; blocked units match
  `floor_allowed` exactly (0 mismatches) and the Phase 10.1 floor table's measure. NO ICC, Δ, AUROC or verdict
  computed; feature values only tested for finiteness, counts and ranges
- FINDINGS (for the Phase 11b settings, not results): (i) memory: with nothing running only 7.05 of 15.2 GB is
  available; at 8 workers Eyes-Defy peaked at 7.76 GB total (1.74 GB per worker) and available RAM fell to 0.0006
  GB; Girija palm at 12 workers to 0.0045 GB. The RAM guard gates submissions only, so it cannot stop running workers.
  A declared timing re-run of the same 9 images (Eyes-Defy 4, palm 6, eye 12 workers) kept ≥ 0.93 GB available
  (peaks 6.04 / 4.70 / 2.32 GB). (ii) time per unit on real images: Eyes-Defy 28.8 s (4 workers), palm 18.0 s (6),
  eye 1.03 s (12), against the synthetic 9.1 / 5.1 / 0.29 s: wall ≈ 8.0 h + 42.5 h + 1.3 h ≈ 52 h at the safe
  settings (≈ 42 h at 8 / 12 / 12 with RAM exhausted). (iii) PRE-RUN NOTE: 23 chromatic features (CIELAB a* and b*
  histogram tail bins) are 0 on all 9 clean images; on the full data their ICCs will be undefined (left out, never 1,
  K6 / AC4) unless a perturbation moves tissue colours into those bins
- Why: verify the loaders before a ≈ 2-day run
- Supersedes: — · Superseded by: —
- Evidence: `data/processed/phase11_dryrun/checks.json`, `run_monitor.json`, `timing_w4_6_12/run_monitor.json`
  (git-ignored, aggregates only); docs/phase_reports/phase11a_analysis_code_and_dry_run.md §5
- Outcome: loaders verified; the dry-run participants stay in the full run, which recomputes everything in its own
  directory
- Status history: 2026-12-11 ✅ Phase 11a

### D-124 ⏳ OPEN — Phase 11b: full extraction run and frozen analysis, on PI instruction
- Decided: 2026-12-11 · By: PI · Phase: 11a (recorded; nothing run)
- Earlier: D-116 (Claim 3 real-data run)
- Now: run `scripts/phase11_claim3_run.py` on all three sites, then `scripts/phase11_analyse.py` unchanged
  (commands in the Phase 11a report §6). Points for the PI before the start: (a) worker counts: the dry run shows the
  prescribed 8 (Eyes-Defy) / 12 (Girija) exhaust RAM on this machine; recommended Eyes-Defy 4, Girija palm 6, Girija
  eye 12 (≈ 52 h), or 8 / 12 only with ≥ 12 GB free at start; (b) AC21: the §4.1 mask-scale chromatic sensitivity
  needs a separate extraction, not built; build it in 11b or record it as not done
- Why: D-117 (analysis frozen first); D-123 (loaders verified)
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-11
- Outcome: pending
- Status history: 2026-12-11 ⏳ Phase 11a

### D-125 ✅ DONE — Claim 1 results package compiled in results/claim_1/ (Phase 11c)
- Decided: 2026-12-11 · By: PI · Phase: 11c
- Earlier: Claim 1 evidence spread over Phase 4 (perturbation), Phase 8.1 (repaired point estimates) and Phase 9
  (Collings) outputs
- Now: Claim 1 results package compiled in results/claim_1/ (PI request 2026-12-11); includes recomputation of
  bootstrap CIs, ICI and benefit-forgone on the censoring-repaired numbers (closes that part of the outstanding
  repairs, D-057); fold-repeat of the Phase 4 dose-response remains ⏳ unless done here. Claim 3 is not touched
- Why: one place for the Claim 1 evidence, every number regenerated by code and traceable
- Supersedes: — · Superseded by: —
- Evidence: PI request in planning chat, 2026-12-11
- Outcome: DONE. Reproduction check PASSED (9/9 pilot estimates, max diff 0.0; dose refit 3.8e-15 vs Phase 8.1).
  India → Italy (pre-specified): home AUROC 0.505 [0.373, 0.634], transferred 0.204 [0.101, 0.328] (ranking inverted;
  no home discrimination, so "discrimination holds" is not testable here); calibration-in-the-large −2.40, ICI 0.534;
  prior component predicted −2.38 vs observed −2.21 (remainder +0.18 [−0.75, 1.10]); prior correction cut ICI by
  0.387 [0.262, 0.499] (72%); benefit forgone vs oracle recalibration 113 [66, 156] / 213 [129, 287] per 1,000 at
  0.2 / 0.3. Italy 1-31: pooled correction leaves ICI 0.491; Italy 32-123 not computable. Italy → India (plan v2 §1,
  first run): AUROC 0.873 → 0.757 (Δ −0.116 [−0.249, 0.014], MDE80 0.19: INCONCLUSIVE), calibration failed
  (calibration-in-the-large 5.88, slope 0.33, ICI 0.545; prior correction removes 39%; remainder +1.42 [0.24, 2.60]).
  Collings (supporting): AUROC 0.819 vs 0.817, LX5 model on iPhone b 0.46, ICI 0.32 vs 0.05. Dose-response
  (repaired, single fold draw): white balance 2×/3× AUROC 0.187/0.171; D-010 verdict unchanged. Fold-repeat NOT run
  (D-057 stays ⏳ for it and for Phase 8 C3-C5). Report: docs/phase_reports/phase11c_claim1_results.md; package:
  results/claim_1/README.md
- Status history: 2026-12-11 🔄 Phase 11c; 2026-12-11 ✅ Phase 11c
- 2026-12-12 (Phase 12, A7, D-129): the India → Italy pilot is UNINFORMATIVE for Claim 1 (home AUROC 0.505); the
  113 / 213 per 1,000 benefit-forgone figures are withdrawn as a cost of miscalibration (oracle D re-fitted on a
  flipped ranking). Kept as a cautionary result.

### D-126 ✅ DONE — Order of work (replaces D-069)
- Decided: 2026-12-12 · By: PI · Phase: 12
- Earlier: D-069: Claim 3 build and run → Claim 1 finish → Claim 2 → Claim 1b decision → reproductions → synthesis →
  pipeline
- Now: Claim 1 v2 (Phase 12) → Claim 3 staged run (4 / 6 / 12 workers; the §4.1 mask-scale chromatic sensitivity
  built and committed first; needs the PI's overlay check) → Claim 3 frozen analysis → Claim 2 (definition axis with
  Yakimov and the Girija 12.5 case; Spisak test; Locks simulation) → Claim 1b negative write-up → synthesis and
  manuscript → screening pipeline derived from the results
- Why: PI decision
- Supersedes: D-069 · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-12
- Outcome: PHASE CHECKLIST planned lines rewritten in this order at the Phase 12 close-out
- Status history: 2026-12-12 ✅ Phase 12

### D-127 ✅ DONE — Claim 1b: written up as a documented NEGATIVE result (closes D-012 as decided)
- Decided: 2026-12-12 · By: PI · Phase: 12
- Earlier: D-012 (open: one-shot v3 registration or the negative result)
- Now: no v3 registration. Claim 1b is reported as a negative result: the generalised method failed its registered
  synthetic validation (D-011) and, even passing, could not demonstrate the blind regime at n = 217 (power ceiling,
  D-048). Write-up during synthesis
- Why: PI decision (cost and power ceiling)
- Supersedes: — (decides D-012) · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-12
- Outcome: decided; write-up pending (synthesis phase)
- Status history: 2026-12-12 ✅ Phase 12

### D-128 🚫 REJECTED — Reproduction of published pipelines on Eyes-Defy
- Decided: 2026-12-12 · By: PI · Phase: 12
- Earlier: roadmap item "Reproductions of published pipelines on Eyes-Defy (scope not yet decided)" (D-039 item 12,
  D-069)
- Now: DROPPED
- Why: cost against return; the literature audit (0 of 26) and Claim 1 v2 carry the point the reproductions were to
  make
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-12
- Outcome: removed from the PHASE CHECKLIST plan (struck line kept as 🚫)
- Status history: 2026-12-12 🚫 Phase 12

### D-129 ✅ DONE — A7: the India → Italy pilot is UNINFORMATIVE for Claim 1; its benefit-forgone figures are withdrawn as a cost of miscalibration
- Decided: 2026-12-12 · By: PI (declared) · Phase: 12
- Earlier: D-125 and the planning-chat handoff and summaries presented the pilot as Claim 1 "confirmed on real data"
- Now: home AUROC 0.505 (no skill); predictions near-constant near India's prevalence, so the F6 prior-shift result on
  this data is near-trivial (a near-constant predictor's intercept shift must equal the prevalence logit
  difference); the transferred AUROC 0.204 is a ranking inversion most likely driven by the Italy batch artefact; the
  113 / 213 per 1,000 "net benefit forgone" figures are WITHDRAWN as a cost of miscalibration, because condition D
  re-fitted on target labels with a flipped ranking (an oracle that inverts the ranking is not a recalibration).
  Retained as a CAUTIONARY result: a no-skill model looked well calibrated at home (ICI 0.018)
- Why: A7. Attribution: the planning-chat handoff and summaries said "confirmed on real data" without checking home
  AUROC; the Phase 11c report itself stated the absence of home discrimination (§1.1 "Reading")
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-12; docs/phase_reports/phase11c_claim1_results.md §1.1;
  results/claim_1/tables/T1_*.csv
- Outcome: Claim 1 evidence base rebuilt in Claim 1 v2 (D-130); the pilot is analysis D there (cautionary, not
  re-run, not in the verdict)
- Status history: 2026-12-12 ✅ Phase 12

### D-130 ✅ DONE — Claim 1 v2 design adopted (registration `docs/claim1_registration_v2.md`)
- Decided: 2026-12-12 · By: PI (design); Claude Code (document) · Phase: 12
- Earlier: Claim 1 evidence as compiled in Phase 11c (D-125), partly withdrawn (D-129)
- Now: competence gate (home AUROC lower 95% CI ≥ 0.65, nested CV); AUROC equivalence margin δ = 0.05 (90% CI);
  Eyes-Defy ↔ Girija conjunctiva transfer with labels harmonised at Hb < 12.5 (A-primary Eyes-Defy → Girija eye;
  A-secondary reverse) with label-free EM prior correction; Collings equivalence test, cross-validated threshold,
  cross-fitted label-free alignment (B); fold-repeat of the Phase 4 dose-response, 20 seeds (C; closes D-057's
  dose-response part); India → Italy as cautionary only (D). Claim wording unchanged (C1 not triggered)
- Why: rebuild Claim 1's evidence with a competence gate and equivalence testing, registered before analysis
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-12
- Outcome: registration frozen at `3f458fa`, tag `claim1-v2-registration` (pushed before any A-C computation); code
  `025a256` (pushed before the real-data run); results in D-132. §9 holds execution notes E1 (low-memory restart) and E2
  (diverged calibration-in-the-large in C; no regime affected)
- Status history: 2026-12-12 🔄 Phase 12; 2026-12-12 ✅ Phase 12

### D-131 ✅ DONE — Prior-art additions to verify in Phase 12 STEP 6
- Decided: 2026-12-12 · By: PI · Phase: 12
- Earlier: —
- Now: verify and record (ADJACENT unless stated): Roschewitz et al. 2023 (Nat Commun, doi 10.1038/s41467-023-42396-y;
  if absent from earlier lists, an A7 gap); Van Calster et al. 2019 (BMC Med 17:230, doi 10.1186/s12916-019-1466-7);
  the multi-device point-of-care haemoglobin study in refugees (PMC8284642); Mannino et al. 2018 (Nat Commun 9:4924,
  doi 10.1038/s41467-018-07262-2); Saerens et al. 2002 (EM prior adjustment)
- Why: A4
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-12
- Outcome: Roschewitz 2023 already verified (v2-decomposition V16; source_verification S2.3): NO A7 gap. Van Calster
  2019 = V14, Saerens 2002 = V4, Mannino 2018 = V41 (already present). New: V55 Young MF et al. 2021, PLoS One
  16(7):e0254629, doi 10.1371/journal.pone.0254629 (PubMed PMID 34270591): same smartphone Hb app, Apple bias −1.6 vs
  Android −0.7 g/dL, different operating points; ADJACENT. Claim 1 novelty position unchanged
  (docs/prior_art_v1.md "Phase 12 additions")
- Status history: 2026-12-12 ⏳ Phase 12; 2026-12-12 ✅ Phase 12

### D-132 ✅ DONE — Phase 12: Claim 1 v2 run and results (results/claim_1/v2/)
- Decided: 2026-12-12 · By: PI · Phase: 12
- Earlier: D-125
- Now: precision check (synthetic / analytic only) → registration frozen and tagged → code and synthetic tests
  committed → real-data run of A-primary, A-secondary, B, C exactly as registered
- Why: D-130
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-12
- Outcome: **Overall Claim 1 verdict (registration §7): PARTIALLY SUPPORTED** (A-primary R2). Gates: all four
  registered source models pass (Eyes-Defy 0.889 [0.843, 0.928]; Girija eye 0.754 [0.718, 0.788]; Collings LX5 0.811
  [0.712, 0.896]; C 20/20 seeds, median 0.788); D fails (0.505). A-primary Eyes-Defy → Girija eye: AUROC 0.889 →
  0.507, Δ −0.383 (90% CI −0.434 to −0.331) DEGRADED; calibration fails (calibration-in-the-large −4.06, slope −0.002,
  ICI 0.374); R2; transported threshold sensitivity −0.358 and specificity −0.262 (both CIs < 0); EM estimated target
  prevalence 0.414 vs observed 0.156 (correction ineffective, ICI 0.372); oracle rejected (slope −0.002). A-secondary
  Girija eye → Eyes-Defy: 0.754 → 0.786, Δ +0.032 (−0.030 to +0.091) INDETERMINATE; calibration fails (slope 0.092);
  R4; within India alone the target AUROC was 0.504 (pooled AUROC carries region signal); EM over-corrected (0.871 vs
  0.422). B Collings: Δ −0.007 (−0.072 to +0.057) INDETERMINATE, calibration fails (calibration-in-the-large 3.91,
  slope 0.42, ICI 0.32 vs 0.07); R4 as predicted by §6; out-of-sample threshold sensitivity −0.53 (−0.68 to −0.37);
  label-free alignment recovered ICI to 0.087 (mean-ratio) / 0.067 (quantile), median recovery 0.87 / 0.97 over 20
  splits. C (20 seeds): no condition shows R1; modal R2 in 16 of 32 conditions (colour perturbations), R3 in 14
  (gamma mild, JPEG, rotation, translation), R4 in 2. A7 (Claude Code): the first STEP 5 attempt ran two jobs
  concurrently against the Phase 11a RAM finding and both were stopped for low memory (§9 E1). Report:
  docs/phase_reports/phase12_claim1_v2.md; package: results/claim_1/v2/, README v2 section
- Status history: 2026-12-12 🔄 Phase 12; 2026-12-12 ✅ Phase 12

### D-134 ⏳ OPEN — Next: Claim 3 staged run (needs the PI's overlay check)
- Decided: 2026-12-12 · By: PI · Phase: 12 (recorded; nothing run)
- Earlier: D-124 (Phase 11b: worker counts, AC21)
- Now: per D-126: build and commit the §4.1 mask-scale chromatic sensitivity first (AC21), PI overlay check, then the
  staged run with 4 / 6 / 12 workers (Eyes-Defy / Girija palm / Girija eye), then the frozen analysis unchanged. The
  Claim 3 report must cite D-133 (cross-claim exposure)
- Why: D-126 order of work
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-12
- Outcome: pending
- Status history: 2026-12-12 ⏳ Phase 12

### D-133 ✅ DONE — Cross-claim exposure declared: Claim 1 v2 computes a labelled chromatic AUROC on the Eyes-Defy combined mask before the Claim 3 run
- Decided: 2026-12-12 · By: PI (on Claude Code declaration) · Phase: 12
- Earlier: Claim 3 registration (frozen `ccca847`) declared that no chromatic feature on the Eyes-Defy combined mask had
  been modelled; Phase 3 had extracted combined-mask chromatic features at mask resolution but never modelled them
- Now: Claim 1 v2 analysis A (registration §1, §4 A) fits chromatic models on the Eyes-Defy combined mask at native
  resolution (Hb < 12.5 label, nested L2 logistic) and reports their home and transferred AUROC BEFORE the Claim 3
  run. Claim 3 §6.3 reports chromatic informativeness on the same tissue (WHO sex-specific label, its own model). The
  Claim 3 analysis code is frozen and pushed at `9997ebc` (D-117), so the exposure cannot change it. The Claim 3 report
  must cite this entry
- Why: A3 (no quiet drift); pre-registration integrity across claims
- Supersedes: — · Superseded by: —
- Evidence: PI decision in planning chat, 2026-12-12; docs/claim1_registration_v2.md §1 ("Cross-claim exposure
  declared"); commit `3f458fa` (tag `claim1-v2-registration`)
- Outcome: declared; to be cited in the Claim 3 (Phase 11b) report. No Claim 3 file touched
- Status history: 2026-12-12 ✅ Phase 12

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
