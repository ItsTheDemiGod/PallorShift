<!-- CLAUDE.md section "Phase 4". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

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
