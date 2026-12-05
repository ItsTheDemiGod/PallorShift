"""Phase 5b: size and power of the Claim 3 TEST OF RECORD (d_slope_departure = |b_chrom - 1| - |b_struct - 1|,
shift.block_robustness_test, both blocks refitted on bootstrap resamples, target resampled) at the actual SEWA
held-out stratum sizes. SYNTHETIC data only; no dataset is read.
  target 1900 (one device model, or one light / skin-tone tertile), 1681 (pregnancy), 429 (field-representative group)
  training 4000, prevalence 0.3, B = 200, 500 replicates per cell, n_jobs = 8 (memory: the full-core run was stopped).
Writes incrementally, one cell at a time, and resumes: a cell already in the replicates table is not re-run.
  results/tables/phase5b_sewa_size_replicates.csv   per replicate p-value and point estimate (synthetic)
  results/tables/phase5b_sewa_size_power.csv        rejection rate per cell with Wilson CIs
Usage: python scripts/phase5b_sewa_size_power.py [--n-jobs N] [--report-only]
  also writes phase5b_minimum_detectable_effect.csv, phase5b_required_n.csv and
  results/figures/phase5b_power_vs_target_size.{svg,pdf}
"""
import os
import sys
import time
import warnings
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, [str(SRC), os.environ.get("PYTHONPATH")]))  # joblib workers

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from pallorshift import config
from pallorshift.evaluation import shift as S
from pallorshift.evaluation.synthetic import StratumSpec, make_stratified_cohort

warnings.filterwarnings("ignore")
SEED, N_REP, N_BOOT, PREV, N_TRAIN = config.RANDOM_SEED, 500, 200, 0.3, 4000
TARGETS = (1900, 1681, 429)
CONDITIONS = {"null B: both blocks slope ~0.7": dict(scale=1 / 0.7, distort_robust=True),
              "power: fragile slope ~0.7": dict(scale=1 / 0.7),
              "power: fragile slope ~0.85": dict(scale=1 / 0.85)}
REPS = config.TABLES / "phase5b_sewa_size_replicates.csv"
OUT = config.TABLES / "phase5b_sewa_size_power.csv"


def replicate(condition, n_target, seed):
    df, prm = make_stratified_cohort([StratumSpec(N_TRAIN, PREV, name="train"),
                                      StratumSpec(n_target, PREV, name="target", **CONDITIONS[condition])],
                                     reference_prevalence=PREV, seed=seed)
    row = {"condition": condition, "n_train": N_TRAIN, "n_target": n_target, "seed": seed}
    try:
        r = S.block_robustness_test(df, prm["blocks"]["fragile"], prm["blocks"]["robust"], "target", n_boot=N_BOOT,
                                    resample_target=True, seed=seed + 1)
    except S.Suppressed:  # < 10 cases or non-cases: not estimable
        return {**row, "p": np.nan, "point": np.nan, "slope_fragile": np.nan, "slope_robust": np.nan}
    t = r.table.set_index("statistic").loc["d_slope_departure"]
    return {**row, "p": t.p_value, "point": t.point, "slope_fragile": r.params["point_slope_a"],
            "slope_robust": r.params["point_slope_b"]}


def summarise(reps):
    rows = []
    for (c, ne), g in reps.groupby(["condition", "n_target"], sort=False):
        p = g.p.dropna()
        k, n = int((p < 0.05).sum()), len(p)
        lo, hi = S.C._wilson(k, n)
        rows.append({"condition": c, "n_train": N_TRAIN, "n_target": ne, "n_boot": N_BOOT,
                     "statistic": "d_slope_departure", "rejection_rate": k / n, "ci_low": lo, "ci_high": hi,
                     "n_replicates": n, "n_not_estimable": int(len(g) - n),
                     "rejections_chromatic_worse": int(((g.p < 0.05) & (g.point > 0)).sum()),
                     "rejections_structural_worse": int(((g.p < 0.05) & (g.point < 0)).sum()),
                     "mean_point": g.point.mean(), "sd_point": g.point.std(),
                     "mean_slope_fragile": g.slope_fragile.mean(), "mean_slope_robust": g.slope_robust.mean()})
    return pd.DataFrame(rows)


def analyse(out):
    """Minimum detectable effect (MDE) and required n for the test of record, training fixed at 4000.
    Effects are expressed as delta = 1 - chromatic slope (structural unshifted), measured at 0.15 and 0.30.
    (1) MDE at a measured size: probit(power) linear in delta through the two measured effects; INTERPOLATION if the
        80% point lies between them, otherwise EXTRAPOLATION (flagged).
    (2) Required size: a three-part model (see the code comment) fitted to the six measured alternative cells
        (targets 429, 1681, 1900 at slopes 0.7 and 0.85); its fit is reported as the largest absolute power error. Always an EXTRAPOLATION when beyond the measured sizes. Also reported for
        training = 2 x target (leave-one-out over a three-level axis), scaling K as 4000 / n_train."""
    from scipy import stats

    alt = pd.concat([out, _grid_rows()], ignore_index=True)
    alt = alt[alt.condition.str.startswith("power")].copy()
    alt["delta"] = np.where(alt.condition.str.contains("0.85"), 0.15, 0.30)
    zp = stats.norm.ppf(0.8)
    rows = []
    for ne, g in alt.groupby("n_target"):
        g = g.set_index("delta")
        if not {0.15, 0.30} <= set(g.index):
            continue
        q = stats.norm.ppf(np.clip(g.loc[[0.15, 0.30], "rejection_rate"].to_numpy(dtype=float), 1e-3, 1 - 1e-3))
        slope = (q[1] - q[0]) / 0.15
        d80 = 0.15 + (zp - q[0]) / slope
        rows.append({"n_target": ne, "power_slope_0.7": g.loc[0.30, "rejection_rate"],
                     "power_slope_0.85": g.loc[0.15, "rejection_rate"], "mde_delta_80": d80,
                     "mde_slope_80": 1 - d80, "mde_method": "interpolation" if 0.15 <= d80 <= 0.30 else
                     "extrapolation (probit-linear in delta beyond the measured effects)"})
    mde = pd.DataFrame(rows)
    # Model for extrapolation, fitted to this script's cells (they carry replicate point estimates):
    #   sd(n)^2 = K + Bt / n           sampling SD of the statistic, training fixed at 4000 (K = training floor)
    #   mu(n)   = delta - c * sd(n)    the structural block's |b - 1| noise biases the statistic down by ~c * sd
    #   probit(power) = alpha + beta * mu / sd
    # Then 80% power needs mu / sd = z80, i.e. sd = delta / (z80 + c).
    sd = out[out.condition.str.startswith("power")].copy()
    sd["delta"] = np.where(sd.condition.str.contains("0.85"), 0.15, 0.30)
    X = np.column_stack([np.ones(len(sd)), 1 / sd.n_target.to_numpy(dtype=float)])
    K, Bt = np.linalg.lstsq(X, sd.sd_point.to_numpy(dtype=float) ** 2, rcond=None)[0]
    c = float(np.sum((sd.delta - sd.mean_point) * sd.sd_point) / np.sum(sd.sd_point ** 2))
    zr = (sd.mean_point / sd.sd_point).to_numpy(dtype=float)
    qq = stats.norm.ppf(np.clip(sd.rejection_rate.to_numpy(dtype=float), 1e-3, 1 - 1e-3))
    beta, alpha = np.polyfit(zr, qq, 1)
    z80 = (zp - alpha) / beta
    sdn = np.sqrt(K + Bt / mde.n_target.to_numpy(dtype=float))
    mde["mde_slope_80_model"] = 1 - (z80 + c) * sdn  # cross-check of the two-point probit MDE
    s85 = 0.15 / (z80 + c)  # SD needed for 80% power at slope 0.85

    def need(ratio=None):
        """Target n for 80% power at slope 0.85; ratio = n_train / n_target (None: training fixed at N_TRAIN)."""
        if ratio is None:
            room = s85 ** 2 - K
            return np.inf if room <= 0 else Bt / room
        return (K * N_TRAIN / ratio + Bt) / s85 ** 2  # sd^2 = K * 4000 / n_train + Bt / n_target, n_train = r n

    pred = stats.norm.cdf(alpha + beta * (sd.delta - c * sd.sd_point) / sd.sd_point)
    req = {"model_K_training_floor_var": K, "model_Bt_target_var_x_n": Bt, "model_c_mean_bias_per_sd": c,
           "probit_map_alpha": alpha, "probit_map_beta": beta, "mu_over_sd_for_80pct": z80,
           "max_abs_error_model_vs_observed_power": float(np.max(np.abs(pred - sd.rejection_rate))),
           "sd_needed_for_80pct_at_slope_0.85": s85,
           "training_floor_sd_at_4000": float(np.sqrt(K)),
           "required_n_target_slope_0.85_train_4000": need(),
           "required_n_target_slope_0.85_train_2x_target": need(2.0),
           "required_n_total_three_level_axis_slope_0.85": 3 * need(2.0)}
    return mde, req, (K, Bt, alpha, beta, c)


def _grid_rows():
    """Test-of-record rows at 4000 training rows from the four-statistic grid (targets 200, 400, 800)."""
    g = pd.read_csv(config.TABLES / "phase5b_statistic_comparison.csv")
    return g[(g.statistic == "d_slope_departure") & (g.n_train == N_TRAIN)
             & g.condition.isin(["power: fragile slope ~0.7", "power: fragile slope ~0.85",
                                 "null B: both blocks slope ~0.7"])]


def fig_power_vs_n(out, model):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy import stats

    from pallorshift.utils.figures import save_figure

    INK, INK2 = "#191919", "#666666"
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                         "grid.color": "#e6e6e6", "legend.frameon": False, "svg.fonttype": "none"})
    allr = pd.concat([out, _grid_rows()], ignore_index=True)
    K, Bt, alpha, beta, c = model
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9), gridspec_kw={"width_ratios": [1.6, 1]})
    nn = np.geomspace(150, 30000, 200)
    for cond, col, lab in (("power: fragile slope ~0.7", "#257de0", "chromatic slope ~0.7"),
                           ("power: fragile slope ~0.85", "#f47230", "chromatic slope ~0.85")):
        d = allr[allr.condition == cond].sort_values("n_target")
        axes[0].errorbar(d.n_target, d.rejection_rate, yerr=[d.rejection_rate - d.ci_low, d.ci_high - d.rejection_rate],
                         fmt="o", color=col, ms=5, elinewidth=1, label=f"{lab} (simulated)")
        delta, sdn = (0.15 if "0.85" in cond else 0.30), np.sqrt(K + Bt / nn)
        pw = stats.norm.cdf(alpha + beta * (delta - c * sdn) / sdn)
        fit = (nn >= 429) & (nn <= 1900)  # the model was fitted to targets 429-1900
        axes[0].plot(nn[fit], pw[fit], color=col, lw=1.2, label=f"{lab} (model fit)")
        axes[0].plot(nn[nn >= 1900], pw[nn >= 1900], color=col, lw=1, ls="--", label=f"{lab} (model extrapolation)")
        axes[0].plot(nn[nn <= 429], pw[nn <= 429], color=col, lw=1, ls="--")
    d = allr[allr.condition.str.startswith("null B")].sort_values("n_target")
    axes[1].errorbar(d.n_target, d.rejection_rate, yerr=[d.rejection_rate - d.ci_low, d.ci_high - d.rejection_rate],
                     fmt="o", color="#7b2cbf", ms=5, elinewidth=1, label="Null B (both blocks slope ~0.7)")
    axes[0].axhline(0.8, color=INK, lw=1, ls=":")
    axes[1].axhline(0.05, color=INK, lw=1, ls="--", label="nominal 0.05")
    for ax in axes:
        for n in (429, 1681, 1900):
            ax.axvline(n, color=INK2, lw=0.7, alpha=0.6)
        ax.set_xscale("log")
        ax.set_xlabel("Held-out (target) stratum size, 4000 training rows")
    for n, t, ha in ((429, "field\n429", "right"), (1681, "pregnancy\n1681", "right"), (1900, "device,\ntertile\n1900", "left")):
        axes[0].text(n * (0.97 if ha == "right" else 1.03), 0.97, t, ha=ha, va="top", fontsize=7, color=INK2)
    axes[0].set_ylim(0, 1.02)
    axes[0].set_ylabel("Power (p < 0.05)")
    axes[0].set_title("Power of the test of record (|b-1| difference)", loc="left", fontweight="bold")
    axes[1].set_ylabel("False-positive rate (p < 0.05)")
    axes[1].set_ylim(0, 0.12)
    axes[1].set_xlim(150, 2600)
    axes[1].set_xticks([200, 429, 800, 1900], ["200", "429", "800", "1900"])
    axes[1].xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    axes[1].set_title("Size under Null B", loc="left", fontweight="bold")
    axes[0].legend(loc="center left", bbox_to_anchor=(0.0, 0.62), fontsize=7)
    axes[1].legend(loc="upper left", fontsize=7)
    fig.text(0.01, -0.1, f"Synthetic; prevalence {PREV}, B = {N_BOOT}, 500 replicates per point, Wilson 95% CIs. "
             "Targets 200/400/800 from the four-statistic grid, 429/1681/1900 from this study. Dotted: 80% power.\n"
             "With 4000 training rows the slope-0.85 curve levels off below 0.8: the training data alone set a floor on "
             "the statistic's sampling SD.",
             fontsize=7.5, color=INK2)
    fig.tight_layout()
    save_figure(fig, "phase5b_power_vs_target_size", contains_imagery=False)
    plt.close(fig)


def report():
    out = pd.read_csv(OUT)
    mde, req, model = analyse(out)
    mde.to_csv(config.TABLES / "phase5b_minimum_detectable_effect.csv", index=False)
    pd.Series(req).to_frame("value").to_csv(config.TABLES / "phase5b_required_n.csv")
    print(mde.round(3).to_string())
    print(pd.Series(req).round(4).to_string())
    fig_power_vs_n(out, model)


def main():
    if "--report-only" in sys.argv:
        return report()
    n_jobs = int(sys.argv[sys.argv.index("--n-jobs") + 1]) if "--n-jobs" in sys.argv else 8
    config.ensure_dirs()
    cells = [(ci, c, ne) for ci, c in enumerate(CONDITIONS) for ne in TARGETS]
    done = pd.read_csv(REPS) if REPS.exists() else pd.DataFrame(columns=["condition", "n_target"])
    todo = [x for x in cells if not ((done.condition == x[1]) & (done.n_target == x[2])).any()]
    fits = len(todo) * N_REP * 2 * (N_BOOT + 1)
    t0 = time.time()
    replicate("power: fragile slope ~0.7", 1900, SEED)  # one timing replicate at the largest size
    per_rep = time.time() - t0
    est = per_rep * len(todo) * N_REP / n_jobs
    print(f"{len(todo)} of {len(cells)} cells to run: {fits:,} model fits (2 blocks x (B + 1)); one 1900-row "
          f"replicate took {per_rep:.1f} s single-core, so about {est / 60:.0f} min on {n_jobs} workers "
          "(upper bound: smaller targets are faster)", flush=True)
    for ci, c, ne in todo:
        t1 = time.time()
        rows = Parallel(n_jobs=n_jobs, batch_size=2)(
            delayed(replicate)(c, ne, SEED + 3_000_000 + 1_000_000 * ci + 10 * ne + 7 * r) for r in range(N_REP))
        pd.DataFrame(rows).to_csv(REPS, mode="a", header=not REPS.exists(), index=False)  # incremental
        g = pd.DataFrame(rows)
        print(f"{c}, target {ne}: rejection {(g.p < 0.05).mean():.3f} ({time.time() - t1:.0f} s)", flush=True)
    out = summarise(pd.read_csv(REPS))
    out.to_csv(OUT, index=False)
    print(out.round(3).to_string())
    report()


if __name__ == "__main__":
    main()
