"""Phase 9 Step 5: Collings et al. 2016 paired-device analysis, exactly per docs/claim3_registration_v2.md §10.

Run AFTER the registration freeze (tag claim3-v2-registration). Data: data/raw/collings/ (CC0, tabular, no images).
Outputs (aggregate only): results/tables/phase9_collings_{agreement,threshold,model}.csv, figure phase9_collings.
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pallorshift import config  # noqa: E402
from pallorshift.evaluation import device_agreement as DA  # noqa: E402
from pallorshift.evaluation.calibration import calibration_intercept_and_slope  # noqa: E402

RAW = config.PROJECT_ROOT / "data" / "raw" / "collings" / "conjunctival_pallor_data_2753898.xlsx"
TABLES = config.RESULTS / "tables"
B, SEED, HB_CUT = 2000, config.RANDOM_SEED, 110.0  # Collings: anaemia = Hb < 110 g/L, both sexes


def load():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # openpyxl "unknown extension"
        d = pd.read_excel(RAW, sheet_name="Participant characteristics")
    d = d.rename(columns={"Haemoglobin": "hb", "Palpebral conjunctival EI (LX5)": "lx5",
                          "Palpebral conjunctival EI (Iphone)": "iph"})[["Study Number", "hb", "lx5", "iph"]]
    d = d.dropna(subset=["hb", "lx5", "iph"])
    assert d["Study Number"].is_unique and len(d) == 94, len(d)
    return d.assign(y=(d.hb < HB_CUT).astype(int))


def pct_ci(draws):
    draws = np.asarray(draws, float)
    draws = draws[np.isfinite(draws)]
    return np.quantile(draws, [0.025, 0.975]) if len(draws) else (np.nan, np.nan)


def agreement_stats(a, b):
    r = DA.icc(np.c_[a, b])
    return {"icc_a1": r["icc_a1"], "icc_c1": r["icc_c1"], "spearman": stats.spearmanr(a, b)[0],
            "bias_iph_minus_lx5": (b - a).mean(), "ratio_iph_over_lx5": b.mean() / a.mean(),
            "sd_diff": (b - a).std(ddof=1), "loa_low": (b - a).mean() - 1.96 * (b - a).std(ddof=1),
            "loa_high": (b - a).mean() + 1.96 * (b - a).std(ddof=1), "mean_lx5": a.mean(), "mean_iph": b.mean()}


def fit_lx5(x, y):
    import statsmodels.api as sm
    return sm.Logit(y, sm.add_constant(x)).fit(disp=0).params


def model_stats(lx5, iph, y):
    from sklearn.metrics import roc_auc_score
    beta = fit_lx5(lx5, y)
    out = {}
    for dev, x in (("lx5", lx5), ("iph", iph)):
        p = 1 / (1 + np.exp(-(beta[0] + beta[1] * x)))
        cal = calibration_intercept_and_slope(y, p)
        out |= {f"{dev}_cal_intercept_joint": cal.slope.details["slope_model_intercept"],
                f"{dev}_cal_slope": cal.slope.value, f"{dev}_citl": cal.intercept.value,
                f"{dev}_auroc": roc_auc_score(y, -x)}  # lower EI = paler; AUROC is model-free (monotone)
    return out, beta


def main():
    d = load()
    a, b, y = d.lx5.to_numpy(float), d.iph.to_numpy(float), d.y.to_numpy()
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(d), (B, len(d)))
    print(f"n = {len(d)}; anaemic (Hb < 110 g/L) = {y.sum()}")

    # (i) agreement
    point = agreement_stats(a, b)
    boot = pd.DataFrame([agreement_stats(a[i], b[i]) for i in idx])
    ba = DA.bland_altman(a, b)
    rows = []
    for k, v in point.items():
        lo, hi = pct_ci(boot[k])
        rows.append({"statistic": k, "estimate": v, "ci_low": lo, "ci_high": hi, "ci_method": "bootstrap percentile"})
    rows += [{"statistic": "bias_iph_minus_lx5", "estimate": ba["bias"], "ci_low": ba["bias_ci_low"],
              "ci_high": ba["bias_ci_high"], "ci_method": "t interval"},
             {"statistic": "loa_low", "estimate": ba["loa_low"], "ci_low": ba["loa_low_ci"][0],
              "ci_high": ba["loa_low_ci"][1], "ci_method": "Bland-Altman 1999 approx SE"},
             {"statistic": "loa_high", "estimate": ba["loa_high"], "ci_low": ba["loa_high_ci"][0],
              "ci_high": ba["loa_high_ci"][1], "ci_method": "Bland-Altman 1999 approx SE"}]
    agr = pd.DataFrame(rows).assign(n=len(d))
    agr.to_csv(TABLES / "phase9_collings_agreement.csv", index=False)
    print(agr.round(4).to_string())

    # (ii) threshold transfer
    t = DA.youden_threshold(a, y)
    t_iph_own = DA.youden_threshold(b, y)
    thr = pd.DataFrame([{"device": "lx5", "threshold_source": "lx5 Youden (apparent)", "threshold": t,
                         **DA.sens_spec(a, y, t)},
                        {"device": "iph", "threshold_source": "lx5 Youden, transferred", "threshold": t,
                         **DA.sens_spec(b, y, t)},
                        {"device": "iph", "threshold_source": "iph own Youden (descriptive, apparent)",
                         "threshold": t_iph_own, **DA.sens_spec(b, y, t_iph_own)}])
    thr.to_csv(TABLES / "phase9_collings_threshold.csv", index=False)
    print(thr.round(3).to_string())

    # (iii) model transfer (LX5 model refitted in every resample)
    mpoint, beta = model_stats(a, b, y)
    mboot = []
    for i in idx:
        if 0 < y[i].sum() < len(i):
            try:
                mboot.append(model_stats(a[i], b[i], y[i])[0])
            except Exception:  # separation / non-convergence in a resample: counted, not hidden
                pass
    mboot = pd.DataFrame(mboot)
    mod = pd.DataFrame([{"statistic": k, "estimate": v, "ci_low": pct_ci(mboot[k])[0], "ci_high": pct_ci(mboot[k])[1]}
                        for k, v in mpoint.items()]).assign(n=len(d), n_boot_ok=len(mboot), n_boot=B,
                                                            lx5_beta0=beta[0], lx5_beta1=beta[1])
    mod.to_csv(TABLES / "phase9_collings_model.csv", index=False)
    print(mod.round(4).to_string())

    import matplotlib.pyplot as plt
    from pallorshift.utils.figures import save_figure
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.8))
    ax[0].scatter(a, b, s=12, c=np.where(y, "#c0392b", "#7f8c8d"))
    lim = [min(a.min(), b.min()) - 2, max(a.max(), b.max()) + 2]
    ax[0].plot(lim, lim, color="grey", lw=0.8, ls=":")
    ax[0].plot(lim, np.array(lim) * point["ratio_iph_over_lx5"], color="black", lw=0.8)
    ax[0].set(xlabel="palpebral EI, Panasonic LX5", ylabel="palpebral EI, iPhone 5S",
              title=f"ICC(A,1) {point['icc_a1']:.2f}, ICC(C,1) {point['icc_c1']:.2f}; red = Hb < 110 g/L")
    m, dd = (a + b) / 2, b - a
    ax[1].scatter(m, dd, s=12, color="#34495e")
    for v, ls in ((ba["bias"], "-"), (ba["loa_low"], "--"), (ba["loa_high"], "--")):
        ax[1].axhline(v, color="black", lw=0.8, ls=ls)
    ax[1].set(xlabel="mean of devices", ylabel="iPhone − LX5", title=f"Bland-Altman, bias {ba['bias']:.1f}")
    fig.suptitle("Collings et al. 2016 published EI (n = 94; published measurements, not this project's)", fontsize=9)
    fig.tight_layout()
    save_figure(fig, "phase9_collings", contains_imagery=False)


if __name__ == "__main__":
    main()
