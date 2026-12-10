<!-- CLAUDE.md section "Claim 1b decomposition: validated formulas and C1-C9 verdicts". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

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
