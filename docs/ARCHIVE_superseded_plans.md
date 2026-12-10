<!-- Superseded plans (verbatim, do not act on). -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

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
