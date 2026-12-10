"""Claim 3 structural feature extractor: exactly the 73 features of `docs/claim3_registration_v2.md` §4.2-4.5
(frozen at commit ccca847, tag `claim3-v2-registration`; implementation details fixed before any real data in its
§14 "Clarification before real data", K6-K15). No feature may be added, removed, renamed or re-parameterised.

- Channel: sRGB green as delivered (uint8); the 18 luminance features use Y = rgb2gray(img) * 255.
- Region R: boolean tissue mask at native resolution; nothing outside R enters any feature (+inf in the filtration).
- Tier 1 (24): order-based persistence features in rank units q (mid-rank ECDF of G over R).
- Tier 2 (20): persistence lifetimes in G units (and normalised forms); LBP on green.
- Tier 3 (29): GLCM (green, luminance), LBP on luminance, first-order luminance statistics, Frangi vesselness.
`extract(rgb, region)` returns {name: value} in FEATURES order; undefined values are NaN (the registration's §3 NaN
rule is applied by the analysis, not here).
"""
from __future__ import annotations

import warnings

import numpy as np

from pallorshift.features.chromatic import _summ

_T1 = [f"st1_h{d}_{s}" for d in (0, 1) for s in ("npairs", "density", "birthq_med", "deathq_med", "rlife_med",
                                                  "rlife_iqr", "rlife_max", "betti_q10", "betti_q25", "betti_q50",
                                                  "betti_q75", "betti_q90")]
_T2 = [f"st2_h{d}_{s}" for d in (0, 1) for s in ("life_mean", "life_med", "life_max", "totpers", "entropy",
                                                  "life_mean_iqr", "life_max_iqr", "totpers_area_iqr")]
_T2 += [f"st2_lbp_g_r{r}_{s}" for r in (1, 3) for s in ("entropy", "energy")]
_GLCM_PROPS = ("contrast", "homogeneity", "energy", "correlation")
_T3 = [f"st3_glcm_{c}_d{d}_{p}" for c in ("g", "y") for d in (1, 4) for p in _GLCM_PROPS]
_T3 += [f"st3_lbp_y_r{r}_{s}" for r in (1, 3) for s in ("entropy", "energy")]
_T3 += [f"st3_fo_y_{s}" for s in ("mean", "sd", "skew", "kurt", "p05", "p95")]
_T3 += ["st3_frangi_density", "st3_frangi_width", "st3_frangi_branch"]

TIERS: dict[str, int] = {**{n: 1 for n in _T1}, **{n: 2 for n in _T2}, **{n: 3 for n in _T3}}
FEATURES: tuple[str, ...] = tuple(TIERS)
LUMINANCE: tuple[str, ...] = tuple(n for n in FEATURES if "_y_" in n)   # the 18 white-balance-eligible features
GREEN: tuple[str, ...] = tuple(n for n in FEATURES if n not in LUMINANCE)

assert len(FEATURES) == 73 and len(set(FEATURES)) == 73
assert [sum(t == k for t in TIERS.values()) for k in (1, 2, 3)] == [24, 20, 29]
assert len(LUMINANCE) == 18 and len(GREEN) == 55

BETTI_Q = (0.10, 0.25, 0.50, 0.75, 0.90)
FRANGI_SIGMAS = (1, 2, 4, 8)
_PAD = 40  # >= truncate 4 x largest Frangi sigma 8: cropping to R's box + pad leaves every feature unchanged


def eligible(member: str) -> tuple[str, ...]:
    """Structural features entering Δ_member (registration §6.2; §14 K3)."""
    if member == "white_balance":
        return LUMINANCE
    if member in ("exposure", "gamma"):
        return tuple(n for n in FEATURES if TIERS[n] in (2, 3))
    if member in ("gaussian_blur", "downsample", "jpeg"):
        return FEATURES
    raise ValueError(member)


# ------------------------------------------------------------------------------------------------ persistence
def _pairs(g: np.ndarray, region: np.ndarray):
    """Positive finite (birth, death) pairs of H0 and H1 of the sublevel cubical filtration of g on R."""
    import gudhi

    f = np.where(region, g.astype(np.float64), np.inf)
    cc = gudhi.CubicalComplex(top_dimensional_cells=f)
    cc.compute_persistence(homology_coeff_field=2, min_persistence=-1)
    out = []
    for d in (0, 1):
        iv = np.asarray(cc.persistence_intervals_in_dimension(d), dtype=np.float64).reshape(-1, 2)
        iv = iv[np.isfinite(iv).all(1) & (iv[:, 1] > iv[:, 0])]
        out.append(iv)
    return out


def _rank(sorted_vals: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Mid-rank empirical CDF q(v) = (#{G < v} + #{G = v}/2) / n (§14 K10)."""
    lo = np.searchsorted(sorted_vals, v, "left")
    hi = np.searchsorted(sorted_vals, v, "right")
    return (lo + 0.5 * (hi - lo)) / len(sorted_vals)


def _nan_stat(fn, x):
    return float(fn(x)) if len(x) else np.nan


def _iqr(x):
    return float(np.subtract(*np.percentile(x, [75, 25]))) if len(x) else np.nan


def _persistence_features(g, region):
    vals = np.sort(g[region].astype(np.float64))
    area = float(region.sum())
    iqr_g = _iqr(vals)
    out = {}
    for d, iv in zip((0, 1), _pairs(g, region)):
        qb, qd = _rank(vals, iv[:, 0]), _rank(vals, iv[:, 1])
        rl, life = qd - qb, iv[:, 1] - iv[:, 0]
        n = len(iv)
        out[f"st1_h{d}_npairs"] = float(n)
        out[f"st1_h{d}_density"] = n / area * 1e4
        out[f"st1_h{d}_birthq_med"] = _nan_stat(np.median, qb)
        out[f"st1_h{d}_deathq_med"] = _nan_stat(np.median, qd)
        out[f"st1_h{d}_rlife_med"] = _nan_stat(np.median, rl)
        out[f"st1_h{d}_rlife_iqr"] = _iqr(rl)
        out[f"st1_h{d}_rlife_max"] = _nan_stat(np.max, rl)
        for q in BETTI_Q:
            out[f"st1_h{d}_betti_q{int(round(q * 100))}"] = float(((qb <= q) & (q < qd)).sum())
        L = life.sum()
        p = life / L if L > 0 else life
        norm = iqr_g if iqr_g > 0 else np.nan
        out[f"st2_h{d}_life_mean"] = _nan_stat(np.mean, life)
        out[f"st2_h{d}_life_med"] = _nan_stat(np.median, life)
        out[f"st2_h{d}_life_max"] = _nan_stat(np.max, life)
        out[f"st2_h{d}_totpers"] = float(L)
        out[f"st2_h{d}_entropy"] = float(-(p * np.log2(p)).sum()) if L > 0 else np.nan
        out[f"st2_h{d}_life_mean_iqr"] = out[f"st2_h{d}_life_mean"] / norm
        out[f"st2_h{d}_life_max_iqr"] = out[f"st2_h{d}_life_max"] / norm
        out[f"st2_h{d}_totpers_area_iqr"] = float(L) / (area * norm)
    return out


# ------------------------------------------------------------------------------------------------ texture
def _lbp(chan, region, radius, prefix):
    from scipy.ndimage import binary_erosion
    from skimage.feature import local_binary_pattern

    k = int(np.ceil(radius))
    inner = binary_erosion(region, structure=np.ones((2 * k + 1, 2 * k + 1), bool), border_value=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # skimage warns on float input (luminance); the method is as registered
        codes = local_binary_pattern(chan, P=8, R=radius, method="uniform")
    if not inner.any():
        return {f"{prefix}_r{radius}_entropy": np.nan, f"{prefix}_r{radius}_energy": np.nan}
    f = np.bincount(codes[inner].astype(np.int64), minlength=10)[:10] / inner.sum()
    nz = f[f > 0]
    return {f"{prefix}_r{radius}_entropy": float(-(nz * np.log2(nz)).sum()),
            f"{prefix}_r{radius}_energy": float((f ** 2).sum())}


def _glcm(chan, region, tag):
    from skimage.feature import graycomatrix, graycoprops

    lev = np.minimum(np.floor(chan.astype(np.float64) * 32.0 / 256.0), 31).astype(np.uint8)
    lev[~region] = 32
    P = graycomatrix(lev, distances=[1, 4], angles=[0, np.pi / 4, np.pi / 2, 3 * np.pi / 4], levels=33,
                     symmetric=True, normed=False)[:32, :32].astype(np.float64)
    s = P.sum(axis=(0, 1), keepdims=True)
    out = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        P = P / s
        for prop in _GLCM_PROPS:
            v = graycoprops(P, prop)  # (distances, angles)
            for i, d in enumerate((1, 4)):
                ok = np.isfinite(s[0, 0, i]).all() and (s[0, 0, i] > 0).all()
                out[f"st3_glcm_{tag}_d{d}_{prop}"] = float(v[i].mean()) if ok else np.nan
    return out


def _frangi(g, region):
    from scipy.ndimage import convolve, distance_transform_edt
    from skimage.filters import frangi, threshold_otsu
    from skimage.morphology import skeletonize

    V = frangi(g.astype(np.float64), sigmas=FRANGI_SIGMAS, black_ridges=True, beta=0.5, gamma=None)
    vr = V[region]
    nan = {"st3_frangi_density": np.nan, "st3_frangi_width": np.nan, "st3_frangi_branch": np.nan}
    if not np.isfinite(vr).all() or np.ptp(vr) == 0:
        return nan
    vessel = (V > threshold_otsu(vr)) & region
    skel = skeletonize(vessel)
    area = float(region.sum())
    nb = convolve(skel.astype(np.int32), np.ones((3, 3), np.int32), mode="constant") - skel
    return {"st3_frangi_density": float(vessel.sum()) / area,
            "st3_frangi_width": float(2 * distance_transform_edt(vessel)[skel].mean()) if skel.any() else np.nan,
            "st3_frangi_branch": float((skel & (nb >= 3)).sum()) / area * 1e4}


# ------------------------------------------------------------------------------------------------ public
def extract(rgb: np.ndarray, region) -> dict:
    """The 73 registered structural features of one image inside tissue region R, in FEATURES order."""
    from skimage.color import rgb2gray

    rgb, region = np.asarray(rgb), np.asarray(region)
    if rgb.ndim != 3 or rgb.shape[2] != 3 or rgb.dtype != np.uint8:
        raise ValueError(f"rgb must be HxWx3 uint8, got {rgb.shape} {rgb.dtype}")
    if region.shape != rgb.shape[:2] or region.dtype != bool:
        raise ValueError("region must be a boolean mask of the image's shape")
    if not region.any():
        raise ValueError("empty region")
    ys, xs = np.nonzero(region)
    y0, y1 = max(ys.min() - _PAD, 0), min(ys.max() + _PAD + 1, region.shape[0])
    x0, x1 = max(xs.min() - _PAD, 0), min(xs.max() + _PAD + 1, region.shape[1])
    rgb, region = rgb[y0:y1, x0:x1], region[y0:y1, x0:x1]
    g = rgb[..., 1]
    y = rgb2gray(rgb) * 255.0
    out = _persistence_features(g, region)
    for r in (1, 3):
        out.update(_lbp(g, region, r, "st2_lbp_g"))
        out.update(_lbp(y, region, r, "st3_lbp_y"))
    out.update(_glcm(g, region, "g"))
    out.update(_glcm(y, region, "y"))
    s = _summ(y[region])
    out.update({f"st3_fo_y_{k}": float(s[k]) for k in ("mean", "sd", "skew", "kurt", "p05", "p95")})
    out.update(_frangi(g, region))
    return {n: float(out[n]) for n in FEATURES}
