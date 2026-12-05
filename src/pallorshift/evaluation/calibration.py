"""Calibration and discrimination metrics for binary risk predictions (Phase 4).

Every metric takes (y_true, y_pred_proba) and returns a MetricResult (or a small tuple or dict of them) that carries the
sample size. Policy for problem inputs, so no metric ever silently returns a wrong number:
- invalid input (length mismatch, not 1-D, empty, non-finite values, labels other than 0/1, probabilities outside
  [0, 1]): raises ValueError.
- n < MIN_CELL (hard constraint 5): value NaN, reason "suppressed".
- a single class present: value NaN with a reason for metrics that are undefined with one class (AUROC, AUPRC,
  sensitivity or specificity, Brier skill, calibration intercept and slope, ICI). Metrics still defined with one class
  (Brier, ECE, MCE, ACE, signed error, O/E) return their value with a `note`.
- probabilities of exactly 0 or 1: value NaN with a reason for logit-based metrics (calibration intercept and slope,
  spline ICI), because logit(0) = -inf. Clip deliberately with `clip_eps=` if that is really intended; the number of
  clipped values is then recorded in `note`.

Two families: (A) binned, ML-conventional; (B) clinical-prediction conventional (Van Calster et al. 2019 hierarchy:
calibration-in-the-large, slope, flexible curve). The sign convention for intercept and signed error is stated on each
function.
"""
import warnings
from dataclasses import dataclass, field
from typing import NamedTuple

import numpy as np
import pandas as pd
from scipy import special, stats

from pallorshift.config import MIN_CELL


@dataclass(frozen=True)
class MetricResult:
    name: str
    value: float
    n: int
    reason: str | None = None  # why value is NaN
    note: str | None = None  # caveat attached to a valid value
    details: dict = field(default_factory=dict)

    def __float__(self) -> float:
        return float(self.value)

    @property
    def ok(self) -> bool:
        return self.reason is None


def validate(y_true, y_pred_proba):
    y = np.asarray(y_true)
    p = np.asarray(y_pred_proba, dtype=float)
    if y.ndim != 1 or p.ndim != 1:
        raise ValueError("y_true and y_pred_proba must be 1-D")
    if len(y) != len(p):
        raise ValueError(f"length mismatch: y_true has {len(y)}, y_pred_proba has {len(p)}")
    if len(y) == 0:
        raise ValueError("empty input")
    if not np.all(np.isfinite(p)):
        raise ValueError("y_pred_proba contains NaN or inf")
    if np.any((p < 0) | (p > 1)):
        raise ValueError("y_pred_proba must lie in [0, 1]")
    yf = y.astype(float)
    if not np.all(np.isin(yf, (0.0, 1.0))):
        raise ValueError("y_true must contain only 0 and 1")
    return yf.astype(np.int8), p


def _guard(name, y, p, both_classes=False, open_interval=False, clip_eps=None):
    """Returns (MetricResult-if-not-computable or None, p_possibly_clipped, note)."""
    n = len(y)
    if n < MIN_CELL:
        return MetricResult(name, np.nan, n, reason=f"suppressed: n={n} < {MIN_CELL}"), p, None
    single = y.min() == y.max()
    if both_classes and single:
        return MetricResult(name, np.nan, n, reason=f"undefined: only class {int(y[0])} present"), p, None
    note = f"only class {int(y[0])} present" if single else None
    if open_interval:
        k = int(np.sum((p == 0) | (p == 1)))
        if k:
            if clip_eps is None:
                return MetricResult(name, np.nan, n, reason=f"{k} predictions are exactly 0 or 1 (logit infinite); "
                                                            "pass clip_eps to clip deliberately"), p, None
            p = np.clip(p, clip_eps, 1 - clip_eps)
            note = f"{k} predictions clipped to [{clip_eps}, 1-{clip_eps}]"
    return None, p, note


# ================================================================================================ binning
BINNINGS = ("equal_width", "equal_mass")


def bin_indices(p: np.ndarray, n_bins: int = 10, binning: str = "equal_mass") -> list[np.ndarray]:
    """Index arrays of the non-empty bins. equal_mass: sorted predictions split into n_bins near-equal-count groups
    (ties may straddle a boundary). equal_width: [0, 1/B), ..., [(B-1)/B, 1]."""
    if n_bins < 1:
        raise ValueError("n_bins must be >= 1")
    if binning == "equal_mass":
        return [b for b in np.array_split(np.argsort(p, kind="stable"), min(n_bins, len(p))) if len(b)]
    if binning == "equal_width":
        k = np.clip(np.searchsorted(np.linspace(0, 1, n_bins + 1), p, side="right") - 1, 0, n_bins - 1)
        return [np.flatnonzero(k == b) for b in range(n_bins) if np.any(k == b)]
    raise ValueError(f"binning must be one of {BINNINGS}")


def _bin_table(y, p, n_bins, binning):
    bins = bin_indices(p, n_bins, binning)
    n_b = np.array([len(b) for b in bins])
    conf = np.array([p[b].mean() for b in bins])
    obs = np.array([y[b].mean() for b in bins])
    return n_b, conf, obs


# ================================================================================================ family A
def brier_score(y_true, y_pred_proba) -> MetricResult:
    """Mean squared error of the probabilities. Strongly base-rate dependent (about E[p(1-p)] even when calibrated)."""
    y, p = validate(y_true, y_pred_proba)
    bad, p, note = _guard("brier_score", y, p)
    if bad:
        return bad
    return MetricResult("brier_score", float(np.mean((p - y) ** 2)), len(y), note=note)


def brier_skill_score(y_true, y_pred_proba) -> MetricResult:
    """Scaled Brier score 1 - BS / BS_ref, where BS_ref = ybar(1 - ybar) is the Brier score of always predicting the
    observed base rate ybar (stated in details). 1 is perfect, 0 is no better than the base rate.
    NOTE: under perfect calibration BSS equals the variance of p divided by ybar(1 - ybar), so it measures
    discrimination as much as calibration."""
    y, p = validate(y_true, y_pred_proba)
    bad, p, note = _guard("brier_skill_score", y, p, both_classes=True)
    if bad:
        return bad
    base = float(y.mean())
    ref = base * (1 - base)
    bs = float(np.mean((p - y) ** 2))
    return MetricResult("brier_skill_score", 1 - bs / ref, len(y), note=note,
                        details={"base_rate": base, "brier": bs, "brier_reference": ref})


def expected_calibration_error(y_true, y_pred_proba, n_bins: int = 10, binning: str = "equal_mass") -> MetricResult:
    """ECE = sum_b (n_b / N) |mean(y)_b - mean(p)_b|.

    Binning: equal-width ECE is binning-dependent when predictions are skewed, which they always are at low
    prevalence. Most predictions fall in the lowest bin(s) and the upper bins are thin and noisy. Equal-mass (quantile)
    bins give every bin the same n and are the default here. Measured in Phase 4 against the known true calibration
    error, however, neither binning is uniformly better:
      - under real miscalibration at low prevalence, equal-mass ECE is more stable across bin counts (it varied less
        than equal-width on 30 of 30 seeds at prevalence 0.05, n = 20,000);
      - under PERFECT calibration at low prevalence, equal-mass ECE has the HIGHER noise floor (about +0.0095 against
        +0.0052 at prevalence 0.02, n = 2,000, 20 bins);
      - root-mean-square error against the truth favoured equal-mass in 9 of 18 conditions.
    ECE is never unbiased: even when perfectly calibrated it has a positive noise floor of about sum_b w_b * sqrt(2/pi)
    * SE_b, which grows with B and shrinks with n. ECE values are therefore comparable ONLY at matched n, B and binning,
    and a cross-domain ECE difference must be judged against that floor (e.g. with a paired bootstrap)."""
    y, p = validate(y_true, y_pred_proba)
    name = f"ece_{binning}_{n_bins}"
    bad, p, note = _guard(name, y, p)
    if bad:
        return bad
    n_b, conf, obs = _bin_table(y, p, n_bins, binning)
    return MetricResult(name, float(np.sum(n_b / len(y) * np.abs(obs - conf))), len(y), note=note,
                        details={"binning": binning, "n_bins": n_bins, "n_nonempty_bins": len(n_b),
                                 "min_bin_n": int(n_b.min())})


def maximum_calibration_error(y_true, y_pred_proba, n_bins: int = 10, binning: str = "equal_mass") -> MetricResult:
    """MCE = max over non-empty bins of |mean(y)_b - mean(p)_b|. Worst-case and noisy: with equal-width bins it is
    usually set by the thinnest bin (the bin n is reported in details)."""
    y, p = validate(y_true, y_pred_proba)
    name = f"mce_{binning}_{n_bins}"
    bad, p, note = _guard(name, y, p)
    if bad:
        return bad
    n_b, conf, obs = _bin_table(y, p, n_bins, binning)
    gap = np.abs(obs - conf)
    k = int(np.argmax(gap))
    return MetricResult(name, float(gap[k]), len(y), note=note,
                        details={"binning": binning, "n_bins": n_bins, "worst_bin_n": int(n_b[k]),
                                 "worst_bin_mean_pred": float(conf[k])})


def adaptive_calibration_error(y_true, y_pred_proba, n_bins: int = 10) -> MetricResult:
    """ACE (Nixon et al. 2019): equal-mass ranges, computed for BOTH classes (p for class 1 and 1 - p for class 0),
    then the unweighted mean of |accuracy - confidence| over all ranges and classes.

    For binary problems the class-0 term mirrors the class-1 term exactly, and equal-mass bins carry equal weight, so
    ACE equals equal-mass ECE up to bin-boundary rounding. It is reported for comparability with the ML literature but
    is redundant with equal-mass ECE."""
    y, p = validate(y_true, y_pred_proba)
    name = f"ace_{n_bins}"
    bad, p, note = _guard(name, y, p)
    if bad:
        return bad
    gaps = []
    for yc, pc in ((y, p), (1 - y, 1 - p)):
        _, conf, obs = _bin_table(yc, pc, n_bins, "equal_mass")
        gaps.append(np.abs(obs - conf))
    return MetricResult(name, float(np.mean(np.concatenate(gaps))), len(y), note=note, details={"n_bins": n_bins})


def signed_calibration_error(y_true, y_pred_proba, n_bins: int = 10, binning: str = "equal_mass") -> MetricResult:
    """Direction-preserving calibration error. Sign convention: POSITIVE = OVER-prediction (predicted risk above
    observed), NEGATIVE = UNDER-prediction. For anaemia screening, under-prediction in the low-risk region is the
    harmful direction: a confidently wrong "not anaemic".

    value = sum_b w_b (mean(p)_b - mean(y)_b), which telescopes EXACTLY to mean(p) - mean(y) whatever the binning.
    Over- and under-prediction in different bins therefore cancel, so a signed scalar alone hides an S-shaped failure.
    details holds the decomposition ECE = over + under: over = sum_b w_b max(conf - obs, 0), under = sum_b w_b
    max(obs - conf, 0), plus the per-bin signed gaps. Report the decomposition, not just the scalar."""
    y, p = validate(y_true, y_pred_proba)
    name = f"signed_ce_{binning}_{n_bins}"
    bad, p, note = _guard(name, y, p)
    if bad:
        return bad
    n_b, conf, obs = _bin_table(y, p, n_bins, binning)
    w = n_b / len(y)
    d = conf - obs
    return MetricResult(name, float(np.sum(w * d)), len(y), note=note,
                        details={"over_prediction": float(np.sum(w * np.maximum(d, 0))),
                                 "under_prediction": float(np.sum(w * np.maximum(-d, 0))),
                                 "per_bin_signed": d.tolist(), "per_bin_n": n_b.tolist(),
                                 "per_bin_mean_pred": conf.tolist()})


# ================================================================================================ family B
class InterceptSlope(NamedTuple):
    intercept: MetricResult  # calibration-in-the-large, slope fixed at 1. 0 is ideal
    slope: MetricResult  # 1 is ideal


def _glm_logit(y, X, offset=None):
    import statsmodels.api as sm

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        fit = sm.GLM(y, X, family=sm.families.Binomial(), offset=offset).fit()
    msgs = [str(w.message) for w in caught]
    return fit, msgs


def calibration_intercept_and_slope(y_true, y_pred_proba, alpha: float = 0.05, clip_eps: float | None = None) -> InterceptSlope:
    """Logistic recalibration (Cox 1958):
        slope:     logit P(y=1) = a + b * logit(p)        -> b, with a Wald CI. b = 1 is ideal; b < 1 means
                                                             overconfident (predictions too extreme).
        intercept: logit P(y=1) = a + 1 * logit(p)        (offset) -> a, with a Wald CI. a = 0 is ideal.
    Sign convention: a > 0 means observed risk is HIGHER than predicted (UNDER-prediction); a < 0 means over-prediction.
    A logit shift of +delta applied to calibrated predictions therefore gives a = -delta.

    The slope result's details also carry `slope_model_intercept` (the intercept of the JOINT model, with b estimated).
    Phase 4 finding: under logit-linear miscalibration, the joint (intercept, slope) pair is base-rate invariant (pure
    prior shift: intercept = logit(prev_t) - logit(prev_s) and slope = 1; pure slope error: intercept = 0, slope = b),
    whereas the slope-fixed intercept absorbs any slope error by an amount that depends on the location of the logits,
    and therefore on prevalence."""
    y, p = validate(y_true, y_pred_proba)
    out = []
    for name in ("calibration_intercept", "calibration_slope"):
        bad, pc, note = _guard(name, y, p, both_classes=True, open_interval=True, clip_eps=clip_eps)
        if bad:
            out.append(bad)
            continue
        lp = special.logit(pc)
        if name == "calibration_slope":
            fit, msgs = _glm_logit(y, np.column_stack([np.ones_like(lp), lp]))
            est, se = float(fit.params[1]), float(fit.bse[1])
            extra = {"slope_model_intercept": float(fit.params[0]), "slope_model_intercept_se": float(fit.bse[0])}
        else:
            fit, msgs = _glm_logit(y, np.ones((len(y), 1)), offset=lp)
            est, se = float(fit.params[0]), float(fit.bse[0])
            extra = {}
        z = stats.norm.ppf(1 - alpha / 2)
        if msgs:
            note = "; ".join(filter(None, [note, "statsmodels: " + " | ".join(sorted(set(msgs)))]))
        out.append(MetricResult(name, est, len(y), note=note,
                                details={"se": se, "ci_low": est - z * se, "ci_high": est + z * se, "alpha": alpha,
                                         "converged": bool(fit.converged), **extra}))
    return InterceptSlope(*out)


def _smooth_curve(y, p, smoother, df, frac, clip_eps):
    """Returns (fitted smoothed P(y=1 | p) at each p, predictor for new p, note) or raises ValueError."""
    if smoother == "spline":
        from patsy import build_design_matrices, dmatrix

        lp = special.logit(p)
        design = dmatrix(f"cr(x, df={df}, constraints='center')", {"x": lp})
        fit, msgs = _glm_logit(y, np.asarray(design))

        def predict(newp):
            newp = np.clip(newp, p.min(), p.max())  # no extrapolation outside the observed range
            (X,) = build_design_matrices([design.design_info], {"x": special.logit(newp)})
            return special.expit(np.asarray(X) @ fit.params)

        return np.asarray(fit.mu), predict, msgs  # mu = fitted mean response on the probability scale
    if smoother == "lowess":
        from statsmodels.nonparametric.smoothers_lowess import lowess

        fitted = lowess(y.astype(float), p, frac=frac, it=0, return_sorted=False)  # it=0: no robustness iterations for binary y
        fitted = np.clip(fitted, 0, 1)
        order = np.argsort(p)

        def predict(newp):
            return np.interp(newp, p[order], fitted[order])

        return fitted, predict, []
    raise ValueError("smoother must be 'spline' or 'lowess'")


def integrated_calibration_index(y_true, y_pred_proba, smoother: str = "spline", df: int = 4, frac: float = 0.75,
                                 clip_eps: float | None = None) -> MetricResult:
    """ICI (Austin & Steyerberg 2019): mean |smoothed calibration curve(p_i) - p_i| over the observed predictions, with
    E50, E90 and Emax in details.

    smoother "spline" (default): logistic regression of y on a natural cubic regression spline of logit(p) with `df`
    degrees of freedom. It is a proper probability model, has little boundary bias and needs p strictly in (0, 1).
    "lowess": local-linear smoother of y on p (span `frac`, no robustness iterations); this is the original proposal,
    but it is slow for large n and biased at the boundaries.
    ICI is binning-free but smoother-dependent, and has a positive noise floor of roughly sqrt(df / n)."""
    y, p = validate(y_true, y_pred_proba)
    name = f"ici_{smoother}"
    bad, pc, note = _guard(name, y, p, both_classes=True, open_interval=(smoother == "spline"), clip_eps=clip_eps)
    if bad:
        return bad
    fitted, _, msgs = _smooth_curve(y, pc, smoother, df, frac, clip_eps)
    err = np.abs(np.asarray(fitted) - pc)
    if msgs:
        note = "; ".join(filter(None, [note, "statsmodels: " + " | ".join(sorted(set(msgs)))]))
    return MetricResult(name, float(err.mean()), len(y), note=note,
                        details={"E50": float(np.median(err)), "E90": float(np.percentile(err, 90)),
                                 "Emax": float(err.max()), "smoother": smoother, "df": df, "frac": frac})


def observed_expected_ratio(y_true, y_pred_proba, alpha: float = 0.05) -> MetricResult:
    """O/E = sum(y) / sum(p). 1 is ideal; > 1 means under-prediction. CI uses a Poisson approximation on O:
    exp(log(O/E) +/- z / sqrt(O))."""
    y, p = validate(y_true, y_pred_proba)
    bad, p, note = _guard("observed_expected_ratio", y, p)
    if bad:
        return bad
    o, e = float(y.sum()), float(p.sum())
    if e == 0:
        return MetricResult("observed_expected_ratio", np.nan, len(y), reason="expected count is 0")
    r = o / e
    z = stats.norm.ppf(1 - alpha / 2)
    ci = (r * np.exp(-z / np.sqrt(o)), r * np.exp(z / np.sqrt(o))) if o > 0 else (np.nan, np.nan)
    return MetricResult("observed_expected_ratio", r, len(y), note=note,
                        details={"observed": o, "expected": e, "ci_low": ci[0], "ci_high": ci[1]})


def reliability_curve(y_true, y_pred_proba, n_bins: int = 10, binning: str = "equal_mass", smoother: str = "spline",
                      df: int = 4, n_grid: int = 200, clip_eps: float | None = None) -> dict:
    """Data for a reliability diagram.

    binned: one row per non-empty bin with n, mean_pred, observed rate and a Wilson 95% CI. Bins with n < MIN_CELL are
            flagged `suppressed` and their observed rate and CI are set to NaN.
    smoothed: the smoothed calibration curve on a grid spanning the 1st to 99th percentile of the predictions (no
              extrapolation), or None with a reason when it cannot be fitted."""
    y, p = validate(y_true, y_pred_proba)
    rows = []
    for b in bin_indices(p, n_bins, binning):
        n = len(b)
        k = int(y[b].sum())
        lo, hi = _wilson(k, n)
        sup = n < MIN_CELL
        rows.append({"n": n, "mean_pred": float(p[b].mean()), "obs_rate": np.nan if sup else k / n,
                     "ci_low": np.nan if sup else lo, "ci_high": np.nan if sup else hi, "suppressed": sup})
    binned = pd.DataFrame(rows)
    out = {"binned": binned, "smoothed": None, "smoothed_reason": None, "n": len(y)}
    bad, pc, _ = _guard("reliability_smoothed", y, p, both_classes=True, open_interval=(smoother == "spline"),
                        clip_eps=clip_eps)
    if bad:
        out["smoothed_reason"] = bad.reason
        return out
    _, predict, _ = _smooth_curve(y, pc, smoother, df, 0.75, clip_eps)
    grid = np.linspace(*np.percentile(pc, [1, 99]), n_grid)
    out["smoothed"] = pd.DataFrame({"pred": grid, "smoothed_obs": predict(grid)})
    return out


def _wilson(k, n, z=1.959963984540054):
    if n == 0:
        return np.nan, np.nan
    ph = k / n
    den = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / den
    h = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


# ================================================================================================ discrimination
def discrimination_metrics(y_true, y_pred_proba, threshold: float = 0.5) -> dict:
    """AUROC, AUPRC (average precision), and sensitivity and specificity at `threshold` (positive if p >= threshold).

    AUROC depends only on the ORDER of the scores and is invariant to any strictly increasing transform. That is why it
    cannot see monotone miscalibration (the basis of Claim 1).
    AUPRC is base-rate dependent: a random classifier scores the prevalence, so AUPRC is not comparable across domains
    with different prevalence without an explicit adjustment. details gives `auprc_minus_base_rate`, the adjustment
    used by the international blood-donor comparison studies, which subtracted the deferral rate (that study's base
    rate). (That citation comes from the project brief; the exact reference is to be added in Phase 7.)
    Sensitivity and specificity at a fixed threshold move with any monotone distortion that moves scores across the
    threshold."""
    y, p = validate(y_true, y_pred_proba)
    from sklearn.metrics import average_precision_score, roc_auc_score

    out = {}
    for name in ("auroc", "auprc", "sensitivity", "specificity"):
        bad, _, note = _guard(name, y, p, both_classes=True)
        if bad:
            out[name] = bad
            continue
        if name == "auroc":
            out[name] = MetricResult(name, float(roc_auc_score(y, p)), len(y), note=note)
        elif name == "auprc":
            ap, base = float(average_precision_score(y, p)), float(y.mean())
            out[name] = MetricResult(name, ap, len(y), note=note,
                                     details={"base_rate": base, "auprc_minus_base_rate": ap - base})
        else:
            pos = p >= threshold
            cls = 1 if name == "sensitivity" else 0
            m = y == cls
            hit = pos[m] if cls == 1 else ~pos[m]
            if m.sum() < MIN_CELL:
                out[name] = MetricResult(name, np.nan, int(m.sum()),
                                         reason=f"suppressed: {int(m.sum())} class-{cls} cases < {MIN_CELL}")
            else:
                out[name] = MetricResult(name, float(hit.mean()), int(m.sum()), note=note,
                                         details={"threshold": threshold, "n_total": len(y)})
    return out
