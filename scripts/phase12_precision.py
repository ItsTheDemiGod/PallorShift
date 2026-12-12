"""Phase 12 STEP 2: precision check for Claim 1 v2 (registration §6). ANALYTIC / SYNTHETIC ONLY.

Inputs are counts (n, events) from manifests and label tables; no model is fitted and no score is computed on real
data. Expected 90% CI half-width of ΔAUROC at plausible AUROC 0.75-0.85, by Hanley & McNeil (1982) for independent
samples and by binormal Monte Carlo (equal AUROC, within-class score correlation rho) for paired designs.
Output: results/claim_1/v2/precision_check.csv (+ .md).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pallorshift import config  # noqa: E402

OUT = config.RESULTS / "claim_1" / "v2"
Z90, MARGIN, SEED = stats.norm.ppf(0.95), 0.05, config.RANDOM_SEED
AUCS = (0.75, 0.80, 0.85)


def hanley_mcneil_se(a, n_pos, n_neg):
    q1, q2 = a / (2 - a), 2 * a * a / (1 + a)
    return np.sqrt((a * (1 - a) + (n_pos - 1) * (q1 - a * a) + (n_neg - 1) * (q2 - a * a)) / (n_pos * n_neg))


def auroc_rows(pos, neg):
    """AUROC of each row: pos (r, n1), neg (r, n0) via ranks."""
    allv = np.concatenate([pos, neg], axis=1)
    r = stats.rankdata(allv, axis=1)[:, : pos.shape[1]].sum(1)
    n1, n0 = pos.shape[1], neg.shape[1]
    return (r - n1 * (n1 + 1) / 2) / (n1 * n0)


def mc_paired_sd(a, n_pos, n_neg, rho, n_sim=4000, seed=SEED):
    """SD of AUROC_2 - AUROC_1 when both scores have AUROC a (binormal, unit variance) and within-class corr rho."""
    rng = np.random.default_rng(seed)
    mu = np.sqrt(2) * stats.norm.ppf(a)
    cov = [[1, rho], [rho, 1]]
    p = rng.multivariate_normal([0, 0], cov, size=(n_sim, n_pos)) + mu
    q = rng.multivariate_normal([0, 0], cov, size=(n_sim, n_neg))
    return float(np.std(auroc_rows(p[..., 1], q[..., 1]) - auroc_rows(p[..., 0], q[..., 0]), ddof=1))


def mc_indep_sd(a, n1s, n0s, n1t, n0t, n_sim=4000, seed=SEED):
    rng = np.random.default_rng(seed)
    mu = np.sqrt(2) * stats.norm.ppf(a)
    s = auroc_rows(rng.normal(mu, 1, (n_sim, n1s)), rng.normal(0, 1, (n_sim, n0s)))
    t = auroc_rows(rng.normal(mu, 1, (n_sim, n1t)), rng.normal(0, 1, (n_sim, n0t)))
    return float(np.std(t - s, ddof=1))


def counts():
    """(n, events) per analysis, from manifests and label tables only."""
    p = pd.read_csv(config.DATA_PROCESSED / "eyes_defy_repaired_participants.csv")
    m = pd.read_csv(config.DATA_PROCESSED / "phase3_eyes_defy_masks.csv", usecols=["participant", "kind", "used"])
    comb = set(m[(m.kind == "forniceal_palpebral") & m.used.astype(bool)].participant)
    ed = p[p.participant.isin(comb) & p.hb_g_dl.notna()]
    man = pd.read_csv(config.DATA_INTERIM / "phase8_6_exclusion_manifest_girija_eye.csv")
    gi = man[man.exclusion_reason.isna() & man.readable.astype(bool)].groupby("participant").csv_class.first()
    p4 = p[~p.excl_no_usable_palpebral.astype(bool) & ~p.excl_missing_hb.astype(bool)]
    import phase9_collings as P9
    col = P9.load()
    return {"eyes_defy_combined_hb_lt_12_5": (len(ed), int((ed.hb_g_dl < 12.5).sum())),
            "girija_eye_participants": (len(gi), int((gi == "Anemia").sum())),
            "collings": (len(col), int(col.y.sum())),
            "eyes_defy_phase4_who": (len(p4), int(p4.y_who_sex_specific.sum()))}


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    c = counts()
    (ne, ee), (ng, eg), (nc, ec), (n4, e4) = (c[k] for k in ("eyes_defy_combined_hb_lt_12_5", "girija_eye_participants",
                                                              "collings", "eyes_defy_phase4_who"))
    rows = []
    for a in AUCS:
        hm = np.sqrt(hanley_mcneil_se(a, ee, ne - ee) ** 2 + hanley_mcneil_se(a, eg, ng - eg) ** 2)
        mc = mc_indep_sd(a, ee, ne - ee, eg, ng - eg)
        for name in ("A-primary (Eyes-Defy -> Girija eye)", "A-secondary (Girija eye -> Eyes-Defy)"):
            rows.append({"analysis": name, "design": "independent", "auroc": a, "rho": np.nan,
                         "n_source": ne if "primary" in name else ng, "events_source": ee if "primary" in name else eg,
                         "n_target": ng if "primary" in name else ne, "events_target": eg if "primary" in name else ee,
                         "sd_hanley_mcneil": hm, "sd_monte_carlo": mc})
        for rho in (0.5, 0.75, 0.9):
            rows.append({"analysis": "B (Collings, iPhone - LX5, paired)", "design": "paired", "auroc": a, "rho": rho,
                         "n_source": nc, "events_source": ec, "n_target": nc, "events_target": ec,
                         "sd_hanley_mcneil": np.nan, "sd_monte_carlo": mc_paired_sd(a, ec, nc - ec, rho)})
        for rho in (0.5, 0.75, 0.9, 0.97):
            rows.append({"analysis": "C (Eyes-Defy perturbed - unperturbed, paired, per seed)", "design": "paired",
                         "auroc": a, "rho": rho, "n_source": n4, "events_source": e4, "n_target": n4,
                         "events_target": e4, "sd_hanley_mcneil": np.nan,
                         "sd_monte_carlo": mc_paired_sd(a, e4, n4 - e4, rho)})
    T = pd.DataFrame(rows)
    sd = T.sd_monte_carlo
    T["half_width_90"] = Z90 * sd
    T["half_width_90_hanley_mcneil"] = Z90 * T.sd_hanley_mcneil
    T["equivalence_attainable"] = T.half_width_90 < MARGIN  # at true ΔAUROC = 0
    # largest true |Δ| at which equivalence is still expected (half-width + |Δ| < margin)
    T["max_true_abs_delta_for_equivalence"] = np.clip(MARGIN - T.half_width_90, 0, None)
    T["prevalence_source"] = T.events_source / T.n_source
    T["source"] = "scripts/phase12_precision.py (counts only; no model, no real score)"
    OUT.mkdir(parents=True, exist_ok=True)
    T.to_csv(OUT / "precision_check.csv", index=False)
    show = T[["analysis", "auroc", "rho", "n_source", "events_source", "n_target", "events_target", "half_width_90",
              "half_width_90_hanley_mcneil", "equivalence_attainable"]]
    from phase11c_claim1 import _md_table
    (OUT / "precision_check.md").write_text("# Claim 1 v2 precision check (registration §6)\n\n" + _md_table(show),
                                            encoding="utf-8")
    print(c)
    print(show.round(4).to_string())


if __name__ == "__main__":
    main()
