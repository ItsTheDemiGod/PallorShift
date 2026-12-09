"""Aggregate haemoglobin audit helpers (dataset-agnostic; reused for SEWA). All return cohort-level numbers only."""
import numpy as np
import pandas as pd
from scipy import stats


def describe_hb(hb: pd.Series) -> dict:
    hb = pd.to_numeric(hb, errors="raise").dropna()
    q1, med, q3 = np.percentile(hb, [25, 50, 75])
    return {"n": int(len(hb)), "mean": float(hb.mean()), "sd": float(hb.std(ddof=1)), "median": float(med),
            "q1": float(q1), "q3": float(q3), "iqr": float(q3 - q1), "min": float(hb.min()), "max": float(hb.max())}


def near_threshold(hb: pd.Series, threshold: float = 11.0, margin: float = 0.5) -> dict:
    """Counts within `margin` of `threshold`: below = [t-m, t) (labelled anaemic), above = [t, t+m] (not anaemic)."""
    hb = pd.to_numeric(hb, errors="raise").dropna()
    eps = 1e-9  # Hb is stored as decimal floats; 10.5 must count as within 0.5 of 11
    below = int(((hb >= threshold - margin - eps) & (hb < threshold)).sum())
    above = int(((hb >= threshold) & (hb <= threshold + margin + eps)).sum())
    return {"below": below, "above": above, "total": below + above, "frac": (below + above) / len(hb)}


def granularity(hb: pd.Series) -> dict:
    """Recording resolution of Hb: decimals used, tenths-digit preference, and a chi-square test vs a uniform digit."""
    hb = pd.to_numeric(hb, errors="raise").dropna()
    hundredths = np.round(hb.to_numpy() * 100).astype(int)
    two_dec = hundredths % 10 != 0
    tenths = (hundredths[~two_dec] // 10) % 10  # digit preference only meaningful for 1-decimal values
    counts = np.bincount(tenths, minlength=10)
    chi2, p = stats.chisquare(counts) if counts.sum() else (np.nan, np.nan)
    return {"n_one_decimal": int((~two_dec).sum()), "n_two_decimal": int(two_dec.sum()),
            "tenths_digit_counts": {str(d): int(c) for d, c in enumerate(counts)},
            "frac_on_whole": float(counts[0] / counts.sum()), "frac_on_half": float(counts[5] / counts.sum()),
            "chi2_uniform_tenths": float(chi2), "p_uniform_tenths": float(p),
            "n_distinct_values": int(hb.nunique())}


def whole_number_share(hb) -> tuple[int, int]:
    """(count, n) of values that are whole g/dL at 0.1 resolution (round(10*Hb) divisible by 10). Phase 8.6 H-DEF P1."""
    tenths = np.round(np.asarray(hb, float) * 10).astype(int)
    return int((tenths % 10 == 0).sum()), int(len(tenths))


def distinct_per_gdl(hb) -> float:
    """Distinct values per g/dL over the observed span: n_distinct / (max - min + 0.1). Phase 8.6 H-DEF P3."""
    tenths = np.unique(np.round(np.asarray(hb, float) * 10).astype(int))
    return float("nan") if not len(tenths) else len(tenths) / ((tenths[-1] - tenths[0] + 1) / 10)
