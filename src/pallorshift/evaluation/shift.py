"""Distribution-shift evaluation framework (Phase 5). Built and verified on synthetic data before any real data.

Everything here REUSES the Phase 4 measurement layer (calibration.py, bootstrap.py, recalibration.py); nothing in this
module re-implements a calibration metric. What it adds is the experimental design around those metrics:

- evaluate_regimes:            pooled random split vs leave-one-stratum-out (LOSO) vs within-stratum, tidy long output
- calibration_transfer:        conditions A (deploy as-is), B (target recalibration), C (target-trained ceiling) and
                               the paired-bootstrap transfer gaps behind Claim 1
- attribute_shift:             prior / covariate (slope) / residual-nonlinearity decomposition behind Claim 2
- net_benefit, decision_curve, benefit_forgone: the common currency for discrimination and calibration failures
- label_noise_attribution:     bounds the share of degradation that label-instrument error alone explains (risk R2)
- confounding_check:           instrument-by-stratum association (risk R3)
- cox_recalibration_test, paired_calibration_difference_test, power_*: tests and power used by the above

Conventions
- Predicted probabilities are clipped to [CLIP, 1 - CLIP] before logit-based metrics (logistic regression can round
  to exactly 0 or 1 in float64); the clip count is recorded by Phase 4 as a note.
- Calibration intercept: the JOINT intercept a in logit P(y) = a + b logit(p) (Phase 4 primary measure), a > 0 means
  under-prediction; slope b < 1 means overconfident.
- Hard constraint 5: any stratum with fewer than MIN_CELL rows is suppressed. Whole-stratum procedures raise
  `Suppressed`; the long-format harness turns that into NaN rows with an explicit reason.
"""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy import special, stats
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from pallorshift.config import MIN_CELL, RANDOM_SEED
from pallorshift.evaluation import calibration as C
from pallorshift.evaluation.bootstrap import BootstrapResult, paired_bootstrap_difference
from pallorshift.evaluation.recalibration import PlattScaling

CLIP = 1e-12
REGIMES = ("pooled", "loso", "within")
ALL = "ALL"  # pseudo-stratum: every row that has a prediction in all three regimes


class Suppressed(ValueError):
    """Raised when a stratum is too small (n < MIN_CELL, or too few cases) to support the requested statistic."""


def default_model():
    """Standardised logistic regression. The model is not the research object; the harness is."""
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))


def _clip(p):
    return np.clip(np.asarray(p, dtype=float), CLIP, 1 - CLIP)


def _check_trainable(y, what):
    y = np.asarray(y)
    k = int(min(y.sum(), len(y) - y.sum()))
    if len(y) < MIN_CELL or k < 2:
        raise Suppressed(f"suppressed: {what} has n={len(y)} and {k} in the minority class "
                         f"(need n >= {MIN_CELL} and >= 2 per class)")
    return k


def _oof(model_factory, X, y, n_folds, seed):
    """Out-of-fold predicted probabilities plus the (train, test) index pairs used."""
    k = _check_trainable(y, "training data")
    folds = StratifiedKFold(n_splits=min(n_folds, k), shuffle=True, random_state=seed)
    p, pairs = np.full(len(y), np.nan), []
    for tr, te in folds.split(X, y):
        p[te] = model_factory().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
        pairs.append((tr, te))
    return p, pairs


# ================================================================================================ per-cell metrics
PRIMARY = ("auroc", "calibration_intercept", "calibration_slope")
SECONDARY = ("ici", "ici_E50", "ici_E90", "ece_equal_mass")


def cell_metrics(y, p) -> list[dict]:
    """Primary metrics (AUROC, joint intercept and slope with Wald CIs) and secondary metrics (ICI, E50, E90,
    equal-mass ECE). Secondary metrics are only comparable between cells with matched n and prevalence: in this
    module that holds across REGIMES within one stratum (identical rows), never across strata."""
    y, p = np.asarray(y, dtype=int), np.asarray(p, dtype=float)
    pc = _clip(p)
    d = C.discrimination_metrics(y, pc)["auroc"]
    cs = C.calibration_intercept_and_slope(y, pc).slope
    ici = C.integrated_calibration_index(y, pc)
    ece = C.expected_calibration_error(y, pc, 10, "equal_mass")
    nan_ci = {"ci_low": np.nan, "ci_high": np.nan}
    rows = [{"metric": "auroc", "value": d.value, **nan_ci, "n": d.n, "reason": d.reason}]
    if cs.ok:
        a, se_a, z = cs.details["slope_model_intercept"], cs.details["slope_model_intercept_se"], stats.norm.ppf(0.975)
        rows += [{"metric": "calibration_intercept", "value": a, "ci_low": a - z * se_a, "ci_high": a + z * se_a,
                  "n": cs.n, "reason": None},
                 {"metric": "calibration_slope", "value": cs.value, "ci_low": cs.details["ci_low"],
                  "ci_high": cs.details["ci_high"], "n": cs.n, "reason": None}]
    else:
        rows += [{"metric": m, "value": np.nan, **nan_ci, "n": cs.n, "reason": cs.reason}
                 for m in ("calibration_intercept", "calibration_slope")]
    rows += [{"metric": "ici", "value": ici.value, **nan_ci, "n": ici.n, "reason": ici.reason}]
    rows += [{"metric": f"ici_{e}", "value": ici.details.get(e, np.nan), **nan_ci, "n": ici.n, "reason": ici.reason}
             for e in ("E50", "E90")]
    rows += [{"metric": "ece_equal_mass", "value": ece.value, **nan_ci, "n": ece.n, "reason": ece.reason},
             {"metric": "prevalence", "value": float(y.mean()) if len(y) >= MIN_CELL else np.nan, **nan_ci,
              "n": len(y), "reason": None if len(y) >= MIN_CELL else f"suppressed: n={len(y)} < {MIN_CELL}"}]
    for r in rows:
        r["role"] = "primary" if r["metric"] in PRIMARY else ("secondary" if r["metric"] in SECONDARY else "descriptive")
    return rows


def _suppressed_rows(n, reason):
    return [{"metric": m, "value": np.nan, "ci_low": np.nan, "ci_high": np.nan, "n": n, "reason": reason,
             "role": "primary" if m in PRIMARY else ("secondary" if m in SECONDARY else "descriptive")}
            for m in (*PRIMARY, *SECONDARY, "prevalence")]


# ================================================================================================ Task 2: regimes
@dataclass
class ShiftEvaluation:
    results: pd.DataFrame  # tidy: regime, stratum, block, metric, value, ci_low, ci_high, n, role, reason
    predictions: pd.DataFrame  # one row per input row: stratum, label, p_pooled, p_loso, p_within
    splits: list = field(default_factory=list)  # (regime, unit, train_positions, test_positions) for the leakage audit


def evaluate_regimes(df: pd.DataFrame, features: list[str], block: str, stratum_col: str = "stratum",
                     label_col: str = "y_gold", model_factory=default_model, n_folds: int = 5,
                     seed: int = RANDOM_SEED) -> ShiftEvaluation:
    """Run the three regimes on the SAME rows so that every comparison between regimes is paired:
    pooled:  K-fold random cross-validation over all strata (the published-literature design); every row gets one
             out-of-fold prediction.
    loso:    for each stratum, a model trained on all other strata predicts that stratum.
    within:  K-fold cross-validation inside each stratum (the achievable ceiling for that stratum).
    Results are reported per stratum and for ALL (rows predicted in every regime). A stratum with n < MIN_CELL, or
    too few cases to train, gets NaN rows with the reason in every regime; it is never silently computed.
    Leakage is asserted for every split: no row is in both train and test, and every row is predicted at most once
    per regime."""
    X = df[features].to_numpy(dtype=float)
    y = df[label_col].to_numpy().astype(int)
    s = df[stratum_col].astype("str").to_numpy()
    n = len(df)
    strata = list(dict.fromkeys(s))
    preds = {r: np.full(n, np.nan) for r in REGIMES}
    splits, suppressed = [], {}

    def record(regime, unit, tr, te):
        if np.intersect1d(tr, te).size:
            raise AssertionError(f"leakage: {regime}/{unit} has rows in both train and test")
        if np.isfinite(preds[regime][te]).any():
            raise AssertionError(f"{regime}/{unit}: a row was predicted twice")
        splits.append((regime, unit, tr, te))

    p, pairs = _oof(model_factory, X, y, n_folds, seed)
    for i, (tr, te) in enumerate(pairs):
        record("pooled", f"fold{i}", tr, te)
    preds["pooled"] = p
    for st in strata:
        te = np.flatnonzero(s == st)
        tr = np.flatnonzero(s != st)
        if len(te) < MIN_CELL:
            suppressed[st] = f"suppressed: stratum n={len(te)} < {MIN_CELL}"
            continue
        try:
            _check_trainable(y[tr], f"LOSO training set without {st}")
            record("loso", st, tr, te)
            preds["loso"][te] = model_factory().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
            pw, wpairs = _oof(model_factory, X[te], y[te], n_folds, seed)
        except Suppressed as e:
            suppressed[st] = f"{e} (stratum {st})"
            preds["loso"][te] = np.nan
            continue
        for i, (a, b) in enumerate(wpairs):
            record("within", f"{st}/fold{i}", te[a], te[b])
        preds["within"][te] = pw

    rows = []
    complete = np.all([np.isfinite(preds[r]) for r in REGIMES], axis=0)
    for regime in REGIMES:
        for st in [*strata, ALL]:
            if st in suppressed:
                cells = _suppressed_rows(int((s == st).sum()), suppressed[st])
            else:
                m = complete if st == ALL else (s == st) & complete
                cells = cell_metrics(y[m], preds[regime][m])
            rows += [{"regime": regime, "stratum": st, "block": block, **c} for c in cells]
    res = pd.DataFrame(rows)[["regime", "stratum", "block", "metric", "value", "ci_low", "ci_high", "n", "role",
                              "reason"]]
    pr = pd.DataFrame({"stratum": s, "label": y, **{f"p_{r}": preds[r] for r in REGIMES}}, index=df.index)
    return ShiftEvaluation(res, pr, splits)


def transfer_loss(results: pd.DataFrame) -> pd.DataFrame:
    """Per (block, stratum): what deployment to an unseen stratum costs relative to the within-stratum ceiling, and
    what the pooled split reports. Columns: auroc_{regime}, slope_{regime}, intercept_{regime}, ici_{regime},
    auroc_loss = within - loso, ici_excess = loso - within (matched rows), cal_dev_{regime} = |b - 1| + |a|."""
    w = results.pivot_table(index=["block", "stratum"], columns=["metric", "regime"], values="value", dropna=False)
    out = pd.DataFrame(index=w.index)
    for r in REGIMES:
        out[f"auroc_{r}"] = w[("auroc", r)]
        out[f"slope_{r}"] = w[("calibration_slope", r)]
        out[f"intercept_{r}"] = w[("calibration_intercept", r)]
        out[f"ici_{r}"] = w[("ici", r)]
        out[f"cal_dev_{r}"] = (out[f"slope_{r}"] - 1).abs() + out[f"intercept_{r}"].abs()
    out["auroc_loss"] = out["auroc_within"] - out["auroc_loso"]
    out["ici_excess"] = out["ici_loso"] - out["ici_within"]
    return out.reset_index()


# ================================================================================================ tests used throughout
def cox_recalibration_test(y, p) -> C.MetricResult:
    """Likelihood-ratio test of perfect calibration, H0: (a, b) = (0, 1) in logit P(y) = a + b logit(p), 2 df. This is
    the joint test that the (intercept, slope) pair "excludes (0, 1)". value = LR statistic, details hold p, a, b."""
    y, p = np.asarray(y, dtype=int), _clip(p)
    cs = C.calibration_intercept_and_slope(y, p).slope
    if not cs.ok:
        return C.MetricResult("cox_recalibration_lr", np.nan, cs.n, reason=cs.reason)
    a, b = cs.details["slope_model_intercept"], cs.value
    q = _clip(special.expit(a + b * special.logit(p)))

    def ll(r):
        return float(np.sum(y * np.log(r) + (1 - y) * np.log1p(-r)))

    lr = max(0.0, 2 * (ll(q) - ll(p)))
    return C.MetricResult("cox_recalibration_lr", lr, len(y), details={"p_value": float(stats.chi2.sf(lr, 2)),
                                                                        "a": a, "b": b})


def paired_calibration_difference_test(y, p1, p2) -> dict:
    """Do two models (e.g. fragile vs robust block) differ in calibration on the SAME rows? Stacks both sets of
    predictions, fits logit P(y) = a + b lp + g (da + db lp) with g = model-2 indicator, and Wald-tests (da, db) = 0
    with cluster-robust covariance (cluster = row), which accounts for each row appearing twice. 2 df.
    CAVEAT (Phase 5 finding): the test conditions on the two FITTED models. Their own estimation error makes their
    calibration differ slightly even without any shift, and a large target detects it. With 4000 source rows and a
    target of 800 its size is about 0.07-0.10 averaged over source draws (Phase 5b: 0.092 at prevalence 0.3, 0.074 at
    0.5, 500 replicates each); the 0.19 reported in Phase 5 was ONE source draw (seed 42, prevalence 0.5), and single
    draws ranged 0.06-0.18. 0.055-0.075 with 40000 source rows. On real data, use it only together with refitting both models on
    bootstrap resamples of the source, or against the within-stratum reference, before reading a difference as
    Claim 3 evidence."""
    import statsmodels.api as sm

    y = np.asarray(y, dtype=int)
    k = int(min(y.sum(), len(y) - y.sum()))
    if k < MIN_CELL:  # with fewer events the stacked fit separates and the sandwich Wald test is anti-conservative
        return {"chi2": np.nan, "p_value": np.nan, "d_intercept": np.nan, "d_slope": np.nan, "n": len(y),
                "reason": f"suppressed: {k} in the minority class < {MIN_CELL}"}
    lp = np.concatenate([special.logit(_clip(p1)), special.logit(_clip(p2))])
    g = np.repeat([0.0, 1.0], len(y))
    X = np.column_stack([np.ones_like(lp), lp, g, g * lp])
    try:
        fit = sm.GLM(np.tile(y, 2), X, family=sm.families.Binomial()).fit(
            cov_type="cluster", cov_kwds={"groups": np.tile(np.arange(len(y)), 2)})
        beta, V = fit.params[2:], fit.cov_params()[2:, 2:]
        chi2 = float(beta @ np.linalg.solve(V, beta))
    except (np.linalg.LinAlgError, ValueError) as e:  # separation / singular information at very small n
        return {"chi2": np.nan, "p_value": np.nan, "d_intercept": np.nan, "d_slope": np.nan, "n": len(y),
                "reason": f"not estimable: {type(e).__name__}"}
    if not np.isfinite(chi2):
        return {"chi2": np.nan, "p_value": np.nan, "d_intercept": np.nan, "d_slope": np.nan, "n": len(y),
                "reason": "not estimable: non-finite Wald statistic"}
    return {"chi2": chi2, "p_value": float(stats.chi2.sf(chi2, 2)), "d_intercept": float(beta[0]),
            "d_slope": float(beta[1]), "n": len(y), "reason": None}


# ================================================================================================ Task 3: transfer
@dataclass
class TransferResult:
    conditions: pd.DataFrame  # condition x metric (A, B, C)
    discrimination_gap: BootstrapResult  # AUROC(A) - AUROC(C), paired over target evaluation rows
    calibration_gap: BootstrapResult  # ICI(A) - ICI(B), paired over target evaluation rows
    cox_test_A: C.MetricResult
    claim1: dict
    y_eval: np.ndarray
    p: dict  # {"A": ..., "B": ..., "C": ...} on the target evaluation rows
    source_y: np.ndarray
    source_p: np.ndarray  # source-calibrated out-of-fold predictions on the source (calibrated by construction)
    params: dict
    eval_index: pd.Index  # df index labels of the target evaluation rows (e.g. to look up gold Hb)


def _fit_calibrated(model_factory, X, y, n_folds, seed):
    """Model fitted on all of (X, y) plus a Platt calibrator fitted on its out-of-fold predictions."""
    oof, _ = _oof(model_factory, X, y, n_folds, seed)
    platt = PlattScaling(clip_eps=CLIP).fit(y, oof)
    return model_factory().fit(X, y), platt, platt.apply(oof)


def calibration_transfer(df: pd.DataFrame, features: list[str], target: str, sources: list[str] | None = None,
                         stratum_col: str = "stratum", label_col: str = "y_gold", model_factory=default_model,
                         target_fit_frac: float = 0.5, n_folds: int = 5, n_boot: int = 2000, alpha: float = 0.05,
                         seed: int = RANDOM_SEED) -> TransferResult:
    """Source -> target transfer under three conditions, all evaluated on the same held-out target rows:
    A  source model + source-fitted Platt calibrator, no recalibration          (deployment reality)
    B  source model + Platt calibrator fitted on the target-fit half           (recalibration only, no retraining)
    C  model trained on the target-fit half + its own Platt calibrator         (ceiling)
    The target is split (stratified on the label) into a fit part (`target_fit_frac`) and an evaluation part.
    Gaps (paired bootstrap over evaluation rows, label-stratified, `n_boot` resamples):
        calibration transfer gap    = ICI(A) - ICI(B)    (B and A have identical ranking, so this is pure calibration)
        discrimination transfer gap = AUROC(A) - AUROC(C)
    Claim 1 in its testable form: the AUROC gap CI contains 0 AND the Cox test rejects (a, b) = (0, 1) for A.
    The bootstrap treats the fitted calibrators as fixed (their own estimation error is not propagated)."""
    X = df[features].to_numpy(dtype=float)
    y = df[label_col].to_numpy().astype(int)
    s = df[stratum_col].astype("str").to_numpy()
    sources = [x for x in dict.fromkeys(s) if x != target] if sources is None else list(sources)
    src, tgt = np.isin(s, sources), s == target
    _check_trainable(y[tgt], f"target stratum {target}")
    if tgt.sum() < 2 * MIN_CELL:
        raise Suppressed(f"suppressed: target {target} n={int(tgt.sum())} cannot be split into two parts of >= {MIN_CELL}")
    ti = np.flatnonzero(tgt)
    fit_i, ev_i = train_test_split(ti, train_size=target_fit_frac, stratify=y[ti], random_state=seed)
    _check_trainable(y[fit_i], f"target-fit part of {target}")
    _check_trainable(y[ev_i], f"target-evaluation part of {target}")
    if np.intersect1d(fit_i, ev_i).size or np.intersect1d(np.flatnonzero(src), ti).size:
        raise AssertionError("leakage between source, target-fit and target-evaluation rows")

    model_s, platt_s, source_p = _fit_calibrated(model_factory, X[src], y[src], n_folds, seed)
    raw_eval, raw_fit = model_s.predict_proba(X[ev_i])[:, 1], model_s.predict_proba(X[fit_i])[:, 1]
    pA = platt_s.apply(raw_eval)
    platt_b = PlattScaling(clip_eps=CLIP).fit(y[fit_i], raw_fit)
    pB = platt_b.apply(raw_eval)
    model_t, platt_t, _ = _fit_calibrated(model_factory, X[fit_i], y[fit_i], n_folds, seed)
    pC = platt_t.apply(model_t.predict_proba(X[ev_i])[:, 1])
    ye = y[ev_i]

    rows = []
    for k, pk in (("A", pA), ("B", pB), ("C", pC)):
        cox = cox_recalibration_test(ye, pk)
        for r in cell_metrics(ye, pk):
            rows.append({"condition": k, **r})
        rows.append({"condition": k, "metric": "cox_lr_p_value", "value": cox.details.get("p_value", np.nan),
                     "ci_low": np.nan, "ci_high": np.nan, "n": cox.n, "reason": cox.reason, "role": "test"})
    cond = pd.DataFrame(rows)

    def auroc(yy, a, b, c, which):
        return C.discrimination_metrics(yy, {"A": a, "B": b, "C": c}[which])["auroc"]

    def ici(yy, a, b, c, which):
        return C.integrated_calibration_index(yy, _clip({"A": a, "B": b, "C": c}[which]))

    arrays = (ye, pA, pB, pC)
    dgap = paired_bootstrap_difference(lambda *a: auroc(*a, "A"), lambda *a: auroc(*a, "C"), *arrays,
                                       n_resamples=n_boot, seed=seed, strata=ye)
    cgap = paired_bootstrap_difference(lambda *a: ici(*a, "A"), lambda *a: ici(*a, "B"), *arrays,
                                       n_resamples=n_boot, seed=seed, strata=ye)
    coxA = cox_recalibration_test(ye, pA)
    claim1 = {"auroc_gap_A_minus_C": dgap.point, "auroc_gap_ci": (dgap.lower, dgap.upper),
              "auroc_gap_indistinguishable_from_zero": dgap.contains(0.0),
              "ici_gap_A_minus_B": cgap.point, "ici_gap_ci": (cgap.lower, cgap.upper),
              "cox_lr_A": coxA.value, "cox_p_A": coxA.details.get("p_value", np.nan),
              "calibration_A_excludes_ideal": bool(coxA.details.get("p_value", 1.0) < alpha)}
    claim1["claim1_supported"] = claim1["auroc_gap_indistinguishable_from_zero"] and claim1["calibration_A_excludes_ideal"]
    params = {"target": target, "sources": sources, "n_source": int(src.sum()), "n_target_fit": len(fit_i),
              "n_target_eval": len(ev_i), "platt_source": platt_s.params, "platt_target_on_source_model": platt_b.params,
              "n_boot": n_boot, "seed": seed, "alpha": alpha}
    return TransferResult(cond, dgap, cgap, coxA, claim1, ye, {"A": pA, "B": pB, "C": pC}, y[src], source_p, params,
                          df.index[ev_i])


# ================================================================================================ Task 4: attribution
def _centred_intercept(y, p, centre):
    """A in logit P(y) = logit(p) + A + (b - 1)(logit(p) - centre): the calibration intercept measured AT the source
    centre, so a slope change pivoting about the source mean logit does not leak into it. Returns (A, se(A), b, se(b))."""
    q = special.expit(special.logit(_clip(p)) - centre)
    cs = C.calibration_intercept_and_slope(y, _clip(q)).slope
    if not cs.ok:
        raise Suppressed(cs.reason)
    return (cs.details["slope_model_intercept"] - centre, cs.details["slope_model_intercept_se"], cs.value,
            cs.details["se"])


def attribute_shift(y_target, p_target, y_source, p_source, alpha: float = 0.05, n_null: int = 200,
                    seed: int = RANDOM_SEED) -> dict:
    """Decompose the miscalibration of a source-calibrated model on a target into three components.

    p_source: the model's calibrated predictions on (held-out) SOURCE rows; p_target: the same model on the target.
    1 PRIOR (label shift): predicted intercept displacement delta = logit(prev_t) - logit(prev_s), against the OBSERVED
      displacement A_t - A_s, where A is the intercept measured at the source mean logit c_s (pure prior shift moves
      A by exactly delta and leaves b = 1). remainder = observed - predicted.
    2 COVARIATE (slope): the joint calibration slope b on the target, with CI; a ranking-preserving score distortion
      moves b.
    3 RESIDUAL NONLINEARITY: Platt-recalibrate on the target (the best linear-on-logit correction), then ICI, E50 and
      E90 of what remains. Its null floor is the (1 - alpha) quantile of the same statistic over `n_null` parametric
      bootstrap replicates in which the recalibrated model is true (Platt refitted each time).
    Each component is flagged at level alpha. Also returned: an ICI "waterfall" (ICI as deployed, after correcting
    the prior component only, after full linear recalibration) for plotting in one unit, and the target's
    calibration curve (Phase 4 reliability_curve), which is required evidence because the (a, b) split is exact only
    for logit-linear miscalibration."""
    yt, pt = np.asarray(y_target, dtype=int), _clip(p_target)
    ys, ps = np.asarray(y_source, dtype=int), _clip(p_source)
    _check_trainable(yt, "attribution target")
    _check_trainable(ys, "attribution source")
    z = stats.norm.ppf(1 - alpha / 2)
    c_s = float(np.mean(special.logit(ps)))
    A_s, se_As, _, _ = _centred_intercept(ys, ps, c_s)
    A_t, se_At, b, se_b = _centred_intercept(yt, pt, c_s)
    pi_s, pi_t = ys.mean(), yt.mean()
    delta = float(special.logit(pi_t) - special.logit(pi_s))
    se_delta = float(np.sqrt(1 / (len(yt) * pi_t * (1 - pi_t)) + 1 / (len(ys) * pi_s * (1 - pi_s))))
    obs, se_obs = A_t - A_s, float(np.hypot(se_At, se_As))
    rem, se_rem = obs - delta, float(np.hypot(se_obs, se_delta))

    platt = PlattScaling(clip_eps=CLIP).fit(yt, pt)
    q = _clip(platt.apply(pt))
    ici_lin = C.integrated_calibration_index(yt, q)
    rng = np.random.default_rng(seed)
    null = []
    for _ in range(n_null):
        ystar = rng.binomial(1, q)
        if ystar.min() == ystar.max():
            continue
        qs = _clip(PlattScaling(clip_eps=CLIP).fit(ystar, pt).apply(pt))
        null.append(C.integrated_calibration_index(ystar, qs).value)
    null = np.asarray(null)
    floor = float(np.quantile(null, 1 - alpha))
    ici_A = C.integrated_calibration_index(yt, pt).value
    ici_prior = C.integrated_calibration_index(yt, _clip(special.expit(special.logit(pt) + delta))).value

    comp = pd.DataFrame([
        {"component": "prior", "quantity": "predicted_intercept_shift", "value": delta,
         "ci_low": delta - z * se_delta, "ci_high": delta + z * se_delta, "present": abs(delta) > z * se_delta},
        {"component": "prior", "quantity": "observed_intercept_shift", "value": obs,
         "ci_low": obs - z * se_obs, "ci_high": obs + z * se_obs, "present": abs(obs) > z * se_obs},
        {"component": "prior", "quantity": "unexplained_intercept_remainder", "value": rem,
         "ci_low": rem - z * se_rem, "ci_high": rem + z * se_rem, "present": abs(rem) > z * se_rem},
        {"component": "covariate", "quantity": "calibration_slope", "value": b,
         "ci_low": b - z * se_b, "ci_high": b + z * se_b, "present": abs(b - 1) > z * se_b},
        {"component": "residual", "quantity": "ici_after_linear_recalibration", "value": ici_lin.value,
         "ci_low": np.nan, "ci_high": floor, "present": ici_lin.value > floor},
        {"component": "residual", "quantity": "E50_after_linear_recalibration", "value": ici_lin.details["E50"],
         "ci_low": np.nan, "ci_high": np.nan, "present": np.nan},
        {"component": "residual", "quantity": "E90_after_linear_recalibration", "value": ici_lin.details["E90"],
         "ci_low": np.nan, "ci_high": np.nan, "present": np.nan},
    ])
    comp["n_target"], comp["n_source"] = len(yt), len(ys)
    flags = {"prior": bool(comp.loc[0, "present"]), "intercept_remainder": bool(comp.loc[2, "present"]),
             "covariate": bool(comp.loc[3, "present"]), "residual": bool(comp.loc[4, "present"])}
    return {"components": comp, "flags": flags,
            "waterfall": {"ici_as_deployed": ici_A, "ici_after_prior_correction": ici_prior,
                          "ici_after_linear_recalibration": ici_lin.value, "residual_null_floor": floor,
                          "prior_part": ici_A - ici_prior, "linear_part": ici_prior - ici_lin.value},
             "residual_null_p": float(np.mean(null >= ici_lin.value)) if len(null) else np.nan,
             "curve": C.reliability_curve(yt, pt), "centre_logit_source": c_s}


# ================================================================================================ Task 5: net benefit
def net_benefit(y_true, y_pred_proba, threshold: float) -> float:
    """NB = TP/n - FP/n * pt / (1 - pt), treating everyone with p >= pt (Vickers & Elkin 2006)."""
    y, p = C.validate(y_true, y_pred_proba)
    if not 0 < threshold < 1:
        raise ValueError("threshold must be in (0, 1)")
    if len(y) < MIN_CELL:
        return np.nan
    treat = p >= threshold
    n = len(y)
    return float(np.sum(treat & (y == 1)) / n - np.sum(treat & (y == 0)) / n * threshold / (1 - threshold))


def decision_curve(y_true, y_pred_proba, thresholds=None) -> pd.DataFrame:
    """Net benefit of the model, of treating everyone and of treating no one (always 0) over `thresholds`."""
    y, p = C.validate(y_true, y_pred_proba)
    thresholds = np.linspace(0.02, 0.6, 59) if thresholds is None else np.asarray(thresholds, dtype=float)
    prev = y.mean()
    return pd.DataFrame({"threshold": thresholds,
                         "nb_model": [net_benefit(y, p, t) for t in thresholds],
                         "nb_treat_all": prev - (1 - prev) * thresholds / (1 - thresholds) if len(y) >= MIN_CELL
                         else np.nan,
                         "nb_treat_none": 0.0})


def benefit_forgone(y_true, p_deployed, p_recalibrated, threshold: float) -> dict:
    """Same model, same ranking, same clinical threshold pt: net benefit with the source calibration as deployed
    (condition A) versus with target recalibration (condition B). Positive = benefit lost to miscalibration alone.
    Expressed also per 1000 people screened (net true positives forgone)."""
    nb_a, nb_b = net_benefit(y_true, p_deployed, threshold), net_benefit(y_true, p_recalibrated, threshold)
    return {"threshold": threshold, "nb_deployed": nb_a, "nb_recalibrated": nb_b, "benefit_forgone": nb_b - nb_a,
            "net_true_positives_forgone_per_1000": 1000 * (nb_b - nb_a)}


# ================================================================================================ Task 6: label noise
def estimate_label_noise(gold_continuous, measured_continuous) -> dict:
    """Systematic bias and random SD of a measurement against the gold measurement on the same samples (in SEWA:
    capillary or venous HemoCue against the lab analyser, in whatever latent units the labels are defined on)."""
    d = np.asarray(measured_continuous, dtype=float) - np.asarray(gold_continuous, dtype=float)
    d = d[np.isfinite(d)]
    if len(d) < MIN_CELL:
        raise Suppressed(f"suppressed: {len(d)} paired measurements < {MIN_CELL}")
    return {"bias": float(d.mean()), "sd": float(d.std(ddof=1)), "n_pairs": len(d)}


def _primary(y, p):
    out = {"auroc": C.discrimination_metrics(y, p)["auroc"].value}
    cs = C.calibration_intercept_and_slope(y, p).slope
    out["calibration_intercept"] = cs.details.get("slope_model_intercept", np.nan) if cs.ok else np.nan
    out["calibration_slope"] = cs.value
    return out


def label_noise_attribution(p, y_noisy, noise_bias: float, noise_sd: float, gold_continuous=None, y_gold=None,
                            n_sim: int = 500, alpha: float = 0.05, seed: int = RANDOM_SEED) -> dict:
    """How much of an observed degradation can label-instrument error alone explain? (risk R2)

    Labels are 1[latent > 0]; the noisy instrument reads latent + N(noise_bias, noise_sd).
    GOLD mode (gold_continuous given; in SEWA the lab-analyser Hb): label-noise-only replicates are simulated EXACTLY
      from the observed gold values, y* = 1[gold + m* > 0]. Then
        noise effect (observed)  = metric(p, y_noisy) - metric(p, y_gold), compared with its simulated interval;
        degradation beyond noise = the model's miscalibration against GOLD labels (Cox test vs (0, 1)).
    MODEL-LATENT mode (no gold available): under H0 "the model is calibrated for the gold label and only label noise
      acts", latent* = logit(p) + Logistic(0, 1) and y* = 1[latent* + m* > 0]; the observed noisy-label metrics are
      compared with that null. This assumes the latent residual given the score is standard logistic, which a real
      instrument scale need not satisfy (see the Phase 5 report): prefer gold mode.
    Verdict: exceeds_label_noise is True when degradation beyond label noise is detected at level alpha (gold mode:
    Cox test on gold labels; model-latent mode: any primary metric outside its Bonferroni (alpha/3) null interval)."""
    p = _clip(p)
    yn = np.asarray(y_noisy, dtype=int)
    _check_trainable(yn, "label-noise attribution sample")
    rng = np.random.default_rng(seed)
    observed = _primary(yn, p)
    mode = "gold" if gold_continuous is not None else "model_latent"
    sims = []
    if mode == "gold":
        g = np.asarray(gold_continuous, dtype=float)
        yg = (g > 0).astype(int) if y_gold is None else np.asarray(y_gold, dtype=int)
        gold = _primary(yg, p)
        for _ in range(n_sim):
            ys = (g + rng.normal(noise_bias, noise_sd, len(g)) > 0).astype(int)
            if ys.min() != ys.max():
                m = _primary(ys, p)
                sims.append({k: m[k] - gold[k] for k in m})
    else:
        gold = None
        lp = special.logit(p)
        for _ in range(n_sim):
            lat = lp + rng.logistic(0.0, 1.0, len(p))
            ys = (lat + rng.normal(noise_bias, noise_sd, len(p)) > 0).astype(int)
            if ys.min() != ys.max():
                sims.append(_primary(ys, p))
    sims = pd.DataFrame(sims)
    a = alpha / 3 if mode == "model_latent" else alpha
    rows = []
    for k in observed:
        lo, med, hi = np.quantile(sims[k].dropna(), [a / 2, 0.5, 1 - a / 2])
        row = {"metric": k, "vs_noisy": observed[k]}
        if mode == "gold":
            eff = observed[k] - gold[k]
            row.update({"vs_gold": gold[k], "noise_effect_observed": eff, "noise_effect_simulated": med,
                        "sim_low": lo, "sim_high": hi, "noise_effect_consistent": bool(lo <= eff <= hi)})
        else:
            row.update({"null_median": med, "null_low": lo, "null_high": hi,
                        "outside_null": bool(not lo <= observed[k] <= hi), "excess_over_null": observed[k] - med})
        rows.append(row)
    table = pd.DataFrame(rows)
    if mode == "gold":
        cox = cox_recalibration_test(yg, p)
        exceeds = bool(cox.details.get("p_value", 1.0) < alpha)
        excess = {"calibration_intercept_vs_gold": gold["calibration_intercept"],
                  "calibration_slope_vs_gold": gold["calibration_slope"], "cox_p_vs_gold": cox.details.get("p_value")}
    else:
        exceeds = bool(table["outside_null"].any())
        excess = dict(zip(table["metric"], table["excess_over_null"]))
    verdict = ("degradation EXCEEDS label noise: residual miscalibration remains against gold-standard labels"
               if exceeds and mode == "gold" else
               "degradation EXCEEDS label noise: observed metrics fall outside the label-noise-only null"
               if exceeds else "degradation is consistent with label noise alone; no covariate shift attributed")
    return {"mode": mode, "table": table, "exceeds_label_noise": exceeds, "excess": excess, "verdict": verdict,
            "n_sim_used": len(sims), "noise": {"bias": noise_bias, "sd": noise_sd}}


# ================================================================================================ Task 7: confounding
def confounding_check(df: pd.DataFrame, stratum_cols: list[str], instrument_cols: list[str], alpha: float = 0.05,
                      min_effect: float = 0.1, n_perm: int = 2000, seed: int = RANDOM_SEED):
    """Is label-instrument availability or type associated with any stratum variable? (risk R3)

    Categorical instrument column (or any column with <= 10 distinct values): cross-tabulation with missing values as
    their own level "missing", so AVAILABILITY and TYPE are tested together; Pearson chi-square test of independence
    (Monte Carlo permutation p-value, `n_perm` permutations, when more than 20% of expected counts are below 5);
    effect size Cramer's V. Numeric instrument column (> 10 distinct values, e.g. a capillary-minus-lab difference):
    Kruskal-Wallis across strata, effect size epsilon-squared, plus an availability chi-square when values are
    missing. A numeric stratum column with > 10 distinct values is cut into quartile bands.
    CONFOUNDED = p < alpha AND effect >= min_effect (default 0.1: a small association by Cohen's convention for V;
    with thousands of rows a trivial association would otherwise be "significant").
    Returns (summary, crosstabs). Crosstab cells below MIN_CELL are suppressed (NaN) in the returned tables; the
    tests themselves use the full counts."""
    rng = np.random.default_rng(seed)
    summary, tabs = [], {}

    def chi_test(a, b):
        tab = pd.crosstab(a, b)
        if min(tab.shape) < 2:
            return tab, np.nan, np.nan, np.nan, "constant: no variation to test"
        chi2, pv, _, exp = stats.chi2_contingency(tab.to_numpy(), correction=False)
        method = "chi-square"
        if (exp < 5).mean() > 0.2:
            bb = b.to_numpy()
            hits = sum(stats.chi2_contingency(pd.crosstab(a.to_numpy(), rng.permutation(bb)).to_numpy(),
                                              correction=False)[0] >= chi2 for _ in range(n_perm))
            pv, method = (hits + 1) / (n_perm + 1), "chi-square, permutation p"
        v = float(np.sqrt(chi2 / (tab.to_numpy().sum() * (min(tab.shape) - 1))))
        return tab, float(chi2), float(pv), v, method

    for sc in stratum_cols:
        st = df[sc]
        if pd.api.types.is_numeric_dtype(st) and st.nunique() > 10:
            st = pd.qcut(st, 4, duplicates="drop").astype("str")
        st = st.astype("str").fillna("missing")
        for ic in instrument_cols:
            col = df[ic]
            numeric = pd.api.types.is_numeric_dtype(col) and col.nunique() > 10
            tests = []
            if numeric:
                avail = col.notna().map({True: "available", False: "missing"})
                if avail.nunique() > 1:
                    tests.append(("availability", avail))
                groups = [col[(st == k) & col.notna()].to_numpy() for k in st.unique()]
                groups = [g for g in groups if len(g) >= MIN_CELL]
                if len(groups) >= 2:
                    H, pv = stats.kruskal(*groups)
                    n_ = sum(len(g) for g in groups)
                    eps = float((H - len(groups) + 1) / (n_ - len(groups)))
                    summary.append({"stratum_col": sc, "instrument_col": ic, "aspect": "value",
                                    "method": "Kruskal-Wallis", "statistic": float(H), "p_value": float(pv),
                                    "effect_size": eps, "effect_measure": "epsilon_squared",
                                    "confounded": bool(pv < alpha and eps >= min_effect / 10), "n": n_})
            else:
                tests.append(("availability_and_type", col.astype("str").fillna("missing")))
            for aspect, b in tests:
                tab, chi2, pv, v, method = chi_test(st, b)
                summary.append({"stratum_col": sc, "instrument_col": ic, "aspect": aspect, "method": method,
                                "statistic": chi2, "p_value": pv, "effect_size": v, "effect_measure": "cramers_v",
                                "confounded": bool(np.isfinite(pv) and pv < alpha and v >= min_effect),
                                "n": int(tab.to_numpy().sum())})
                tabs[(sc, ic, aspect)] = tab.astype(float).mask(tab < MIN_CELL)
    out = pd.DataFrame(summary)
    out["thresholds"] = f"alpha={alpha}; cramers_v>={min_effect}; epsilon_squared>={min_effect / 10}"
    return out, tabs


# ================================================================================================ Task 9: power
def power_slope_departure(n: int, prevalence: float, slope: float, discrimination: float = 0.8, n_rep: int = 200,
                          alpha: float = 0.05, seed: int = RANDOM_SEED) -> dict:
    """Probability that the Wald CI of the calibration slope excludes 1 when the true slope is `slope`, in a stratum
    of n rows at `prevalence` (predictions from make_calibrated + inject_slope_distortion). Replicates in which the
    slope is not estimable count as non-detections and are reported; a replicate is estimable only with at least
    MIN_CELL cases AND MIN_CELL non-cases (hard constraint 5 applied to events: below that the Wald test is
    unreliable, and SEWA cells that thin are not analysable anyway)."""
    from pallorshift.evaluation.synthetic import inject_slope_distortion, make_calibrated

    hits = failed = 0
    for r in range(n_rep):
        sset = make_calibrated(n, prevalence, discrimination, seed=seed + r)
        q = inject_slope_distortion(sset.p_pred, slope)[0] if slope != 1 else sset.p_pred
        cs = C.calibration_intercept_and_slope(sset.y, _clip(q), alpha=alpha).slope
        if not cs.ok or min(sset.y.sum(), n - sset.y.sum()) < MIN_CELL:
            failed += 1
            continue
        hits += not cs.details["ci_low"] <= 1 <= cs.details["ci_high"]
    return {"n": n, "prevalence": prevalence, "effect_slope": slope, "power": hits / n_rep,
            "not_estimable": failed / n_rep, "n_rep": n_rep}


def power_block_difference(n: int, prevalence: float, fragile_slope: float, n_rep: int = 200, alpha: float = 0.05,
                           n_source: int = 40000, seed: int = RANDOM_SEED) -> dict:
    """Probability that paired_calibration_difference_test separates the fragile from the robust block on a held-out
    stratum of n rows, when that stratum's fragile features are scaled by 1 / fragile_slope (inducing a fragile
    calibration slope of about `fragile_slope`; the robust block is unaffected). Models are trained once on an
    undistorted source of n_source rows at the same prevalence. n_source is large BY DESIGN: the paired test treats
    the fitted models as fixed, and with a 4000-row source its size at a target n of 800 is about 0.07-0.10 averaged
    over source draws (0.19 for the single source draw seed 42 reported in Phase 5; see Phase 5b). The two models' own
    estimation error is real and detectable. 40000 isolates the target-n question; power on real data,
    where source uncertainty must be propagated (see paired_calibration_difference_test), is lower. Estimability rule as power_slope_departure (via the
    test's own >= MIN_CELL-per-class guard)."""
    from pallorshift.evaluation.synthetic import StratumSpec, make_stratified_cohort

    src, prm = make_stratified_cohort([StratumSpec(n_source, prevalence)], reference_prevalence=prevalence,
                                      seed=seed)
    models = {}
    for blk in ("fragile", "robust"):
        cols = prm["blocks"][blk]
        models[blk] = (cols, _fit_calibrated(default_model, src[cols].to_numpy(), src["y_gold"].to_numpy(), 5, seed))
    hits = failed = 0
    for r in range(n_rep):
        tgt, _ = make_stratified_cohort([StratumSpec(n, prevalence, scale=1 / fragile_slope)],
                                        reference_prevalence=prevalence, seed=seed + 1 + r)
        y = tgt["y_gold"].to_numpy().astype(int)
        pr = {}
        for blk, (cols, (m, platt, _)) in models.items():
            pr[blk] = platt.apply(m.predict_proba(tgt[cols].to_numpy())[:, 1])
        t = paired_calibration_difference_test(y, pr["fragile"], pr["robust"])
        if not np.isfinite(t["p_value"]):
            failed += 1
            continue
        hits += t["p_value"] < alpha
    return {"n": n, "prevalence": prevalence, "effect_slope": fragile_slope, "power": hits / n_rep,
            "not_estimable": failed / n_rep, "n_rep": n_rep}


def minimum_n(power_table: pd.DataFrame, target_power: float = 0.8) -> float:
    """Smallest n reaching target_power, by linear interpolation in log(n) between the grid points that bracket it;
    NaN if the largest n on the grid does not reach it (report as '> max n')."""
    t = power_table.sort_values("n")
    n, pw = t["n"].to_numpy(dtype=float), t["power"].to_numpy(dtype=float)
    above = np.flatnonzero(pw >= target_power)
    if not len(above):
        return np.nan
    i = above[0]
    if i == 0:
        return float(n[0])
    x0, x1, y0, y1 = np.log(n[i - 1]), np.log(n[i]), pw[i - 1], pw[i]
    return float(np.exp(x0 + (target_power - y0) * (x1 - x0) / (y1 - y0)))


# ================================================================================================ Phase 5b: corrected block test
class GroupSampler:
    """Stratified cluster bootstrap. Whole groups (participants; or any grouping whose rows are correlated) are drawn
    with replacement within each stratum, so within-group correlation is preserved and stratum sizes (in groups) are
    kept fixed. A group's stratum is the stratum of its first row."""

    def __init__(self, groups, strata):
        groups, strata = np.asarray(groups), np.asarray(strata).astype(str)
        uniq, first, inv = np.unique(groups, return_index=True, return_inverse=True)
        self.order = np.argsort(inv, kind="stable")  # rows sorted by group
        self.sizes = np.bincount(inv)
        self.starts = np.concatenate([[0], np.cumsum(self.sizes)[:-1]])
        gstrat = strata[first]
        self.by_stratum = [np.flatnonzero(gstrat == s) for s in np.unique(gstrat)]
        self.groups = uniq

    def draw(self, rng) -> np.ndarray:
        """Row positions (into the arrays given at construction) of one resample."""
        chosen = np.concatenate([rng.choice(g, len(g), replace=True) for g in self.by_stratum])
        sz = self.sizes[chosen]
        offs = np.repeat(self.starts[chosen] - np.cumsum(sz) + sz, sz) + np.arange(sz.sum())
        return self.order[offs]


BLOCK_STATS = ("d_slope_departure", "d_intercept_departure", "d_slope", "d_intercept", "d_slope_sq_departure",
               "d_ici", "d_wald")
# Phase 5b candidates evaluated against the test of record d_slope_departure (docs/phase_reports/
# phase5b_test_correction.md); reported, never tested:
# d_slope_sq_departure = (b_A - 1)^2 - (b_B - 1)^2: identical p-values to d_slope_departure (same sign in every draw).
# d_ici = ICI_A - ICI_B: a DESCRIPTIVE secondary (no power gain, direction-tilted).
# d_wald = W_A - W_B, W = 2-df Wald statistic of (a, b) = (0, 1): DISQUALIFIED, it blames whichever block has b < 1.
# d_slope (signed) is DESCRIPTIVE only: it tests a different hypothesis (direction, not magnitude of departure).


def _wald_perfect_calibration(y, p) -> float:
    """2-df Wald statistic for H0 (a, b) = (0, 1) in logit P(y) = a + b logit(p), using the fitted covariance (Wald is
    invariant to the affine reparametrisation, so the uncentred joint fit is used)."""
    lp = special.logit(_clip(p))
    fit, _ = C._glm_logit(y, np.column_stack([np.ones_like(lp), lp]))
    d = np.asarray(fit.params) - np.array([0.0, 1.0])
    return float(d @ np.linalg.solve(np.asarray(fit.cov_params()), d))


def _block_calibration(model_a, model_b, Xa_tr, Xb_tr, Xa_t, Xb_t, y_t):
    """Per block: centred intercept A (at that block's training mean logit) and joint slope b on the target, then the
    block-A-minus-block-B differences. Departures: |b - 1| and |A|; positive d_* = block A degrades MORE.
    ICI is NOT compared across strata (Phase 4 rule: it is prevalence-dependent). d_ici is a PAIRED within-stratum
    difference: both blocks are scored on the same target rows, so n and prevalence are identical on both sides and
    the prevalence dependence cancels within the comparison; the Phase 4 rule is not violated."""
    out = {}
    for k, m, Xtr, Xt in (("a", model_a, Xa_tr, Xa_t), ("b", model_b, Xb_tr, Xb_t)):
        centre = float(np.mean(special.logit(_clip(m.predict_proba(Xtr)[:, 1]))))
        p = m.predict_proba(Xt)[:, 1]
        A, _, b, _ = _centred_intercept(y_t, p, centre)
        out[k] = (A, b, C.integrated_calibration_index(y_t, _clip(p)).value, _wald_perfect_calibration(y_t, p))
    (Aa, ba, ia, wa), (Ab, bb, ib, wb) = out["a"], out["b"]
    return {"d_slope_departure": abs(ba - 1) - abs(bb - 1), "d_intercept_departure": abs(Aa) - abs(Ab),
            "d_slope": ba - bb, "d_intercept": Aa - Ab, "d_slope_sq_departure": (ba - 1) ** 2 - (bb - 1) ** 2,
            "d_ici": ia - ib, "d_wald": wa - wb, "slope_a": ba, "slope_b": bb, "intercept_a": Aa,
            "intercept_b": Ab, "ici_a": ia, "ici_b": ib, "wald_a": wa, "wald_b": wb}


@dataclass
class BlockRobustnessResult:
    table: pd.DataFrame  # statistic, point, ci_low, ci_high, p_value, n_boot_used
    draws: pd.DataFrame  # one row per resample (NaN where the resample was not estimable)
    params: dict
    train_indices: list | None = None  # positional row indices of each training resample, if requested


def _events_ok(y):
    y = np.asarray(y)
    return min(int(y.sum()), int(len(y) - y.sum())) >= MIN_CELL


def block_robustness_test(df: pd.DataFrame, features_a: list[str], features_b: list[str], target: str,
                          stratum_col: str = "stratum", label_col: str = "y_gold", group_col: str | None = None,
                          sources: list[str] | None = None, model_factory=default_model, n_boot: int = 1000,
                          resample_target: bool = True, ci: float = 0.95, seed: int = RANDOM_SEED,
                          return_indices: bool = False) -> BlockRobustnessResult:
    """Is feature block A less robust than block B on the held-out `target` stratum? (Claim 3; Phase 5b.)

    Corrects the Phase 5 defect of paired_calibration_difference_test, which conditions on two FITTED models: here
    BOTH blocks are refitted on each of `n_boot` stratified cluster-bootstrap resamples of the TRAINING data (groups =
    `group_col`, e.g. the participant ID; rows if None), so training-set variability is propagated.
    resample_target=True (METHOD OF RECORD) also resamples the target groups on each draw, with the same target
    resample for both blocks, so test-set variability is propagated as well. resample_target=False conditions on the
    observed target rows (it answers "on THESE target rows" and is anti-conservative for a population claim).

    LOSO structure: training rows come only from `sources` (default: all strata except the target), and any group
    that has rows in the target stratum is removed from training (a participant photographed under two lighting
    conditions must not be on both sides).
    Statistics (block A minus block B, measured on the target): d_slope_departure = |b_A - 1| - |b_B - 1| (PRIMARY),
    d_intercept_departure = |A_A| - |A_B| (intercept centred at each block's training mean logit), and the signed
    d_slope and d_intercept. Positive departure differences mean block A degrades MORE.
    Inference: percentile CI, and the two-sided bootstrap p-value 2 * min(P*(d <= 0), P*(d >= 0)) with the +1
    correction. Resamples in which either block's calibration is not estimable, or whose target resample has fewer
    than MIN_CELL cases or non-cases, are dropped and counted in n_boot_used.
    Runtime: two model fits and four small GLMs per resample, about 25-40 ms with the default model at 4000 training
    rows on the Phase 0 machine, so B = 1000 takes roughly 30-40 s per held-out stratum (single core).
    """
    Xa, Xb = df[features_a].to_numpy(dtype=float), df[features_b].to_numpy(dtype=float)
    y = df[label_col].to_numpy().astype(int)
    s = df[stratum_col].astype("str").to_numpy()
    g = df[group_col].to_numpy() if group_col is not None else np.arange(len(df))
    sources = [x for x in dict.fromkeys(s) if x != target] if sources is None else list(sources)
    tgt = np.flatnonzero(s == target)
    if len(tgt) < MIN_CELL or not _events_ok(y[tgt]):
        raise Suppressed(f"suppressed: target {target} needs >= {MIN_CELL} cases and non-cases")
    shared = np.isin(g, g[tgt])
    src = np.flatnonzero(np.isin(s, sources) & ~shared)
    if not _events_ok(y[src]):
        raise Suppressed("suppressed: training data needs >= 10 cases and non-cases")
    n_dropped = int((np.isin(s, sources) & shared).sum())

    def fit(idx):
        return model_factory().fit(Xa[idx], y[idx]), model_factory().fit(Xb[idx], y[idx])

    ma, mb = fit(src)
    point = _block_calibration(ma, mb, Xa[src], Xb[src], Xa[tgt], Xb[tgt], y[tgt])
    rng = np.random.default_rng(seed)
    src_sampler = GroupSampler(g[src], s[src])
    tgt_sampler = GroupSampler(g[tgt], s[tgt])
    draws, kept = [], []
    for _ in range(n_boot):
        idx = src[src_sampler.draw(rng)]
        tidx = tgt[tgt_sampler.draw(rng)] if resample_target else tgt
        if return_indices:
            kept.append(idx)
        if not (_events_ok(y[idx]) and _events_ok(y[tidx])):
            draws.append({k: np.nan for k in point})
            continue
        try:
            draws.append(_block_calibration(*fit(idx), Xa[idx], Xb[idx], Xa[tidx], Xb[tidx], y[tidx]))
        except (Suppressed, np.linalg.LinAlgError, ValueError):
            draws.append({k: np.nan for k in point})
    draws = pd.DataFrame(draws)
    a = (1 - ci) / 2
    rows = []
    for k in BLOCK_STATS:
        d = draws[k].dropna().to_numpy()
        lo, hi = np.quantile(d, [a, 1 - a]) if len(d) else (np.nan, np.nan)
        pv = min(1.0, 2 * min((np.sum(d <= 0) + 1) / (len(d) + 1), (np.sum(d >= 0) + 1) / (len(d) + 1)))
        rows.append({"statistic": k, "point": point[k], "ci_low": lo, "ci_high": hi,
                     "p_value": pv if len(d) else np.nan, "n_boot_used": len(d)})
    params = {"target": target, "sources": sources, "n_train": len(src), "n_target": len(tgt),
              "n_train_rows_dropped_shared_groups": n_dropped, "n_boot": n_boot, "resample_target": resample_target,
              "ci": ci, "seed": seed, "group_col": group_col, **{f"point_{k}": v for k, v in point.items()}}
    return BlockRobustnessResult(pd.DataFrame(rows), draws, params, kept if return_indices else None)


def block_test_replicate(n_train: int, n_target: int, prevalence: float = 0.3, target_scale: float = 1.0,
                         equal_distortion: bool = False, n_boot: int = 200, seed: int = RANDOM_SEED) -> dict:
    """One synthetic replicate for validating block comparisons (Phase 5b). Training = one undistorted stratum of
    n_train rows; target = a stratum of n_target rows whose FRAGILE block is scaled by `target_scale` (1.0 = the
    'neither block shifts' null; with equal_distortion=True the robust block gets the same scale, the 'equally
    fragile' null). Returns the p-values of the old fixed-model test and of both bootstrap-refit variants, computed
    on the same data. The bootstrap-refit variants share one set of training resamples (seeded identically)."""
    from pallorshift.evaluation.synthetic import StratumSpec, make_stratified_cohort

    df, prm = make_stratified_cohort([StratumSpec(n_train, prevalence, name="train"),
                                      StratumSpec(n_target, prevalence, scale=target_scale, name="target",
                                                  distort_robust=equal_distortion)],
                                     reference_prevalence=prevalence, seed=seed)
    fa, fb = prm["blocks"]["fragile"], prm["blocks"]["robust"]
    out = {"n_train": n_train, "n_target": n_target, "prevalence": prevalence, "target_scale": target_scale,
           "equal_distortion": equal_distortion, "seed": seed}
    tr, te = (df.stratum == "train").to_numpy(), (df.stratum == "target").to_numpy()
    y = df.y_gold.to_numpy().astype(int)
    if not (_events_ok(y[tr]) and _events_ok(y[te])):
        return {**out, "p_old": np.nan, "p_refit_fixed_target": np.nan, "p_refit": np.nan}
    ma = default_model().fit(df.loc[tr, fa].to_numpy(), y[tr])
    mb = default_model().fit(df.loc[tr, fb].to_numpy(), y[tr])
    old = paired_calibration_difference_test(y[te], ma.predict_proba(df.loc[te, fa].to_numpy())[:, 1],
                                             mb.predict_proba(df.loc[te, fb].to_numpy())[:, 1])
    out["p_old"] = old["p_value"]
    for name, rt in (("p_refit_fixed_target", False), ("p_refit", True)):
        r = block_robustness_test(df, fa, fb, "target", n_boot=n_boot, resample_target=rt, seed=seed + 1)
        row = r.table.set_index("statistic")
        out[name] = row.loc["d_slope_departure", "p_value"]
        out[name + "_intercept"] = row.loc["d_intercept_departure", "p_value"]
        out[name + "_signed_slope"] = row.loc["d_slope", "p_value"]
        out[name + "_signed_intercept"] = row.loc["d_intercept", "p_value"]
        out[name.replace("p_", "point_")] = row.loc["d_slope_departure", "point"]
    return out


# ================================================================================================ multiplicity
def fdr_bh(p_values, alpha: float = 0.05, labels=None) -> pd.DataFrame:
    """Benjamini-Hochberg FDR control over ONE test family (project rule: one family = the strata of one shift axis,
    for one claim's test). NaN p-values (suppressed or not estimable strata) are reported but are NOT members of the
    family: they neither count towards m nor can be rejected. Valid under independence and positive regression
    dependence (PRDS), which covers LOSO tests whose models share training data. Uses statsmodels' implementation."""
    from statsmodels.stats.multitest import multipletests

    p = np.asarray(p_values, dtype=float)
    labels = list(range(len(p))) if labels is None else list(labels)
    ok = np.isfinite(p)
    if ((p[ok] < 0) | (p[ok] > 1)).any():
        raise ValueError("p-values must be in [0, 1]")
    adj, rej = np.full(len(p), np.nan), np.zeros(len(p), dtype=bool)
    if ok.any():
        rej[ok], adj[ok] = multipletests(p[ok], alpha=alpha, method="fdr_bh")[:2]
    return pd.DataFrame({"label": labels, "p_value": p, "p_adjusted": adj, "reject": rej, "in_family": ok,
                         "family_size": int(ok.sum()), "alpha": alpha})
