# Phase 9: Claim 3 v2 registration (frozen) and Collings paired-device analysis (2026-12-10)

**Run record.** HEAD at start `8131cd0` (clean, in sync with origin). Freeze commit `ccca847` ("phase 9: Claim 3 v2
registration (frozen)"), annotated tag `claim3-v2-registration`, both pushed BEFORE the Collings data were analysed.
No chromatic or structural feature was computed on any real image (Eyes-Defy, Girija, Yakimov) in this phase. The only
real data analysed were the Collings tabular data, after the freeze. `data/raw` unchanged.

## 1. Decisions recorded first (A9)

D-093 closed. D-094 Claim 3 sites (primary Eyes-Defy conjunctiva, Girija palm; secondary Girija eye; Yakimov out).
D-095 Girija binary class approved for the relative informativeness check, with a mandatory verbatim caveat. D-096
Collings as supporting real-device evidence (still EXCLUDED as an image dataset). D-097 Yakimov to Claim 2's
definition axis. D-098 A7: Phase 8.6's H-DEF P2 was tautological (origin: the planning-chat brief); dated line on
D-089. D-099 registration (✅ frozen). D-100 Collings analysis (✅). D-101 ⏳ Claim 3 build.

## 2. Precision simulation (Step 2; synthetic only)

`scripts/phase9_precision.py`, `results/tables/phase9_precision.csv`, figure `results/figures/phase9_precision`
(svg+pdf). F_c = 191, F_s = 60 (placeholder; the frozen family has 73), per-feature ICC known (chromatic median 0.80),
one shared factor per family (ρ = 0.5 or 0.9), 500 replicates per cell, participant bootstrap B = 1,000, seed 42. The
fast ICC (five weighted sums per feature) reproduces the generic formula and Shrout & Fleiss (1979).

| n | ρ | size at Δ = 0 | CI width (Δ = 0.05) | power Δ = .02 / .05 / .10 / .15 | MDE80 |
|---|---|---|---|---|---|
| 217 | 0.5 | 0.042 | 0.064 | 0.22 / 0.89 / 1.00 / 1.00 | 0.046 |
| 217 | 0.9 | 0.050 | 0.111 | 0.11 / 0.44 / 0.99 / 1.00 | 0.083 |
| 1,368 | 0.5 | 0.024 | 0.027 | 0.78 / 1.00 / 1.00 / 1.00 | 0.023 |
| 1,368 | 0.9 | 0.046 | 0.044 | 0.34 / 1.00 / 1.00 / 1.00 | 0.041 |

MDE of record: Eyes-Defy Δ ≈ 0.05-0.08, Girija palm Δ ≈ 0.02-0.04. *Limits (B11):* no level shift is simulated
(ICC(A,1) = ICC(C,1)), direction of its effect unknown; Eyes-Defy has 212 combined-mask participants, not 217
(slightly optimistic); Girija palm rows are images clustered in participants (direction: CI about as wide or
narrower); the structural ICC distribution is a guess.

## 3. Registration summary (`docs/claim3_registration_v2.md`)

- **Hypotheses:** H3-X crossover (Δ_photo > 0, Δ_res < 0); H3-T1 Tier 1 positive control (ICC(A,1) ≥ 0.99; Tier 1
  excluded from the photometric arm, included in the resolution arm); H3-I informativeness beside every robustness
  result; H3-S (Wemyss V46) chromatic vs chromatic + structural AUROC.
- **Features:** chromatic = the frozen 191, now read at native resolution on the same pixels as the structural
  family (declared change). Structural on sRGB green, 73 features: **Tier 1 = 24** (cubical sublevel persistence:
  positive-pair counts and densities, rank-quantile birth/death/lifetime statistics, rank-indexed Betti curves, H0 and
  H1); **Tier 2 = 20** (lifetime mean/median/max, total persistence, entropy, IQR- and area-normalised lifetimes; LBP
  on green, Tier 2 because skimage interpolates off-grid neighbours); **Tier 3 = 29** (GLCM on green and luminance;
  LBP and first-order statistics on luminance; Frangi vessel density, width, branch density). Mask-geometry features
  are excluded (ICC 1 by construction); green first-order statistics are excluded (identical to frozen chromatic
  features). Libraries named: gudhi, scikit-image 0.26.0, scipy, Pillow (installed in the build phase).
- **Perturbations:** photometric = white balance, exposure, gamma. Strong level = mean erythema index × r (r from
  Collings, below), with mild/moderate at 1/3 and 2/3 of the log-gain; fallback to Phase 4 dataset-scale magnitudes
  (exposure expected to fall back). White balance leaves the green channel unchanged (gains normalised to G = 1), so
  green structural features are excluded from that member's contrast. Resolution/compression = Gaussian blur σ 0.5 /
  1.5 / 3.5, downsample-then-upsample k = 2 / 4 / 8 (box down, bicubic up), JPEG q 90 / 75 / 50; floor 64 px
  (Eyes-Defy and Girija palm pass at k = 8; Girija eye only k = 2 expected).
- **Metrics:** ICC(A,1) primary, ICC(C,1) secondary, cluster-bootstrap CIs (B = 2,000); Zwanenburg classes;
  Δ_photo / Δ_res = mean of per-member Δ of median ICCs; nested-CV L2-logistic informativeness; top-10
  matched-information sensitivity; model-level secondary.
- **Decision rule (strong level):** CONFIRMED only if Δ_photo CI > 0 and Δ_res CI < 0 on both primary sites
  (intersection-union); PARTIALLY CONFIRMED / NOT CONFIRMED otherwise; structural or chromatic dominance named;
  non-detections INCONCLUSIVE against the §8 MDE. H3-T1 PASS if ≥ 95% of Tier 1 features reach ICC(A,1) ≥ 0.99.
- **§11 instrument validation** on synthetic vessel phantoms before any real image; one pre-specified fix allowed.

## 4. Collings et al. 2016 paired devices (Step 5; registration §10)

Collings S et al., *PLoS ONE* 2016;11(4):e0153286. n = 94; anaemia = **Hb < 110 g/L** (the authors' single cut-off,
both sexes; no sex column, so no WHO sex-specific label): 38 anaemic. Tables `results/tables/phase9_collings_{agreement,threshold,model}.csv`;
figure `results/figures/phase9_collings` (scatter and Bland-Altman). Bootstrap B = 2,000, seed 42.

**(i) Device agreement, palpebral EI, LX5 vs iPhone 5S**

| Statistic | Estimate (95% CI) |
|---|---|
| ICC(A,1) | **0.205** (0.156-0.257) |
| ICC(C,1) | **0.524** (0.440-0.600) |
| Spearman ρ | 0.749 (0.646-0.824) |
| Bland-Altman bias, iPhone − LX5 | **+11.94** (t: 10.59-13.30) |
| SD of differences | 6.60 (5.65-7.46) |
| 95% limits of agreement | −0.99 (B&A SE: −3.33 to 1.35) to +24.87 (22.53-27.22) |
| Device means | LX5 18.79 (18.03-19.54); iPhone 30.74 (28.94-32.58) |
| **Ratio of means r (iPhone / LX5)** | **1.636 (1.573-1.703)**, the §5.1 photometric anchor |

**(ii) Threshold transfer** (anaemia if EI < t; t = LX5 Youden = 17.95; the paper's training-half cut-off was 18.14)

| Device | Sensitivity (Wilson 95% CI) | Specificity |
|---|---|---|
| LX5 (apparent) | 0.684 (26/38; 0.525-0.809) | 0.839 (47/56; 0.722-0.913) |
| iPhone, LX5 threshold transferred | **0.132** (5/38; 0.058-0.273) | 1.000 (56/56; 0.936-1.000) |
| iPhone, own Youden t = 30.36 (descriptive, apparent) | 0.816 (31/38; 0.666-0.908) | 0.696 (39/56; 0.567-0.801) |

**(iii) Model transfer** (logistic anaemia ~ EI fitted on LX5: β0 6.66, β1 −0.381; refitted in every resample)

| Device | AUROC | Joint intercept a | Slope b | CITL (descriptive) |
|---|---|---|---|---|
| LX5 (in-sample check) | 0.819 (0.725-0.901) | 0.00 | 1.00 | 0.00 |
| iPhone, transferred | **0.817** (0.722-0.894) | **+1.71** (1.03-2.66) | **0.46** (0.28-0.71) | +3.91 (2.39-6.73) |

**Finding.** A real device change left discrimination unchanged (AUROC 0.82 on both devices; a model on one monotone
feature cannot lose ranking within a device, so this equality is partly structural) and destroyed calibration and the
decision threshold: the iPhone EI runs 64% higher, the transferred model under-predicts (a = +1.71, CI excludes 0)
and is too extreme (b = 0.46, CI excludes 1), and the transferred threshold catches 5 of 38 anaemic patients instead
of 26. The ranking is only partly preserved across devices (ICC(C,1) 0.52, Spearman 0.75); the absolute agreement is
poor (ICC(A,1) 0.21). This is the Claim 1 signature (calibration and threshold fail while AUROC holds) on a real,
paired, published device shift, and the chromatic-side fragility Claim 3 predicts.

**Limitations, adjacent (B11):** n = 94, one haemato-oncology centre (Wellington Blood and Cancer Centre); two devices
of about 2013 vintage; a single chromatic summary (EI), not the 191-feature family, and nothing about structural
features; no images; the two devices differ in sensor, raw vs JPEG processing and white balance, so this is a
whole-pipeline shift, not a pure colour shift (direction for Claim 3: unknown); LX5 sensitivity/specificity and
calibration are apparent (optimistic; the transferred iPhone figures are not); published measurements, not this
project's own; anaemia at < 110 g/L with no sex-specific cut-off (WHO prevalence would be higher). The ratio r is
carried into our perturbation anchor as an approximation: Collings' EI is colour-card standardised and ours is not.
No paired test of the AUROC difference was pre-specified, so none is reported.

## 5. A3 / A7 declarations

- **A3, deviations from the phase prompt, declared in the registration:** (1) the prompt's resolution anchors were
  checked and do not hold as stated: Eyes-Defy native / Girija-eye box ratio is 4.9, not ≈ 8; q75 matches Girija
  nails (excluded), while palm and eye are q95. Levels kept as specified. (2) Green-channel first-order statistics
  left out of the structural family (duplicates of frozen chromatic features). (3) Chromatic features read at native
  resolution on the combined mask (Phase 4 used the palpebral mask at mask scale). (4) Mask-geometry features excluded.
  (5) White balance does not change the green channel, so green structural features are excluded from that member's
  contrast, extending the prompt's Tier 1 exclusion rule by the same logic. (6) Blur levels (σ = (k − 1)/2) were not
  given in the prompt and were chosen from the downsampling factors. (7) The ICC helpers were committed with the freeze
  because the precision code needs them; Bland-Altman and threshold helpers were added after it.
- **A3, during drafting:** green LBP was first drafted as Tier 1 and moved to Tier 2 before the freeze (skimage
  interpolates off-grid neighbours). A hand-computed ICC test value was first written wrong (my arithmetic) and
  corrected; the implementation was right.
- **A3, after the freeze:** the Collings script was re-run once to add bootstrap CIs required by §10(i); logged in
  §14 with the other post-freeze notes.
- **A7:** D-098 (the H-DEF P2 tautology; origin the planning brief). Known before the freeze: the anchor value r was
  visible in Phase 8.6's descriptive table.

## 6. Adherence (PROJECT_COMMITMENTS)

- **A1:** every Collings number with a CI; Claim 3 MDE simulated before any data (§8). **A2/B11:** limitations beside
  each result. **A3:** §5. **A4:** no new claim; Claim 3 prior art checked in Phase 8.6 (D-092).
- **A5:** the Collings result is reported in full, including the parts that weaken it (partial ranking change,
  whole-pipeline shift). **A6:** n/a. **A7:** D-098. **A8:** no new thread; Collings' lighting sheet still not
  pursued. **A9:** decisions recorded at start (D-093 to D-100), updated at close (D-099, D-100 ✅; D-101 ⏳).
- **B1:** no new dataset modelled; Collings already audited (Phase 8.6). **B2-B5:** no repair, no outcome touched.
  **B6:** Collings role stated (supporting published measurement). **B8:** registration keeps colour inside the tissue
  mask from the source photo. **B9/B10/B12:** n/a beyond the above. **C1:** Claim 3 wording unchanged; test design
  per D-068 with PI approval. **C2/C3:** unchanged.
