<!-- CLAUDE.md section "The three claims under test". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## The three claims under test

- **Claim 1: calibration transfers worse than discrimination.** Calibration transfers across sites and strata worse than
  discrimination does, and this has never been measured in this field. Almost all published work reports AUC, accuracy or
  sensitivity. Calibration is what a screening programme actually needs, because it determines triage decisions under
  scarce resources.
  *PI decision on C1 (recorded 2026-12-09, Phase 6), verbatim:* "Claim 1 is NOT reformulated. It stands as
  pre-registered and is reported as tested, with the prior-shift axis confirmed and the strong-chromatic-shift
  prediction failed. A new Claim 1b is ADDED alongside it (regime boundary), to be registered as data-derived and
  tested on perturbation types outside the frozen Phase 4 battery."
  *Prior art (Phase 6, `docs/prior_art_v1.md`):* the general proposition is ESTABLISHED in clinical prediction
  (Davis 2017 JAMIA; Steyerberg & Vergouwe 2014 ABCD; Van Calster 2016/2019) and was restated for medical imaging in
  2026 (arXiv 2609.05140, 2608.22059). Claim 1's remaining novelty is the first measurement of calibration under
  transfer in surface-image anaemia screening (0 of 26 full-text studies screened assess it), not the concept.
  *Idea 5a scope (recorded 2026-12-09, Phase 7.1; correction 5):* the ECE evidential-bounds work (Phase 13) is
  SCOPED DOWN to an audit tool for published anaemia ECE claims (what true miscalibration a reported ECE, n, binning
  and prevalence are consistent with). It is not a general contribution to calibration-error theory, whose bias and
  consistency results are prior art (Kumar 2019, Roelofs 2022, Błasiok 2023, TCE UAI 2023, Berta 2026).
- **Claim 1b: score-displacement decomposition predicts which metric fails (REGISTERED 2026-12-09, Phase 7;
  UNTESTED; DATA-DERIVED).** Wording of record (`docs/prior_art_v2_decomposition.md` S7):
  > For a frozen linear model applied to paired clean and perturbed versions of the same images, write the per-image
  > logit displacement as Δ = α + β·s + ε (least squares on the clean logit s, computed without outcome labels), and let
  > γ̂ = Var(ε) / σ²_w, where σ²_w is the pooled within-class variance of s on the labelled clean set. Then, for
  > perturbation types and magnitudes not used to derive this claim: (P1) the change in AUROC is predicted by the
  > binormal noise relation of Jung et al. (Theorem 4.1) evaluated at the clean AUROC and γ̂; (P2) the post-shift
  > calibration slope and intercept (joint logistic recalibration) are predicted by b ≈ 1/(1 + β), attenuated by γ̂,
  > and a ≈ −α/(1 + β); (P3) a perturbation is classified in advance as calibration-only (γ̂ below a pre-registered
  > threshold, with 1 + β > 0) or ranking-degrading (γ̂ above it), and the classification agrees with the observed
  > paired-bootstrap ΔAUROC CI (containing 0 vs excluding 0) at a pre-registered rate.
  **The regime boundary was derived from Phase 4 (perturbation) data, post hoc: Phase 4 results and any retrospective
  fit to them (Phase 8) are NOT confirmatory evidence.** Confirmatory test = Phase 10, on Eyes-Defy, perturbation types
  OUTSIDE the frozen Phase 4 battery, with thresholds, tolerances and types fixed in a registration document before any
  out-of-battery computation (Girija diagnostic replication only, B6). Needs PAIRED images: a stress-test tool, not a
  deployment monitor; natural-shift data (Phase 9) can test only distribution-level implications.
  Prior art (Phase 7 verdict ADJACENT, close to TAKEN on its quantitative core): the AUROC mapping is Jung et al. 2017
  Thm 4.1 (arXiv 1702.04690); case-mix vs coefficients is Vergouwe 2010 / Nieboer 2016; both regimes are Ovadia 2019 /
  CRS-Bench 2026; label-free calibration-only repair is Roschewitz 2023. What is ours is the paired per-image
  decomposition used to classify a shift in advance and predict ΔAUROC and (a, b) jointly. (Supersedes the Phase 6
  placeholder, whose Spearman-rho candidate is dropped.)
  **Attribution (recorded 2026-12-09, Phase 7.1; correction 3):** the mapping from residual-to-signal ratio to AUROC
  change is Jung et al. 2017, Theorem 4.1 (arXiv 1702.04690): CITED, NOT CLAIMED. The case-mix versus coefficient
  framing is Vergouwe et al. 2010 and Nieboer et al. 2016: cited, not claimed. AUROC invariance to strictly monotone
  score maps is textbook: cited, not claimed. Our delta is only the paired per-image decomposition that classifies a
  shift in advance and predicts ΔAUROC, calibration intercept and calibration slope jointly.
  **Erratum (Phase 7.1, before any test; A7):** Jung's theorem applies to s' = α + (1+β)s + ε only after rescaling,
  so P1 must be evaluated at γ_eff = γ̂/(1+β)², not γ̂ (identical only when β = 0). Under the same binormal assumptions
  P2 becomes b = 1/((1+β)(1+γ_eff)) and a = μ̄·γ_eff/(1+γ_eff) − α·b, with μ̄ the mean of the class-conditional clean
  logit means. The registered wording above is left as registered; the amended wording goes into the Phase 10
  registration document for PI approval. Jung verdict: APPLIES WITH CONDITIONS C1-C9
  (`docs/source_verification_v1.md` S1.5), all checked by Phase 8 on derivation data. Open question for the PI: in a
  paired stress test the perturbed images carry the clean labels, so "label-free" buys mechanism and variance
  reduction, not access to an unobservable quantity.
- **Claim 2: the label instrument is part of the domain.** Shift in anaemia screening decomposes into three components that
  the literature treats as one:
  - *covariate shift*: skin tone, device, lighting, operator;
  - *label shift*: capillary HemoCue vs venous HemoCue vs venous lab analyser;
  - *concept shift*: aetiology mix, altitude, and whether an imported haemoglobin threshold means the same thing in this
    population.
  *Method of record for idea 5b (recorded 2026-12-09, Phase 7.1; correction 4):* site/batch confounding of the score is
  tested with Spisak's partial confounder test (GigaScience 2022, doi 10.1093/gigascience/giac082; `mlconfound`):
  H0 ŷ ⊥ c | y, statistic R² between model output and confounder, conditional permutations from Q(c|y) (mnlogit for a
  categorical c, saturated for binary y and categorical site). NOT a statistic of our own, and its R² is reported as
  Spisak's test statistic, never relabelled as a "share of score variance due to site".
- **Claim 3: chromatic features carry the shift; structural features carry the physiology.** Testable by building matched
  chromatic-only, structural-only and combined models and comparing their degradation across shift axes.
  *Revised framing (Phase 5b):* Hong et al. argued from principle that structural features are more robust than
  chromatic ones to lighting, device and format, and never measured it. This project measures it, using data with
  recorded skin tone, three device models, logged light intensity, and within-person indoor and outdoor repeat
  captures. Additionally, the component structural features protect (the calibration slope) is the less clinically
  costly one at screening thresholds, while the intercept component driven by local prevalence and label definition
  dominates the harm. Note that Hong et al. excluded shape features, so geometric and morphological features remain
  entirely unexamined in this literature.
  *2026-12-10 (Phase 9, D-099): the test of record is now `docs/claim3_registration_v2.md`, frozen at `ccca847`
  (tag `claim3-v2-registration`).*
  *2026-12-10 (D-068): the test design below is SUPERSEDED by the PI's redesign (2×2 feature family × shift family,
  crossover prediction, informativeness check, real shifts); the v2 registration is the next phase. Kept as the record.*
  *Test of record (settled Phase 5b):* the difference in |slope − 1| between the blocks, `d_slope_departure` =
  |b_chrom − 1| − |b_struct − 1|, from `shift.block_robustness_test(..., group_col=participant, resample_target=True,
  n_boot=1000)` (both blocks refitted on participant-level resamples of the training strata, target resampled too).
  Benjamini-Hochberg q = 0.05 per shift axis, across that axis's tested strata. See "Claim 3 test of record" below and
  `docs/analysis_plan_v1.md`. The Phase 5 fixed-model `paired_calibration_difference_test` must NOT be used as Claim 3
  evidence. Phase 5b caveat: the within-
  person indoor/outdoor repeats are few (5,869 rows for 5,782 people, i.e. about 87 extra captures), far too few for a
  calibration test; they support a label-free within-person FEATURE-stability analysis instead (analysis plan v1).
  *Invariance stratification (recorded 2026-12-09, Phase 7.1; THREE tiers; proof in
  `docs/source_verification_v1.md` S4):*
  - **Tier 1:** order-based topological features (total pair counts, essential-class counts, rank-indexed Betti
    curves, pairing/location) on a SINGLE channel, on unsmoothed, unresampled pixels; plus purely geometric mask
    features. Invariant to strictly increasing per-channel maps (gain, exposure, per-channel gamma), up to
    quantisation and clipping.
  - **Tier 2:** persistence-valued features (lifetimes, total persistence, entropy, landscapes) and normalised or ratio
    representations (normalised lifetimes, chromaticity, neighbour colour ratios). Partially invariant: only to a
    sub-group (affine maps; common intensity scaling; diagonal gains in linear RGB), otherwise drift bounded by the
    bottleneck stability theorem.
  - **Tier 3:** grayscale intensity texture (GLCM etc.) and any feature computed after a colour-weighted channel
    combination, or after smoothing or resampling of a non-affinely mapped image. Not invariant.
  - Persistence LIFETIMES are not invariant to monotone maps (a lifetime is a difference of filtration values);
    counts at a fixed intensity or above a fixed persistence are not invariant either.
  - **The tier of every structural feature, and the perturbation group it is claimed invariant to, must be
    pre-specified before Phase 11 computes anything.** Colour-invariance theory (Geusebroek 2001; Gevers & Smeulders
    1999, read in full) is a prior, not a guarantee: its conditions (opaque material, linear sensor response,
    narrow-band sensors) are not met by conjunctival phone JPEGs. Kim 2019's TDA robustness concerned geometric and
    noise perturbations only, not photometric ones.
