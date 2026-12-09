"""Phase 8: Claim 1b decomposition, formula gate and Jung-condition checks on Phase 4 (perturbation) data.

DIAGNOSTIC, NOT CONFIRMATORY. Phase 4 data derived Claim 1b's regime boundary; nothing here is evidence for it.
This script does NOT compare predictions with observed dose-response (Phase 8b) and does NOT run Spisak's test.

Steps:
  gate         Part 1 + Part 3: formula gate and Monte Carlo fallback on the synthetic binormal grid (both seeds)
  assumptions  Part 2: conditions C1-C9 (docs/source_verification_v1.md S1.5) on the Phase 4 out-of-fold predictions

Score of record. s = the deployed (Platt-calibrated) logit of the frozen per-fold linear model, recovered WITHOUT the
Phase 4 clip: s = a_k + b_k logit(p_raw), with (a_k, b_k) each fold's Platt map, re-estimated exactly from the
unclipped rows (fit residual < 1e-12). Rows whose p_raw is exactly 0 or 1 in float64 have lost their linear
predictor; they are dropped from that condition and counted (`n_censored`). Recovering them needs a model refit
(a recomputation: PI decision). Rows whose perturbed features failed to extract are dropped and counted.

Verdict rules (fixed before the first real-data run of this script):
  C1  lead: |binormal AUROC - empirical AUROC| on the clean logits. HOLDS <= 0.01, MARGINAL <= 0.03, FAILS > 0.03.
      Shapiro-Wilk per class reported alongside, not used for the verdict.
  C2  ratio var(s|y=1)/var(s|y=0), class-stratified bootstrap CI (2000). HOLDS if the CI contains 1; MARGINAL if it
      excludes 1 but the ratio is in [2/3, 3/2]; FAILS otherwise. Brown-Forsythe p reported.
  C3  residual skewness g1 and excess kurtosis g2 per condition. HOLDS |g1| <= 0.5 and |g2| <= 1; MARGINAL |g1| <= 1
      and |g2| <= 3; FAILS otherwise. Shapiro p reported, not used.
  C4  residual vs class: KS (distribution), Welch (mean), Brown-Forsythe (variance); p4 = min x 3 (Bonferroni), then
      BH across the dataset's conditions. FAILS q < 0.05; MARGINAL raw p4 < 0.05; HOLDS otherwise. Effect reported:
      relative change in class separation, (mean eps|1 - mean eps|0) / ((1 + beta)(mean s|1 - mean s|0)).
  C5  residual vs s: |eps| on s (slope), eps^2 on (s, s^2) (joint F), eps on s^2 (mean curvature); p5 = min x 3, BH,
      same verdict scheme. Effect reported: residual SD in the top vs bottom tercile of s.
  C6  1 + beta with participant bootstrap CI (2000). HOLDS lower bound > 0; MARGINAL point > 0, CI reaches 0; FAILS
      point <= 0.
  C7  clean joint (a, b), Cox LR test of (0, 1). HOLDS p >= 0.05; MARGINAL p < 0.05 with |a| <= 0.1 and |b - 1| <= 0.1;
      FAILS otherwise. (P2 only.)
  C8  descriptive noise floor: clean AUROC bootstrap CI width; median paired dAUROC CI width and MDE80 from
      results/tables/phase4p_dose_response.csv.
  C9  residual vs fold (Kruskal-Wallis: the five frozen fold models) and lag-1 Spearman in participant-ID order
      (capture-order proxy); p9 = min x 2, BH, same verdict scheme.
  Conditions with no displacement (Var(Delta) < 1e-12) are N/A for C3-C6, C9.
Tracked, aggregate only: results/tables/phase8_*.csv, results/figures/phase8_*.svg|pdf.
Usage: python scripts/phase8_decomposition.py {gate|assumptions}
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from scipy import special, stats
from sklearn.metrics import roc_auc_score

from pallorshift import config
from pallorshift.evaluation import decomposition as D
from pallorshift.evaluation.bootstrap import bootstrap_ci
from pallorshift.evaluation.calibration import calibration_intercept_and_slope
from pallorshift.evaluation.shift import cox_recalibration_test, fdr_bh

SEED, TABLES, PROC = config.RANDOM_SEED, config.TABLES, config.DATA_PROCESSED
NB = 2000


def gate(_):
    G = D.formula_gate(seeds=(SEED, 7))
    G.to_csv(TABLES / "phase8_formula_gate.csv", index=False)
    errs = ["err_auroc", "err_slope", "err_intercept", "err_auroc_mc", "neg_err_auroc_gamma_hat",
            "neg_err_intercept_sample_mean"]
    S = G.groupby("seed")[errs].max().T.assign(
        criterion=["<= 0.002", "<= 0.010", "<= 0.020", "<= 0.002", "> 0.03 (must fail)", "> 0.3 (must fail)"])
    S.to_csv(TABLES / "phase8_formula_gate_summary.csv")
    print(S.to_string())
    print("clean fit: max |a| / SE", (G.clean_a.abs() / G.clean_a_se).max().round(2), " max |b-1| / SE",
          ((G.clean_b - 1).abs() / G.clean_b_se).max().round(2))


# ------------------------------------------------------------------------------------------------ Part 2
def scores(ds) -> pd.DataFrame:
    O = pd.read_csv(PROC / f"phase4p_oof_{ds}.csv")
    O["censored"] = (O.p_raw <= 0) | (O.p_raw >= 1)
    ok = (O.p_raw > 1e-12) & (O.p_raw < 1 - 1e-12)
    O["s"] = np.nan
    for k, g in O.groupby("fold"):
        b, a = np.polyfit(special.logit(g.p_raw[ok]), special.logit(g.p[ok]), 1)
        fit = a + b * special.logit(g.p_raw[ok])
        assert np.abs(fit - special.logit(g.p[ok])).max() < 1e-9, "Platt map not recovered exactly"
        keep = g.index[~g.censored]
        O.loc[keep, "s"] = a + b * special.logit(O.p_raw[keep])
    O["order"] = O.participant.map(lambda p: int(re.findall(r"\d+", p)[-1]))
    O["site"] = O.participant.str.split("-").str[1]
    return O


def verdict3(p_raw, q):
    return np.where(~np.isfinite(p_raw), "N/A", np.where(q < 0.05, "FAILS", np.where(p_raw < 0.05, "MARGINAL", "HOLDS")))


def global_checks(ds, O, rng):
    c = O[(O.perturbation == "none") & ~O.censored]
    s, y = c.s.to_numpy(), c.y.to_numpy()
    s1, s0 = s[y == 1], s[y == 0]
    emp = roc_auc_score(y, s)

    def binorm(s, y):
        a, b = s[y == 1], s[y == 0]
        return stats.norm.cdf((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) + b.var(ddof=1)))

    disc = bootstrap_ci(lambda s, y: binorm(s, y) - roc_auc_score(y, s), s, y, n_resamples=NB, strata=y)
    ratio = bootstrap_ci(lambda s, y: s[y == 1].var(ddof=1) / s[y == 0].var(ddof=1), s, y, n_resamples=NB, strata=y)
    auc = bootstrap_ci(lambda s, y: roc_auc_score(y, s), s, y, n_resamples=NB, strata=y)
    p = special.expit(s)
    cs = calibration_intercept_and_slope(y, p, clip_eps=1e-15)
    cox = cox_recalibration_test(y, p)
    a_j, b_j = cs.slope.details["slope_model_intercept"], cs.slope.value
    DR = pd.read_csv(TABLES / "phase4p_dose_response.csv")
    DR = DR[(DR.dataset == ds) & (DR.perturbation != "none")]
    d1 = abs(binorm(s, y) - emp)
    r, rlo, rhi = ratio.point, ratio.lower, ratio.upper
    cox_p = cox.details["p_value"]
    row = dict(
        dataset=ds, n=len(c), events=int(y.sum()), n_censored_clean=int(O[O.perturbation == "none"].censored.sum()),
        c1_auroc_empirical=emp, c1_auroc_binormal=binorm(s, y), c1_discrepancy=d1 * np.sign(binorm(s, y) - emp),
        c1_disc_ci_low=disc.lower, c1_disc_ci_high=disc.upper,
        c1_shapiro_p_y1=stats.shapiro(s1).pvalue, c1_shapiro_p_y0=stats.shapiro(s0).pvalue,
        c1_skew_y1=stats.skew(s1), c1_skew_y0=stats.skew(s0),
        c1_exkurt_y1=stats.kurtosis(s1), c1_exkurt_y0=stats.kurtosis(s0),
        c1_verdict="HOLDS" if d1 <= 0.01 else "MARGINAL" if d1 <= 0.03 else "FAILS",
        c2_var_y1=s1.var(ddof=1), c2_var_y0=s0.var(ddof=1), c2_ratio=r, c2_ci_low=rlo, c2_ci_high=rhi,
        c2_brown_forsythe_p=stats.levene(s1, s0, center="median").pvalue,
        c2_verdict="HOLDS" if rlo <= 1 <= rhi else "MARGINAL" if 2 / 3 <= r <= 3 / 2 else "FAILS",
        c7_a=a_j, c7_b=b_j, c7_b_ci_low=cs.slope.details["ci_low"], c7_b_ci_high=cs.slope.details["ci_high"], c7_citl=cs.intercept.value,
        c7_cox_p=cox_p,
        c7_verdict="HOLDS" if cox_p >= 0.05 else "MARGINAL" if abs(a_j) <= 0.1 and abs(b_j - 1) <= 0.1 else "FAILS",
        c8_auroc_ci_low=auc.lower, c8_auroc_ci_high=auc.upper, c8_auroc_ci_width=auc.upper - auc.lower,
        c8_median_paired_dauroc_ci_width=float((DR.d_auroc_ci_high - DR.d_auroc_ci_low).median()),
        c8_median_dauroc_mde80=float(DR.d_auroc_mde80.median()), c8_verdict="N/A (noise floor)",
        sigma2_w=D.pooled_within_class_variance(s, y), mu_bar=D.mu_bar(s, y), mean_s=float(s.mean()))
    qq = {cls: np.percentile(v, np.arange(1, 100)) for cls, v in (("y1", s1), ("y0", s0))}
    return row, qq


def condition_checks(ds, O, rng):
    clean = O[O.perturbation == "none"].set_index("participant")
    rows = []
    for (pert, lev), g in O[O.perturbation != "none"].groupby(["perturbation", "level"], sort=False):
        g = g.set_index("participant")
        m = g.join(clean[["s", "censored"]].add_suffix("0"))
        drop_fail = int(m.feature_failed.sum())
        use = m[~m.censored & ~m.censored0 & ~m.feature_failed.astype(bool)].sort_values("order")
        s, t, y = use.s0.to_numpy(), use.s.to_numpy(), use.y.to_numpy()
        row = dict(dataset=ds, perturbation=pert, level=lev, magnitude=g.magnitude.iloc[0], n_used=len(use),
                   n_censored=int((m.censored | m.censored0).sum()), n_feature_failed=drop_fail)
        if np.var(t - s) < 1e-12:
            rows.append(row | dict(no_displacement=True))
            rows[-1].update({f"c{i}_verdict": "N/A (no displacement)" for i in (3, 4, 5, 6, 9)})
            continue
        al, be, e = D.fit_displacement(s, t)
        gh = D.gamma_hat(e, s, y)
        # C6: participant bootstrap of 1 + beta (closed form, vectorised)
        idx = rng.integers(0, len(s), size=(NB, len(s)))
        S_, T_ = s[idx], (t - s)[idx]
        bb = ((S_ - S_.mean(1, keepdims=True)) * (T_ - T_.mean(1, keepdims=True))).sum(1) / \
            ((S_ - S_.mean(1, keepdims=True)) ** 2).sum(1)
        lo, hi = np.percentile(1 + bb, [2.5, 97.5])
        e1, e0 = e[y == 1], e[y == 0]
        p4 = min(1, 3 * min(stats.ks_2samp(e1, e0).pvalue, stats.ttest_ind(e1, e0, equal_var=False).pvalue,
                            stats.levene(e1, e0, center="median").pvalue))
        X1 = np.column_stack([np.ones_like(s), s])
        X2 = np.column_stack([np.ones_like(s), s, s ** 2])

        def ols_p(Xf, v, cols):  # F test that the coefficients in `cols` are zero
            from statsmodels.api import OLS
            f = OLS(v, Xf).fit()
            R = np.zeros((len(cols), Xf.shape[1]))
            R[range(len(cols)), cols] = 1
            return float(f.f_test(R).pvalue)

        p5 = min(1, 3 * min(ols_p(X1, np.abs(e), [1]), ols_p(X2, e ** 2, [1, 2]),
                            ols_p(np.column_stack([np.ones_like(s), s ** 2]), e, [1])))
        ter = np.quantile(s, [1 / 3, 2 / 3])
        p9 = min(1, 2 * min(stats.kruskal(*[e[use.fold.to_numpy() == k] for k in np.unique(use.fold)]).pvalue,
                            stats.spearmanr(e[:-1], e[1:]).pvalue))
        g1, g2 = stats.skew(e), stats.kurtosis(e)
        rows.append(row | dict(
            no_displacement=False, alpha=al, beta=be, one_plus_beta=1 + be, c6_ci_low=lo, c6_ci_high=hi,
            gamma_hat=gh, gamma_eff=D.gamma_eff(gh, be) if 1 + be > 0 else np.nan,
            c3_skew=g1, c3_exkurt=g2, c3_shapiro_p=stats.shapiro(e).pvalue,
            c3_verdict="HOLDS" if abs(g1) <= 0.5 and abs(g2) <= 1 else "MARGINAL" if abs(g1) <= 1 and abs(g2) <= 3
            else "FAILS",
            c4_p=p4, c4_mean_diff=e1.mean() - e0.mean(), c4_sd_ratio=e1.std(ddof=1) / e0.std(ddof=1),
            c4_rel_separation_change=(e1.mean() - e0.mean()) / ((1 + be) * (s[y == 1].mean() - s[y == 0].mean())),
            c5_p=p5, c5_sd_ratio_top_bottom_tercile=e[s > ter[1]].std(ddof=1) / e[s < ter[0]].std(ddof=1),
            c5_corr_abs_resid_s=stats.spearmanr(np.abs(e), s).statistic,
            c6_verdict="HOLDS" if lo > 0 else "MARGINAL" if 1 + be > 0 else "FAILS",
            c9_p=p9, c9_fold_kw_p=stats.kruskal(*[e[use.fold.to_numpy() == k] for k in np.unique(use.fold)]).pvalue,
            c9_lag1_rho=stats.spearmanr(e[:-1], e[1:]).statistic))
    R = pd.DataFrame(rows)
    for c in ("c4", "c5", "c9"):
        R[f"{c}_q"] = fdr_bh(R[f"{c}_p"].to_numpy())["p_adjusted"].to_numpy()
        live = ~R.no_displacement
        R.loc[live, f"{c}_verdict"] = verdict3(R.loc[live, f"{c}_p"].to_numpy(), R.loc[live, f"{c}_q"].to_numpy())
    return R


def qq_figure(qqs):
    import matplotlib.pyplot as plt

    from pallorshift.utils.figures import save_figure
    z = stats.norm.ppf(np.arange(1, 100) / 100)
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.6), constrained_layout=True)
    for ax, (ds, qq) in zip(axs, qqs.items()):
        for cls, col, lab in (("y0", "#4C72B0", "non-anaemic"), ("y1", "#C44E52", "anaemic")):
            q = qq[cls]
            ax.plot(z, q, "o", ms=2.5, color=col, label=lab)
            sl, ic = np.polyfit(z[24:75], q[24:75], 1)  # reference line through the inter-quartile percentiles
            ax.plot(z, ic + sl * z, "-", lw=0.8, color=col)
        ax.set(title=ds.replace("_", "-"), xlabel="standard normal quantile", ylabel="clean logit percentile")
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].legend(frameon=False)
    fig.suptitle("C1: per-class normal Q-Q of clean logits (percentiles 1-99; diagnostic)", fontsize=10)
    save_figure(fig, "phase8_c1_qq", contains_imagery=False)


def assumptions(_):
    rng = np.random.default_rng(SEED)
    glob, conds, qqs = [], [], {}
    for ds in ("eyes_defy", "girija"):
        O = scores(ds)
        row, qqs[ds] = global_checks(ds, O, rng)
        glob.append(row)
        conds.append(condition_checks(ds, O, rng))
    Gl, Co = pd.DataFrame(glob), pd.concat(conds, ignore_index=True)
    Gl.to_csv(TABLES / "phase8_assumptions_global.csv", index=False)
    Co.to_csv(TABLES / "phase8_assumptions_conditions.csv", index=False)
    qq_figure(qqs)
    pd.set_option("display.width", 250)
    print(Gl.T.to_string())
    vc = ["c3_verdict", "c4_verdict", "c5_verdict", "c6_verdict", "c9_verdict"]
    print(Co[["dataset", "perturbation", "level", "n_used", "n_censored", "beta", "gamma_hat", "c4_rel_separation_change"]
             + vc].to_string())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["gate", "assumptions"])
    a = ap.parse_args()
    {"gate": gate, "assumptions": assumptions}[a.step](a)


if __name__ == "__main__":
    main()
