<!-- CLAUDE.md section "Perturbations". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## Perturbations (Phase 4 (perturbation); `src/pallorshift/features/perturbations.py`)

- Every perturbation is `f(img_uint8, magnitude, mask=None, seed=RANDOM_SEED) -> (img, mask, params)`; `apply(name,
  ...)`; registry `PERTURBATIONS`; groups `COLOUR`, `ENCODING`, `CONTROLS`. Magnitude 0 returns a pixel-identical copy
  (short-circuit). Deterministic given the seed; the input is never modified.
- Colour operations work in linear sRGB and re-encode with rounding and clipping:
  - `white_balance` (kelvin shift from 6504 K; Planckian locus by the Kim 2002 cubic; von Kries gains);
  - `illuminant_change` (fraction of the xy distance D65 -> F11; Bradford adaptation, not diagonal);
  - `exposure` (EV);
  - `gamma` (log2 of the exponent on encoded values);
  - `melanin` (optical density at red; channel weights from the eumelanin power law lambda^-3.46 at 610/545/465 nm;
    an approximation, not skin optics).
- `jpeg` (magnitude = 100 - quality, 4:2:0).
- Controls `rotation` (degrees, sign from the seed; bilinear image, nearest mask) and `translation` (pixels, direction
  from the seed) transform the mask identically.
- `colour_statistics(pixels)` gives log B/R, log G/sqrt(RB) and L*, the magnitude-calibration statistics (`CAL_STAT`).
  ITA was dropped: conjunctival L* sits near 50, where ITA is unstable (Eyes-Defy SD 72 degrees).
- Magnitudes (amendment v2.1 section 4.3; `results/tables/phase4p_magnitude_calibration.csv`) are matched to the
  within-Eyes-Defy SD and the Eyes-Defy -> Girija median difference of tissue-masked statistics, then 2x and 3x.
  Unreachable targets are set to the physical bound (white balance at 25,000 K; exposure +1.25 EV).
- Tests: `tests/test_perturbations.py` (25).
