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
