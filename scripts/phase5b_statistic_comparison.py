"""Phase 5b (continued): compare four direction-agnostic Claim 3 statistics, all inside the bootstrap-refit block test
(shift.block_robustness_test, resample_target=True), on SYNTHETIC data only (no dataset is read). Produces:
  results/tables/phase5b_statistic_replicates.csv   every replicate's p-value per statistic (synthetic)
  results/tables/phase5b_statistic_comparison.csv   rejection rate per statistic x condition x grid cell, Wilson CIs
  results/tables/phase5b_claim3_rerun.csv            (rewritten) Phase 5 demo strata, now with all statistics
  results/figures/phase5b_statistic_size.{svg,pdf}, phase5b_statistic_power.{svg,pdf}
Seeds derive from config.RANDOM_SEED; each replicate has its own seed, so results do not depend on the core count.
"""
import importlib.util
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

from pallorshift import config
from pallorshift.evaluation import shift as S
from pallorshift.evaluation.synthetic import StratumSpec, make_stratified_cohort
from pallorshift.utils.figures import save_figure

warnings.filterwarnings("ignore")
RERUN_DEMO = "--skip-demo" not in sys.argv  # the demo re-run takes ~10 min and is deterministic
SEED, N_REP, N_BOOT, PREV = config.RANDOM_SEED, 500, 200, 0.3
TRAIN_NS, TARGET_NS = (1000, 4000), (200, 400, 800)
STATS = {"d_slope_departure": ("|b-1| difference (incumbent)", "#257de0"),
         "d_slope_sq_departure": ("(b-1)² difference", "#00b894"),
         "d_ici": ("ICI difference", "#f47230"),
         "d_wald": ("Joint Wald distance difference", "#7b2cbf")}
# condition: (fragile scale, robust handling). Slope induced in the target is about 1 / scale.
CONDITIONS = {"null A: neither block shifts": dict(scale=1.0),
              "null B: both blocks slope ~0.7": dict(scale=1 / 0.7, distort_robust=True),
              "power: fragile slope ~0.7": dict(scale=1 / 0.7),
              "power: fragile slope ~0.85": dict(scale=1 / 0.85),
              "null C: slopes ~1.19 vs ~0.80": dict(scale=1 / 1.19, robust_scale=1 / 0.80),
              # mirror images: is a statistic's verdict symmetric in the DIRECTION of the slope departure?
              "null C mirror: slopes ~0.80 vs ~1.19": dict(scale=1 / 0.80, robust_scale=1 / 1.19),
              "power: fragile slope ~1.43 (mirror of 0.7)": dict(scale=0.7)}
# power of the test of record at the actual SEWA stratum sizes: scripts/phase5b_sewa_size_power.py
SEWA_ONLY = {"null C: slopes ~1.19 vs ~0.80", "null C mirror: slopes ~0.80 vs ~1.19",
             "power: fragile slope ~1.43 (mirror of 0.7)"}  # run at the SEWA configuration only
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "text.color": INK, "axes.titlesize": 9.5, "axes.titleweight": "bold",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "legend.frameon": False, "svg.fonttype": "none"})


def replicate(condition, n_train, n_target, seed):
    kw = CONDITIONS[condition]
    df, prm = make_stratified_cohort([StratumSpec(n_train, PREV, name="train"),
                                      StratumSpec(n_target, PREV, name="target", **kw)],
                                     reference_prevalence=PREV, seed=seed)
    out = {"condition": condition, "n_train": n_train, "n_target": n_target, "seed": seed}
    try:
        r = S.block_robustness_test(df, prm["blocks"]["fragile"], prm["blocks"]["robust"], "target",
                                    n_boot=N_BOOT, resample_target=True, seed=seed + 1)
    except S.Suppressed:  # fewer than 10 cases or non-cases: counted as not estimable
        return {**out, **{f"p_{k}": np.nan for k in STATS}}
    t = r.table.set_index("statistic")
    out.update({f"p_{k}": t.loc[k, "p_value"] for k in STATS})
    out.update({f"point_{k}": t.loc[k, "point"] for k in STATS})  # sign = which block departs more
    out.update({"slope_fragile": r.params["point_slope_a"], "slope_robust": r.params["point_slope_b"]})
    return out


def run_grid():
    """Resumable: conditions already in the replicates table are not re-run (seeds depend only on the condition's
    position in CONDITIONS, so appending conditions leaves existing replicates unchanged)."""
    path = config.TABLES / "phase5b_statistic_replicates.csv"
    done = pd.read_csv(path) if path.exists() else pd.DataFrame(columns=["condition"])
    jobs = []
    for ci, cond in enumerate(CONDITIONS):
        cells = [(4000, 800)] if cond in SEWA_ONLY else [(a, b) for a in TRAIN_NS for b in TARGET_NS]
        if cond in set(done.condition):
            continue
        for nt, ne in cells:
            jobs += [(cond, nt, ne, SEED + 1_000_000 * (ci + 1) + 10_000 * ne + nt + 7 * r) for r in range(N_REP)]
    new = pd.DataFrame(Parallel(n_jobs=-1, batch_size=4)(delayed(replicate)(*j) for j in jobs)) if jobs else None
    reps = pd.concat([done, new], ignore_index=True) if new is not None and len(done) else (new if new is not None
                                                                                            else done)
    reps.to_csv(path, index=False)
    return reps


def rate_table(reps):
    rows = []
    for (cond, nt, ne), g in reps.groupby(["condition", "n_train", "n_target"], sort=False):
        for k in STATS:
            p = g[f"p_{k}"].dropna()
            hits, n = int((p < 0.05).sum()), len(p)
            lo, hi = S.C._wilson(hits, n)
            rows.append({"condition": cond, "n_train": nt, "n_target": ne, "n_boot": N_BOOT, "statistic": k,
                         "rejection_rate": hits / n, "ci_low": lo, "ci_high": hi, "n_replicates": n,
                         "n_not_estimable": int(len(g) - n),
                         "mean_slope_fragile": g.slope_fragile.mean(), "mean_slope_robust": g.slope_robust.mean()})
    return pd.DataFrame(rows)


PLOT = {"d_slope_departure": ("|b-1| difference = (b-1)² difference (identical p-values)", "#257de0"),
        "d_ici": ("ICI difference", "#f47230"),
        "d_wald": ("Joint Wald distance difference", "#7b2cbf")}


def _ci_bar(ax, x, d, col, filled, label):
    ax.errorbar(x, d.rejection_rate, yerr=[np.clip(d.rejection_rate - d.ci_low, 0, None),
                                           np.clip(d.ci_high - d.rejection_rate, 0, None)],
                fmt="o", color=col, ms=5, mec=col, mfc=col if filled else "white", mew=1.3, elinewidth=1,
                label=label)


def _panel(ax, d):
    x = np.arange(len(TARGET_NS))
    for j, (k, (lab, col)) in enumerate(PLOT.items()):
        for nt in TRAIN_NS:
            e = d[(d.statistic == k) & (d.n_train == nt)].set_index("n_target").reindex(TARGET_NS)
            _ci_bar(ax, x + (j - 1) * 0.24 + (0.06 if nt == 4000 else -0.06), e, col, nt == 4000,
                    f"{lab}, train {nt}")
    ax.set_xticks(x, [f"target {n}" for n in TARGET_NS])


def fig_size(rates):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.0), sharey=True)
    for ax, cond, title in zip(axes, ("null A: neither block shifts", "null B: both blocks slope ~0.7"),
                               ("Null A: neither block shifts", "Null B: both blocks equally shifted (slope ~0.7)")):
        _panel(ax, rates[rates.condition == cond])
        ax.axhline(0.05, color=INK, lw=1, ls="--")
        ax.set_title(title, loc="left")
    axes[0].text(-0.45, 0.052, "nominal 0.05", va="bottom", fontsize=8)
    axes[0].set_ylabel("False-positive rate (p < 0.05)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=3, fontsize=7, bbox_to_anchor=(0.5, -0.12))
    fig.suptitle("Synthetic: false-positive rate of the Claim 3 statistics (bootstrap refit, target resampled)",
                 x=0.01, ha="left", fontweight="bold", fontsize=10)
    fig.text(0.01, -0.19, f"{N_REP} replicates per cell, B = {N_BOOT}, prevalence {PREV}; Wilson 95% CIs. Filled: "
             "4000 training rows; hollow: 1000. Null B is the null that could produce a false Claim 3.",
             fontsize=7.5, color=INK2)
    fig.tight_layout()
    save_figure(fig, "phase5b_statistic_size", contains_imagery=False)
    plt.close(fig)


def fig_power(rates, reps):
    """SEWA configuration (4000 / 800). Left: power, including the mirrored effect. Right: rejections under the two
    equal-magnitude, opposite-direction nulls, split by the block declared worse (the Wald directional bias)."""
    sewa = rates[(rates.n_train == 4000) & (rates.n_target == 800)]
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0), gridspec_kw={"width_ratios": [1.15, 1]})
    conds = [("power: fragile slope ~0.7", "chromatic slope ~0.7\n(overconfident)"),
             ("power: fragile slope ~1.43 (mirror of 0.7)", "chromatic slope ~1.43\n(mirror: underconfident)"),
             ("power: fragile slope ~0.85", "chromatic slope ~0.85")]
    x = np.arange(len(conds))
    for j, (k, (lab, col)) in enumerate(PLOT.items()):
        d = sewa[sewa.statistic == k].set_index("condition").loc[[c for c, _ in conds]]
        _ci_bar(axes[0], x + (j - 1) * 0.22, d, col, True, lab)
    axes[0].axhline(0.8, color=INK2, lw=0.8, ls=":")
    axes[0].set_xticks(x, [t for _, t in conds], fontsize=8)
    axes[0].set_ylim(0, 1.02)
    axes[0].set_ylabel("Power (p < 0.05)")
    axes[0].set_title("Power, structural block unshifted", loc="left")
    nulls = [("null C: slopes ~1.19 vs ~0.80", "chromatic 1.19,\nstructural 0.80"),
             ("null C mirror: slopes ~0.80 vs ~1.19", "chromatic 0.80,\nstructural 1.19")]
    w = 0.13
    for i, (c, _) in enumerate(nulls):
        g = reps[reps.condition == c]
        for j, (k, (lab, col)) in enumerate(PLOT.items()):
            rej = g[f"p_{k}"] < 0.05
            chrom, struct = (rej & (g[f"point_{k}"] > 0)).mean(), (rej & (g[f"point_{k}"] < 0)).mean()
            xc = i + (j - 1) * 2.2 * w
            axes[1].bar(xc - w / 2, chrom, w, color=col)
            axes[1].bar(xc + w / 2, struct, w, color="white", edgecolor=col, hatch="///", lw=1)
    axes[1].axhline(0.025, color=INK, lw=1, ls="--")
    axes[1].set_ylim(0, 0.12)
    axes[1].set_xticks(range(len(nulls)), [t for _, t in nulls], fontsize=8)
    axes[1].set_ylabel("Rejection rate, by block declared worse")
    axes[1].set_title("Equal |b-1|, opposite directions (a null)", loc="left")
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    axes[1].legend([Patch(color=INK2), Patch(facecolor="white", edgecolor=INK2, hatch="///"),
                    Line2D([], [], color=INK, ls="--")],
                   ["declares chromatic worse", "declares structural worse", "0.025 per direction"],
                   loc="upper right", fontsize=7.5)
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=3, fontsize=7.5, bbox_to_anchor=(0.5, -0.1))
    fig.suptitle("Synthetic, SEWA configuration (4000 training, 800 target rows): power and directional bias",
                 x=0.01, ha="left", fontweight="bold", fontsize=10)
    fig.text(0.01, -0.17, f"{N_REP} replicates per condition, B = {N_BOOT}, prevalence {PREV}; Wilson 95% CIs. "
             "Joint Wald's power gain at slope 0.7 disappears in the mirror, and under the equal-magnitude nulls it "
             "blames whichever block has b < 1.", fontsize=7.5, color=INK2)
    fig.tight_layout()
    save_figure(fig, "phase5b_statistic_power", contains_imagery=False)
    plt.close(fig)


def main():
    config.ensure_dirs()
    t0 = time.time()
    spec = importlib.util.spec_from_file_location("v", Path(__file__).with_name("phase5b_block_test_validation.py"))
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    c3 = v.claim3_rerun() if RERUN_DEMO else pd.read_csv(config.TABLES / "phase5b_claim3_rerun.csv")  # same seeds as before, so the incumbent's columns must reproduce exactly
    print(c3[["held_out_stratum", "slope_fragile", "slope_robust"] + [f"refit_{k}_p" for k in STATS]].round(4)
          .to_string())
    reps = run_grid()
    rates = rate_table(reps)
    rates.to_csv(config.TABLES / "phase5b_statistic_comparison.csv", index=False)
    print(rates.pivot_table(index=["condition", "n_train", "n_target"], columns="statistic",
                            values="rejection_rate").round(3).to_string())
    fig_size(rates)
    fig_power(rates, reps)
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
