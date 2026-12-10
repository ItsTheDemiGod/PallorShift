<!-- CLAUDE.md section "Related work". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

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
