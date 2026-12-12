"""Claim 1 v2 analysis functions (registration `docs/claim1_registration_v2.md`, tag `claim1-v2-registration`).

Competence gate (§2); ΔAUROC independent and paired bootstraps, equivalence classification and regimes (§3);
calibration on the uncensored logit (D-042); label-free EM prior correction (Saerens et al. 2002); cross-fitted
label-free alignment for paired devices (§4 B iii); out-of-sample Youden threshold; oracle-slope check; the §7 rule.
Scores are LOGITS throughout (s); probabilities only where a threshold or net benefit needs them.
"""
from __future__ import annotations

import numpy as np
from scipy import special
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold

from pallorshift.config import MIN_CELL, RANDOM_SEED
from pallorshift.evaluation import calibration as C
from pallorshift.evaluation.decomposition import logistic_ab
from pallorshift.evaluation.device_agreement import youden_threshold

MARGIN, GATE, Z95 = 0.05, 0.65, 1.959964


# ------------------------------------------------------------------------------------------------ models
def tuned_model(seed: int = RANDOM_SEED, n_jobs: int = 1):
    """§4 A: median imputation + indicators -> standardisation -> L2 logistic; C by inner 5-fold CV on log loss."""
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GridSearchCV
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    pipe = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler(),
                         LogisticRegression(max_iter=5000))
    return GridSearchCV(pipe, {"logisticregression__C": np.logspace(-4, 2, 13)}, scoring="neg_log_loss",
                        cv=StratifiedKFold(5, shuffle=True, random_state=seed), n_jobs=n_jobs)


def fit_deployed(factory, X, y, seed: int = RANDOM_SEED):
    """Model on all (X, y) + Platt on its 5-fold out-of-fold predictions (house `_fit_calibrated`); returns a function
    X -> uncensored deployed logit."""
    from pallorshift.evaluation.shift import _fit_calibrated

    mdl, platt, _ = _fit_calibrated(factory, X, y, 5, seed)
    a, b = platt.params["a"], platt.params["b"]

    def deployed(Xn):
        return a + b * mdl.decision_function(Xn)
    deployed.model = mdl
    return deployed


def home_oof(factory, X, y, seed: int = RANDOM_SEED, n_folds: int = 5) -> np.ndarray:
    """§2 nested home estimate: the whole fit_deployed procedure inside each outer participant-level training fold."""
    s = np.full(len(y), np.nan)
    for tr, te in StratifiedKFold(n_folds, shuffle=True, random_state=seed).split(X, y):
        s[te] = fit_deployed(factory, X[tr], y[tr], seed)(X[te])
    return s


# ------------------------------------------------------------------------------------------------ bootstrap
def strat_idx(y, n_boot: int, seed: int) -> list[np.ndarray]:
    """Participant resamples within label strata (prevalence fixed)."""
    rng, y = np.random.default_rng(seed), np.asarray(y)
    groups = [np.flatnonzero(y == v) for v in np.unique(y)]
    return [np.concatenate([rng.choice(g, len(g)) for g in groups]) for _ in range(n_boot)]


def auroc(y, s) -> float:
    return float(roc_auc_score(y, s))


def competence_gate(y, s_oof, n_boot: int = 2000, seed: int = RANDOM_SEED, gate: float = GATE) -> dict:
    """§2: home out-of-fold AUROC with a 95% percentile CI; passes if the lower bound >= gate."""
    y, s = np.asarray(y), np.asarray(s_oof, float)
    d = np.array([auroc(y[i], s[i]) for i in strat_idx(y, n_boot, seed)])
    lo, hi = np.quantile(d, [0.025, 0.975])
    return {"auroc": auroc(y, s), "ci_low": float(lo), "ci_high": float(hi), "passed": bool(lo >= gate)}


def delta_auroc_independent(y_h, s_h, y_t, s_t, n_boot: int = 2000, seed: int = RANDOM_SEED) -> dict:
    """§3: target − home AUROC; home and target bootstrapped independently; 90% percentile CI."""
    y_h, s_h, y_t, s_t = map(np.asarray, (y_h, s_h, y_t, s_t))
    dh = np.array([auroc(y_h[i], s_h[i]) for i in strat_idx(y_h, n_boot, seed)])
    dt = np.array([auroc(y_t[i], s_t[i]) for i in strat_idx(y_t, n_boot, seed + 1)])
    lo, hi = np.quantile(dt - dh, [0.05, 0.95])
    return {"delta": auroc(y_t, s_t) - auroc(y_h, s_h), "ci90_low": float(lo), "ci90_high": float(hi)}


def delta_auroc_paired(y, s_a, s_b, n_boot: int = 2000, seed: int = RANDOM_SEED) -> dict:
    """§3: AUROC(s_b) − AUROC(s_a) on the same participants; one paired bootstrap; 90% percentile CI."""
    y, s_a, s_b = map(np.asarray, (y, s_a, s_b))
    d = np.array([auroc(y[i], s_b[i]) - auroc(y[i], s_a[i]) for i in strat_idx(y, n_boot, seed)])
    lo, hi = np.quantile(d, [0.05, 0.95])
    return {"delta": auroc(y, s_b) - auroc(y, s_a), "ci90_low": float(lo), "ci90_high": float(hi)}


def classify_auroc(lo: float, hi: float, margin: float = MARGIN) -> str:
    if -margin < lo and hi < margin:
        return "EQUIVALENT"
    if hi < -margin:
        return "DEGRADED"
    return "INDETERMINATE (improved)" if lo > margin else "INDETERMINATE"


# ------------------------------------------------------------------------------------------------ calibration
def ici_logit(y, s, df: int = 4) -> tuple[float, float, float]:
    """ICI, E50, E90 on the logit scale (no probability clipping): spline of y on s, as calibration.ICI."""
    from patsy import dmatrix

    y, s = np.asarray(y, int), np.asarray(s, float)
    fit, _ = C._glm_logit(y, np.asarray(dmatrix(f"cr(x, df={df}, constraints='center')", {"x": s})))
    err = np.abs(np.asarray(fit.mu) - special.expit(s))
    return float(err.mean()), float(np.median(err)), float(np.percentile(err, 90))


def calibration_logit(y, s) -> dict:
    """§3: calibration-in-the-large (offset model) and slope (joint a + b·s), Wald 95% CIs; ICI/E50/E90; fails flag."""
    y, s = np.asarray(y, int), np.asarray(s, float)
    fit, _ = C._glm_logit(y, np.ones((len(y), 1)), offset=s)
    citl, se_c = float(fit.params[0]), float(fit.bse[0])
    a, b, se_a, se_b = logistic_ab(y, s, se=True)
    ici, e50, e90 = ici_logit(y, s)
    d = {"citl": citl, "citl_ci_low": citl - Z95 * se_c, "citl_ci_high": citl + Z95 * se_c, "cal_a": a,
         "cal_a_ci_low": a - Z95 * se_a, "cal_a_ci_high": a + Z95 * se_a, "slope": b, "slope_ci_low": b - Z95 * se_b,
         "slope_ci_high": b + Z95 * se_b, "ici": ici, "e50": e50, "e90": e90}
    d["calibration_fails"] = bool(not (d["citl_ci_low"] <= 0 <= d["citl_ci_high"])
                                  or not (d["slope_ci_low"] <= 1 <= d["slope_ci_high"]))
    return d


def regime(auroc_class: str, calibration_fails: bool) -> str:
    if not calibration_fails:
        return "R3"
    return {"EQUIVALENT": "R1", "DEGRADED": "R2"}.get(auroc_class, "R4")


# ------------------------------------------------------------------------------------------------ corrections
def prior_shift(s, pi_s: float, pi_t: float) -> np.ndarray:
    return np.asarray(s, float) + special.logit(pi_t) - special.logit(pi_s)


def em_prior(s, pi_s: float, tol: float = 1e-8, max_iter: int = 1000) -> dict:
    """Saerens, Latinne & Decaestecker (2002): target prior from unlabelled posteriors calibrated to pi_s. Uses no
    label. Returns the estimate and the corrected logits."""
    pi = float(pi_s)
    for it in range(1, max_iter + 1):
        new = float(special.expit(prior_shift(s, pi_s, pi)).mean())
        done = abs(new - pi) < tol
        pi = new
        if done:
            break
    return {"pi_hat": pi, "iterations": it, "converged": bool(done), "s_corrected": prior_shift(s, pi_s, pi)}


def oracle_recalibration(y, s, seed: int = RANDOM_SEED, n_folds: int = 5) -> dict:
    """§3 (ii): cross-fitted logistic recalibration on target labels, USED only if the whole-target slope > 0."""
    y, s = np.asarray(y, int), np.asarray(s, float)
    _, b = logistic_ab(y, s)
    out = np.full(len(y), np.nan)
    for tr, te in StratifiedKFold(n_folds, shuffle=True, random_state=seed).split(s, y):
        a_, b_ = logistic_ab(y[tr], s[tr])
        out[te] = a_ + b_ * s[te]
    return {"slope": float(b), "used": bool(b > 0), "s_recal": out if b > 0 else None}


# ------------------------------------------------------------------------------------------------ thresholds
wilson = C._wilson


def threshold_metrics(y, positive, min_cell: int = MIN_CELL) -> dict:
    """Sensitivity, specificity, PPV, NPV with Wilson CIs; a ratio whose denominator is < min_cell is NaN (HC5)."""
    y, pos = np.asarray(y).astype(bool), np.asarray(positive).astype(bool)
    out = {}
    for name, k, n in (("sens", (pos & y).sum(), y.sum()), ("spec", (~pos & ~y).sum(), (~y).sum()),
                       ("ppv", (pos & y).sum(), pos.sum()), ("npv", (~pos & ~y).sum(), (~pos).sum())):
        ok = n >= max(min_cell, 1)
        lo, hi = wilson(int(k), int(n)) if ok else (np.nan, np.nan)
        out.update({name: k / n if ok else np.nan, f"{name}_ci_low": lo, f"{name}_ci_high": hi,
                    f"{name}_n": int(n) if ok else np.nan})  # a denominator < min_cell is itself suppressed
    return out


def net_benefit(y, p, t: float) -> float:
    y, treat = np.asarray(y, int), np.asarray(p, float) >= t
    return float(((treat & (y == 1)).sum() - (treat & (y == 0)).sum() * t / (1 - t)) / len(y))


def oof_youden(x, y, n_folds: int = 10, seed: int = RANDOM_SEED, positive_below: bool = True) -> np.ndarray:
    """§4 B ii: per participant, the Youden threshold chosen on the OTHER folds (out-of-sample)."""
    x, y = np.asarray(x, float), np.asarray(y, int)
    t = np.full(len(y), np.nan)
    for tr, te in StratifiedKFold(n_folds, shuffle=True, random_state=seed).split(x, y):
        t[te] = youden_threshold(x[tr], y[tr], positive_below)
    return t


# ------------------------------------------------------------------------------------------------ alignment
def mean_ratio_map(x, ref) -> np.ndarray:
    return np.asarray(x, float) * np.mean(ref) / np.mean(x)


def quantile_map(x, ref) -> np.ndarray:
    """Empirical quantile mapping of x onto ref's distribution (mid-ranks, linear interpolation); monotone."""
    from scipy.stats import rankdata

    x, ref = np.asarray(x, float), np.sort(np.asarray(ref, float))
    q = (rankdata(x) - 0.5) / len(x)
    return np.interp(q, (np.arange(len(ref)) + 0.5) / len(ref), ref)


MAPPINGS = {"mean_ratio": mean_ratio_map, "quantile": quantile_map}


def cross_fitted_alignment(src_x, tgt_x, y, seed: int, mapping: str) -> dict:
    """§4 B iii. Halves stratified on y. Per direction: the source half's src_x and y fit the model (logit = a + b·x)
    and the Youden threshold and give the reference distribution; the evaluation half contributes ONLY its unlabelled
    tgt_x to the mapping; its src_x and y never enter a fit. Returns per-participant logits and positives (pooled
    over both directions) for: aligned, raw (no alignment), home (model on the evaluation half's src_x)."""
    src_x, tgt_x, y = np.asarray(src_x, float), np.asarray(tgt_x, float), np.asarray(y, int)
    n = len(y)
    out = {k: np.full(n, np.nan) for k in ("s_aligned", "s_raw", "s_home", "threshold")}
    out["half"] = np.full(n, -1)
    for h, (fit, ev) in enumerate(StratifiedKFold(2, shuffle=True, random_state=seed).split(src_x, y)):
        a, b = logistic_ab(y[fit], src_x[fit])
        t = youden_threshold(src_x[fit], y[fit], positive_below=b < 0)
        mapped = MAPPINGS[mapping](tgt_x[ev], src_x[fit])
        out["s_aligned"][ev], out["s_raw"][ev], out["s_home"][ev] = a + b * mapped, a + b * tgt_x[ev], a + b * src_x[ev]
        out["threshold"][ev], out["half"][ev] = t, h
        out.setdefault("mapped", np.full(n, np.nan))[ev] = mapped
        out.setdefault("positive_below", np.zeros(n, bool))[ev] = b < 0
    return out


# ------------------------------------------------------------------------------------------------ verdict (§7)
def verdict(real: list[dict], c_shows_r1: bool) -> tuple[str, str]:
    """real: dicts with analysis ('A-primary' | 'A-secondary' | 'B'), gate_passed, regime, cost_deterioration."""
    ok = [r for r in real if r["gate_passed"]]
    for r in ok:
        if r["analysis"] in ("A-primary", "B") and r["regime"] == "R1" and r["cost_deterioration"]:
            return "SUPPORTED ON REAL SHIFT", f"{r['analysis']} R1 with clinical-cost deterioration"
    why = [f"{r['analysis']} R2" for r in ok if r["regime"] == "R2"]
    why += [f"{r['analysis']} R1 without clinical-cost deterioration" for r in ok
            if r["regime"] == "R1" and r["analysis"] in ("A-primary", "B")]
    why += ["A-secondary R1" for r in ok if r["regime"] == "R1" and r["analysis"] == "A-secondary"]
    if why or c_shows_r1:
        return "PARTIALLY SUPPORTED", "; ".join(why + (["C shows R1 (controlled perturbation)"] if c_shows_r1 else []))
    if ok and all(r["regime"] == "R3" for r in ok):
        return "NOT SUPPORTED", "every gate-passing real-shift analysis R3"
    return "NOT DETERMINED at this precision", "no R1/R2 on real shift, C without R1, not all R3"
