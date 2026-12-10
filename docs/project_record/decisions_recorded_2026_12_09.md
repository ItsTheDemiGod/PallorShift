<!-- CLAUDE.md section "Decisions recorded 2026-12-09". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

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
