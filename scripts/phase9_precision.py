"""Phase 9 Step 2: precision of the Claim 3 family contrast (SYNTHETIC ONLY; no real data is read).

Delta_hat = median ICC(A,1) over structural features - median ICC(A,1) over chromatic features, between a clean and
a perturbed condition, with a participant-level percentile bootstrap CI (B = 1,000). For each n (217 Eyes-Defy,
1,368 Girija palm), true Delta in {0, .02, .05, .10, .15} and within-family correlation rho in {0.5, 0.9}, 500
simulation replicates give the mean CI width and the share of CIs excluding 0 (power for Delta > 0, two-sided size for
Delta = 0). MDE80 = smallest Delta with power >= 0.80, by linear interpolation on the grid.

Generative model (placeholders, stated in the registration §8): F_c = 191 chromatic, F_s = 60 structural features
(structural count is a placeholder). Feature j: clean = t_j + e1_j, perturbed = t_j + e2_j, Var(t) = 1,
Var(e) = (1 - ICC_j) / ICC_j, so ICC(A,1) = ICC(C,1) = ICC_j (no level shift; a level shift only lowers both families'
ICC(A,1) and is not what limits precision). Within a family, t and e each share one common factor with correlation
rho between features (chromatic features are highly redundant). True ICCs: logit(ICC_j) = logit(m) + 0.5 q_j, q_j
evenly spaced on [-1, 1]; chromatic median m_c = 0.80; structural median m_c + Delta.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pallorshift import config  # noqa: E402
from pallorshift.evaluation.device_agreement import bootstrap_weights, icc_two_condition_weighted  # noqa: E402

F_C, F_S, M_C, SPREAD = 191, 60, 0.80, 0.5
NS, DELTAS, RHOS = (217, 1368), (0.0, 0.02, 0.05, 0.10, 0.15), (0.5, 0.9)
N_REP, N_BOOT = 500, 1000


def true_iccs(median: float, f: int) -> np.ndarray:
    logit = np.log(median / (1 - median)) + SPREAD * np.linspace(-1, 1, f)
    return 1 / (1 + np.exp(-logit))


def correlated(n, f, rho, rng):
    return np.sqrt(rho) * rng.standard_normal((n, 1)) + np.sqrt(1 - rho) * rng.standard_normal((n, f))


def simulate_family(n, iccs, rho, rng):
    sd = np.sqrt((1 - iccs) / iccs)
    t = correlated(n, len(iccs), rho, rng)
    return t + sd * correlated(n, len(iccs), rho, rng), t + sd * correlated(n, len(iccs), rho, rng)


def replicate(n, delta, rho, seed):
    rng = np.random.default_rng(seed)
    ic, is_ = true_iccs(M_C, F_C), true_iccs(M_C + delta, F_S)
    (c1, c2), (s1, s2) = simulate_family(n, ic, rho, rng), simulate_family(n, is_, rho, rng)
    W = bootstrap_weights(n, N_BOOT, rng)  # same resamples for both families: the contrast is paired
    point = np.median(icc_two_condition_weighted(s1, s2)[0]) - np.median(icc_two_condition_weighted(c1, c2)[0])
    d = np.median(icc_two_condition_weighted(s1, s2, W)[0], 1) - np.median(icc_two_condition_weighted(c1, c2, W)[0], 1)
    lo, hi = np.quantile(d, [0.025, 0.975])
    return point, lo, hi


def run_cell(n, delta, rho, cell):
    seeds = np.random.SeedSequence([config.RANDOM_SEED, cell]).generate_state(N_REP)
    r = np.array([replicate(n, delta, rho, int(s)) for s in seeds])
    true_delta = np.median(true_iccs(M_C + delta, F_S)) - np.median(true_iccs(M_C, F_C))
    excl = (r[:, 1] > 0) | (r[:, 2] < 0)
    return {"n": n, "rho": rho, "delta_nominal": delta, "delta_true_median_diff": true_delta,
            "mean_delta_hat": r[:, 0].mean(), "sd_delta_hat": r[:, 0].std(ddof=1),
            "mean_ci_width": (r[:, 2] - r[:, 1]).mean(), "share_ci_excludes_0": excl.mean(),
            "share_ci_above_0": (r[:, 1] > 0).mean(),
            "mc_se_share": np.sqrt(excl.mean() * (1 - excl.mean()) / N_REP), "n_rep": N_REP, "n_boot": N_BOOT}


def mde80(cells: pd.DataFrame) -> float:
    c = cells[cells.delta_nominal > 0].sort_values("delta_nominal")
    x, p = c.delta_true_median_diff.to_numpy(), c.share_ci_above_0.to_numpy()
    above = np.flatnonzero(p >= 0.8)
    if not len(above):
        return np.nan  # beyond the grid
    i = above[0]
    if i == 0:
        return float(x[0])
    return float(x[i - 1] + (0.8 - p[i - 1]) * (x[i] - x[i - 1]) / (p[i] - p[i - 1]))


def main():
    grid = [(n, d, r) for n in NS for r in RHOS for d in DELTAS]
    rows = Parallel(n_jobs=-1)(delayed(run_cell)(n, d, r, i) for i, (n, d, r) in enumerate(grid))
    t = pd.DataFrame(rows)
    m = t.groupby(["n", "rho"]).apply(mde80, include_groups=False).rename("mde80_delta").reset_index()
    t = t.merge(m, on=["n", "rho"])
    out = config.RESULTS / "tables" / "phase9_precision.csv"
    t.to_csv(out, index=False)
    print(t.round(4).to_string())

    import matplotlib.pyplot as plt
    from pallorshift.utils.figures import save_figure
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
    for (n, rho), g in t.groupby(["n", "rho"]):
        kw = dict(marker="o", ls="-" if rho == 0.5 else "--", label=f"n = {n:,}, rho = {rho}")
        ax[0].plot(g.delta_true_median_diff, g.share_ci_above_0.where(g.delta_nominal > 0, g.share_ci_excludes_0),
                   **kw)
        ax[1].plot(g.delta_true_median_diff, g.mean_ci_width, **kw)
    ax[0].axhline(0.8, color="grey", lw=0.8)
    ax[0].axhline(0.05, color="grey", lw=0.8, ls=":")
    ax[0].set(xlabel="true Δ (median ICC struct − chrom)", ylabel="share of CIs excluding 0", ylim=(0, 1.02))
    ax[1].set(xlabel="true Δ", ylabel="mean 95% CI width")
    ax[0].legend(fontsize=7, frameon=False)
    fig.suptitle("Phase 9 precision simulation (synthetic; F_c = 191, F_s = 60 placeholder)", fontsize=9)
    fig.tight_layout()
    save_figure(fig, "phase9_precision", contains_imagery=False)


if __name__ == "__main__":
    main()
