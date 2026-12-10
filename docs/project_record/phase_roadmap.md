<!-- CLAUDE.md section "Phase roadmap". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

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
