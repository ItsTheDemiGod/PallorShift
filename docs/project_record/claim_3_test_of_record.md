<!-- CLAUDE.md section "Claim 3 test of record". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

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
