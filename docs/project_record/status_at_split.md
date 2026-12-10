<!-- STATUS BOARD and PHASE CHECKLIST as they stood at the split (CLAUDE.md keeps the live versions). -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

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
