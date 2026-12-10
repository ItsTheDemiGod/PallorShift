<!-- CLAUDE.md section "Chromatic features". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## Chromatic features (Phase 3; `src/pallorshift/features/chromatic.py`)

- `extract(rgb_uint8, mask_bool, bins=16, red_threshold=20, exclude_extremes=True, min_pixels=50) -> dict`. Raises
  on a None, mis-shaped, non-boolean or too-small mask (never a whole-image fallback). Excludes exactly-black and
  clipped (any channel 255) pixels unless `exclude_extremes=False`.
- 191 model features + `chr_n_pixels`: `chr_{rgb,hsv,lab}_<channel>_<stat>` (mean, sd, median, skew, kurt, p05,
  p25, p75, p95; HSV hue shifted by 0.5 as `hshift`), `chr_idx_*` (r/g/b chroma, erythema = log10 R − log10 G,
  a_over_L, chroma_ab, hue_ab, red_frac), `chr_hist_<ch>_bKKofNN` (channels r, g, b, L, a, bb) and `chr_ent_<ch>`.
- `extract_many(items)` tidy frame; `feature_families(columns)` (rgb_stats, hsv_stats, lab_stats, index, histogram,
  entropy, meta; NaN for non-chromatic); `chromatic_columns(columns, families=None)` (model inputs, meta excluded).
- Eyes-Defy: colour is read from the EXIF-oriented PHOTO box-resampled to the mask size, inside the repaired mask
  (never from the cut-out). Tests: analytic values on constant and two-colour images (bit-exact for integer-valued
  statistics; 1e-12 relative for ratio means).
- **FROZEN by amendment v2.1** (2026-12-09) at commit `3a8b87e` (blob `e3f14a0`; column-list SHA-256 `72f18271...`).
  No feature may be added, removed or redefined without a further dated amendment. The first models on Eyes-Defy
  were fitted in Phase 4 (perturbation), after the freeze was committed (`01acce1`).
