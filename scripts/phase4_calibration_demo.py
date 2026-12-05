"""Phase 4 demonstration on SYNTHETIC data only (no dataset is read). Produces:
  results/figures/phase4_reliability_panel.{svg,pdf}
  results/figures/phase4_central_monotone_invariance.{svg,pdf}   (candidate paper figure)
  results/figures/phase4_base_rate_sensitivity.{svg,pdf}
  results/tables/phase4_metric_behaviour.csv                      (Phase 5 metric-selection reference)
  results/tables/phase4_central_sweep.csv, phase4_base_rate_sweep.csv  (the data behind figures 2 and 3)
Seeds derive from config.RANDOM_SEED. Figure styling follows the project's dataviz rules: one y-scale per panel (small
multiples instead of a dual axis), a fixed categorical order with a legend plus direct labels, and recessive axes.
"""
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from pallorshift import config
from pallorshift.evaluation import calibration as C
from pallorshift.evaluation.synthetic import (MONOTONE_KINDS, ShiftSpec, inject_intercept_shift,
                                              inject_monotone_distortion, inject_slope_distortion, make_calibrated,
                                              make_shift_pair)
from pallorshift.utils.figures import save_figure

SEED = config.RANDOM_SEED
N_REP = 20  # replicate datasets per condition (figures 2 and 3)
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"  # categorical slots 1-4, fixed order
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "text.color": INK, "axes.titlesize": 9.5, "axes.titleweight": "bold",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "legend.frameon": False, "svg.fonttype": "none"})


def metric_row(y, p):
    """All metrics as plain floats (NaN if suppressed or undefined)."""
    cs = C.calibration_intercept_and_slope(y, p, clip_eps=1e-9)
    d = C.discrimination_metrics(y, p, threshold=0.5)
    sce = C.signed_calibration_error(y, p)
    return {
        "brier": C.brier_score(y, p).value, "brier_skill": C.brier_skill_score(y, p).value,
        "ece_equal_width": C.expected_calibration_error(y, p, 10, "equal_width").value,
        "ece_equal_mass": C.expected_calibration_error(y, p, 10, "equal_mass").value,
        "mce_equal_mass": C.maximum_calibration_error(y, p, 10, "equal_mass").value,
        "ace": C.adaptive_calibration_error(y, p).value,
        "signed_ce": sce.value, "signed_ce_under_part": sce.details.get("under_prediction", np.nan),
        "calibration_intercept": cs.intercept.value, "calibration_slope": cs.slope.value,
        "calibration_joint_intercept": cs.slope.details.get("slope_model_intercept", np.nan),
        "ici": C.integrated_calibration_index(y, p, clip_eps=1e-9).value,
        "oe_ratio": C.observed_expected_ratio(y, p).value,
        "auroc": d["auroc"].value, "auprc": d["auprc"].value, "sensitivity_at_0.5": d["sensitivity"].value,
        "specificity_at_0.5": d["specificity"].value,
    }


IDEAL = {"ece_equal_width": 0, "ece_equal_mass": 0, "mce_equal_mass": 0, "ace": 0, "signed_ce": 0,
         "signed_ce_under_part": 0, "calibration_intercept": 0, "calibration_joint_intercept": 0, "calibration_slope": 1, "ici": 0, "oe_ratio": 1}
DIRECTION = {"signed_ce": "yes (+ = over-prediction; under/over parts in details)",
             "calibration_intercept": "yes (+ = under-prediction)",
             "calibration_joint_intercept": "yes (+ = under-prediction, given the fitted slope)",
             "calibration_slope": "yes (<1 overconfident, >1 underconfident)", "oe_ratio": "yes (>1 = under-prediction)",
             "signed_ce_under_part": "yes (under-prediction mass only)"}


# ------------------------------------------------------------------------------------------------ figure 1
def fig_reliability():
    s = make_calibrated(20_000, 0.3, 0.8, seed=SEED)
    panels = [("Perfectly calibrated", s.p_pred),
              ("Intercept shift (+0.7 logit: over-prediction)", inject_intercept_shift(s.p_pred, 0.7)[0]),
              ("Slope 0.6 (overconfident)", inject_slope_distortion(s.p_pred, 0.6)[0]),
              ("Monotone warp (beta_cdf, strength 1.0)", inject_monotone_distortion(s.p_pred, "beta_cdf", 1.0)[0])]
    fig, axes = plt.subplots(2, 2, figsize=(8.2, 8.0), sharex=True, sharey=True)
    for ax, (title, q) in zip(axes.flat, panels):
        rc = C.reliability_curve(s.y, q, n_bins=10, binning="equal_width")
        b = rc["binned"]
        ax.plot([0, 1], [0, 1], color=INK2, lw=1, ls="--", zorder=1)
        ok = ~b["suppressed"]
        ax.errorbar(b.loc[ok, "mean_pred"], b.loc[ok, "obs_rate"],
                    yerr=[b.loc[ok, "obs_rate"] - b.loc[ok, "ci_low"], b.loc[ok, "ci_high"] - b.loc[ok, "obs_rate"]],
                    fmt="o", ms=5, color=BLUE, mec="white", mew=1, elinewidth=1, capsize=0, zorder=3,
                    label="Binned (equal-width, 95% Wilson CI)")
        if (~ok).any():
            ax.plot(b.loc[~ok, "mean_pred"], np.full((~ok).sum(), 0.02), "o", ms=5, mfc="white", mec=BLUE,
                    label=f"Bin suppressed (n < {config.MIN_CELL})")
        if rc["smoothed"] is not None:
            ax.plot(rc["smoothed"]["pred"], rc["smoothed"]["smoothed_obs"], color=ORANGE, lw=2, zorder=2,
                    label="Smoothed (spline)")
        for _, r in b.iterrows():  # per-bin counts along the top edge
            ax.annotate(f"{int(r['n'])}", (r["mean_pred"], 1.0), ha="center", va="bottom", fontsize=6.5,
                        color=INK2, rotation=90, annotation_clip=False)
        m = metric_row(s.y, q)
        ax.text(0.04, 0.80, f"ECE {m['ece_equal_mass']:.3f}\nICI {m['ici']:.3f}\nslope {m['calibration_slope']:.2f}\n"
                            f"intercept {m['calibration_intercept']:+.2f}\nAUROC {m['auroc']:.4f}",
                transform=ax.transAxes, fontsize=7.5, va="top", family="monospace")
        ax.set_title(title, pad=24)
        ax.set(xlim=(0, 1), ylim=(0, 1.0))
        ax.set_aspect("equal")
    for ax in axes[-1]:
        ax.set_xlabel("Predicted probability")
    for ax in axes[:, 0]:
        ax.set_ylabel("Observed proportion")
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.01))
    fig.suptitle("Synthetic data, n = 20,000, prevalence 0.30, AUROC 0.80; numbers above each panel = bin n",
                 fontsize=9, color=INK2, y=0.995)
    fig.tight_layout(rect=(0, 0.04, 1, 0.98))
    save_figure(fig, "phase4_reliability_panel", contains_imagery=False)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------ figure 2
def central_sweep():
    strengths = np.round(np.linspace(0, 1, 11), 2)
    rows = []
    for rep in range(N_REP):
        s = make_calibrated(5000, 0.3, 0.8, seed=SEED + rep)
        for kind in MONOTONE_KINDS:
            for st in strengths:
                q = inject_monotone_distortion(s.p_pred, kind, st)[0] if st > 0 else s.p_pred
                m = metric_row(s.y, q)
                rows.append({"rep": rep, "kind": kind, "strength": st, "auroc": m["auroc"],
                             "ece_equal_mass": m["ece_equal_mass"], "ici": m["ici"],
                             "abs_slope_dev": abs(m["calibration_slope"] - 1),
                             "abs_intercept": abs(m["calibration_intercept"])})
    d = pd.DataFrame(rows)
    # exactness check across every replicate: AUROC identical to the undistorted value
    base = d[d.strength == 0].set_index(["rep", "kind"])["auroc"]
    max_dev = (d.set_index(["rep", "kind"])["auroc"] - base).abs().max()
    summ = d.drop(columns="rep").groupby(["kind", "strength"]).agg(["mean", "std"])
    summ.columns = [f"{a}_{b}" for a, b in summ.columns]
    summ = summ.reset_index()
    summ.to_csv(config.TABLES / "phase4_central_sweep.csv", index=False)
    return summ, float(max_dev)


def fig_central(summ, max_dev):
    label_dy = {"ece_equal_mass": 7, "ici": -7}  # ECE and ICI nearly coincide: offset their direct labels
    rows = [("auroc", "AUROC", [("auroc", BLUE, "o", "AUROC")]),
            ("cal", "ECE / ICI", [("ece_equal_mass", ORANGE, "s", "ECE (equal-mass)"), ("ici", AQUA, "^", "ICI (dashed)")]),
            ("slope", "|calibration slope - 1|", [("abs_slope_dev", YELLOW, "D", "|slope - 1|")])]
    fig, axes = plt.subplots(3, 3, figsize=(9.6, 7.2), sharex=True, sharey="row")
    for j, kind in enumerate(MONOTONE_KINDS):
        k = summ[summ.kind == kind]
        for i, (_, ylab, series) in enumerate(rows):
            ax = axes[i, j]
            for col, color, mk, lab in series:
                mu, sd = k[f"{col}_mean"], k[f"{col}_std"]
                ax.fill_between(k.strength, mu - sd, mu + sd, color=color, alpha=0.15, lw=0)
                ax.plot(k.strength, mu, color=color, lw=2, marker=mk, ms=4.5, mec="white", mew=0.8, label=lab,
                        ls="--" if col == "ici" else "-")
                if j == 2:  # direct labels at the right edge
                    ax.annotate(lab, (k.strength.iloc[-1], mu.iloc[-1]), xytext=(6, label_dy.get(col, 0)),
                                textcoords="offset points",
                                va="center", fontsize=7.5, color=INK, annotation_clip=False)
            if j == 0:
                ax.set_ylabel(ylab)
            if i == 0:
                ax.set_title(kind.replace("_", " "))
                ax.set_ylim(0.70, 0.90)
            if i == 2:
                ax.set_xlabel("Monotone distortion strength")
    fig.suptitle("Strictly increasing score distortions leave AUROC exactly unchanged while calibration degrades\n"
                 f"synthetic, n = 5,000 per replicate, {N_REP} replicates; line = mean, band = +/-1 SD; "
                 f"max |change in AUROC| over all replicates and conditions = {max_dev:.1e}", fontsize=9.5)
    fig.tight_layout(rect=(0, 0, 0.90, 0.96))
    save_figure(fig, "phase4_central_monotone_invariance", contains_imagery=False)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------ figure 3
PREVS = [0.01, 0.05, 0.10, 0.30, 0.50]


def base_rate_sweep():
    rows = []
    for rep in range(N_REP):
        for pi in PREVS:
            s = make_calibrated(20_000, pi, 0.8, seed=SEED + 100 + rep)
            for cond, q in (("perfect", s.p_pred), ("slope_0.7", inject_slope_distortion(s.p_pred, 0.7)[0])):
                rows.append({"rep": rep, "prevalence": pi, "condition": cond, **metric_row(s.y, q)})
    d = pd.DataFrame(rows)
    d.drop(columns="rep").groupby(["condition", "prevalence"]).agg(["mean", "std"]).pipe(
        lambda t: t.set_axis([f"{a}_{b}" for a, b in t.columns], axis=1)).reset_index().to_csv(
        config.TABLES / "phase4_base_rate_sweep.csv", index=False)
    return d


def fig_base_rate(d):
    show = [("ece_equal_mass", "ECE (equal-mass)"), ("ici", "ICI"), ("mce_equal_mass", "MCE"),
            ("calibration_intercept", "Intercept (slope fixed at 1)"),
            ("calibration_joint_intercept", "Intercept (joint with slope)"), ("calibration_slope", "Calibration slope"),
            ("oe_ratio", "O/E ratio"), ("brier", "Brier score"), ("brier_skill", "Brier skill score"),
            ("auprc", "AUPRC"), ("auroc", "AUROC"), ("sensitivity_at_0.5", "Sensitivity at p >= 0.5")]
    fig, axes = plt.subplots(2, 6, figsize=(14, 5.6), sharex=True)
    for ax, (col, title) in zip(axes.flat, show):
        for cond, color, mk, lab in (("perfect", BLUE, "o", "Perfectly calibrated"),
                                      ("slope_0.7", ORANGE, "s", "Fixed slope 0.7 injected")):
            g = d[d.condition == cond].groupby("prevalence")[col]
            mu, sd = g.mean(), g.std()
            ax.fill_between(mu.index, mu - sd, mu + sd, color=color, alpha=0.15, lw=0)
            ax.plot(mu.index, mu.values, color=color, lw=2, marker=mk, ms=4.5, mec="white", mew=0.8, label=lab)
        if col in IDEAL:
            ax.axhline(IDEAL[col], color=INK2, lw=1, ls="--")
        ax.set_title(title)
        ax.set_xscale("log")
        ax.set_xticks(PREVS, [f"{p:g}" for p in PREVS], rotation=45)
        ax.minorticks_off()
    for ax in axes[-1]:
        ax.set_xlabel("Prevalence (log scale)")
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.01))
    fig.suptitle(f"Metric behaviour across prevalence at fixed AUROC 0.80 (synthetic, n = 20,000, {N_REP} replicates; "
                 "dashed = ideal value; band = +/-1 SD)", fontsize=9.5)
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    save_figure(fig, "phase4_base_rate_sensitivity", contains_imagery=False)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------ table
def behaviour_table(base_d):
    metrics = list(metric_row(np.array([0, 1] * 10), np.linspace(0.05, 0.95, 20)).keys())
    out = {m: {} for m in metrics}

    def diff_sig(cond, m):
        g = base_d[base_d.condition == cond].groupby("prevalence")[m]
        mu, se = g.mean(), g.std() / np.sqrt(g.count())
        lo, hi = mu.loc[0.01], mu.loc[0.5]
        z = abs(hi - lo) / np.sqrt(se.loc[0.01] ** 2 + se.loc[0.5] ** 2)
        return lo, hi, z

    for m in metrics:
        lo, hi, z = diff_sig("perfect", m)
        out[m].update({"null_value_prev_0.01": lo, "null_value_prev_0.50": hi,
                       "drifts_with_prevalence_under_perfect_calibration": bool(z > 4)})
        lo, hi, z = diff_sig("slope_0.7", m)
        out[m].update({"slope0.7_value_prev_0.01": lo, "slope0.7_value_prev_0.50": hi,
                       "scale_changes_with_prevalence_at_fixed_logit_miscalibration": bool(z > 4)})

    # binning / smoother dependence: prevalence 0.05, slope 0.7, n = 20000, N_REP replicates
    rng_rows = []
    for rep in range(N_REP):
        s = make_calibrated(20_000, 0.05, 0.8, seed=SEED + 200 + rep)
        q = inject_slope_distortion(s.p_pred, 0.7)[0]
        r = {}
        for key, fn in (("ece_equal_width", lambda k: C.expected_calibration_error(s.y, q, k, "equal_width")),
                        ("ece_equal_mass", lambda k: C.expected_calibration_error(s.y, q, k, "equal_mass")),
                        ("mce_equal_mass", lambda k: C.maximum_calibration_error(s.y, q, k, "equal_mass")),
                        ("ace", lambda k: C.adaptive_calibration_error(s.y, q, k)),
                        ("signed_ce_under_part", lambda k: C.signed_calibration_error(s.y, q, k).details["under_prediction"])):
            v = [float(getattr(fn(k), "value", fn(k))) for k in (5, 10, 15, 20)]
            r[key] = max(v) - min(v)
        v = [C.integrated_calibration_index(s.y, q, df=df).value for df in (3, 4, 6)]
        r["ici"] = max(v) - min(v)
        rng_rows.append(r)
    rr = pd.DataFrame(rng_rows)
    for m in metrics:
        if m in rr:
            se = rr[m].std() / np.sqrt(len(rr))
            out[m]["binning_or_smoother_mean_range"] = rr[m].mean()
            out[m]["binning_dependent"] = ("smoother-df dependent: " if m == "ici" else "") + \
                ("yes" if rr[m].mean() > 4 * se and rr[m].mean() > 1e-4 else "negligible")
        else:
            out[m]["binning_or_smoother_mean_range"] = np.nan
            out[m]["binning_dependent"] = "no (not binned)"
    out["signed_ce"]["binning_dependent"] = "no (telescopes to mean(p) - mean(y) exactly)"
    for m in metrics:
        out[m]["preserves_direction"] = DIRECTION.get(m, "no" if m in IDEAL or m.startswith(("brier", "ece", "mce")) else "n/a")
        out[m]["ideal_value"] = IDEAL.get(m, np.nan)

    # value under each injected distortion type (one dataset, n = 50000, prevalence 0.3, AUROC 0.8)
    s = make_calibrated(50_000, 0.3, 0.8, seed=SEED)
    conds = {"none": s.p_pred,
             "intercept_+0.5": inject_intercept_shift(s.p_pred, 0.5)[0],
             "intercept_-0.5": inject_intercept_shift(s.p_pred, -0.5)[0],
             "slope_0.6": inject_slope_distortion(s.p_pred, 0.6)[0],
             "slope_1.5": inject_slope_distortion(s.p_pred, 1.5)[0],
             "monotone_beta_cdf_1.0": inject_monotone_distortion(s.p_pred, "beta_cdf", 1.0)[0],
             "monotone_power_0.5": inject_monotone_distortion(s.p_pred, "power", 0.5)[0],
             "monotone_logit_stretch_1.0": inject_monotone_distortion(s.p_pred, "logit_stretch", 1.0)[0]}
    vals = {c: metric_row(s.y, q) for c, q in conds.items()}
    for c, spec in (("label_shift_prev_0.3_to_0.1", ShiftSpec(0.3, 0.8, prevalence_target=0.1)),
                    ("label_noise_sd0.8_bias+0.5", ShiftSpec(0.3, 0.8, label_noise_sd=0.8, label_bias=0.5))):
        t = make_shift_pair(10_000, 50_000, spec, seed=SEED).target
        vals[c] = metric_row(t.y, t.p_pred)
    for m in metrics:
        for c in vals:
            out[m][f"value_{c}"] = vals[c][m]

    tab = pd.DataFrame(out).T.rename_axis("metric")
    comparable = []
    for m, r in tab.iterrows():
        bad = []
        if r["drifts_with_prevalence_under_perfect_calibration"]:
            bad.append("drifts in the null")
        if r["scale_changes_with_prevalence_at_fixed_logit_miscalibration"]:
            bad.append("scale depends on prevalence")
        if str(r["binning_dependent"]).endswith("yes"):
            bad.append("binning/smoother dependent")
        if m in ("auroc",):
            bad.append("blind to monotone miscalibration (not a calibration measure)")
        comparable.append("yes" if not bad else "no: " + "; ".join(bad))
    tab["safe_for_cross_domain_calibration_comparison"] = comparable
    tab.to_csv(config.TABLES / "phase4_metric_behaviour.csv")
    return tab


def recovery_table():
    """Injected vs recovered calibration intercept and slope (n = 50,000, prevalence 0.3, AUROC 0.8, one seed)."""
    s = make_calibrated(50_000, 0.3, 0.8, seed=SEED)
    rows = []
    for delta in (-1.0, -0.5, -0.2, 0.2, 0.5, 1.0):
        cs = C.calibration_intercept_and_slope(s.y, inject_intercept_shift(s.p_pred, delta)[0]).intercept
        rows.append({"parameter": "calibration_intercept", "injected": f"logit shift {delta:+}", "expected": -delta,
                     "recovered": cs.value, "se": cs.details["se"], "ci_low": cs.details["ci_low"],
                     "ci_high": cs.details["ci_high"]})
    for b in (0.5, 0.7, 0.85, 1.25, 1.5, 2.0):
        cs = C.calibration_intercept_and_slope(s.y, inject_slope_distortion(s.p_pred, b)[0]).slope
        rows.append({"parameter": "calibration_slope", "injected": f"slope {b}", "expected": b, "recovered": cs.value,
                     "se": cs.details["se"], "ci_low": cs.details["ci_low"], "ci_high": cs.details["ci_high"]})
    t = pd.DataFrame(rows)
    t["error"] = t.recovered - t.expected
    t["error_in_se"] = t.error / t.se
    t["tolerance"] = "4 SE"
    t["within_tolerance"] = t.error_in_se.abs() < 4
    t.to_csv(config.TABLES / "phase4_parameter_recovery.csv", index=False)
    return t


def main():
    config.ensure_dirs()
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    print(recovery_table().round(4).to_string(index=False))
    fig_reliability()
    summ, max_dev = central_sweep()
    fig_central(summ, max_dev)
    d = base_rate_sweep()
    fig_base_rate(d)
    tab = behaviour_table(d)
    pd.set_option("display.width", 250, "display.max_columns", 50)
    print(f"central sweep: max |dAUROC| = {max_dev:.3e}")
    print(summ[summ.strength.isin([0, 0.5, 1.0])].round(4).to_string(index=False))
    print(tab[["drifts_with_prevalence_under_perfect_calibration",
               "scale_changes_with_prevalence_at_fixed_logit_miscalibration", "binning_dependent",
               "preserves_direction", "safe_for_cross_domain_calibration_comparison"]].to_string())


if __name__ == "__main__":
    main()
