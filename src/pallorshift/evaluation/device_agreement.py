"""Agreement between two measurement conditions (devices, or clean vs perturbed images): ICCs (Phase 9).

ICC forms follow McGraw & Wong (1996), two-way model, single measurement:
- ICC(A,1), absolute agreement = Shrout & Fleiss (1979) ICC(2,1): (MSR - MSE) / (MSR + (k-1) MSE + k (MSC - MSE) / n).
  A level shift between conditions lowers it, so it is the form that sees calibration-breaking shifts.
- ICC(C,1), consistency = Shrout & Fleiss ICC(3,1): (MSR - MSE) / (MSR + (k-1) MSE). Blind to a common level shift; it
  sees changes in ranking/scale only.
MSR = between-subject mean square, MSC = between-condition mean square, MSE = residual mean square.

`icc_two_condition_weighted` computes both ICCs for k = 2 conditions and MANY features at once, with bootstrap
multiplicity weights (each resample = a weight vector of counts summing to n). It needs only five weighted sums per
feature, so a participant bootstrap over hundreds of features is a handful of matrix products. A resampled duplicate
counts as a separate subject, the usual bootstrap convention.
"""
from __future__ import annotations

import numpy as np


def icc(x) -> dict:
    """ICC(A,1) and ICC(C,1) of an (n subjects, k conditions) array (no missing values)."""
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or x.shape[1] < 2 or x.shape[0] < 2 or not np.isfinite(x).all():
        raise ValueError("need a finite (n >= 2, k >= 2) array")
    n, k = x.shape
    g = x.mean()
    ssr = k * ((x.mean(1) - g) ** 2).sum()
    ssc = n * ((x.mean(0) - g) ** 2).sum()
    sse = ((x - g) ** 2).sum() - ssr - ssc
    msr, msc, mse = ssr / (n - 1), ssc / (k - 1), sse / ((n - 1) * (k - 1))
    return {"icc_a1": (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n),
            "icc_c1": (msr - mse) / (msr + (k - 1) * mse), "msr": msr, "msc": msc, "mse": mse, "n": n, "k": k}


def icc_two_condition_weighted(a, b, w=None) -> tuple[np.ndarray, np.ndarray]:
    """ICC(A,1), ICC(C,1) for k = 2 conditions. a, b: (n,) or (n, F) values under condition 1 and 2 (F features).
    w: None (all ones), (n,) or (B, n) non-negative counts, each row summing to the number of subjects it represents.
    Returns two arrays of shape (B, F) (or (F,) when w is None or 1-D)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.ndim == 1:
        a, b = a[:, None], b[:, None]
    single = w is None or np.ndim(w) == 1
    W = np.ones((1, len(a))) if w is None else np.atleast_2d(np.asarray(w, float))
    n = W.sum(1, keepdims=True)
    sa, sb = W @ a, W @ b
    saa, sbb, sab = W @ (a * a), W @ (b * b), W @ (a * b)
    g = (sa + sb) / (2 * n)
    ssr = 2 * ((saa + 2 * sab + sbb) / 4 - n * g ** 2)
    ssc = n * ((sa / n - g) ** 2 + (sb / n - g) ** 2)
    sse = saa + sbb - 2 * n * g ** 2 - ssr - ssc
    msr, msc, mse = ssr / (n - 1), ssc, sse / (n - 1)
    ia = (msr - mse) / (msr + mse + 2 * (msc - mse) / n)
    ic = (msr - mse) / (msr + mse)
    return (ia[0], ic[0]) if single else (ia, ic)


def bootstrap_weights(n: int, n_boot: int, rng) -> np.ndarray:
    """(n_boot, n) participant-level bootstrap counts (each row sums to n)."""
    idx = rng.integers(0, n, (n_boot, n))
    return np.stack([np.bincount(r, minlength=n) for r in idx]).astype(float)


def bland_altman(a, b) -> dict:
    """Bland-Altman for paired measurements; difference = b - a. Bias t-interval and the Bland & Altman (1999)
    approximate SE of each 95% limit of agreement, sqrt(3 s^2 / n)."""
    from scipy import stats

    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    n, bias, sd = len(d), d.mean(), d.std(ddof=1)
    t = stats.t.ppf(0.975, n - 1)
    se_bias, se_loa = sd / np.sqrt(n), np.sqrt(3 * sd ** 2 / n)
    lo, hi = bias - 1.96 * sd, bias + 1.96 * sd
    return {"n": n, "bias": bias, "sd_diff": sd, "bias_ci_low": bias - t * se_bias, "bias_ci_high": bias + t * se_bias,
            "loa_low": lo, "loa_high": hi, "loa_low_ci": (lo - t * se_loa, lo + t * se_loa),
            "loa_high_ci": (hi - t * se_loa, hi + t * se_loa)}


def youden_threshold(x, y, positive_below: bool = True) -> float:
    """Threshold t maximising Youden's J = sens + spec - 1 over midpoints between consecutive distinct values of x;
    the rule is "positive if x < t" (positive_below) or "x > t". Ties in J go to the higher sensitivity."""
    x, y = np.asarray(x, float), np.asarray(y).astype(bool)
    u = np.unique(x)
    if len(u) < 2 or y.all() or not y.any():
        raise ValueError("need >= 2 distinct values and both classes")
    best = None
    for t in (u[:-1] + u[1:]) / 2:
        pred = x < t if positive_below else x > t
        sens, spec = pred[y].mean(), (~pred[~y]).mean()
        key = (sens + spec - 1, sens)
        if best is None or key > best[0]:
            best = (key, t)
    return float(best[1])


def sens_spec(x, y, t: float, positive_below: bool = True) -> dict:
    """Sensitivity and specificity of the rule at threshold t, with Wilson 95% CIs."""
    from statsmodels.stats.proportion import proportion_confint

    x, y = np.asarray(x, float), np.asarray(y).astype(bool)
    pred = x < t if positive_below else x > t
    out = {}
    for name, hits, n in (("sens", int(pred[y].sum()), int(y.sum())), ("spec", int((~pred[~y]).sum()), int((~y).sum()))):
        lo, hi = proportion_confint(hits, n, method="wilson")
        out.update({name: hits / n, f"{name}_k": hits, f"{name}_n": n, f"{name}_ci_low": lo, f"{name}_ci_high": hi})
    return out
