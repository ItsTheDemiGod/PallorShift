# Phase 10: Claim 3 build, synthetic instrument validation (FAILED), anchor NOT calibrated

**Date:** 2026-12-10. **Governing document:** `docs/claim3_registration_v2.md`, frozen at `ccca847` (tag
`claim3-v2-registration`); body unchanged, §14 entries only. **Verdict:** the §11 instrument validation FAILED on
(a) (gamma) and (c) (Frangi density); (b) and (d) PASSED. The one allowed fix was NOT used (§5). Step 6 (anchor
calibration on Eyes-Defy) was NOT run. **No real image was opened and no label was loaded in this phase.**

Preceded, in the same session, by the PI-ordered CLAUDE.md split (D-102, commit `0aa81cc`, tag
`claude-md-pre-split`): 2,730 original non-blank lines, 0 missing; CLAUDE.md 247,051 → 19,126 characters at the end of this phase.

## 1. Step 0 preconditions

HEAD before the phase `80f07db`, then the split commit `0aa81cc` (parent `80f07db`); tag `claim3-v2-registration` on
`ccca847`; tree clean and in sync with origin. `git diff claim3-v2-registration -- docs/claim3_registration_v2.md`
before this phase: only the Phase 9 §14 entry (lines added, 0 removed). After this phase: §14 additions only (0
removed lines).

## 2. Step 1: registration ambiguity audit (commit `8fce77b`, before any data)

18 points (K1-K18), recorded in the registration's §14 as "Clarification before real data" and in D-103. Rule: most
literal reading, then the more conservative.

| # | Point | Verdict | Adopted |
|---|---|---|---|
| K1 | Δ_photo / Δ_res formation | UNAMBIGUOUS | Δ_member = median struct − median chrom; arm = mean of 3 members |
| K2 | both primary sites | UNAMBIGUOUS | 4 arm CIs; an unevaluable member makes the arm undefined (half not holding) |
| K3 | eligible sets | UNAMBIGUOUS | chromatic 191 always; structural WB 18 luminance, exposure/gamma 49, resolution 73 |
| K4 | fallback values | UNAMBIGUOUS | WB +1300.5 K, exposure +0.4413 EV, gamma −0.3262 (Phase 4 table); bracket test |
| K5 | anchored EI | UNAMBIGUOUS | frozen `chr_idx_erythema` on native combined-mask pixels, 212 participants |
| K6 | NaN / undefined ICC | AMBIGUOUS | §3 rule once per site, held fixed; undefined ICC left out, never set to 1 |
| K7 | Girija eye fill | UNAMBIGUOUS | R from the clean image, fixed; whole image perturbed; no black/clipped exclusion |
| K8 | bootstrap | UNAMBIGUOUS | participant cluster, B 2,000, seed 42, paired across members |
| K9 | 64 px floor | AMBIGUOUS | downsampling only; tissue-box short side / k; > 10% blocked = level not evaluated |
| K10 | rank transform | AMBIGUOUS | mid-rank ECDF (#{<v} + ½#{=v}) / n |
| K11 | pairs, Betti | UNAMBIGUOUS | essential excluded everywhere; q(b) ≤ q < q(d) |
| K12 | LBP neighbourhood | AMBIGUOUS | R eroded by (2⌈r⌉+1) square |
| K13 | GLCM | AMBIGUOUS | 32 levels ⌊v·32/256⌋; level 33 removed; per-angle props averaged |
| K14 | Frangi | AMBIGUOUS | on R's box + 40 px (gamma scale not set by distant scene content) |
| K15 | luminance | UNAMBIGUOUS | Y = rgb2gray·255; `chromatic._summ` |
| K16 | resolution members | UNAMBIGUOUS | skimage gaussian (nearest, truncate 4); PIL BOX/BICUBIC; Pillow JPEG 4:2:0 |
| K17 | validation levels | AMBIGUOUS | (a) at fallback levels AND re-run at anchored levels; both must pass |
| K18 | phantom details | AMBIGUOUS | background (190,150,140), noise SD 4, depth ratios R 0.25 / B 0.5, SD w/2, max-combine |

Declared (A3): the extractor and perturbation code was drafted in the working tree while the §14 text was being
written, before the clarification commit; no data of any kind had been opened.

## 3. Steps 2-4: implementation

- **Dependencies (D-104):** gudhi 3.13.0 (installed, pinned); scikit-image 0.26.0, scipy 1.18.1, pillow 13.0.0
  (already pinned). `verify_environment.py` re-run: CUDA matmul PASSED.
- **`src/pallorshift/features/structural.py`:** `FEATURES` (73 names, registered order), `TIERS`, `LUMINANCE` (18),
  `GREEN` (55), `eligible(member)`, `extract(rgb, region)`. Import-time asserts: 73 unique names, tier counts
  24 / 20 / 29, 18 luminance, 55 green. Every §4 feature was implementable as written; none dropped or improvised.
  The image is cropped to R's bounding box + 40 px before computing (exact for persistence, LBP and GLCM; Frangi per
  K14).
- **`perturbations.py` (extended only):** `gaussian_blur`, `downsample`, `floor_allowed` (64 px, K9), `claim3_levels`
  (1/3, 2/3 log-gain; white balance via ln(g_R/g_B) bisection), groups `RESOLUTION`, `PHOTOMETRIC_CLAIM3`. Existing
  functions unchanged; the existing test file only gained magnitudes for the two new names.
- **`evaluation/synthetic.vessel_phantom`** (K18), with a `noise_sd` argument added for the post hoc diagnostic
  (default 4 = the registered value).

## 4. Step 5: §11 validation (synthetic only; `scripts/phase10_validation.py provisional`, 6 min)

50 phantoms 512 × 512 (seeds 42-91). Photometric levels for (a) per K17: white balance 378.2 / 807.7 / 1300.5 K;
exposure 0.1471 / 0.2942 / 0.4413 EV; gamma −0.1087 / −0.2175 / −0.3262.

| Check | Registered threshold | Result | Verdict |
|---|---|---|---|
| (a) white balance, every level | ≥ 95% of 24 Tier 1 features with ICC(A,1) ≥ 0.99 | 100% (all ICC 1.000) | pass |
| (a) exposure, every level | same | 100% (all ICC 1.000) | pass |
| (a) gamma mild / moderate / strong | same | 91.7% / 66.7% / 37.5% (min ICC 0.985 / 0.281 / −0.268) | **FAIL** |
| (b) depth ×{0.5…2} vs `st2_h0_life_mean` | ρ ≥ 0.9 in ≥ 90% of phantoms | ρ = 1.0 in 100% | pass |
| (c) k = 8: `st1_h1_npairs` below clean | ≥ 90% of phantoms | 100% (median ratio 0.011) | pass |
| (c) σ = 3.5: `st1_h1_npairs` below clean | ≥ 90% | 100% (0.007) | pass |
| (c) k = 8: `st3_frangi_density` below clean | ≥ 90% | **0%** (median ratio 1.48) | **FAIL** |
| (c) σ = 3.5: `st3_frangi_density` below clean | ≥ 90% | **0%** (1.88) | **FAIL** |
| (d) Shrout & Fleiss ICC(2,1), ICC(3,1) | 0.29, 0.71 (2 d.p.) | 0.2898, 0.7148 | pass |
| (d) hand example (Phase 9) / generic formula | exact | exact / max diff 4.4e-16 | pass |
| engineering: finite (not registered) | all 73 finite | 0 non-finite over 50 × 19 settings | pass |
| engineering: deterministic (not registered) | identical reruns | identical | pass |

Per-feature (a) table with the rounding shortfall: `results/tables/phase10_validation_a_features_provisional.csv`
(Tier 1 features failing gamma: 2 / 8 / 15 of 24 at mild / moderate / strong; the median share of phantoms whose value
changed: 0 / 5% / 19%).

**Causes.**
- (a) gamma: v → v^0.80 is compressive above about 83 grey levels, so 8-bit rounding merges adjacent levels (68 → 62
  occupied G levels inside R in phantom 42). Ties change the noise-dominated pairings (`st1_h0_npairs` 14,855 →
  14,322; `st1_h1_betti_q90` 12,624 → 9,122). The theorem's quantisation condition (source verification S4.1) is
  exactly what fails. The ICCs are low partly because the registered phantoms differ little from each other, so Tier 1
  features have little between-phantom variance. Exposure (+0.44 EV) is expansive in this range and loses no level,
  hence ICC exactly 1.
- (c) Frangi density: blur and resampling widen dark ridges (mean width 2.0 → 3.4 px under σ = 3.5 in phantom 42),
  so the vessel share of R grows. The registered expectation ("below the clean value") is physically wrong for an area
  share under this phantom. This is not an implementation error: `frangi(black_ridges=True)` with Otsu behaves as
  specified.

## 5. The one fix: NOT used (declared)

§11 allows ONE pre-specified fix (an implementation bug or a phantom parameter that makes an expectation physically
wrong). Two independent checks failed for two different reasons. A declared **post hoc diagnostic** (synthetic;
`scripts/phase10_diagnostic.py`, `results/tables/phase10_posthoc_noise_diagnostic.csv`) re-ran the gamma-strong (a)
and both (c) members at phantom noise SD 4 / 1 / 0:

| noise SD | (a) gamma strong share ≥ 0.99 | (a) min ICC | Frangi density below clean (k 8 / σ 3.5) |
|---|---|---|---|
| 4 (registered) | 0.375 | −0.268 | 0% / 0% |
| 1 | 0.750 | 0.886 | 0% / 0% |
| 0 | 0.292 | 0.956 | 0% / 0% |

No single phantom-noise change passes either check, and (c) for Frangi density fails at every noise level. There is no
implementation bug to fix. Any single change would therefore be a post hoc alteration with a known failure on re-run,
so the fix was not spent; the decision is the PI's (D-106). Thresholds were not changed.

## 6. Step 6: anchor calibration: NOT RUN

Not run because Step 5 did not pass (phase rule and §11). `scripts/phase10_anchor.py` is written (bisection on the
frozen `chr_idx_erythema` over the 212 combined-mask participants, pixelwise perturbation of masked pixels, levels
file `config/claim3_perturbation_levels.json`, 64 px floor check from dimensions and masks) but has **never been
executed**; no config file exists. The 64 px floor counts are therefore not reported from real masks; the Phase 8.5
gate expectations stand (registration §5.2).

## 7. Step 7: compute budget (synthetic phantoms at real sizes; `scripts/phase10_validation.py timing`)

Serial seconds per image for clean + 18 perturbed versions (perturb + structural + chromatic):

| Site | per image | images (after manifests) | serial hours |
|---|---|---|---|
| Eyes-Defy conjunctiva (tissue 1,329 px; perturbations on the 12 MP photo: 16.7 s) | 172 s | 212 | 10.1 |
| Girija palm (1,061 px) | 97 s | 2,680 | 72.3 |
| Girija eye (273 px) | 5.5 s | 2,728 | 4.1 |
| **Total** | | | **≈ 86** |

Machine: Ryzen 9 8940HX, 32 logical cores, 15 GB RAM. Images are independent, so the run parallelises (joblib); at
about 12 workers (RAM-limited for 12 MP Eyes-Defy float buffers) ≈ 7-8 h wall. Structural extraction dominates
(persistence and Frangi). Bootstrap ICCs reuse the feature tables (weights), so they add little. Not measured on real
images (phase rule).

## 8. Step 8: tests and checks

- New `tests/test_structural.py` (synthetic): feature-list integrity (names, 73, tiers, eligible sets),
  determinism + finiteness + order, bad-region rejection, exact Tier 1 invariance under an injective strictly
  increasing map, resolution members (shape, dtype, determinism), JPEG quality ordering, downsample size path, monotone
  photometric maps (and green unchanged under white balance), the 64 px floor, `claim3_levels`. `tests/test_claude_md_size.py`.
- Full suite: 202 passed, 1 xfailed (16 min); the strict xfail `tests/test_decomposition_generalised.py:42` still xfails.
- `data/raw` untouched (no real image opened); guard passes; registration body unchanged since the tag (§14 only).

## 9. Not done, and why

- Step 6 anchor and real-mask floor counts: blocked by the validation failure (rule).
- (a) re-run at anchored levels (K17): no anchored levels exist.
- "⏳ Claim 3 run on real data" entry: not added (only if validated); D-106 instead.

## 10. Adherence

- **A1:** no claim made; validation reported with its thresholds. **A2/B11:** limits stated beside each result
  (phantom homogeneity, 8-bit merging). **A3, declared:** (i) code drafted before the clarification commit (no data);
  (ii) the post hoc noise diagnostic and the `noise_sd` argument; (iii) phantom sizes 1,329 / 1,061 / 273 used only
  for timing, not for the verdict; (iv) the commit name differs from the planned "anchor calibration" because none
  was run. **A4:** no new claim. **A5:** the failure is reported at full weight; the fix was not used to chase a
  pass. **A6:** n/a. **A7:** none new. **A8:** in scope. **A9:** D-102 to D-106 entered; D-101 ❌; STATUS BOARD,
  OPEN list and PHASE CHECKLIST updated in CLAUDE.md. **B1-B12:** no dataset touched. **C1:** Claim 3 wording
  unchanged; no threshold, feature or rule altered. **C2-C3:** n/a.
