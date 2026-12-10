<!-- CLAUDE.md section "Phase 3 findings". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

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
