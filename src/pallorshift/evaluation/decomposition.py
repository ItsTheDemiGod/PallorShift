"""Claim 1b score-displacement decomposition (Phase 8).

For a frozen model applied to PAIRED clean and perturbed versions of the same images (hard constraint 6: a
pre-deployment stress test, never a deployment monitor), write the per-image logit displacement as
    Delta = s' - s = alpha + beta * s + eps        (least squares on the clean logit s; no labels)
so that s' = alpha + (1 + beta) s + eps. Under Jung et al. 2017 Thm 4.1 (arXiv 1702.04690; CITED, NOT CLAIMED) and
the binormal derivation in docs/source_verification_v1.md S1.4:
    P1  AUROC' = Phi(Phi^-1(AUROC) / sqrt(1 + gamma_eff)),   gamma_eff = gamma_hat / (1 + beta)^2
    P2  b = 1 / ((1 + beta)(1 + gamma_eff)),   a = mu_bar * gamma_eff / (1 + gamma_eff) - alpha * b
Conditions C1-C9 (source_verification_v1.md S1.5) are checked in docs/phase_reports/phase8_decomposition.md.
Validated against synthetic ground truth in tests/test_decomposition.py (the Phase 8 formula gate).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import special, stats

from pallorshift.config import RANDOM_SEED


def _arr(x, name):
    a = np.asarray(x, dtype=float)
    if a.ndim != 1 or a.size < 3 or not np.isfinite(a).all():
        raise ValueError(f"{name} must be a finite 1-d array with at least 3 values")
    return a


def _labels(y, n):
    y = np.asarray(y)
    if y.shape != (n,) or not np.isin(y, (0, 1)).all() or np.unique(y).size != 2:
        raise ValueError("y must be binary (0/1), contain both classes and match the scores in length")
    return y.astype(bool)


def fit_displacement(s_clean, s_perturbed):
    """Least squares of Delta = s_perturbed - s_clean on s_clean. Returns (alpha, beta, residual).
    Label-free BY SIGNATURE: there is deliberately no label argument (Claim 1b's decomposition is computed without
    outcome labels; tests/test_decomposition.py asserts the signature)."""
    s, t = _arr(s_clean, "s_clean"), _arr(s_perturbed, "s_perturbed")
    if s.shape != t.shape:
        raise ValueError("s_clean and s_perturbed must be paired (same length)")
    X = np.column_stack([np.ones_like(s), s])
    coef, *_ = np.linalg.lstsq(X, t - s, rcond=None)
    return float(coef[0]), float(coef[1]), (t - s) - X @ coef


def pooled_within_class_variance(s_clean, y) -> float:
    """sigma^2_w: pooled within-class variance of s on the labelled clean set (each class about its own mean)."""
    s = _arr(s_clean, "s_clean")
    y = _labels(y, s.size)
    n1, n0 = y.sum(), (~y).sum()
    return float(((n1 - 1) * s[y].var(ddof=1) + (n0 - 1) * s[~y].var(ddof=1)) / (n1 + n0 - 2))


def gamma_hat(residual, s_clean, y) -> float:
    """Var(residual) / sigma^2_w. Residual variance uses n - 2 (two fitted displacement parameters)."""
    r = _arr(residual, "residual")
    return float(np.sum((r - r.mean()) ** 2) / (r.size - 2) / pooled_within_class_variance(s_clean, y))


def gamma_eff(gamma_hat: float, beta: float) -> float:
    """gamma_hat / (1 + beta)^2: Jung's noise ratio after rescaling s' by 1/(1+beta) (Phase 7.1 erratum, A7).
    Equal to gamma_hat only when beta = 0. Requires 1 + beta > 0 (condition C6)."""
    if not 1 + beta > 0:
        raise ValueError("1 + beta must be > 0 (C6): the affine part reverses the ranking, outside Jung Thm 4.1")
    return gamma_hat / (1 + beta) ** 2


def predict_auroc(auroc_clean: float, gamma_eff: float) -> float:
    """P1, Jung et al. 2017 Thm 4.1: Phi(Phi^-1(AUROC_clean) / sqrt(1 + gamma_eff)). Pass gamma_eff, NOT gamma_hat."""
    return float(stats.norm.cdf(stats.norm.ppf(auroc_clean) / np.sqrt(1 + gamma_eff)))


def predict_slope(beta: float, gamma_eff: float) -> float:
    """P2 slope: 1 / ((1 + beta)(1 + gamma_eff)). Assumes the clean logit is calibrated (C7)."""
    return 1.0 / ((1 + beta) * (1 + gamma_eff))


def predict_intercept(mu_bar: float, alpha: float, gamma_eff: float, beta: float) -> float:
    """P2 joint intercept: mu_bar * gamma_eff / (1 + gamma_eff) - alpha * b. mu_bar from `mu_bar()`, never mean(s)."""
    return mu_bar * gamma_eff / (1 + gamma_eff) - alpha * predict_slope(beta, gamma_eff)


def mu_bar(s_clean, y) -> float:
    """The UNWEIGHTED mean of the two class-conditional means of s: (mean(s | y=1) + mean(s | y=0)) / 2.

    This is NOT the sample mean of s. Under the binormal calibrated model mu_bar equals logit(prevalence), while the
    sample mean is mu_bar + sigma_w^2 (prevalence - 1/2): at prevalence 0.05 and sigma_w^2 = 3 they differ by 1.35
    logits, and the sample-mean reading breaks the intercept prediction (the gate's negative control: error > 0.3)."""
    s = _arr(s_clean, "s_clean")
    y = _labels(y, s.size)
    return float((s[y].mean() + s[~y].mean()) / 2)


def predict_auroc_mc(s_clean, y, beta: float, residual, n_rep: int = 1, seed: int = RANDOM_SEED) -> float:
    """Monte Carlo fallback for P1 (source_verification_v1.md S1.5, last row), with no normality assumption:
        AUROC' = Pr(s_p + eps_p / (1 + beta) > s_n + eps_n / (1 + beta))
    over the EMPIRICAL within-class clean scores and the EMPIRICAL residual pool (resampled with replacement, `n_rep`
    draws per image; the AUROC of the stacked draws is the U-statistic estimate of that probability).
    Relaxes C1 (binormal clean scores) and C3 (Gaussian residual) ONLY. It still requires C4 (residual independent of
    class) and C5 (residual independent of s), because it pairs residuals with scores at random; and C6 (1 + beta > 0),
    since alpha and the positive factor 1 + beta drop out of the ranking only then."""
    from sklearn.metrics import roc_auc_score

    s = _arr(s_clean, "s_clean")
    yb = _labels(y, s.size)
    r = _arr(residual, "residual")
    if not 1 + beta > 0:
        raise ValueError("1 + beta must be > 0 (C6)")
    rng = np.random.default_rng(seed)
    sim = np.tile(s, n_rep) + rng.choice(r, size=s.size * n_rep, replace=True) / (1 + beta)
    return float(roc_auc_score(np.tile(yb, n_rep), sim))


def logistic_ab(y, x, n_iter: int = 50, tol: float = 1e-10, se: bool = False) -> tuple:
    """Joint logistic recalibration logit P(y=1) = a + b x by Newton-Raphson; returns (a, b). The same model as
    calibration.calibration_intercept_and_slope (joint intercept and slope) without its CIs, fast enough for
    n = 2e6 (checked against it in tests/test_decomposition.py). se=True also returns the two Wald SEs."""
    x = _arr(x, "x")
    y = _labels(y, x.size).astype(float)
    X = np.column_stack([np.ones_like(x), x])
    w = np.array([special.logit(y.mean()), 0.0])
    for _ in range(n_iter):
        p = special.expit(X @ w)
        H = (X * (p * (1 - p))[:, None]).T @ X
        step = np.linalg.solve(H, X.T @ (y - p))
        w += step
        if np.abs(step).max() < tol:
            break
    if not se:
        return float(w[0]), float(w[1])
    sd = np.sqrt(np.diag(np.linalg.inv(H)))
    return float(w[0]), float(w[1]), float(sd[0]), float(sd[1])


# ------------------------------------------------------------------------------------------------ formula gate
GATE_SIGMA2 = (1.5, 3.0)
GATE_PI1 = (0.5, 0.15, 0.05)
GATE_PERTURB = ((0.0, 0.0, 0.5), (0.5, 0.0, 0.5), (0.0, -0.3, 0.5), (0.8, 0.4, 1.2), (-0.6, -0.5, 0.25),
                (0.3, 0.2, 0.0))  # (alpha, beta, gamma_hat)
GATE_N = 2_000_000


def gate_cell(sigma2, pi1, alpha, beta, gamma, n=GATE_N, seed=RANDOM_SEED, cell=0) -> dict:
    """One cell of the Phase 8 formula gate. Binormal cohort with common within-class variance sigma2 in which the
    clean score IS the calibrated logit (mu1 = L + sigma2/2, mu0 = L - sigma2/2, L = logit(pi1)); perturbed as
    s' = alpha + (1 + beta) s + eps, eps ~ N(0, gamma sigma2) independent of s and class. Every prediction is made from
    ESTIMATED quantities (fit_displacement, gamma_hat, mu_bar), as on real data, and compared with the observed
    AUROC and joint logistic (a, b) of s'. Also returns the two negative controls."""
    from sklearn.metrics import roc_auc_score

    rng = np.random.default_rng([seed, cell])
    L = special.logit(pi1)
    y = rng.random(n) < pi1
    s = np.where(y, L + sigma2 / 2, L - sigma2 / 2) + np.sqrt(sigma2) * rng.standard_normal(n)
    t = alpha + (1 + beta) * s + np.sqrt(gamma * sigma2) * rng.standard_normal(n)
    a0, b0, a0_se, b0_se = logistic_ab(y, s, se=True)
    al, be, res = fit_displacement(s, t)
    gh = gamma_hat(res, s, y)
    ge = gamma_eff(gh, be)
    auc0, auc1 = roc_auc_score(y, s), roc_auc_score(y, t)
    a1, b1 = logistic_ab(y, t)
    mb = mu_bar(s, y)
    return dict(seed=seed, cell=cell, sigma2=sigma2, pi1=pi1, alpha=alpha, beta=beta, gamma=gamma,
                clean_a=a0, clean_b=b0, clean_a_se=a0_se, clean_b_se=b0_se, alpha_hat=al, beta_hat=be, gamma_hat=gh, gamma_eff=ge,
                auroc_clean=auc0, auroc_obs=auc1, auroc_pred=predict_auroc(auc0, ge),
                auroc_mc=predict_auroc_mc(s, y, be, res, seed=seed),
                b_obs=b1, b_pred=predict_slope(be, ge), a_obs=a1, a_pred=predict_intercept(mb, al, ge, be),
                neg_auroc_pred_gamma_hat=predict_auroc(auc0, gh),
                neg_a_pred_sample_mean=predict_intercept(float(s.mean()), al, ge, be))


def formula_gate(seeds=(RANDOM_SEED, 7), n=GATE_N) -> pd.DataFrame:
    """The full Phase 8 grid (2 x 3 x 6 cells) under each seed, with absolute errors."""
    grid = [(s2, p, a, b, g) for s2 in GATE_SIGMA2 for p in GATE_PI1 for a, b, g in GATE_PERTURB]
    rows = [gate_cell(*c, n=n, seed=sd, cell=i) for sd in seeds for i, c in enumerate(grid)]
    G = pd.DataFrame(rows)
    return G.assign(err_auroc=(G.auroc_pred - G.auroc_obs).abs(), err_slope=(G.b_pred - G.b_obs).abs(),
                    err_intercept=(G.a_pred - G.a_obs).abs(), err_auroc_mc=(G.auroc_mc - G.auroc_obs).abs(),
                    neg_err_auroc_gamma_hat=(G.neg_auroc_pred_gamma_hat - G.auroc_obs).abs(),
                    neg_err_intercept_sample_mean=(G.neg_a_pred_sample_mean - G.a_obs).abs())


# ================================================================================================ Phase 8.1: generalised
# Registered in docs/claim1b_registration_v2.md BEFORE any real-data use. The Phase 8 closed forms above are the
# validated affine-Gaussian special case and are kept unchanged.
RCS_KNOT_QUANTILES = (0.05, 0.35, 0.65, 0.95)  # Harrell (RMS 2015, sec. 2.4.6) default for 4 knots: 3 df
D1_RHO_BOUNDS = (0.8, 1.25)  # tercile IQR ratio within class
D1_DELTA_MAX = 0.2  # range of tercile medians, in robust SD (IQR / 1.349) of the class residual
D3_RHO_MAX = 0.1
GRID_POINTS = 512


def rcs_knots(s) -> np.ndarray:
    return np.quantile(_arr(s, "s"), RCS_KNOT_QUANTILES)


def rcs_basis(s, knots) -> np.ndarray:
    """Natural (restricted) cubic spline basis [1, s, h_1 .. h_{K-2}] (Harrell's form, linear beyond the outer knots),
    scaled by (t_K - t_1)^2 for conditioning."""
    s, t = np.asarray(s, float), np.asarray(knots, float)
    K, sc = t.size, (t[-1] - t[0]) ** 2
    p3 = lambda u: np.maximum(u, 0) ** 3  # noqa: E731
    cols = [np.ones_like(s), s]
    for j in range(K - 2):
        cols.append((p3(s - t[j]) - p3(s - t[K - 2]) * (t[K - 1] - t[j]) / (t[K - 1] - t[K - 2])
                     + p3(s - t[K - 1]) * (t[K - 2] - t[j]) / (t[K - 1] - t[K - 2])) / sc)
    return np.column_stack(cols)


def fit_displacement_spline(s_clean, s_perturbed, knots=None) -> dict:
    """Delta = g(s) + eps with g a natural cubic spline (4 knots at the 5/35/65/95th percentiles of s; 3 df + intercept),
    least squares. NO label argument, by design. Returns {'coef', 'knots', 'residual'}."""
    s, t = _arr(s_clean, "s_clean"), _arr(s_perturbed, "s_perturbed")
    if s.shape != t.shape:
        raise ValueError("s_clean and s_perturbed must be paired (same length)")
    knots = rcs_knots(s) if knots is None else np.asarray(knots, float)
    X = rcs_basis(s, knots)
    coef, *_ = np.linalg.lstsq(X, t - s, rcond=None)
    return {"coef": coef, "knots": knots, "residual": (t - s) - X @ coef}


def m_of_s(fit: dict, s) -> np.ndarray:
    """m(s) = s + g_hat(s): the deterministic part of the perturbed score."""
    s = np.asarray(s, float)
    return s + rcs_basis(s, fit["knots"]) @ fit["coef"]


def _min_slope(fit, grid):
    m = m_of_s(fit, grid)
    return float(np.min(np.diff(m) / np.diff(grid)))


def monotonicity_test(s_clean, s_perturbed, n_boot: int = 1000, seed: int = RANDOM_SEED) -> dict:
    """D2: is m(s) strictly increasing over [min s, max s]? Statistic: minimum finite-difference slope of m on a
    512-point grid. Participant bootstrap (knots held fixed, no labels). HOLDS if the bootstrap 5th percentile of the
    minimum slope is > 0; FAILS if the point estimate is <= 0; INCONCLUSIVE otherwise."""
    s, t = _arr(s_clean, "s_clean"), _arr(s_perturbed, "s_perturbed")
    fit = fit_displacement_spline(s, t)
    grid = np.linspace(s.min(), s.max(), GRID_POINTS)
    pt = _min_slope(fit, grid)
    rng, X, d = np.random.default_rng(seed), rcs_basis(s, fit["knots"]), t - s
    boot = np.empty(n_boot)
    for b in range(n_boot):
        i = rng.integers(0, s.size, s.size)
        boot[b] = _min_slope({"coef": np.linalg.lstsq(X[i], d[i], rcond=None)[0], "knots": fit["knots"]}, grid)
    lo = float(np.percentile(boot, 5))
    return {"min_slope": pt, "min_slope_boot_p05": lo,
            "verdict": "HOLDS" if lo > 0 else "FAILS" if pt <= 0 else "INCONCLUSIVE"}


def _robust_sd(r):
    q75, q25 = np.percentile(r, [75, 25])
    return (q75 - q25) / 1.349


def residual_dependence(residual, s_clean, y) -> dict:
    """D1 statistics: within each class, split s into terciles; Brown-Forsythe (spread) and Kruskal-Wallis (location)
    of the residual across terciles. p = min of the 4 p-values x 4 (Bonferroni). Material if, in either class, the
    top/bottom tercile IQR ratio is outside D1_RHO_BOUNDS or the range of tercile medians exceeds D1_DELTA_MAX robust
    SD. Verdict (needs the family's BH q): see d1_verdict."""
    r, s = _arr(residual, "residual"), _arr(s_clean, "s_clean")
    yb = _labels(y, s.size)
    ps, out, material = [], {}, False
    for c, lab in ((True, "y1"), (False, "y0")):
        rc, sc = r[yb == c], s[yb == c]
        cut = np.quantile(sc, [1 / 3, 2 / 3])
        parts = [rc[sc <= cut[0]], rc[(sc > cut[0]) & (sc <= cut[1])], rc[sc > cut[1]]]
        ps += [stats.levene(*parts, center="median").pvalue, stats.kruskal(*parts).pvalue]
        iqr = [np.subtract(*np.percentile(p, [75, 25])) for p in parts]
        rho = iqr[2] / iqr[0] if iqr[0] > 0 else np.inf
        med = [np.median(p) for p in parts]
        sd = _robust_sd(rc)
        delta = (max(med) - min(med)) / sd if sd > 0 else np.inf
        out |= {f"rho_{lab}": float(rho), f"delta_{lab}": float(delta)}
        material |= not (D1_RHO_BOUNDS[0] <= rho <= D1_RHO_BOUNDS[1]) or delta > D1_DELTA_MAX
    return out | {"p": float(min(1.0, 4 * np.nanmin(ps))), "material": bool(material)}


def d1_verdict(q: float, material: bool) -> str:
    """HOLDS if not material; FAILS if material and q < 0.05; INCONCLUSIVE if material and q >= 0.05."""
    return "HOLDS" if not material else "FAILS" if q < 0.05 else "INCONCLUSIVE"


def predict_mc_stratified(s_clean, y, fit: dict, n_rep: int = 500, seed: int = RANDOM_SEED) -> dict:
    """Class-stratified Monte Carlo predictor (P1 and P2). Simulated perturbed score of image i = m(s_i) + a residual
    drawn with replacement from the EMPIRICAL residuals of image i's class (clean-set labels; the perturbed image
    inherits them). Per replicate: AUROC and the joint logistic recalibration (a, b) of y on the simulated score.
    Returns the replicate means and their Monte Carlo SEs (SD / sqrt(n_rep)). P2 here is a SIMULATION-BASED predictor,
    not an algebraic result; the Phase 8 closed forms are its validated affine-Gaussian special case.
    Requires D1 (residual independent of s within class) and D2 (m strictly increasing) for its interpretation."""
    from sklearn.metrics import roc_auc_score

    s = _arr(s_clean, "s_clean")
    yb = _labels(y, s.size)
    r, m = fit["residual"], m_of_s(fit, s)
    pools = {True: r[yb], False: r[~yb]}
    rng = np.random.default_rng(seed)
    auc, a, b = np.empty(n_rep), np.empty(n_rep), np.empty(n_rep)
    for k in range(n_rep):
        sim = m.copy()
        for c in (True, False):
            sim[yb == c] += rng.choice(pools[c], size=int((yb == c).sum()), replace=True)
        auc[k] = roc_auc_score(yb, sim)
        a[k], b[k] = logistic_ab(yb, sim)
    se = lambda v: float(v.std(ddof=1) / np.sqrt(n_rep)) if n_rep > 1 else np.nan  # noqa: E731
    return {"auroc": float(auc.mean()), "auroc_mc_se": se(auc), "a": float(a.mean()), "a_mc_se": se(a),
            "b": float(b.mean()), "b_mc_se": se(b)}


def lag1_dependence(residual_in_order) -> dict:
    """D3: lag-1 Spearman of residuals in capture-order proxy (participant-ID order). Material if |rho| >= 0.1."""
    r = _arr(residual_in_order, "residual")
    res = stats.spearmanr(r[:-1], r[1:])
    return {"rho": float(res.statistic), "p": float(res.pvalue), "material": bool(abs(res.statistic) >= D3_RHO_MAX)}


# ------------------------------------------------------------------------------------------------ generalised gate
GEN_HARD_CASES = ("class_noise", "score_noise", "heavy_tail", "skewed", "curved_monotone", "curved_breaking",
                  "reversed")
GEN_HARD_EXPECT = {"class_noise": "ok", "score_noise": "D1", "heavy_tail": "ok", "skewed": "ok",
                   "curved_monotone": "ok", "curved_breaking": "D2", "reversed": "D2"}
GEN_HARD_N, GEN_SIGMA2, GEN_PI1 = 200_000, 3.0, (0.5, 0.15)


def _hard_perturb(case, s, y, L, sigma2, rng):
    sd, n = np.sqrt(sigma2), s.size
    z = (s - L) / sd
    e = rng.standard_normal(n)
    return {
        "class_noise": lambda: s + np.where(y, np.sqrt(1.0 * sigma2), np.sqrt(0.25 * sigma2)) * e,
        "score_noise": lambda: s + np.sqrt(0.5 * sigma2) * np.exp(0.5 * z) * e,
        "heavy_tail": lambda: s + np.sqrt(0.5 * sigma2) * rng.standard_t(3, n) / np.sqrt(3),
        "skewed": lambda: s + np.sqrt(0.5 * sigma2) * (rng.exponential(1.0, n) - 1),
        "curved_monotone": lambda: 0.5 * s + 0.6 * sd * np.tanh(z) + np.sqrt(0.25 * sigma2) * e,
        "curved_breaking": lambda: s - 1.6 * sd * np.tanh(z) + np.sqrt(0.25 * sigma2) * e,
        "reversed": lambda: -0.5 * s + np.sqrt(0.25 * sigma2) * e,
    }[case]()


def _binormal(sigma2, pi1, n, rng):
    L = special.logit(pi1)
    y = rng.random(n) < pi1
    return y, np.where(y, L + sigma2 / 2, L - sigma2 / 2) + np.sqrt(sigma2) * rng.standard_normal(n), L


def gen_affine_cell(sigma2, pi1, alpha, beta, gamma, n=GATE_N, seed=RANDOM_SEED, cell=0, n_rep=4) -> dict:
    """Same data as gate_cell (same rng stream); generalised prediction vs the Phase 8 closed form."""
    rng = np.random.default_rng([seed, cell])
    L = special.logit(pi1)
    y = rng.random(n) < pi1
    s = np.where(y, L + sigma2 / 2, L - sigma2 / 2) + np.sqrt(sigma2) * rng.standard_normal(n)
    t = alpha + (1 + beta) * s + np.sqrt(gamma * sigma2) * rng.standard_normal(n)
    from sklearn.metrics import roc_auc_score
    al, be, res = fit_displacement(s, t)
    ge = gamma_eff(gamma_hat(res, s, y), be)
    auc0 = roc_auc_score(y, s)
    g = predict_mc_stratified(s, y, fit_displacement_spline(s, t), n_rep=n_rep, seed=seed)
    return dict(seed=seed, cell=cell, sigma2=sigma2, pi1=pi1, alpha=alpha, beta=beta, gamma=gamma,
                auroc_closed=predict_auroc(auc0, ge), auroc_gen=g["auroc"],
                b_closed=predict_slope(be, ge), b_gen=g["b"],
                a_closed=predict_intercept(mu_bar(s, y), al, ge, be), a_gen=g["a"])


def gen_hard_cell(case, pi1, seed=RANDOM_SEED, n=GEN_HARD_N, n_boot=200, n_rep=4) -> dict:
    from sklearn.metrics import roc_auc_score

    rng = np.random.default_rng([seed, 1000 + GEN_HARD_CASES.index(case), int(pi1 * 100)])
    y, s, L = _binormal(GEN_SIGMA2, pi1, n, rng)
    t = _hard_perturb(case, s, y, L, GEN_SIGMA2, rng)
    fit = fit_displacement_spline(s, t)
    d1 = residual_dependence(fit["residual"], s, y)
    d2 = monotonicity_test(s, t, n_boot=n_boot, seed=seed)
    g = predict_mc_stratified(s, y, fit, n_rep=n_rep, seed=seed)
    a1, b1 = logistic_ab(y, t)
    return dict(case=case, pi1=pi1, seed=seed, expect=GEN_HARD_EXPECT[case],
                d1=d1_verdict(d1["p"], d1["material"]), d1_rho_y1=d1["rho_y1"], d1_rho_y0=d1["rho_y0"],
                d1_delta_y1=d1["delta_y1"], d1_delta_y0=d1["delta_y0"], d2=d2["verdict"], d2_min_slope=d2["min_slope"],
                auroc_obs=roc_auc_score(y, t), auroc_pred=g["auroc"], b_obs=b1, b_pred=g["b"], a_obs=a1, a_pred=g["a"])


def generalised_gate(seeds=(RANDOM_SEED, 7), n_affine=GATE_N, n_hard=GEN_HARD_N) -> tuple[pd.DataFrame, pd.DataFrame]:
    grid = [(s2, p, a, b, g) for s2 in GATE_SIGMA2 for p in GATE_PI1 for a, b, g in GATE_PERTURB]
    A = pd.DataFrame([gen_affine_cell(*c, n=n_affine, seed=sd, cell=i) for sd in seeds for i, c in enumerate(grid)])
    A = A.assign(err_auroc=(A.auroc_gen - A.auroc_closed).abs(), err_slope=(A.b_gen - A.b_closed).abs(),
                 err_intercept=(A.a_gen - A.a_closed).abs())
    H = pd.DataFrame([gen_hard_cell(c, p, seed=sd, n=n_hard) for sd in seeds for c in GEN_HARD_CASES for p in GEN_PI1])
    H = H.assign(err_auroc=(H.auroc_pred - H.auroc_obs).abs(), err_slope=(H.b_pred - H.b_obs).abs(),
                 err_intercept=(H.a_pred - H.a_obs).abs())
    return A, H
