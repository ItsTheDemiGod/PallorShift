"""Phase 5 demonstration on SYNTHETIC data only (no dataset is read). Produces:
  results/figures/phase5_regimes.{svg,pdf}              three regimes x two feature blocks (headline-figure draft)
  results/figures/phase5_calibration_curves.{svg,pdf}   per-stratum calibration curves under LOSO, both blocks
  results/figures/phase5_decision_curves.{svg,pdf}      net benefit, and benefit forgone at the source threshold
  results/figures/phase5_attribution.{svg,pdf}          ICI waterfall per injected-shift scenario
  results/figures/phase5_power.{svg,pdf}                power curves (slope departure; fragile-vs-robust difference)
  results/tables/phase5_*.csv                           the data behind every figure, plus the power table
Seeds derive from config.RANDOM_SEED. Styling as Phase 4: one y-scale per panel, fixed categorical colour order with a
legend, recessive grid.
"""
import os
import sys
import time
import warnings
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, [str(SRC), os.environ.get("PYTHONPATH")]))  # joblib workers

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy import special

from pallorshift import config
from pallorshift.evaluation import calibration as C
from pallorshift.evaluation import shift as S
from pallorshift.evaluation.synthetic import StratumSpec, make_stratified_cohort
from pallorshift.utils.figures import save_figure

warnings.filterwarnings("ignore", category=RuntimeWarning)
SEED = config.RANDOM_SEED
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"  # categorical slots 1-4, fixed order
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "text.color": INK, "axes.titlesize": 9.5, "axes.titleweight": "bold",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "legend.frameon": False, "svg.fonttype": "none"})
REGIME_COL = {"pooled": BLUE, "loso": ORANGE, "within": AQUA}
REGIME_LAB = {"pooled": "Pooled random split", "loso": "Leave-one-stratum-out", "within": "Within-stratum (ceiling)"}
BLOCK_COL = {"fragile": BLUE, "robust": ORANGE}

# A SEWA-like design: unbalanced strata (e.g. devices or lighting bands), each distorting the fragile block differently.
DEMO_STRATA = [StratumSpec(2000, name="A"), StratumSpec(1600, shift=0.8, scale=1.5, name="B"),
               StratumSpec(1200, shift=-0.8, scale=0.6, name="C"), StratumSpec(800, curvature=0.6, shift=0.3, name="D"),
               StratumSpec(400, scale=1.3, curvature=-0.5, shift=-0.4, name="E")]
SCENARIOS = {"none": {}, "prior": dict(prevalence=0.1), "covariate": dict(scale=1.6),
             "prior + covariate": dict(prevalence=0.1, scale=1.6), "non-linear": dict(curvature=1.2, scale=0.4)}


DC_SCEN = ("prior", "covariate", "prior + covariate")


def scenario_cohort(kw):
    return make_stratified_cohort([StratumSpec(2000), StratumSpec(2000), StratumSpec(4000, **kw, name="T")], seed=11)


# ------------------------------------------------------------------------------------------------ regimes (fig 1, 2)
def regimes():
    df, prm = make_stratified_cohort(DEMO_STRATA, fragile_noise=0.6, seed=SEED)
    evs = {b: S.evaluate_regimes(df, prm["blocks"][b], b, seed=SEED) for b in ("fragile", "robust")}
    res = pd.concat([e.results for e in evs.values()], ignore_index=True)
    res.to_csv(config.TABLES / "phase5_regime_results.csv", index=False)
    tl = pd.concat([S.transfer_loss(e.results) for e in evs.values()], ignore_index=True)
    tl.to_csv(config.TABLES / "phase5_transfer_loss.csv", index=False)
    return df, prm, evs, res, tl


def fig_regimes(res):
    strata = [s.name for s in DEMO_STRATA] + [S.ALL]
    metrics = [("auroc", "AUROC", None), ("calibration_slope", "Calibration slope", 1.0),
               ("calibration_intercept", "Calibration intercept", 0.0)]
    fig, axes = plt.subplots(3, 2, figsize=(9.2, 7.4), sharex=True, sharey="row")
    x = np.arange(len(strata))
    for j, blk in enumerate(("fragile", "robust")):
        for i, (m, lab, ideal) in enumerate(metrics):
            ax = axes[i, j]
            for k, reg in enumerate(S.REGIMES):
                d = res[(res.block == blk) & (res.metric == m) & (res.regime == reg)].set_index("stratum").loc[strata]
                xx = x + (k - 1) * 0.22
                if m != "auroc":
                    ax.errorbar(xx, d.value, yerr=[d.value - d.ci_low, d.ci_high - d.value], fmt="none",
                                ecolor=REGIME_COL[reg], elinewidth=1.2, capsize=0)
                ax.plot(xx, d.value, "o", ms=5, color=REGIME_COL[reg], mec="white", mew=0.8,
                        label=REGIME_LAB[reg] if (i == 0 and j == 0) else None)
            if ideal is not None:
                ax.axhline(ideal, color=INK2, lw=0.8, ls="--", zorder=0)
            ax.axvline(len(strata) - 1.5, color=GRID, lw=1.5, zorder=0)
            if j == 0:
                ax.set_ylabel(lab)
            if i == 0:
                ax.set_title(f"{blk.capitalize()} block" + (" (distorted per stratum)" if blk == "fragile"
                                                            else " (invariant by construction)"))
        axes[-1, j].set_xticks(x, [*strata[:-1], "All\nrows"])
        axes[-1, j].set_xlabel("Held-out / evaluated stratum")
    fig.legend(loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.02))
    fig.suptitle("Synthetic: the pooled split and AUROC hide what leave-one-stratum-out exposes in calibration",
                 y=1.06, fontsize=10, fontweight="bold")
    fig.text(0.5, -0.02, "Points: estimates on identical rows in every regime; bars: 95% Wald CIs. Dashed: ideal. "
             "Simulated data (make_stratified_cohort, seed 42).", ha="center", color=INK2, fontsize=8)
    fig.tight_layout()
    save_figure(fig, "phase5_regimes", contains_imagery=False)
    plt.close(fig)


def fig_curves(df, evs):
    strata = [s.name for s in DEMO_STRATA]
    fig, axes = plt.subplots(1, len(strata), figsize=(12, 3.0), sharey=True)
    rows = []
    for ax, st in zip(axes, strata):
        m = (df.stratum == st).to_numpy()
        ax.plot([0, 1], [0, 1], color=INK2, lw=0.8, ls="--", zorder=0)
        for blk in ("fragile", "robust"):
            pr = evs[blk].predictions[m]
            rc = C.reliability_curve(pr.label.to_numpy(), S._clip(pr.p_loso.to_numpy()))
            sm = rc["smoothed"]
            ax.plot(sm.pred, sm.smoothed_obs, color=BLOCK_COL[blk], lw=2, label=f"{blk} block")
            rows.append(sm.assign(stratum=st, block=blk, regime="loso"))
        ax.set_title(f"Stratum {st} (n={int(m.sum())})")
        ax.set_xlim(0, 1), ax.set_ylim(0, 1)
        ax.set_xlabel("Predicted risk")
    axes[0].set_ylabel("Observed risk (smoothed)")
    axes[0].legend(loc="upper left")
    fig.suptitle("Synthetic: calibration under transfer (leave-one-stratum-out), fragile vs robust block",
                 fontsize=10, fontweight="bold", y=1.04)
    fig.tight_layout()
    save_figure(fig, "phase5_calibration_curves", contains_imagery=False)
    plt.close(fig)
    pd.concat(rows).to_csv(config.TABLES / "phase5_calibration_curves.csv", index=False)


# ------------------------------------------------------------------------------------------------ transfer + attribution
def scenarios():
    att_rows, cond_rows, transfers = [], [], {}
    for name, kw in SCENARIOS.items():
        df, prm = scenario_cohort(kw)
        tr = S.calibration_transfer(df, prm["blocks"]["fragile"], "T", target_fit_frac=0.25, n_boot=2000, seed=SEED)
        at = S.attribute_shift(tr.y_eval, tr.p["A"], tr.source_y, tr.source_p, n_null=500, seed=SEED)
        transfers[name] = (df, tr, at)
        comp = at["components"].assign(scenario=name)
        truth = {"injected_prevalence_target": kw.get("prevalence", 0.3),
                 "injected_intercept_shift": float(special.logit(kw.get("prevalence", 0.3)) - special.logit(0.3)),
                 "injected_fragile_scale": kw.get("scale", 1.0), "injected_curvature": kw.get("curvature", 0.0)}
        att_rows.append(comp.assign(**truth))
        att_rows.append(pd.DataFrame([{"scenario": name, "component": "waterfall", "quantity": k, "value": v, **truth}
                                      for k, v in at["waterfall"].items()]))
        c = tr.conditions.assign(scenario=name)
        cond_rows.append(c)
        cond_rows.append(pd.DataFrame([{"scenario": name, "condition": "gap", "metric": k, "value": v[0] if
                                        isinstance(v, tuple) else v, "ci_low": v[0] if isinstance(v, tuple) else np.nan,
                                        "ci_high": v[1] if isinstance(v, tuple) else np.nan}
                                       for k, v in tr.claim1.items()]))
    pd.concat(att_rows, ignore_index=True).to_csv(config.TABLES / "phase5_attribution.csv", index=False)
    pd.concat(cond_rows, ignore_index=True).to_csv(config.TABLES / "phase5_transfer_conditions.csv", index=False)
    return transfers


def fig_attribution(transfers):
    names = list(SCENARIOS)
    w = pd.DataFrame([transfers[n][2]["waterfall"] for n in names], index=names)
    parts = [("prior_part", "Prior (label) shift: removed by the prevalence correction", BLUE),
             ("linear_part", "Linear covariate shift: removed by intercept + slope recalibration", ORANGE),
             ("ici_after_linear_recalibration", "Residual non-linearity (incl. noise floor)", AQUA)]
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    y = np.arange(len(names))[::-1]
    left = np.zeros(len(names))
    for col, lab, colr in parts:
        v = w[col].clip(lower=0).to_numpy()  # tiny negative parts (|x| < 1e-3) are drawn as 0; table has exact values
        ax.barh(y, v, left=left, color=colr, height=0.6, label=lab, edgecolor="white", linewidth=2)
        left += v
    ax.plot(w["residual_null_floor"], y, "|", color=INK, ms=16, mew=2, label="Residual null floor (95th pct)")
    ax.set_yticks(y, [f"Injected: {n}" for n in names])
    ax.set_xlabel("Integrated calibration index of the deployed model (target stratum)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, fontsize=7.5)
    ax.set_title("Synthetic: shift attribution recovers the injected component", loc="left")
    fig.tight_layout()
    save_figure(fig, "phase5_attribution", contains_imagery=False)
    plt.close(fig)


def decision(transfers):
    rows, head = [], []
    th = np.round(np.arange(0.05, 0.61, 0.01), 2)
    for name in DC_SCEN:
        _, tr, _ = transfers[name]
        for k in ("A", "B", "C"):
            dc = S.decision_curve(tr.y_eval, tr.p[k], th)
            rows.append(dc.assign(scenario=name, condition=k))
        for t in (0.1, 0.2, 0.3):
            bf = S.benefit_forgone(tr.y_eval, tr.p["A"], tr.p["B"], t)
            head.append({"scenario": name, **bf, "auroc_change_A_minus_C": tr.claim1["auroc_gap_A_minus_C"],
                         "auroc_change_ci_low": tr.claim1["auroc_gap_ci"][0],
                         "auroc_change_ci_high": tr.claim1["auroc_gap_ci"][1]})
    dcs = pd.concat(rows, ignore_index=True)
    dcs.to_csv(config.TABLES / "phase5_decision_curves.csv", index=False)
    head = pd.DataFrame(head)
    head.to_csv(config.TABLES / "phase5_net_benefit.csv", index=False)
    fig, axes = plt.subplots(2, 3, figsize=(12, 6), sharex=True, height_ratios=[2, 1])
    labs = {"A": "A: source calibration, as deployed", "B": "B: recalibrated on target", "C": "C: target-trained"}
    for j, name in enumerate(DC_SCEN):
        d = dcs[dcs.scenario == name]
        ax = axes[0, j]
        for k, col in zip("ABC", (BLUE, ORANGE, AQUA)):
            dk = d[d.condition == k]
            ax.plot(dk.threshold, dk.nb_model, color=col, lw=2, label=labs[k] if j == 0 else None)
        dk = d[d.condition == "A"]
        ax.plot(dk.threshold, dk.nb_treat_all, color=INK2, lw=1, ls="--", label="Treat all" if j == 0 else None)
        ax.axhline(0, color=INK, lw=0.8, label="Treat none" if j == 0 else None)
        ax.set_ylim(-0.05, None)
        tr = transfers[name][1]
        ax.set_title(f"Injected shift: {name}\nAUROC change, deployed vs target-trained: "
                     f"{tr.claim1['auroc_gap_A_minus_C']:+.3f}")
        a, b = d[d.condition == "A"].set_index("threshold"), d[d.condition == "B"].set_index("threshold")
        axes[1, j].fill_between(a.index, 0, b.nb_model - a.nb_model, color=BLUE, alpha=0.35, lw=0)
        axes[1, j].plot(a.index, b.nb_model - a.nb_model, color=BLUE, lw=1.5)
        axes[1, j].axhline(0, color=INK, lw=0.8)
    axes[0, 0].set_ylabel("Net benefit")
    axes[1, 0].set_ylabel("Benefit forgone\n(B minus A)")
    fig.supxlabel("Threshold probability (treat if predicted risk >= threshold)", fontsize=9)
    fig.suptitle("Synthetic: net benefit lost when the source calibration is deployed on a shifted target",
                 fontsize=10, fontweight="bold", y=1.09)
    fig.legend(loc="upper center", ncol=5, bbox_to_anchor=(0.5, 1.04), fontsize=8)
    fig.tight_layout()
    save_figure(fig, "phase5_decision_curves", contains_imagery=False)
    plt.close(fig)
    return head


# ------------------------------------------------------------------------------------------------ label noise (table)
def label_noise():
    rows = []
    for name, kw in {"noise only": dict(label_bias=0.4, label_sd=0.8),
                     "noise + covariate": dict(label_bias=0.4, label_sd=0.8, scale=1.6)}.items():
        df, prm = scenario_cohort(kw)
        tr = S.calibration_transfer(df, prm["blocks"]["fragile"], "T", target_fit_frac=0.25, n_boot=200, seed=SEED)
        ev = df.loc[tr.eval_index]
        est = S.estimate_label_noise(ev.latent_z, ev.measured_z)
        for gold in (True, False):
            r = S.label_noise_attribution(tr.p["A"], ev.y_noisy.to_numpy(), est["bias"], est["sd"],
                                          gold_continuous=ev.latent_z.to_numpy() if gold else None, n_sim=1000,
                                          seed=SEED)
            rows.append(r["table"].assign(scenario=name, mode=r["mode"], exceeds_label_noise=r["exceeds_label_noise"],
                                          estimated_bias=est["bias"], estimated_sd=est["sd"], injected_bias=0.4,
                                          injected_sd=0.8))
    out = pd.concat(rows, ignore_index=True)
    out.to_csv(config.TABLES / "phase5_label_noise.csv", index=False)
    return out


# ------------------------------------------------------------------------------------------------ power (fig 5)
NS = [25, 50, 100, 200, 400, 800]
PREVS = [0.05, 0.1, 0.3, 0.5]
EFFECTS = [0.6, 0.7, 0.8, 0.9, 1.0]  # 1.0 = no effect: the empirical type I error
N_REP = 200


def power():
    cells = [(kind, n, pv, e) for kind in ("slope_departure", "block_difference") for pv in PREVS for e in EFFECTS
             for n in NS]

    def one(kind, n, pv, e):
        f = S.power_slope_departure if kind == "slope_departure" else S.power_block_difference
        return {"analysis": kind, **f(n, pv, e, n_rep=N_REP, seed=SEED)}

    res = pd.DataFrame(Parallel(n_jobs=-1)(delayed(one)(*c) for c in cells))
    res["mc_se"] = np.sqrt(res.power * (1 - res.power) / res.n_rep)
    res["expected_cases"] = np.round(res.n * res.prevalence).astype(int)
    res.to_csv(config.TABLES / "phase5_power.csv", index=False)
    mins = []
    for (kind, pv, e), g in res[res.effect_slope < 1].groupby(["analysis", "prevalence", "effect_slope"]):
        mn = S.minimum_n(g)
        floor_n = np.ceil(config.MIN_CELL / pv)  # interpolation must not land below the >= 10-cases rule
        mn = max(mn, floor_n) if np.isfinite(mn) else mn
        mins.append({"analysis": kind, "prevalence": pv, "effect_slope": e, "min_n_80pct_power": mn,
                     "min_cases_80pct_power": mn * pv if np.isfinite(mn) else np.nan,
                     "note": "" if np.isfinite(mn) else f"> {max(NS)} (not reached on the grid)"})
    mins = pd.DataFrame(mins)
    mins.to_csv(config.TABLES / "phase5_power_min_n.csv", index=False)
    fig, axes = plt.subplots(2, len(PREVS), figsize=(11, 5.4), sharex=True, sharey=True)
    cols = dict(zip(EFFECTS, (BLUE, ORANGE, AQUA, YELLOW, INK2)))
    for i, kind in enumerate(("slope_departure", "block_difference")):
        for j, pv in enumerate(PREVS):
            ax = axes[i, j]
            for e in EFFECTS:
                d = res[(res.analysis == kind) & (res.prevalence == pv) & (res.effect_slope == e)]
                ax.plot(d.n, d.power, marker="o", color=cols[e], lw=1.8 if e < 1 else 1, ms=3.5,
                        ls="-" if e < 1 else ":", label=(f"slope {e}" if e < 1 else "no effect (size)")
                        if (i == 0 and j == 0) else None)
            ax.axhline(0.8, color=INK, lw=0.8, ls="--")
            ax.set_xscale("log")
            ax.set_xticks(NS, [str(n) for n in NS])
            ax.minorticks_off()
            ax.set_title(f"prevalence {pv}" if i == 0 else "")
            if i == 1:
                ax.set_xlabel("Rows in the stratum")
        axes[i, 0].set_ylabel(("(a) Calibration slope != 1" if i == 0 else "(b) Fragile vs robust\n differ") + "\nPower")
    fig.legend(loc="upper center", ncol=5, bbox_to_anchor=(0.5, 1.03))
    fig.suptitle(f"Synthetic power ({N_REP} replicates per point, alpha 0.05; dashed: 80%)", y=1.07, fontsize=10,
                 fontweight="bold")
    fig.tight_layout()
    save_figure(fig, "phase5_power", contains_imagery=False)
    plt.close(fig)
    return res, mins


def main():
    config.ensure_dirs()
    t0 = time.time()
    df, prm, evs, res, tl = regimes()
    fig_regimes(res)
    fig_curves(df, evs)
    print("transfer loss:\n", tl.round(3).to_string())
    transfers = scenarios()
    fig_attribution(transfers)
    for n, (_, tr, at) in transfers.items():
        print(n, at["flags"], {k: round(v, 4) for k, v in at["waterfall"].items()})
        print("   ", at["components"][["quantity", "value", "ci_low", "ci_high"]].round(3).to_dict("records")[:4])
        print("    claim1:", tr.claim1)
    print("net benefit:\n", decision(transfers).round(4).to_string())
    print("label noise:\n", label_noise().round(3).to_string())
    pres, mins = power()
    print("power min n:\n", mins.round(1).to_string())
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
