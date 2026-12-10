<!-- CLAUDE.md section "Related work and positioning". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## Related work and positioning (Phase 3, 2026-12-09; read from the public records, not the manuscript)

**Islomova, Nishanova and Qodirov, "Beyond Pooled Accuracy: Hospital-Level Validation of Smartphone Image-Based
Anaemia Screening in Pregnant Women" / "Does smartphone AI see anaemia or the hospital? Validation in pregnant women in
Uzbekistan" (manuscript under review).** Analysis plan and code: Zenodo 10.5281/zenodo.24528767 (v2, 25 Nov 2026;
code zip, two-hospital plan v2 with amendments 9.1-9.13, Eyes-Defy plan, code and output) and 10.5281/zenodo.24628403
(v3, 28 Nov 2026; four further two-hospital scripts). MIT code, CC BY 4.0 plan. Read in full on 2026-12-09, including
the zip; the manuscript itself is not public. Detail: `docs/phase_reports/phase3_repairs_and_diagnostics.md` section 0.
- **Study:** two Tashkent hospitals, pregnant women (site 1 n = 150, site 2 n = 74); models M0 (site only) to M4
  (history + colour) predicting Hb; primary metric AUROC (pooled, within each site), plus site-recognition AUROC and
  train-on-one-site/test-on-the-other as a supplementary analysis.
- **Metrics:** AUROC throughout; PR-AUC, sensitivity, specificity, PPV, NPV; Hb-regression MAE, RMSE, bias and limits
  of agreement. **Calibration of a risk score is not assessed in any form, in any file.** ("Kalibrovka" in their files
  means the colour calibration sheet.)
- **Null simulation (`69_simulyatsiya.py`):** 25 Gaussian features; site shifts feature 1 (site-recognition AUROC
  0.60-0.95), anaemia shifts feature 2 (true within-site AUROC 0.50-0.70), independently; prevalence gap 0-0.5. It
  measures pooled minus mean within-site AUROC, with and without per-site standardisation. Discrimination only.
- **Eyes-Defy use:** both cohorts, palpebral-mask colour features read FROM THE CUT-OUT PIXELS, WHO sex-specific
  label, repeated stratified 5-fold CV pooled and within site; no train-on-one-country/test-on-the-other. Site
  recognised from colour at AUROC 0.998; site label alone predicts anaemia at 0.766; pooled 0.867 vs within-Italy
  0.915 and within-India 0.651. Post hoc (labelled): Italy 1-31 is a separate batch holding 21 of 23 Italian anaemic
  patients (this project confirmed it independently in Phase 3).
- **Commitments:** pre-specified interpretation rules (site AUROC ≥ 0.80 and pooled clearly above within-site means
  the site-shortcut mechanism is confirmed); everything else in their code is labelled exploratory/post hoc. Their
  Eyes-Defy plan is dated 24 Nov 2026 but was deposited after the analysis (they say its date cannot be verified).

**Zenodo records of Islomova et al. (all three logged, Phase 8.2):** v1.0.0 10.5281/zenodo.24330157 (18 Nov 2026,
earlier record, first noted in the Phase 6 changelog but missing from this section until now); v2
10.5281/zenodo.24528767 (25 Nov 2026); v3 10.5281/zenodo.24628403 (28 Nov 2026). The manuscript is still under review.

**Ramos-Soto O, Ramos-Frutos J, Perez-Zarate E, Oliva D, Mousavirad SJ, Balderas-Mata SE. Non-invasive anemia
detection from conjunctiva and sclera images using vision transformer with attention map explainability. *Sci Rep.*
2025;15:44142. doi:10.1038/s41598-025-32343-w** (PubMed 41419564; full text read from PMC12717107, 2026-12-09).
- Data: Eyes-Defy, 217 images (126 no anaemia / 91 anaemia, which matches this project's 41.9%), Italy and India
  merged.
- **They augment BEFORE splitting.** Horizontal and vertical flips expand the set to 651, and 20% of the augmented set
  (55 + 76 = 131) is the test set. That is the augment-then-split design this project measured at +0.069 AUROC for
  a linear colour model on Girija (Phase 3 Exp. 2). The size does not transfer to their ViT, which can memorise more.
  Their reported accuracy is 98.47%.
- No calibration.
- Their limitations section states that no other public conjunctiva-sclera dataset with clinical Hb exists, which
  corroborates our scarcity claim (dataset registry).

**Wemyss TA et al. 2025 (COMPETING / ADJACENT work; NOT READ; D-016).** Two records, both verified as metadata only in
`docs/prior_art_v1.md`: V45, "Diagnosing anaemia via smartphone colorimetry of the eye in a population of pregnant
women", *Physiol Meas* 2025, doi:10.1088/1361-6579/adab4d; V46, "Pitfalls in Using Pallor of the Eye to Detect Anaemia
with Digital Cameras", *Annu Int Conf IEEE EMBS* 2025, doi:10.1109/EMBC58623.2025.11253991. V46 bears directly on the
chromatic half of Claim 3. **Must be read before any Claim 3 text is written.**
*2026-12-10 (Phase 8.6, D-085):* V46 READ by the PI; reclassified as MOTIVATION for Claim 3 (physiological confounding
of redness by vessel structure, Monte Carlo simulation, sclera), not competing work. Requirement closed. V45 not read.

**Contrary evidence (not competing work; D-016).**
- Rahat SRUI, Shaikh MH, Sorna IJ, Mahajan M. Calibration failure and limited-label recalibration of retinal image
  classifiers under dataset shift. *Discover Artificial Intelligence* 2026;6:1549. doi:10.1007/s44163-026-02520-5 (full
  text read, Phase 7.1, `docs/source_verification_v1.md`). Internal AUC 0.997 fell to 0.665 externally: ranking broke
  together with calibration. This is evidence against Claim 1's strong form (calibration fails while discrimination
  holds), consistent with this project's own failed prediction (D-010). Retinal, not anaemia, so not competing work.

**Positioning, stated honestly.**
- **They show** that pooled multi-site AUROC is inflated by site signatures plus prevalence differences and conceals
  near-chance within-site discrimination. That is the "pooled accuracy conceals site-level failure" point, and it is
  theirs, on real data. This project's Phase 5 observation that pooled evaluation hides per-stratum failure by
  aggregation is the same genre (for calibration), and must cite them.
- **This project's Claim 1 is different and, in one specific sense, stronger:** discrimination metrics are
  structurally blind to calibration failure EVEN WHEN COMPUTED PER SITE, because AUROC is invariant to any strictly
  increasing transformation of the scores (Phase 4: bit-identical AUROC under monotone distortion while ECE rose to
  0.205). A per-site AUROC analysis like theirs cannot see an intercept or slope failure under transfer, which is what
  determines triage at a threshold. They report no calibration, so nothing they show contradicts or pre-empts Claim 1.
- **But the stronger statement is, today, mathematical and synthetic.** (Update, Phase 4 (perturbation): the first
  real-data results exist, and they WEAKEN it. On real images, strong colour shift broke AUROC too; the India → Italy
  pilot recovered the prior-shift intercept but had no source discrimination.) Phase 3 wording follows: this project
  had NO calibration result on real data yet. Until the India ↔ Italy pilot (or LODO) is run, the overlap is: same public dataset, same
  colour-feature family, same India/Italy split, and the same Italy batch problem, found by them first.
- **Not novel here:** dataset-artefact shortcut demonstrations (theirs: site and batch; this project's Phase 3: crop
  fill) and the Italy 1-31 batch. **Novel here:** calibration under transfer, the attribution decomposition
  (prior/intercept vs slope vs residual), the label-definition audit (Claim 2), and the protocol-leakage measurement.
- Any manuscript must cite them for the site-shortcut and batch findings, and differentiate on calibration and
  transfer.
