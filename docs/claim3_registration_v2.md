# Claim 3: registration v2 (chromatic vs structural feature stability, crossed design), Phase 9

**Registered 2026-12-10. Committed, tagged `claim3-v2-registration` and pushed BEFORE any chromatic or structural
feature is computed on any real image for Claim 3.** Nothing in this document may be changed after that commit. Any
departure goes into §14 as a dated entry; the body is not edited. If any part proves unworkable, the analysis stops
and the decision goes to the principal investigator.

**Declared context (A3).** Written after: the Phase 3/4 chromatic features were extracted on Eyes-Defy (palpebral
mask) and Girija eye, and Phase 4 fitted chromatic models on them; Phase 8.5/8.6 audited Girija palm and eye (image
sizes, duplicates, compression) and Collings (device means and Spearman, post hoc). No structural feature has ever
been computed on any real image in this project, and no chromatic feature has been computed on Girija palm or on the
Eyes-Defy combined mask. The one real-data number used to anchor a perturbation (the Collings device-mean ratio,
§5.1) was already visible as a Phase 8.6 descriptive aggregate (30.74 / 18.79); it is recomputed under §10 after the
freeze.

## 1. Claim wording (unchanged)

> Chromatic and structural features differ in stability under acquisition shift.

Only the test design changed (D-068: 2×2 feature family × shift family, crossover prediction, informativeness
pairing, real shifts as support; D-081: synthetic perturbation chains with ICC as the primary analysis), with PI
approval under C1. The earlier test of record (`d_slope_departure`, D-024) is superseded and not used.

## 2. Hypotheses

- **H3-X (primary, crossover).** At each primary site, with
  Δ = median ICC(A,1) over structural features − median ICC(A,1) over chromatic features (§6.2):
  Δ_photo > 0 under the photometric family, and Δ_res < 0 under the resolution/compression family.
- **H3-T1 (positive control).** Tier 1 structural features have ICC(A,1) ≥ 0.99 under strictly monotone
  per-channel photometric maps of the channel they are computed on (exposure and gamma act strictly monotonically on
  each encoded channel before 8-bit rounding; white balance leaves the green channel unchanged, §5.1). Any shortfall
  is the measured cost of 8-bit rounding and clipping (the four conditions of `docs/source_verification_v1.md` S4.1).
  Because Tier 1 invariance under these maps is a theorem, Tier 1 is **EXCLUDED from the photometric arm of H3-X**
  and **INCLUDED in the resolution arm**. By the same logic, every green-channel structural feature is excluded from
  the white-balance member of the photometric arm (the perturbation does not change the green channel; §5.1).
- **H3-I (informativeness, co-primary reporting requirement).** Every robustness result is reported together with
  the informativeness of the same features (§6.3). Stability is never reported alone.
- **H3-S (secondary; from Wemyss et al. 2025, V46, D-085).** Chromatic features become more informative when
  structural features are added: nested cross-validated AUROC of chromatic-only vs chromatic + structural on
  Eyes-Defy (§6.5).

## 3. Data and exclusions (D-094, D-095)

- **Eyes-Defy conjunctiva (PRIMARY).** All participants with a repaired combined (palpebral + forniceal) mask
  (Phase 3: 212 combined masks, all usable; the 6 without one are the documented "forniceal not visible" cases).
  Robustness (no labels): all with a combined mask. Informativeness: those with lab Hb; label of record = WHO
  sex-specific (`y_who_sex_specific`, analysis plan v2 §3). Italy is a single cohort (D-009); every Eyes-Defy result
  is repeated in the pre-defined sensitivity analysis stratified at the Italy 1-31 / 32-123 discontinuity
  (amendment v2.1).
  - *Declared change from Phase 4 (A3):* Phase 4 read chromatic features from the palpebral mask (218). Claim 3 uses
    the combined mask for BOTH families so that they read the same tissue (prompt specification).
- **Girija palm (PRIMARY).** Phase 8.6 exclusion manifest applied (`data/interim/phase8_6_exclusion_manifest_girija_palm.csv`):
  2,680 images, 1,368 participants (1,312 with both palms). Rows are images; every bootstrap resamples participants
  (both palms together). Label for the relative informativeness check only: CSV class (Hb < 12.5).
- **Girija eye (SECONDARY; reported, not part of the H3-X verdict).** Phase 8.6 manifest: 2,728 images, 1,370
  participants. Same label rule.
- **Mandatory caveat** beside every Girija informativeness result, verbatim (D-095): "H-DEF supported by the
  pre-registered rule, but resting mainly on P1 (whole-number heaping); class = probable donor-deferral label at Hb
  <12.5; continuous Hb unusable."
- **Yakimov: not used** (D-087, D-097). Collings: §10 only (no images).
- **Participant flow** is reported per site: in the release → after manifests → with a readable image → with all
  features extracted at every evaluated level (counts of extraction failures per feature and level). A feature that is
  undefined (NaN) for > 5% of images at a site at any evaluated level is dropped from that site's family summaries
  and listed; otherwise NaN images are dropped for that feature only.

## 4. Features (frozen lists; the build phase implements exactly these)

### 4.1 Chromatic (frozen, unchanged)

The 191 features of `src/pallorshift/features/chromatic.py` (frozen at `3a8b87e`, amendment v2.1), `chr_n_pixels`
excluded. Read from the source photograph inside the tissue region (B8), exclusion of black and clipped pixels as in
the extractor.
- **Pixel scale (declared, A3):** at NATIVE resolution, on exactly the same pixels as the structural features (the
  combined mask nearest-neighbour upsampled to the EXIF-oriented native photo for Eyes-Defy). Phase 3/4 read
  Eyes-Defy colour after box-resampling the photo to mask size; that would read chromatic features at about 1/4 of the
  structural resolution and blunt the resolution arm for chromatic features only. Descriptive sensitivity: the
  Eyes-Defy chromatic ICCs recomputed at mask scale (Phase 3 pipeline). The feature definitions are unchanged.

### 4.2 Structural: common settings

- **Channel:** a SINGLE channel, sRGB green as delivered (uint8, no linearisation). Why: haemoglobin absorbs most
  strongly in the green band, so vessels and pallor contrast are highest there; and any channel combination would put
  a feature in Tier 3 (S4.4: per-channel monotone maps do not preserve order on a weighted sum). The only exception is
  the named grayscale (luminance) Tier 3 features: Y = 0.2125 R + 0.7154 G + 0.0721 B (`skimage.color.rgb2gray`),
  scaled to [0, 255].
- **Tissue region R** at native resolution: Eyes-Defy = combined mask, nearest-upsampled to the oriented photo;
  Girija palm = the whole crop (no fill, Phase 8.5); Girija eye = `repairs.girija_tissue_mask` (non-fill pixels,
  eroded 2 px). No smoothing or resampling of the image before any Tier 1/2 feature.
- **Filtration:** sublevel-set cubical filtration of G on R (pixels are top-dimensional cells; lower-star
  extension), pixels outside R set to +∞ so they never enter. Vessels are dark in green, so H0 classes are dark
  components (vessel segments, pits) and H1 classes are dark loops enclosing brighter regions. Finite pairs only for
  lifetime statistics; essential classes are excluded (they describe the region's topology, which no image
  perturbation changes). A pair is "positive" if death > birth.
- **Rank transform:** q(v) = empirical CDF of G over R (mid-ranks for ties, scaled to [0, 1]). A strictly increasing
  map leaves q unchanged, so quantities in q units are Tier 1.
- **Libraries (installed and pinned in the build phase, not now):** `gudhi` (CubicalComplex) for persistence;
  `scikit-image` 0.26.0 (graycomatrix/graycoprops, local_binary_pattern, frangi, skeletonize, filters.threshold_otsu,
  rgb2gray, gaussian); `scipy.ndimage` (distance transform, convolution); `Pillow` (resampling, JPEG).
- **No mask-geometry features.** Purely geometric mask features (area, perimeter, solidity) are Tier 1 in S4.5, but
  no perturbation in §5 changes the mask, so their ICC is 1 by construction in both arms. They would inflate the
  structural median without measuring anything and are not part of the family.

### 4.3 Tier 1 (order-based, single channel, threshold-free): 24 features

For d ∈ {0, 1} (H0, H1), 12 each:

| Name | Definition |
|---|---|
| `st1_h{d}_npairs` | number of positive finite pairs |
| `st1_h{d}_density` | npairs per 10^4 pixels of R (R is fixed under every perturbation) |
| `st1_h{d}_birthq_med` | median of q(birth) over positive pairs |
| `st1_h{d}_deathq_med` | median of q(death) |
| `st1_h{d}_rlife_med` | median rank-lifetime q(death) − q(birth) |
| `st1_h{d}_rlife_iqr` | IQR of rank-lifetimes |
| `st1_h{d}_rlife_max` | maximum rank-lifetime |
| `st1_h{d}_betti_q{10,25,50,75,90}` | number of classes alive at rank level q (born at q(b) ≤ q < q(d)), 5 features |

Invariance group claimed: all strictly increasing maps of G (exposure, gamma on the encoded channel), up to 8-bit
rounding and clipping; the identity under white balance (G unchanged).

### 4.4 Tier 2 (persistence-valued, normalised, interpolated order statistics): 20 features

For d ∈ {0, 1}, 8 each, lifetimes ℓ = death − birth in G units over positive finite pairs:

| Name | Definition | Invariance group |
|---|---|---|
| `st2_h{d}_life_mean` | mean ℓ | none exact; drift ≤ 2 · sup over t of abs(φ(t) − t) (stability) |
| `st2_h{d}_life_med` | median ℓ | as above |
| `st2_h{d}_life_max` | max ℓ | as above |
| `st2_h{d}_totpers` | Σ ℓ | as above |
| `st2_h{d}_entropy` | −Σ (ℓ/L) log2(ℓ/L), L = Σ ℓ | positive scaling of ℓ, hence positive affine maps of G |
| `st2_h{d}_life_mean_iqr` | mean ℓ / IQR(G over R) | positive affine maps of G |
| `st2_h{d}_life_max_iqr` | max ℓ / IQR(G over R) | positive affine maps of G |
| `st2_h{d}_totpers_area_iqr` | Σ ℓ / (area(R) · IQR(G over R)) | positive affine maps of G |

LBP on green, 4 features: `st2_lbp_g_r{1,3}_{entropy,energy}` = Shannon entropy (bits) and energy (sum of squared
fractions) of the 10-bin histogram of uniform rotation-invariant LBP codes (`local_binary_pattern(G, P=8, R,
method="uniform")`, R ∈ {1, 3}) over pixels of R whose whole neighbourhood lies in R. **Tier 2, reason:** LBP compares
each neighbour with the centre (g_p ≥ g_c), which a strictly increasing map preserves; but skimage samples off-grid
neighbours (the diagonals at R = 1, most neighbours at R = 3) by bilinear interpolation, an average, which commutes
only with positive affine maps (S4.4). Invariance group: positive affine maps of G.

**Optics caveat (Wemyss et al. 2025, V46; D-085), stated as required:** vessel depth and diameter change intensity
contrast without changing visible geometry, so lifetimes (contrast) depend on the same optics that drive chromatic
features. Tier 2 features are therefore NOT independent of the physics behind the chromatic family; a Tier 2 result
cannot be read as "structure without colour".

### 4.5 Tier 3 (not invariant): 29 features

| Name | Definition | Tier 3 because |
|---|---|---|
| `st3_glcm_{g,y}_d{1,4}_{contrast,homogeneity,energy,correlation}` (16) | GLCM of the channel quantised to 32 equal-width levels over 0-255; distances 1 and 4 px, angles 0/45/90/135°, symmetric, normed, averaged over angles; pixels outside R mapped to a 33rd level whose row and column are removed before normalising | depends on intensity differences and fixed bin edges |
| `st3_lbp_y_r{1,3}_{entropy,energy}` (4) | as the green LBP (§4.4) on luminance Y | Y combines channels (S4.4) |
| `st3_fo_y_{mean,sd,skew,kurt,p05,p95}` (6) | first-order statistics of Y over R (definitions as in `chromatic._summ`) | intensity, channel combination |
| `st3_frangi_density` | share of R classified vessel: `frangi(G, sigmas=(1, 2, 4, 8), black_ridges=True, beta=0.5, gamma=None)` within R, thresholded by Otsu on the vesselness of R | Hessian at scale σ smooths the image; the Otsu threshold and the default gamma depend on intensity |
| `st3_frangi_width` | 2 × mean Euclidean distance transform of the vessel mask, sampled on its skeleton (px) | as above |
| `st3_frangi_branch` | skeleton pixels with ≥ 3 skeleton 8-neighbours, per 10^4 pixels of R | as above |

- **Declared deviation from the prompt (A3):** first-order statistics of the GREEN channel are NOT included in the
  structural family: `chr_rgb_g_{mean, sd, median, skew, kurt, p05, ..., p95}` are already frozen chromatic features,
  so including them would put the same quantity in both families. First-order statistics of luminance are included
  as asked; they are intensity, not structure, and are flagged in every Tier 3 table.
- **Totals:** Tier 1 = 24, Tier 2 = 20, Tier 3 = 29; structural family = **73** (the precision simulation used a
  placeholder 60, §8). Green-channel structural features: 24 + 20 + 11 (GLCM g 8, Frangi 3) = 55; luminance: 18.

## 5. Perturbations

All perturbations act on the native-resolution oriented photograph (uint8 sRGB); the tissue region R is unchanged.
Both families are then extracted from the perturbed image. Mapping to D-068: white balance = colour temperature
(Planckian kelvin shift); "resampling" = downsample-then-upsample.

### 5.1 Photometric family (existing `perturbations.py`)

| Member | Function | Notes |
|---|---|---|
| white balance | `white_balance(m = kelvin shift)` | von Kries gains in linear sRGB normalised to **G = 1**: the green channel is returned unchanged (up to the exact 8-bit round trip), so every green-channel structural feature is invariant to it by construction (H3-T1; excluded from this member's H3-X contrast, §2) |
| exposure | `exposure(m = EV)` | linear gain 2^m; strictly increasing on each encoded channel before rounding/clipping |
| gamma | `gamma(m = log2 exponent)` | v → v^(2^m) on encoded values; strictly increasing |

**Anchoring (calibrated in the build phase on Eyes-Defy clean tissue only; no labels, no structural features):**
- r = Collings device-mean ratio, mean palpebral EI(iPhone 5S) / mean EI(LX5), from §10(i) (direction LX5 →
  iPhone, r > 1). Collings' EI is a scaled log(R) − log(G) ("EI = log(S_red) − log(S_green)", ImageJ log), and the
  frozen `chr_idx_erythema` is log10 R − log10 G: both are proportional to ln(R/G), so a ratio carries over.
- **Strong** = the magnitude at which the mean `chr_idx_erythema` over Eyes-Defy clean tissue (combined mask,
  native pixels, all participants with a combined mask) is multiplied by r. Solved by bisection on the participant
  mean of per-image EI to |achieved/target − 1| ≤ 0.005, within the valid ranges: white balance shift such that
  1667 ≤ 6504 + m ≤ 25000 K (warmer direction, m < 0); gamma m ∈ [0, 3]; exposure m ∈ [−3, 3].
- **Fallback:** if r cannot be produced by §10, or a member cannot reach r inside its range, that member's strong
  level = its Phase 4 dataset-scale magnitude (`phase4p_magnitude_calibration.csv`, `eyes_defy_to_girija`: white
  balance +1300.5 K, exposure +0.4413 EV, gamma −0.3262). **Expected in advance:** exposure is a common gain in linear
  light, which leaves R/G almost unchanged after encoding, so exposure will almost certainly fall back.
- **Mild / moderate** = 1/3 and 2/3 of the strong level's log-gain: EV for exposure; log2 exponent for gamma; for
  white balance, the kelvin shift at which ln(g_R / g_B) is 1/3 and 2/3 of the strong level's.
- The same magnitudes are applied unchanged to Girija palm and eye.

### 5.2 Resolution / compression family

| Member | Mild / moderate / strong | Implementation |
|---|---|---|
| Gaussian blur | σ = 0.5 / 1.5 / 3.5 px | `skimage.filters.gaussian(img, sigma, channel_axis=-1, preserve_range=True)`, rounded and clipped to uint8; σ = (k − 1)/2 for k = 2, 4, 8, the anti-aliasing σ of a k-fold downsample |
| downsample-then-upsample | k = 2 / 4 / 8 | down by `PIL.Image.resize(..., BOX)` to (⌈W/k⌉, ⌈H/k⌉) (area averaging, like sensor binning), up by `Image.BICUBIC` to (W, H) |
| JPEG re-compression | quality 90 / 75 / 50 | existing `jpeg(m = 100 − quality)`, 4:2:0 |

- **Floor:** no perturbation may take the tissue short side below 64 px. Applied per image to the downsampling
  member: an image with (median-box tissue short side) / k < 64 is excluded from that level and counted; a level is
  not evaluated at a site if > 10% of its images fail. Check from the Phase 8.5 gate (`phase8_5_resolution_gate.csv`):
  Eyes-Defy native short side median 1,329, p10 1,024 → at k = 8: 166 / 128 (passes); Girija palm 1,061 / 823 → 133 /
  103 (passes). Girija eye 273 / 175 → k = 4 gives p10 44 and k = 8 median 34, so on the SECONDARY site only k = 2 is
  expected to be evaluable (declared now).
- **Anchoring premises checked (A3, declared):** the prompt's "factor 8 approximates the Eyes-Defy native vs
  Girija-eye tissue-scale ratio" does not hold on the box measure: 1,329 / 273 = 4.9 (on post hoc tissue thickness
  1,329 / 130 ≈ 10). k = 4 and 8 bracket it. "Quality 75 matches the estimated Girija compression level" holds for
  Girija NAILS (q ≈ 75, Phase 8.5), an excluded site; Girija palm and eye are q ≈ 95. The levels are kept as
  specified; these are the stated anchors' real values.
- **Seeds:** every perturbation here is deterministic (the `seed` argument is unused by these members); bootstraps
  and folds use seed 42 (`config.RANDOM_SEED`).

## 6. Metrics

### 6.1 Robustness per feature

- **ICC(A,1)** (absolute agreement, PRIMARY; detects level shifts, which break calibration) and **ICC(C,1)**
  (consistency, SECONDARY; detects ranking change), between clean and perturbed values across images at a site,
  two-way model, single measurement (McGraw & Wong 1996; `evaluation/device_agreement.py`, which reproduces Shrout &
  Fleiss 1979 Table 2: ICC(2,1) = 0.29, ICC(3,1) = 0.71).
- 95% CI: participant-cluster percentile bootstrap, B = 2,000, seed 42.
- **Class (Zwanenburg et al. 2019, Sci Rep 9:614):** robust if the ICC(A,1) lower CI ≥ 0.90; non-robust if the upper
  CI < 0.90; indeterminate otherwise.

### 6.2 Family summary and the contrast

- Per site, perturbation member, level and family (and per tier): median ICC(A,1), share robust / indeterminate /
  non-robust.
- For one member: Δ_member = median ICC(A,1) over the eligible structural features − median over the chromatic
  features. Eligible structural features: photometric arm = Tier 2 + Tier 3, minus green-channel features for white
  balance (that member's structural set is the 18 luminance features); resolution arm = all tiers.
- **Δ_photo** = mean of Δ_member over white balance, exposure and gamma; **Δ_res** = mean over blur, downsampling
  and JPEG, at the same level. Per-member Δ values are always reported beside them.
- CI: participant-cluster percentile bootstrap, B = 2,000, seed 42; each resample recomputes every ICC of every
  member and family on the same participants (paired).

### 6.3 Informativeness (H3-I)

- Per feature: univariate clean-image AUROC, reported as |AUROC − 0.5|, with participant bootstrap CI.
- Per family (chromatic, structural, and structural by tier): nested cross-validated L2-logistic AUROC. Outer folds:
  Eyes-Defy = Phase 2 fold of record (`splits/eyes_defy_folds.csv`); Girija = `StratifiedGroupKFold(5, shuffle=True,
  random_state=42)` grouped by participant (palm and eye separately). Inner: 5-fold grid over C ∈ {10^-3, …, 10^2}
  (6 values) maximising AUROC. Pipeline: median imputer with indicator → standardisation → LogisticRegression(L2).
  AUROC of the pooled out-of-fold predictions, participant bootstrap CI (B = 2,000). For Girija, an image-level
  prediction is averaged to the participant before the AUROC.
- Eyes-Defy: label of record. Girija: RELATIVE only (chromatic vs structural on the same participants), with the
  D-095 caveat adjacent. No absolute Girija AUROC is interpreted as screening accuracy.

### 6.4 Matched-information sensitivity

H3-X repeated with each family restricted to its 10 most informative features (ranked by clean univariate
|AUROC − 0.5| at that site; Girija by the deferral label). ICC uses no labels, so the selection does not leak into
robustness. For white balance, the structural top-10 is drawn from the 18 luminance features.

### 6.5 Model-level secondary and H3-S

- Per family, for the clean-trained out-of-fold model (Eyes-Defy, §6.3 pipeline with the selected C), applied to
  perturbed images without refitting: ΔAUROC and joint calibration intercept / slope (`calibration_intercept_and_slope`)
  per member and level, paired participant bootstrap CIs. Descriptive; subject to hard constraint 7 (small ΔAUROC is
  not distinguishable from 0 at n ≈ 211).
- **H3-S:** nested CV AUROC of chromatic vs chromatic + structural (Eyes-Defy, same outer folds), paired bootstrap CI
  of the difference. Secondary; a CI containing 0 is INCONCLUSIVE with its width stated.

## 7. Decision rules (pre-specified, at the STRONG level of each family)

- **H3-X CONFIRMED:** the 95% CI of Δ_photo lies above 0 AND the CI of Δ_res lies below 0, on BOTH primary sites
  (Eyes-Defy conjunctiva, Girija palm). This is an intersection-union rule (all four must hold), so no multiplicity
  correction is applied.
- **PARTIALLY CONFIRMED:** both halves on one primary site, or one half on both sites; the report states which.
- **NOT CONFIRMED:** otherwise.
- Named outcomes, reported when they occur: **structural dominance** (Δ CI > 0 in both families), **chromatic
  dominance** (Δ CI < 0 in both families).
- All four Δ values (two arms × two primary sites) are reported at all three levels, with the secondary site and the
  §6.4 sensitivity, whatever the verdict (A5).
- A non-detection is INCONCLUSIVE when |Δ̂| is below the §8 MDE for that site, never "no difference" (A1).
- **H3-T1:** PASS if ICC(A,1) ≥ 0.99 for ≥ 95% of Tier 1 features under each photometric member and level at each
  site; otherwise the measured violation (which features, how far, attributable to rounding / clipping) is itself
  reported as a finding.

## 8. Precision (Step 2; synthetic only, `scripts/phase9_precision.py`, `results/tables/phase9_precision.csv`, figure `phase9_precision`)

Simulation: F_c = 191 chromatic, F_s = 60 structural features (placeholder; the frozen family has 73); clean and
perturbed values with known per-feature ICC (chromatic median 0.80, logit spread ±0.5; structural median 0.80 + Δ);
one shared factor per family with between-feature correlation ρ = 0.5 or 0.9; 500 replicates per cell, participant
bootstrap B = 1,000, seed 42. Statistic: Δ̂ = median ICC_struct − median ICC_chrom for ONE perturbation member.

| n | ρ | true Δ = 0: share CI excl. 0 | CI width at Δ = 0.05 | power Δ = 0.02 | 0.05 | 0.10 | 0.15 | MDE80 |
|---|---|---|---|---|---|---|---|---|
| 217 | 0.5 | 0.042 | 0.064 | 0.22 | 0.89 | 1.00 | 1.00 | **0.046** |
| 217 | 0.9 | 0.050 | 0.111 | 0.11 | 0.44 | 0.99 | 1.00 | **0.083** |
| 1,368 | 0.5 | 0.024 | 0.027 | 0.78 | 1.00 | 1.00 | 1.00 | **0.023** |
| 1,368 | 0.9 | 0.046 | 0.044 | 0.34 | 1.00 | 1.00 | 1.00 | **0.041** |

(Power = share of CIs entirely above 0; MC SE ≤ 0.022.)

**MDE of record:** Eyes-Defy (n = 212 robust-analysis participants) **Δ ≈ 0.05-0.08**; Girija palm (1,368
participants) **Δ ≈ 0.02-0.04**, the upper ends being the ρ = 0.9 (highly redundant features) case, which is the
realistic one for the chromatic family. Limits (B11): (i) the simulation has no level shift (ICC(A,1) = ICC(C,1)); a
level shift changes the ICC distribution in a direction we cannot predict; (ii) Eyes-Defy has 212, not 217,
participants with a combined mask (precision ~1% optimistic); (iii) Girija palm rows are images (two per participant
for 1,312), simulated as 1,368 single rows: the cluster bootstrap on real data will be about as wide or narrower;
(iv) Δ_photo and Δ_res average three members, which can only narrow the CI if members are not perfectly correlated;
(v) the structural median ICC distribution is a guess.

## 9. Supporting real-shift analyses (descriptive; not part of the H3-X verdict)

- **(a) Eyes-Defy India vs Italy.** Per family: within-class standardised mean differences (Hedges g per feature,
  within WHO class, reported as the median |g| per family and tier), and a domain-classifier AUROC (nested CV as
  §6.3 with country as the outcome; lower = more stable). Confounded by population, recruitment setting, prevalence
  and the Italy batch (R7); stated beside every number.
- **(b) Girija left vs right palm.** Per family and tier, ICC(A,1) between sides over the 1,312 participants with
  both palms. Natural within-person (between-side) variation, NOT a measurement-noise floor (Phase 8.5: no same-tissue
  repeats exist).
- **(c) Collings paired devices (chromatic only):** §10.

## 10. Collings analysis plan (run after the freeze, Phase 9 Step 5)

Data: `data/raw/collings/` (CC0; Dataverse doi:10.7910/DVN/L4MDKC); participants = the 94 rows of the participant
sheet with both palpebral EIs. Paper: Collings S, Thompson O, Hirst E, Goossens L, George A, Weinkove R.
Non-Invasive Detection of Anaemia Using Digital Photographs of the Conjunctiva. *PLoS ONE* 2016;11(4):e0153286,
doi:10.1371/journal.pone.0153286 (read 2026-12-10, journals.plos.org).

- **Anaemia definition:** "Forty percent of participants were anaemic, defined as haemoglobin < 110 g/L." A single
  cut-off for both sexes; the public dataset has no sex column, so a WHO sex-specific label cannot be built. The
  authors' own cut-off is used, so results are comparable with the paper; relative to WHO (women < 120, men < 130
  g/L), prevalence is lower (direction known, size unknown without sex).
- **EI:** "EI = log(S_red) − log(S_green)", ImageJ log (scaled to 0-255), each channel first standardised by
  200 / (mean brightness of the colour card's white square); palpebral region outlined by hand. LX5: raw (RW2),
  white-paper white balance. iPhone 5S: JPEG, automatic white balance. Ambient lighting, not controlled.
- **(i) Device agreement:** ICC(A,1), ICC(C,1), Spearman ρ, Bland-Altman (difference iPhone − LX5: mean bias, SD,
  95% limits of agreement bias ± 1.96 SD), and the ratio of device means r = mean EI(iPhone) / mean EI(LX5). CIs:
  participant percentile bootstrap, B = 2,000, seed 42, for every statistic (bias also with its t interval; LoA also
  with the Bland & Altman 1999 approximate SE √(3 s²/n)). **r is the §5.1 photometric anchor.**
- **(ii) Threshold transfer:** anaemia predicted when EI < t (paler = lower EI). t = the LX5 threshold maximising
  Youden's J over midpoints between consecutive distinct LX5 values; ties broken toward the highest sensitivity. t is
  applied unchanged to the iPhone EI. Sensitivity and specificity on each device with Wilson 95% CIs. The LX5 figures
  are apparent (t chosen on the same data) and labelled so. Descriptive companion: the iPhone's own Youden threshold.
- **(iii) Model transfer:** logistic regression anaemia ~ EI fitted on LX5 (unpenalised), applied unchanged to the
  iPhone EI. Joint calibration intercept and slope (`calibration_intercept_and_slope`) on each device (LX5 is
  in-sample: (0, 1) by construction of the MLE, reported as a check) and AUROC on each device; participant bootstrap
  CIs (B = 2,000; the LX5 model is refitted in each resample so the iPhone CIs include fitting uncertainty).
- **Declared:** Phase 8.6 already computed the device means, SDs and Spearman correlations post hoc (descriptive).
- **B11 limitations (stated beside the results):** n = 94; a haemato-oncology population (Wellington Blood and Cancer
  Centre); two devices of about 2013 vintage; one chromatic summary (EI), not the 191-feature family; no images; the
  two devices differ in optics, raw vs JPEG pipeline and white balance, so the EI shift is a whole-pipeline shift; the
  EI is colour-card standardised while our `chr_idx_erythema` is not, so applying r to our EI is an approximation.

## 11. Instrument validation BEFORE any real data (the Phase 8.1 lesson)

The build phase must pass, on SYNTHETIC images only, before any real image is opened for Claim 3:
- **Phantoms:** 50 uint8 RGB images, 512 × 512 (seed 42): background G ~ 150 with Gaussian noise SD 4; 20-40 dark
  curvilinear vessels (random cubic Bézier centre-lines, Gaussian cross-section, widths 1-3 px, depth 10-40 grey
  levels in G and proportionally less in R and B); a circular tissue region of radius 230 px as R.
- **(a) Tier 1 invariance:** under every §5.1 member and level, ICC(A,1) ≥ 0.99 for ≥ 95% of Tier 1 features
  across the 50 phantoms; the rounding / clipping shortfall is reported per feature.
- **(b) Tier 2 monotone in contrast:** for each phantom rendered at vessel depths ×{0.5, 0.75, 1, 1.5, 2},
  Spearman ρ between depth and `st2_h0_life_mean` ≥ 0.9 in ≥ 90% of phantoms.
- **(c) Resolution direction:** at downsample k = 8 and blur σ = 3.5, `st1_h1_npairs` and `st3_frangi_density` are
  below their clean values in ≥ 90% of phantoms.
- **(d) ICC implementation:** reproduces Shrout & Fleiss (1979) ICC(2,1) = 0.29 and ICC(3,1) = 0.71 (to 2 d.p.) and
  matches the generic formula on random data (already a unit test, `tests/test_device_agreement.py`).
- **If validation fails:** ONE pre-specified fix is allowed (e.g. a feature's implementation bug, or a phantom
  parameter that makes the expectation physically wrong, declared with its reason) before any real data are loaded.
  If it fails again, Claim 3 is reported with the instrument failure (A5) and no real-data verdict. Thresholds above
  are not changed after a failure.

## 12. Replication slot (D-082)

If ImageHB or the Hong et al. multi-device data arrive (D-083), they are analysed with this registration UNCHANGED,
as a replication. Hong's data additionally give real cross-device ICC for the structural family. No re-registration
is allowed to accommodate them.

## 13. What would change the claim

Any outcome other than CONFIRMED is reported at full weight (A5). No tier, feature, perturbation, level, anchor or
decision rule may be added, removed or re-anchored after the freeze. Features dropped by the §3 NaN rule are listed,
not replaced.

## 14. Deviations log

(empty at freeze)

- **2026-12-10 (Phase 9 Step 5, after the freeze at `ccca847`):** §10 run as `scripts/phase9_collings.py`.
  (1) First run gave bootstrap CIs only for ICCs, Spearman, bias and ratio; §10(i) asks for bootstrap CIs on every
  statistic, so the script was corrected and re-run, adding them for the SD of differences, the limits of agreement and
  the two device means. No estimate changed. (2) Addition, descriptive: the slope-fixed calibration-in-the-large is
  reported beside the joint (a, b). (3) Not pre-specified, therefore not computed: a paired test of the device AUROC
  difference; the two AUROCs are reported with separate CIs only. (4) **§5.1 anchor r = 1.6356 (bootstrap 95% CI
  1.5725-1.7030)**; the strong photometric levels are calibrated to it in the build phase.

- **2026-12-10 (Phase 10 Step 1) — Clarification before real data.** Written before any code of the build phase,
  and when **no real data, no labels and no real-image feature (chromatic or structural) had been computed** for
  Claim 3. Audit of every point where two competent implementations could differ. Rule: the most literal reading;
  where two remain, the more conservative (harder to reach CONFIRMED). The body above is unchanged.
  - **K1 (§6.2) Δ_photo / Δ_res: UNAMBIGUOUS.** "Δ_member = median ICC(A,1) over the eligible structural features −
    median over the chromatic features"; "Δ_photo = mean of Δ_member over white balance, exposure and gamma; Δ_res =
    mean over blur, downsampling and JPEG, at the same level". Implemented as written: one Δ per member (difference of
    two medians), the arm Δ = arithmetic mean of its three members; no pooled median over member × feature.
  - **K2 (§7) both primary sites: UNAMBIGUOUS.** The verdict uses the four arm-level CIs (2 arms × 2 sites) at the
    strong level; per-member Δ values are reported only. A member that is not evaluable at a site (K9) makes that
    site's arm mean undefined, so that half counts as NOT holding (conservative; literal: the mean of three is not
    computable from two).
  - **K3 (§2, §6.2) eligible sets per member: UNAMBIGUOUS, stated per member.** Chromatic: all 191 frozen features for
    every member. Structural: white balance = the 18 luminance Tier 3 features (GLCM y 8, LBP y 4, first-order y 6);
    exposure, gamma = Tier 2 + Tier 3 = 49; blur, downsampling, JPEG = all 73. Minus §3 NaN drops (K6).
  - **K4 (§5.1) fallback values: UNAMBIGUOUS.** White balance +1300.5 K, exposure +0.4413 EV, gamma −0.3262
    (`results/tables/phase4p_magnitude_calibration.csv`, level `eyes_defy_to_girija`: the magnitudes that moved the
    tissue-masked log(B/R) and L* medians by the Eyes-Defy → Girija difference, Phase 4). Operational reading of "cannot
    reach r inside its range": bisection over the full registered range; if the target is not bracketed by the range
    end-points, the member falls back. Mild / moderate of a fallback member = 1/3, 2/3 of its log-gain (exposure 0.1471,
    0.2942 EV). Note (literal, not changed): the white-balance fallback is in the cooler direction, opposite to the
    anchored (warmer) direction; it applies only if white balance cannot reach r.
  - **K5 (§5.1) the anchored statistic: UNAMBIGUOUS, detail fixed.** Per-image EI = `chr_idx_erythema` exactly as the
    frozen extractor computes it (mean over valid pixels of log10 R − log10 G; black and clipped pixels excluded; R, G
    > 0), on the native oriented photo inside the combined mask (PIL NEAREST upsampling of the mask); participant set =
    the 212 usable combined masks (Phase 3 table). Target = r × clean mean; r = 1.6356 (§14 Phase 9 entry).
  - **K6 (§3, §6.1) NaN and undefined ICCs: AMBIGUOUS.** Adopted (literal extension of §3): (i) the > 5% NaN test is
    applied once per site on the full data, over every evaluated member and level, and a feature dropped by it is
    dropped from ALL of that site's family summaries and listed; the dropped set is held fixed in every bootstrap
    resample; (ii) otherwise ICCs use, per feature, the images where both clean and perturbed values are finite;
    (iii) a feature whose full-data ICC is undefined (zero variance, 0/0) for a member and level is listed and left out
    of that member-level median; in a bootstrap resample, an undefined ICC is left out of that resample's median.
    No undefined ICC is ever set to 1 (which would count a constant feature as perfectly stable).
  - **K7 (§3, §4.2) Girija eye fill: UNAMBIGUOUS, detail fixed.** R = `repairs.girija_tissue_mask` computed on the
    CLEAN image and held fixed under every perturbation (§5: "the tissue region R is unchanged"); perturbations act on
    the whole image, fill included, so blur and resampling mix fill into the tissue border; that is the literal reading
    and is not corrected. Structural features do not apply the chromatic extractor's black/clipped-pixel exclusion
    (none is registered for them); they use every pixel of R.
  - **K8 (§6.1, §6.2) bootstrap: UNAMBIGUOUS.** Participant-cluster percentile bootstrap, B = 2,000, seed 42; feature
    sets fixed (K6); every ICC of every member and family recomputed on the same resample (paired).
  - **K9 (§5.2) 64 px floor: AMBIGUOUS in scope.** Literal: it applies per image to the downsampling member only (blur
    and JPEG do not change the size, so they always pass); tissue short side = the tissue bounding-box short side at
    native resolution (Eyes-Defy: combined mask box in native photo px; Girija palm: crop short side; Girija eye:
    Phase 8.5 `tissue_short_side`); blocked if short side / k < 64; a level is not evaluated at a site if > 10% of its
    images are blocked; blocked counts are reported, never silently skipped.
  - **K10 (§4.2) rank transform: AMBIGUOUS.** Adopted: q(v) = (#{G < v} + ½ #{G = v}) / |R| over pixels of R (the
    mid-rank empirical CDF, literal). Strictly increasing maps leave it unchanged either way.
  - **K11 (§4.2, §4.3) pairs and Betti levels: UNAMBIGUOUS, detail fixed.** gudhi CubicalComplex on the image with
    +∞ outside R; essential pairs excluded everywhere (incl. Betti counts at rank levels); "positive" = finite
    death > birth; Betti at level q counts positive pairs with q(b) ≤ q < q(d). Medians, IQRs: numpy defaults (linear
    interpolation). Empty set → NaN (handled by K6).
  - **K12 (§4.4) LBP neighbourhood: AMBIGUOUS.** "whole neighbourhood lies in R" adopted as: every pixel the
    bilinear sampling can touch, i.e. R eroded by a (2⌈radius⌉ + 1)-square (3×3 at radius 1, 7×7 at radius 3).
  - **K13 (§4.5) GLCM: AMBIGUOUS.** Quantisation level = min(⌊v · 32 / 256⌋, 31) for v ∈ [0, 255] (G uint8; Y float);
    outside R = level 32. Per distance and angle: symmetric count matrix (skimage, levels = 33), drop row/column 32,
    normalise to sum 1, then `graycoprops`; the four angle values of each property are averaged. An empty matrix →
    NaN.
  - **K14 (§4.5) Frangi: AMBIGUOUS.** "the image" could be the whole photograph or the tissue neighbourhood; with
    `gamma=None` skimage sets the scale from the maximum Hessian norm over the image, so scene content far from the
    tissue (eyelids, lashes, background) would change the feature. Adopted: `frangi` on the green channel (float64,
    0-255, not rescaled) of the image cropped to R's bounding box padded by 40 px (≥ 4 × the largest sigma; clipped at
    the image border), then restricted to R; Otsu threshold on the vesselness values of R; vessel = vesselness > threshold within R.
    Width: Euclidean distance transform of the vessel mask (distance to the nearest non-vessel pixel; outside R counts
    as non-vessel), sampled on `skeletonize(vessel)`, mean × 2. Branch: skeleton pixels with ≥ 3 skeleton
    8-neighbours per 10^4 pixels of R. Constant vesselness or empty skeleton → NaN.
  - **K15 (§4.2, §4.5) luminance: UNAMBIGUOUS, detail fixed.** Y = `rgb2gray(img) · 255` (float64); Tier 3 luminance
    LBP on float Y; first-order Y statistics by `chromatic._summ` (population SD, Fisher kurtosis, 0 for constant).
  - **K16 (§5.2) resolution/compression implementation: UNAMBIGUOUS, detail fixed.** Blur: skimage `gaussian`
    defaults otherwise (mode "nearest", truncate 4.0), then `np.rint` and clip. Down/up: PIL `resize` of the RGB image
    with BOX to (⌈W/k⌉, ⌈H/k⌉), then BICUBIC to (W, H). JPEG: the existing `perturbations.jpeg` (Pillow encoder,
    `subsampling=2` = 4:2:0, default quantisation tables, quality 90 / 75 / 50).
  - **K17 (§11) validation levels: AMBIGUOUS (ordering).** §11(a) tests "every §5.1 member and level", but the
    anchored white-balance and gamma levels are calibrated after validation. Adopted (conservative, two chances to
    fail): (a) is run first at the Phase 4 fallback magnitudes (strong) with their 1/3 and 2/3, and RE-RUN on the same
    phantoms at the final anchored levels after calibration; the instrument counts as validated only if (a) passes at
    both. A failure at the re-run is a validation failure under §11's one-fix rule.
  - **K18 (§11) phantom details left open: AMBIGUOUS.** Fixed now: background (R, G, B) = (190, 150, 140), i.i.d.
    Gaussian noise SD 4 per channel; per vessel: depth d ~ U(10, 40) in G, 0.25 d in R and 0.5 d in B ("proportionally
    less": haemoglobin absorbs least in red); width w ~ U(1, 3) px with a Gaussian cross-section of SD w/2; overlapping
    vessels combine by the maximum depth; centre-line control points uniform in the tissue disc; values rounded and
    clipped to uint8. (b): the same geometry and noise realisation rendered at each depth factor. (c): "below" =
    strictly less. The registered verdict uses the 512 × 512 phantoms only; larger phantoms (short sides ≈ 1,329 and
    1,061 px) are used for engineering checks and timing, not for (a)-(d).

- **2026-12-10 (Phase 10 Step 5) — §11 instrument validation: FAILED; the one fix NOT used; awaiting the PI.**
  Synthetic phantoms only (`scripts/phase10_validation.py provisional`; 50 phantoms 512 × 512 per §11 and K18; (a) at
  the Phase 4 fallback levels per K17). No real image, no label. Results against the registered thresholds:
  (a) FAILED: white balance and exposure pass at every level (ICC(A,1) = 1.000 for 24/24 Tier 1 features); gamma fails
  at every level (share of Tier 1 features with ICC(A,1) ≥ 0.99: mild 0.917, moderate 0.667, strong 0.375, against
  ≥ 0.95; minimum ICC 0.985 / 0.281 / −0.268). Cause: the compressive gamma (exponent 0.80 at strong) merges 8-bit
  levels (68 → 62 occupied G levels in one phantom), which changes the noise-dominated pairings, and the phantoms are so
  alike that Tier 1 features have little between-phantom variance, so small changes give low ICC(A,1). (b) PASSED
  (Spearman ρ = 1.0 in 50/50 phantoms). (c) FAILED: `st1_h1_npairs` falls in 100% of phantoms under both strong
  members, but `st3_frangi_density` RISES in 100% (median ratio 1.48 at k = 8, 1.88 at σ = 3.5): blur and resampling
  widen the dark ridges (mean Frangi width 2.0 → 3.4 px in one phantom), so the vessel share of R grows. The
  registered expectation for this feature is physically wrong under the registered phantom; it is not a code bug.
  (d) PASSED (Shrout & Fleiss ICC(2,1) 0.2898, ICC(3,1) 0.7148; hand example exact; generic formula 4e-16).
  Engineering checks (not registered): 0 non-finite values over 50 × 19 settings; deterministic across two runs.
  **The one allowed fix was NOT used.** Declared post hoc diagnostic (`scripts/phase10_diagnostic.py`,
  `results/tables/phase10_posthoc_noise_diagnostic.csv`; a `noise_sd` argument added to `vessel_phantom`, default 4
  unchanged): at phantom noise SD 4 / 1 / 0, gamma-strong (a) shares are 0.375 / 0.750 / 0.292 and Frangi density rises
  in 100% of phantoms at every noise level. So no single admissible change (an implementation bug, or one phantom
  parameter) can make both (a) and (c) pass; spending the fix would add a post hoc change with a known failure.
  Consequences under §11: §5.1 anchoring NOT run (no real image opened); no real-data Claim 3 analysis. The decision
  (spend the one fix, amend with PI approval, or report Claim 3 with the instrument failure, A5) is the PI's (D-106).

- **2026-12-10 (Phase 10.1) — Post-failure amendment to §11 (before real data; consumes the one allowed fix;
  one-shot).** PI decision D-106 (option 2), planning chat 2026-12-10. Written and committed BEFORE the amended checks
  were executed, and when **no real image had been opened, no label loaded and no real-image feature (chromatic or
  structural), ICC, Δ or AUROC computed** for Claim 3. It consumes the ONE fix §11 allows. It is ONE-SHOT: if the
  amended validation fails, Claim 3 is reported with the instrument failure and no real-data verdict (option 3), the
  anchor (§5.1) is not calibrated and §11 is not amended again. The body above is unchanged.
  - **Original criteria (§11, verbatim).** "(a) Tier 1 invariance: under every §5.1 member and level, ICC(A,1) ≥ 0.99
    for ≥ 95% of Tier 1 features across the 50 phantoms; the rounding / clipping shortfall is reported per feature."
    "(c) Resolution direction: at downsample k = 8 and blur σ = 3.5, `st1_h1_npairs` and `st3_frangi_density` are
    below their clean values in ≥ 90% of phantoms."
  - **Observed failures (Phase 10, `docs/phase_reports/phase10_claim3_build.md` §4; D-105).** (a): white balance and
    exposure 24/24 Tier 1 features ICC(A,1) = 1.000 at every level; gamma share ≥ 0.99 = 0.917 / 0.667 / 0.375 at
    mild / moderate / strong (minimum ICC 0.985 / 0.281 / −0.268) against ≥ 0.95. (c): `st1_h1_npairs` below clean in
    100% of phantoms at k = 8 and σ = 3.5 (pass); `st3_frangi_density` below clean in 0% (median ratio 1.48 at k = 8,
    1.88 at σ = 3.5). (b) and (d) passed.
  - **Reasons (A7, D-107; attributed to the planning-chat brief that specified §11).** (i) §11(a) conflated an
    implementation test with a data property that §7 (H3-T1) already designates a FINDING to report: under 8-bit
    rounding a compressive gamma map is not strictly increasing on the occupied grey levels (levels merge), which is
    exactly the break condition of `docs/source_verification_v1.md` S4.4 ("Non-strict maps"). (ii) §11(c) stated that
    blur reduces Frangi vessel density; that is physically wrong: blur widens vessels, so their area share rises. In
    both cases the instrument behaved correctly. (iii) Theoretical basis (D-108): the persistence stability theorem
    (Cohen-Steiner, Edelsbrunner & Harer 2007, DCG 37:103-120, doi 10.1007/s00454-006-1276-5) bounds the bottleneck
    distance between diagrams by the sup-norm difference of the filtration functions; rounding after a map moves each
    pixel by at most half a grey level relative to the exact mapped value, so only pairs with persistence at that scale
    can appear or vanish, and threshold-free Tier 1 counts include them. This explains the 8-bit shortfall.
  - **Amended criteria (thresholds exactly as decided by the PI).**
    - **(a′) IMPLEMENTATION INVARIANCE (replaces (a)).** The registered phantoms generated WITHOUT the final 8-bit
      quantisation (float64 in [0, 1]; same generator, seeds 42-91 and noise SD 4/255; quantisation step removed).
      Strictly increasing maps applied WITHOUT clipping: gamma exponents on a grid covering 0.5 to 2.0 (including the
      registered fallback levels and, after §5.1 calibration, the anchored levels); exposure as a positive gain
      without clipping (including the registered fallback); white balance per-channel gains (including the registered
      fallback). **PASS: for 100% of Tier 1 features on 100% of phantoms under every map, the value is identical to the
      unmapped value (absolute difference ≤ 1e-9). Any failure = FAIL.**
    - **(a″) STABILITY-THEOREM CHECK (new correctness check of the persistence pipeline).** For each phantom and each
      map at 8 bit (registered quantised phantoms and the registered 8-bit perturbation functions): the H0 and H1
      persistence diagrams of the clean and mapped green-channel filtrations, their bottleneck distance with gudhi,
      and ‖f − g‖∞ on the filtration values. **PASS: bottleneck ≤ ‖f − g‖∞ + 1e-9 in 100% of cases. Any violation =
      FAIL** (it would indicate a pipeline error).
    - **(a‴) 8-BIT SHORTFALL: REPORTED, NOT A PASS/FAIL CRITERION.** The original (a) re-run on 8-bit phantoms:
      per-feature ICC(A,1) and the share of Tier 1 features ≥ 0.99, as the measured cost of quantisation (carried
      forward to H3-T1 on real data as a finding). Also, per map, the number of persistence pairs with persistence ≤
      the maximum per-pixel change, against the change in Tier 1 counts.
    - **(b) unchanged** (Tier 2 lifetimes rise monotonically with depth; registered threshold).
    - **(c)-H1 unchanged:** `st1_h1_npairs` below its clean value under blur σ = 3.5 and downsampling k = 8 in ≥ 90%
      of phantoms.
    - **(c′) FRANGI KNOWN-ANSWER (replaces the Frangi-density half of (c)).** 50 known-answer phantoms with rasterised
      vessels whose true vessel-area fraction is known exactly and spans about 0.05 to 0.40 (fixed seeds; the
      registered background and noise model). The registered Frangi vessel density is computed on the clean images.
      **PASS: Spearman ρ between measured density and true area fraction ≥ 0.90.** Reported, not criteria: mean
      absolute error and bias; and, descriptively, the direction and size of the density change under each blur and
      downsampling level (the earlier directional expectation is WITHDRAWN, not replaced).
    - **(d) unchanged** (ICC reproduces Shrout & Fleiss and the Phase 9 hand example). Engineering checks unchanged
      (finite values; determinism), reported, not criteria.
    - **VERDICT RULE: VALIDATED only if (a′), (a″), (b), (c)-H1, (c′) and (d) all PASS.** Otherwise FAIL → option 3.
  - **Implementation details fixed now, before execution** (`scripts/phase10_1_validation.py`, committed with this
    entry; most literal reading, then the more conservative). (1) Float phantoms: `vessel_phantom(..., quantise=False)`
    returns `clip(rgb, 0, 255) / 255` of the same draw (the clip never binds on registered phantoms; with rounding it
    reproduces the registered uint8 phantom exactly, unit-tested). (2) Map grid for (a′), (a″), (a‴): the three
    fallback levels of each member (K4: white balance 378.2 / 807.7 / 1300.5 K, exposure 0.1471 / 0.2942 / 0.4413 EV,
    gamma log2-exponent −0.1087 / −0.2175 / −0.3262), plus gamma exponents {0.5, 0.625, 0.75, 0.875, 1.25, 1.5, 1.75,
    2.0}, exposure {−1, −0.5, +0.5, +1} EV, white balance {−3000, −1500} K (warmer, the anchored direction): 23 maps.
    After calibration, (a′) is re-run at the nine anchored levels (K17), criterion unchanged. (3) Float maps use the
    registered formulas without clip or rounding: gamma v^(2^m); exposure and white balance decode sRGB, multiply by
    2^m or the registered von Kries gains (G = 1), re-encode with the sRGB curve extended beyond 1. (4) Tier 1 on a
    float channel: the frozen extractor's own code (`structural._persistence_features`), unchanged. (5) (a″): diagrams
    = all pairs with finite birth and death > birth, essential classes kept (gudhi matches infinite points
    separately); exact bottleneck (`gudhi.bottleneck_distance(a, b, e=0)`); ‖f − g‖∞ over pixels of R (outside R
    both are +∞); per dimension; 50 phantoms × 23 maps × 2 dimensions = 2,300 cases. (6) (a‴) "maximum per-pixel
    change" read as the change rounding makes: δ = max over R of |8-bit mapped G − exact mapped G| (grey levels), and
    the pairs counted are those of the exact mapped filtration with persistence ≤ δ (also ≤ 2δ, the stability bound on
    what can vanish), beside the change in `st1_h{0,1}_npairs` between clean and mapped 8-bit images; the (a‴) ICC
    table reuses the Phase 10 code (`check_a`). (7) (c′) phantoms (`synthetic.known_area_phantom`): seeds 42-91 paired
    in order with targets linspace(0.05, 0.40, 50); background (190, 150, 140), noise SD 4 per channel, vessels as
    registered (cubic Bézier centre-lines uniform in the disc, depth U(10, 40) in G, 0.25 d in R, 0.5 d in B, width
    U(1, 3)) but rasterised: a pixel is vessel iff its distance to the centre-line ≤ width/2, constant depth,
    overlaps by maximum; vessels are added until the vessel share of R reaches the target; true fraction = vessel
    pixels in R / |R|; density = the registered extractor's `st3_frangi_density` (K14). (8) (b), (c)-H1, (d) run the
    Phase 10 code (`phase10_validation.check_b`, `feats`, `check_d`; (b) and (d) moved into functions without change).
    (c) also reports the Frangi density at all three blur and downsampling levels, descriptively.
  - **Declared before execution (A3):** a plumbing smoke test of the script was run on NON-registered inputs
    (128 × 128 phantoms, seeds 1000-1001, a reduced map grid; outputs written outside the repository) to catch
    crashes; no registered phantom was run, and nothing in the criteria or the code paths that compute them was
    changed after it, other than printing in UTF-8.

- **2026-12-10 (Phase 10.1, deviation in execution, declared BEFORE any amended-check result existed).** Two
  attempts to run `scripts/phase10_1_validation.py run` as committed (`c65840a`) stopped with no check evaluated and
  no output written (logs kept: `logs/phase10_1_validation_run_attempt1_crash.txt`, WinError 1450 with 32 workers;
  `logs/phase10_1_validation_run_attempt2_memory.txt`, MemoryError in `gudhi.bottleneck_distance` with 8 workers).
  Cause, measured on a NON-registered phantom (seed 1000): the exact bottleneck (e = 0, implementation detail (5)
  above) needs about 10 GB for one H0 diagram (14k points) and fails on H1 (26k points) on this 15 GB machine. Changes,
  neither of which touches a criterion or threshold: (i) gudhi's default e (the smallest positive double) instead of
  e = 0: its error is a factor (1 + e) ≈ 1 + 1e-308 on the distance, far inside the 1e-9 tolerance of (a″); on the
  seed-1000 phantom both give 21.0 for H0, peak memory 10 MB against 10 GB; (ii) at most 8 parallel workers. Results
  are per phantom and deterministic, so the worker count cannot change any value.

- **2026-12-10 (Phase 10.1, after the amended validation was VALIDATED; declared BEFORE any anchored value
  existed) — §5.1 anchor: valid range where the anchored statistic is undefined.** The first run of
  `scripts/phase10_anchor.py` stopped while evaluating the white-balance range end-point (6504 − 4837 = 1667 K): for
  at least one participant the perturbed combined-mask pixels kept only 26 non-black, non-clipped pixels, and the
  frozen `chr_idx_erythema` requires 50 (`chromatic.valid_pixels`), so the anchored statistic (K5: mean over ALL 212
  participants) is undefined there. No anchored magnitude, mean or ratio had been computed (log kept:
  `logs/phase10_1_anchor_attempt1_undefined_endpoint.txt`). Reading adopted (literal, conservative): a member's
  "valid range" (§5.1) is the registered range restricted to magnitudes at which the anchored statistic is defined
  for every participant. If a range end-point is undefined, the outermost defined magnitude between 0 and that end is
  found by bisection (30 steps) and used as the bracket end; the per-image EI is never averaged over a reduced set of
  participants; if r is not bracketed inside the restricted range, the member falls back (K4) exactly as before. The
  restricted ranges are written to the levels file (`defined_range`). Nothing else in the anchor procedure changed.
  Also (declared): the floor check now reads only the needed non-label columns of the Girija tables (`usecols`), so no
  class column is loaded in this phase.

- **2026-12-11 (Phase 11a Step 2) — Analysis clarification before real data.** Written with the analysis code
  (`src/pallorshift/evaluation/claim3_analysis.py`, `scripts/phase11_analyse.py`) and committed with it, when **no
  real-image Claim 3 feature, ICC, Δ, AUROC or verdict existed** and no label had been loaded for Claim 3 (D-117).
  Rule as in K1-K18: the most literal reading, then the more conservative one. The body above is unchanged.
  - **AC1 (input).** A unit file with status "ok" gives values; "blocked" = the 64 px floor; a unit with no file is a
    failed unit (`failures.jsonl`). A unit file must match its path (site, image, member, level) or the analysis stops.
    Image → participant: Eyes-Defy image ID = participant; Girija from the Phase 8.6 manifest (`participant`, `side`;
    the `csv_class` column is read only by the label loader).
  - **AC2 (§3 NaN rule, K6 i).** Share of NaN per feature over the non-blocked images at each evaluated setting,
    clean included; a failed unit counts as NaN for every feature (literal: the feature is undefined for that image).
    A feature over 5% at any evaluated setting is dropped from every family summary of the site and listed. If the
    rule drops a whole family, the site has no Δ and the analysis reports it (the decision is the PI's, §0).
  - **AC3 (K9 in the analysis).** Blocked share per setting over the site's listed images; > 10% → the setting is not
    evaluated; otherwise blocked images are left out of that setting's ICCs.
  - **AC4 (K6 ii-iii, undefined ICC).** Undefined = fewer than 2 complete pairs, a total sum of squares ≤ 1e-20 × n ×
    the feature's mean square (numerically constant), or a zero denominator; values are centred per feature first
    (ICC is location-invariant) so the sums do not cancel. A feature undefined on the full data for a member-level is
    left out of that member-level's medians in every resample; within a resample an undefined ICC is left out of that
    resample's median. Never set to 1.
  - **AC5 (CIs).** Percentile 2.5 / 97.5 over the resamples where the statistic is defined; the number undefined is
    reported. Every resample uses `bootstrap_weights` with a fresh `default_rng(42)`, so per-feature ICCs, members and
    arms of one site share the same resamples (K8).
  - **AC6 (class).** Robust if the ICC(A,1) lower limit ≥ 0.90, non-robust if the upper limit < 0.90, indeterminate
    otherwise, "undefined" if the point ICC is undefined.
  - **AC7 (within-subject CV, D-110, descriptive).** √(mean over images of (clean − perturbed)² / 2) / |mean of all
    clean and perturbed values|; no CI; not in any rule.
  - **AC8 (Δ per tier, descriptive).** Structural set = the member's eligible set ∩ tier (minus drops) against the
    same chromatic set; a tier arm is undefined when a member has no feature of that tier (e.g. white balance has no
    Tier 1 or Tier 2 feature).
  - **AC9 (§7 wording).** "One half on both sites" = the SAME half (photometric at both primary sites, or resolution
    at both); a photometric half at one site with the resolution half at the other is NOT CONFIRMED (literal, and the
    more conservative reading). Status of each half: holds; opposite direction (CI excludes 0 against the
    prediction); INCONCLUSIVE (CI contains 0 and |Δ̂| < MDE); not detected (CI contains 0, |Δ̂| ≥ MDE); undefined
    (K2). Named outcomes per site: structural dominance (both arm CIs > 0), chromatic dominance (both < 0).
  - **AC10 (MDE, A1).** The upper end of the §8 MDE of record, the ρ = 0.9 case §8 calls realistic: Eyes-Defy 0.083,
    Girija palm 0.041; Girija eye (secondary, ≈ 1,370 participants) uses Girija palm's 0.041. The larger MDE labels
    more non-detections INCONCLUSIVE rather than "not detected" (conservative). Applied per arm at every level.
  - **AC11 (H3-T1).** Denominator = Tier 1 features left after the §3 drops; an undefined ICC counts as NOT ≥ 0.99;
    evaluated at every site (secondary included), photometric member and level; PASS only if every one passes.
  - **AC12 (univariate informativeness).** Feature averaged over a participant's clean images (Girija: both sides;
    NaN images ignored) before the AUROC, as §6.3 does for predictions; CI of |AUROC − 0.5| from the bootstrap of
    |AUROC − 0.5| itself.
  - **AC13 (nested CV).** Inner folds GROUPED by participant at every site (`StratifiedGroupKFold(5, shuffle=True,
    random_state=42)` on the outer-training rows; §6.3 does not say so, but ungrouped inner folds would put the two
    palms of one Girija participant on both sides); `GridSearchCV` scoring AUROC, refit with the chosen C on the whole
    outer-training set. Model = the project's pipeline (median imputer with indicator → `shift.default_model()`:
    StandardScaler + LogisticRegression L2, lbfgs, max_iter 2000). All features of the family enter the model (the §3
    drop applies to family SUMMARIES, §3). Eyes-Defy: participants without a fold of record are not in the CV.
    Convergence warnings are counted and reported.
  - **AC14 (Girija aggregation).** Participant prediction = mean of its image-level predicted probabilities.
  - **AC15 (§6.5 model level).** Each outer fold's clean-trained model is applied to the held-out participants'
    perturbed images; a participant whose unit at that setting is not "ok" is left out of both the clean and the
    perturbed side for that setting. Joint (a, b) by Newton steps (identical to the MLE of
    `calibration_intercept_and_slope`, unit-tested), predictions clipped to [1e-6, 1 − 1e-6], non-convergence → NaN.
    Paired participant bootstrap (B = 2,000) of the perturbed values and of perturbed − clean. Descriptive.
  - **AC16 (H3-S).** Difference = AUROC(chromatic + structural, all 73) − AUROC(chromatic), same outer folds, paired
    bootstrap; a CI containing 0 is INCONCLUSIVE with its width stated.
  - **AC17 (§9a).** Hedges g = (India − Italy) / pooled SD (ddof 1) × (1 − 3 / (4(n1 + n2) − 9)), within each WHO
    class; groups with < 10 participants suppressed. Domain classifier: outcome Italy = 1, §6.3 nested CV on the
    folds of record (participants with Hb), AUROC with participant bootstrap CI; stratum comparisons use the pooled
    out-of-fold predictions without refitting.
  - **AC18 (§9b).** Participants with a left and a right palm image, both clean "ok"; per-feature ICC(A,1) (left,
    right); median per family and tier with participant bootstrap CI; site-level §3 drops and undefined ICCs excluded.
  - **AC19 (amendment v2.1 strata).** Eyes-Defy strata India / Italy 1-31 / Italy 32-123 from the participant ID
    number (no label). Every Eyes-Defy result is repeated per stratum: per-feature ICC, family summaries, Δ (members,
    arms, all levels), H3-T1, univariate and family informativeness, matched-information Δ, model level and H3-S. The
    site-level §3 drops and floor decisions are used in every stratum (K6 i, K9: once per site); the bootstrap is
    redrawn within the stratum (seed 42). A label-dependent statistic in a stratum with < 10 events or < 10 non-events
    is reported as "not computable", never omitted. The H3-X verdict uses the pooled site only.
  - **AC20 (outputs).** `results/tables/phase11_*.csv` (flow, nan, icc, family_summary, delta, h3t1, left_right,
    informativeness_features, informativeness_families, matched_information, model_level, h3s, india_italy_smd,
    india_italy_domain), strict-JSON `phase11_verdict.json` (NaN → null), figure `phase11_delta`; all aggregate.
  - **AC21 (gap, declared).** The §4.1 descriptive sensitivity (Eyes-Defy chromatic ICCs at mask scale, Phase 3
    pipeline) needs a separate extraction on perturbed images that the runner does not produce. It is NOT implemented
    in Phase 11a and is put to the PI before Phase 11b; the runner and the primary analysis are not changed for it.
  - **AC22 (§6.4).** Per member and family, the 10 most informative features (clean univariate |AUROC − 0.5| at the
    site, pooled) drawn from that member's eligible, non-dropped set (white balance: the 18 luminance features;
    exposure and gamma: the 49 non-Tier 1), ties broken by feature name; then the §6.2 Δ and the §7 rule, reported as
    a sensitivity, never as the verdict.
  - **AC23 (dry-run guard).** The analysis script refuses a units directory whose path contains "dryrun", so no
    outcome can be computed on the Phase 11a dry-run output.