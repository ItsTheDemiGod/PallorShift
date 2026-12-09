"""Chromatic features: colour statistics inside a tissue mask (Claim 3's "fragile" block).

A deliberately fair representation of what the image-based anaemia literature uses: first-order statistics of RGB,
HSV and CIE L*a*b* (D65) channels, chromaticity and redness indices, and per-channel histograms with their entropy.

Rules:
- Features are computed ONLY inside the supplied boolean mask. A missing (None), mis-shaped or empty mask RAISES;
  there is no whole-image fallback.
- By default exactly-black pixels (all channels 0) and clipped pixels (any channel 255) are excluded before any
  statistic (analysis plan v2 section 6): they carry no colour information. `exclude_extremes=False` keeps them
  (used only for the Phase 3 fill-region diagnostic). Fewer than `min_pixels` valid pixels raises.
- Input is 8-bit sRGB (no ICC conversion; the datasets carry no profiles).

Column names are stable: `chr_<space>_<channel>_<stat>`, `chr_idx_<name>`, `chr_hist_<channel>_b<k>of<n>`,
`chr_ent_<channel>`, plus `chr_n_pixels` (a count, family "meta"). `feature_families(columns)` maps each column to its
family; every family belongs to the chromatic block.

Definitions (per pixel, then summarised over valid masked pixels):
- RGB in [0, 255]. HSV from skimage.color.rgb2hsv in [0, 1]; hue is reported SHIFTED, h' = (h + 0.5) mod 1, so that
  conjunctival reds (h near 0 or 1) sit near 0.5 and linear statistics do not break at the wrap-around.
- L*a*b* from skimage.color.rgb2lab (D65, 2 degree observer).
- idx_r_chroma = R / (R + G + B) (likewise g, b); pixels with R + G + B = 0 are excluded anyway.
- idx_erythema = log10(R) - log10(G) (Dawson's erythema index on camera values; the "log(1/G) - log(1/R)" form).
- idx_a_over_L = a* / L*; idx_chroma_ab = mean sqrt(a*^2 + b*^2); idx_hue_ab = atan2(mean b*, mean a*) in degrees (hue of the mean colour);
  idx_red_frac = fraction of pixels with a* > `red_threshold` (default 20).
- Statistics: mean, sd (population, ddof 0), median, skew, kurt (Fisher excess, 0 for a normal), p05, p25, p75, p95.
  skew and kurt are 0 for a constant channel (defined as 0, not NaN).
- Histograms: `bins` equal-width bins over the channel's fixed range (RGB 0-256, L* 0-100, a* and b* -128-128);
  fractions sum to 1. Histogram channels are r, g, b (RGB) and L, a, bb (L*a*b*; 'bb' avoids a
  clash with RGB b). Entropy is the Shannon entropy (bits) of that histogram.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

STATS = ("mean", "sd", "median", "skew", "kurt", "p05", "p25", "p75", "p95")
SPACES = {"rgb": ("r", "g", "b"), "hsv": ("hshift", "s", "v"), "lab": ("L", "a", "b")}
HIST_RANGES = {"r": (0, 256), "g": (0, 256), "b": (0, 256), "L": (0, 100), "a": (-128, 128), "bb": (-128, 128)}
INDICES = ("r_chroma", "g_chroma", "b_chroma", "erythema", "a_over_L", "chroma_ab", "hue_ab", "red_frac")


def _summ(x: np.ndarray) -> dict:
    x = x.astype(np.float64)
    sd = x.std()
    q = np.percentile(x, [5, 25, 50, 75, 95])
    const = sd <= 1e-12 * max(1.0, abs(x.mean()))
    return {"mean": x.mean(), "sd": sd, "median": q[2],
            "skew": 0.0 if const else float(stats.skew(x)), "kurt": 0.0 if const else float(stats.kurtosis(x)),
            "p05": q[0], "p25": q[1], "p75": q[3], "p95": q[4]}


def valid_pixels(rgb: np.ndarray, mask, exclude_extremes: bool = True, min_pixels: int = 50) -> np.ndarray:
    """The (k, 3) uint8 array of masked, valid pixels. Raises on a missing, mis-shaped or too-small mask."""
    if mask is None:
        raise ValueError("mask is required: chromatic features are never computed on the whole image")
    rgb, mask = np.asarray(rgb), np.asarray(mask)
    if rgb.ndim != 3 or rgb.shape[2] != 3 or rgb.dtype != np.uint8:
        raise ValueError(f"rgb must be HxWx3 uint8, got {rgb.shape} {rgb.dtype}")
    if mask.shape != rgb.shape[:2]:
        raise ValueError(f"mask shape {mask.shape} does not match image {rgb.shape[:2]}")
    if mask.dtype != bool:
        raise ValueError("mask must be boolean")
    px = rgb[mask]
    if exclude_extremes:
        px = px[~((px == 0).all(1) | (px == 255).any(1))]
    if len(px) < min_pixels:
        raise ValueError(f"only {len(px)} valid masked pixels (< {min_pixels})")
    return px


def extract(rgb: np.ndarray, mask, bins: int = 16, red_threshold: float = 20.0, exclude_extremes: bool = True,
            min_pixels: int = 50) -> dict:
    """Chromatic features of one image inside `mask`. Returns {column: value}."""
    from skimage.color import rgb2hsv, rgb2lab

    px = valid_pixels(rgb, mask, exclude_extremes, min_pixels)
    f = px.astype(np.float64)
    unit = (f / 255.0)[None]  # (1, k, 3) for skimage
    hsv = rgb2hsv(unit)[0]
    hsv[:, 0] = (hsv[:, 0] + 0.5) % 1.0
    lab = rgb2lab(unit)[0]
    out = {"chr_n_pixels": int(len(px))}
    for space, arr in (("rgb", f), ("hsv", hsv), ("lab", lab)):
        for i, ch in enumerate(SPACES[space]):
            for k, v in _summ(arr[:, i]).items():
                out[f"chr_{space}_{ch}_{k}"] = float(v)
    with np.errstate(divide="ignore", invalid="ignore"):
        s = f.sum(1)
        for i, ch in enumerate("rgb"):
            out[f"chr_idx_{ch}_chroma"] = float(np.mean(f[:, i] / s))
        rg = (f[:, 0] > 0) & (f[:, 1] > 0)  # erythema index needs R, G > 0
        out["chr_idx_erythema"] = float(np.mean(np.log10(f[rg, 0]) - np.log10(f[rg, 1]))) if rg.any() else np.nan
        Lpos = lab[:, 0] > 0
        out["chr_idx_a_over_L"] = float(np.mean(lab[Lpos, 1] / lab[Lpos, 0])) if Lpos.any() else np.nan
    out["chr_idx_chroma_ab"] = float(np.mean(np.hypot(lab[:, 1], lab[:, 2])))
    out["chr_idx_hue_ab"] = float(np.degrees(np.arctan2(lab[:, 2].mean(), lab[:, 1].mean())))
    out["chr_idx_red_frac"] = float(np.mean(lab[:, 1] > red_threshold))
    chans = {"r": f[:, 0], "g": f[:, 1], "b": f[:, 2], "L": lab[:, 0], "a": lab[:, 1], "bb": lab[:, 2]}
    for ch, x in chans.items():
        h, _ = np.histogram(np.clip(x, *HIST_RANGES[ch]), bins=bins, range=HIST_RANGES[ch])
        h = h / h.sum()
        for k, v in enumerate(h):
            out[f"chr_hist_{ch}_b{k + 1:02d}of{bins:02d}"] = float(v)
        nz = h[h > 0]
        out[f"chr_ent_{ch}"] = float(-(nz * np.log2(nz)).sum())
    return out


def extract_many(items, bins: int = 16, **kw) -> pd.DataFrame:
    """Tidy frame, one row per image. `items` yields (id_dict, rgb, mask); id_dict columns lead each row."""
    return pd.DataFrame([{**ids, **extract(rgb, mask, bins=bins, **kw)} for ids, rgb, mask in items])


def feature_families(columns) -> pd.Series:
    """Map each chromatic column to its family: rgb_stats, hsv_stats, lab_stats, index, histogram, entropy, meta.
    Non-chromatic columns map to NaN. The block of every non-meta family is 'chromatic'."""
    def fam(c: str):
        if not c.startswith("chr_"):
            return np.nan
        if c == "chr_n_pixels":
            return "meta"
        part = c.split("_")[1]
        return {"rgb": "rgb_stats", "hsv": "hsv_stats", "lab": "lab_stats", "idx": "index", "hist": "histogram",
                "ent": "entropy"}[part]
    return pd.Series([fam(c) for c in columns], index=list(columns), name="family")


def chromatic_columns(columns, families=None) -> list[str]:
    """Model-input chromatic columns (meta excluded), optionally restricted to the named families."""
    f = feature_families(columns).dropna()
    f = f[f != "meta"]
    return list(f.index if families is None else f[f.isin(families)].index)
