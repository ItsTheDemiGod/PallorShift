"""Phase 3 Tasks 4-6: three diagnostic experiments on Girija conjunctiva images.

THESE ARE DIAGNOSTICS ABOUT A DATASET (Girija et al., EXCLUDED from analysis by the inclusion protocol), NOT findings
about anaemia screening accuracy. Every table carries a `scope` column saying so.

Inputs (from scripts/phase3_repairs.py): data/processed/girija_repaired_participants.csv and
phase3_girija_conjunctiva_images.csv. Unit: the participant; one conjunctiva image per participant (left where
available) unless a protocol says otherwise. Model throughout: shift.default_model (standardised logistic regression)
preceded by median imputation with missingness indicators (only the fill block has missing values).
CIs: participant-level cluster bootstrap (shift.GroupSampler, stratified by label), out-of-fold predictions held
fixed. Chance baseline: a label-permutation null that refits the whole cross-validated pipeline.

Outputs (aggregate only): results/tables/phase3_exp{1,2,3}_*.csv, results/figures/phase3_*.{svg,pdf},
logs/phase3_diagnostics_summary.json.
Usage: python scripts/phase3_girija_diagnostics.py [--n-boot 1000] [--n-perm 200] [--n-jobs 8]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from PIL import Image
from scipy import stats
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.pipeline import make_pipeline

from pallorshift import config
from pallorshift.data import repairs as R
from pallorshift.evaluation import calibration as C
from pallorshift.evaluation.shift import GroupSampler, default_model
from pallorshift.features import chromatic as CH

SEED, MIN = config.RANDOM_SEED, config.MIN_CELL
SCOPE = "DIAGNOSTIC about the Girija dataset (excluded); not a screening-accuracy claim"
GI_ROOT = config.DATA_RAW / "girija"
CLIP = 1e-6
FILL_PIXEL_STATS = ["fill_mean_intensity", "fill_frac_exact0", "fill_max_intensity"]
FILL_GEOM = ["fill_area_frac", "fill_n_components", "fill_boundary_len", "fill_edge_top", "fill_edge_bottom",
             "fill_edge_left", "fill_edge_right", "nonfill_solidity"]
BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"


def model():
    return make_pipeline(SimpleImputer(strategy="median", add_indicator=True), default_model())


# ------------------------------------------------------------------------------------------------ metrics
def point_metrics(y, p) -> dict:
    y, p = np.asarray(y, int), np.clip(np.asarray(p, float), CLIP, 1 - CLIP)
    d = C.discrimination_metrics(y, p)
    cs = C.calibration_intercept_and_slope(y, p).slope
    return {"auroc": d["auroc"].value, "accuracy": float(((p >= 0.5) == y).mean()),
            "sensitivity": d["sensitivity"].value, "specificity": d["specificity"].value,
            "calibration_intercept": cs.details.get("slope_model_intercept", np.nan) if cs.ok else np.nan,
            "calibration_slope": cs.value, "ici": C.integrated_calibration_index(y, p).value,
            "mean_predicted": float(p.mean()), "prevalence": float(y.mean())}


METRICS = list(point_metrics([0, 1] * 10, [0.3, 0.7] * 10))


def cluster_boot(evals: dict, n_boot: int, seed: int) -> pd.DataFrame:
    """evals: name -> (y, p, groups). One participant resample per replicate, shared by every name (paired).
    Returns long rows: name, metric, value, ci_low, ci_high, plus paired differences for every ordered pair."""
    allg = pd.concat([pd.DataFrame({"g": g, "y": y}) for y, _, g in evals.values()]).drop_duplicates("g")
    gs = GroupSampler(allg.g.to_numpy(), allg.y.to_numpy())
    rows_of = {k: pd.Series(np.arange(len(g))).groupby(np.asarray(g)).apply(np.asarray).to_dict()
               for k, (_, _, g) in evals.items()}
    rng = np.random.default_rng(seed)
    reps = {k: [] for k in evals}
    for _ in range(n_boot):
        drawn = allg.g.to_numpy()[gs.draw(rng)]
        for k, (y, p, _) in evals.items():
            idx = np.concatenate([rows_of[k][g] for g in drawn if g in rows_of[k]])
            try:
                reps[k].append(point_metrics(np.asarray(y)[idx], np.asarray(p)[idx]))
            except Exception:  # noqa: BLE001 - a degenerate resample is dropped
                reps[k].append({m: np.nan for m in METRICS})
    out = []
    for k, (y, p, g) in evals.items():
        est, B = point_metrics(y, p), pd.DataFrame(reps[k])
        for m in METRICS:
            lo, hi = np.nanpercentile(B[m], [2.5, 97.5])
            out.append({"name": k, "metric": m, "value": est[m], "ci_low": lo, "ci_high": hi,
                        "n_rows": len(y), "n_participants": int(pd.Series(g).nunique())})
    names = list(evals)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ea, eb = point_metrics(*evals[a][:2]), point_metrics(*evals[b][:2])
            D = pd.DataFrame(reps[a]) - pd.DataFrame(reps[b])
            for m in METRICS:
                lo, hi = np.nanpercentile(D[m], [2.5, 97.5])
                out.append({"name": f"{a} minus {b}", "metric": m, "value": ea[m] - eb[m], "ci_low": lo, "ci_high": hi})
    return pd.DataFrame(out)


def oof(X, y, folds) -> np.ndarray:
    p = np.full(len(y), np.nan)
    for tr, te in folds:
        p[te] = model().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
    return p


def perm_auroc(X, y, groups, seed):
    rng = np.random.default_rng(seed)
    yp = rng.permutation(y)
    folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=SEED).split(X, yp, groups))
    return C.discrimination_metrics(yp, np.clip(oof(X, yp, folds), CLIP, 1 - CLIP))["auroc"].value


# ------------------------------------------------------------------------------------------------ data
def load():
    p = pd.read_csv(config.DATA_PROCESSED / "girija_repaired_participants.csv")
    im = pd.read_csv(config.DATA_PROCESSED / "phase3_girija_conjunctiva_images.csv", low_memory=False)
    im = im.merge(p[["participant", "hb_g_dl", "y_hb_lt_12_0", "y_hb_lt_12_5", "y_hb_lt_13_0",
                     "excl_cross_participant_duplicate"]], on="participant")
    im = im[im.hb_g_dl.notna()]
    # one image per participant: left where available, else right
    one = im.sort_values(["participant", "view"]).groupby("participant").head(1)
    return p, im, one


# ------------------------------------------------------------------------------------------------ Experiment 1
def experiment1(one, a):
    d = one[~one.excl_cross_participant_duplicate.astype(bool)].reset_index(drop=True)
    y, g = d.y_hb_lt_12_5.astype(int).to_numpy(), d.participant.to_numpy()
    tissue_cols = CH.chromatic_columns(d.columns)
    fill_cols = [c for c in d.columns if c.startswith("fill_chr_") and c != "fill_chr_n_pixels"] + FILL_PIXEL_STATS + FILL_GEOM
    assert not set(tissue_cols) & set(fill_cols)
    folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=SEED).split(d, y, g))
    P = {"tissue_only": oof(d[tissue_cols].to_numpy(float), y, folds),
         "fill_only": oof(d[fill_cols].to_numpy(float), y, folds),
         "fill_geometry_only": oof(d[FILL_GEOM].to_numpy(float), y, folds),
         "fill_values_only": oof(d[[c for c in fill_cols if c not in FILL_GEOM]].to_numpy(float), y, folds)}
    res = cluster_boot({k: (y, v, g) for k, v in P.items()}, a.n_boot, SEED)
    perm = {}
    value_cols = [c for c in fill_cols if c not in FILL_GEOM]
    for k, cols in (("tissue_only", tissue_cols), ("fill_only", fill_cols), ("fill_geometry_only", FILL_GEOM),
                    ("fill_values_only", value_cols)):
        null = np.array(Parallel(n_jobs=a.n_jobs)(delayed(perm_auroc)(d[cols].to_numpy(float), y, g, SEED + 1 + i)
                                                  for i in range(a.n_perm)))
        obs = res[(res.name == k) & (res.metric == "auroc")].value.iloc[0]
        perm[k] = {"observed_auroc": obs, "null_mean": float(null.mean()), "null_p95": float(np.percentile(null, 95)),
                   "permutation_p": float((1 + (null >= obs).sum()) / (1 + len(null))), "n_perm": len(null)}
    # fill characteristics by class (participant level)
    char_cols = FILL_GEOM + FILL_PIXEL_STATS + ["fill_mode_is_000", "width", "height"]
    rows = []
    for c in char_cols:
        x = d[c].astype(float)
        ok = x.notna()
        x1, x0 = x[ok & (y == 1)], x[ok & (y == 0)]
        if min(len(x1), len(x0)) < MIN:
            rows.append({"characteristic": c, "reason": "suppressed"})
            continue
        u = stats.mannwhitneyu(x1, x0)
        auc = u.statistic / (len(x1) * len(x0))
        bs = []
        rng = np.random.default_rng(SEED)
        for _ in range(a.n_boot):
            b1, b0 = rng.choice(x1.to_numpy(), len(x1)), rng.choice(x0.to_numpy(), len(x0))
            bs.append(stats.mannwhitneyu(b1, b0).statistic / (len(b1) * len(b0)))
        rows.append({"characteristic": c, "group": "crop property" if c in ("width", "height") else "fill",
                     "n_anaemic": len(x1), "n_non_anaemic": len(x0),
                     "median_anaemic": float(x1.median()), "median_non_anaemic": float(x0.median()),
                     "mean_anaemic": float(x1.mean()), "mean_non_anaemic": float(x0.mean()),
                     "prob_superiority_auc": float(auc), "auc_ci_low": float(np.percentile(bs, 2.5)),
                     "auc_ci_high": float(np.percentile(bs, 97.5)), "cliffs_delta": float(2 * auc - 1),
                     "mannwhitney_p": float(u.pvalue)})
    chars = pd.DataFrame(rows)
    area = {"fill_area_frac_mean": float(d.fill_area_frac.mean()), "fill_area_frac_median": float(d.fill_area_frac.median()),
            "fill_area_frac_iqr": [float(d.fill_area_frac.quantile(.25)), float(d.fill_area_frac.quantile(.75))],
            "images_without_fill": int((d.fill_area_frac == 0).sum()), "n": len(d), "cases": int(y.sum())}
    area.update(fill_nonzero_location(d))
    return res, perm, chars, area, {"n_tissue_features": len(tissue_cols), "n_fill_features": len(fill_cols)}


def _nonzero_near(path):
    from scipy import ndimage
    rgb = np.asarray(Image.open(GI_ROOT / path).convert("RGB"))
    fill = R.crop_fill(rgb)
    if not fill.any() or fill.all():
        return np.nan, np.nan
    dist = ndimage.distance_transform_edt(fill)  # distance (px) from each fill pixel to the nearest non-fill pixel
    nz = fill & ~(rgb == 0).all(-1)
    return float((dist[nz] <= 8).mean()) if nz.any() else np.nan, float(nz[fill & (dist > 8)].mean())


def fill_nonzero_location(d):
    """Where the non-zero (not exactly black) fill pixels lie: share within 8 px (one JPEG block) of the tissue, and
    the non-zero share among fill pixels farther than 8 px. Tests the JPEG chroma-bleed explanation."""
    r = np.array(Parallel(n_jobs=8)(delayed(_nonzero_near)(pth) for pth in d.path))
    return {"nonzero_fill_share_within_8px_of_tissue_median": float(np.nanmedian(r[:, 0])),
            "nonzero_share_of_far_fill_pixels_median": float(np.nanmedian(r[:, 1])),
            "nonzero_share_of_far_fill_pixels_p95": float(np.nanpercentile(r[:, 1], 95))}


# ------------------------------------------------------------------------------------------------ Experiment 2
AUG = ("identity", "hflip", "vflip", "rot15")


def augment(rgb, mask, kind):
    if kind == "identity":
        return rgb, mask
    if kind == "hflip":
        return rgb[:, ::-1], mask[:, ::-1]
    if kind == "vflip":
        return rgb[::-1], mask[::-1]
    im = Image.fromarray(rgb).rotate(15, resample=Image.BILINEAR, expand=True)
    m = Image.fromarray(mask).rotate(15, resample=Image.NEAREST, expand=True)
    return np.asarray(im), np.asarray(m).astype(bool)


def aug_rows(path, pid, view):
    rgb = np.asarray(Image.open(GI_ROOT / path).convert("RGB"))
    tissue = R.girija_tissue_mask(rgb)
    out = []
    for k in AUG:
        r, m = augment(rgb, tissue, k)
        out.append({"participant": pid, "view": view, "aug": k, **CH.extract(np.ascontiguousarray(r), np.ascontiguousarray(m))})
    return out


def experiment2(im, a):
    cache = config.DATA_PROCESSED / "phase3_girija_augmented_features.csv"
    if cache.exists():
        A = pd.read_csv(cache)
    else:
        A = pd.DataFrame([r for rows in Parallel(n_jobs=a.n_jobs)(delayed(aug_rows)(r.path, r.participant, r.view)
                                                                  for r in im.itertuples()) for r in rows])
        A.to_csv(cache, index=False)
    A = A.merge(im[["participant", "view", "y_hb_lt_12_5", "excl_cross_participant_duplicate"]], on=["participant", "view"])
    A["image"] = A.participant + "|" + A.view
    cols = CH.chromatic_columns(A.columns)
    base = A[A.aug == "identity"].set_index("image")[cols]
    ident = {k: float((A[A.aug == k].set_index("image")[cols].loc[base.index] - base).abs().max(axis=1).lt(1e-9).mean())
             for k in AUG if k != "identity"}
    X, y = A[cols].to_numpy(float), A.y_hb_lt_12_5.astype(int).to_numpy()

    def run(rows_mask, unit, pre_split_aug):
        """Fold over `unit` ('row' or 'image' or 'participant'); train on all augmented rows of training units;
        test on original rows (or on all rows, augmented, when augmentation preceded the split)."""
        sub = np.flatnonzero(rows_mask)
        if pre_split_aug:
            folds = StratifiedKFold(5, shuffle=True, random_state=SEED).split(sub, y[sub])
            pairs = [(sub[tr], sub[te]) for tr, te in folds]
        else:
            orig = sub[A.aug.to_numpy()[sub] == "identity"]
            grp = A[unit].to_numpy()
            folds = StratifiedGroupKFold(5, shuffle=True, random_state=SEED).split(orig, y[orig], grp[orig])
            pairs = []
            for tr, te in folds:
                tr_units = set(grp[orig[tr]])
                pairs.append((sub[np.isin(grp[sub], list(tr_units))], orig[te]))
            for tr, te in pairs:  # split integrity: no participant (or image) on both sides
                assert not set(grp[tr]) & set(grp[te])
        p = np.full(len(y), np.nan)
        for tr, te in pairs:
            p[te] = model().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
        te = np.concatenate([t for _, t in pairs])
        return y[te], p[te], A.participant.to_numpy()[te]

    dup = A.excl_cross_participant_duplicate.astype(bool).to_numpy()
    allrows = np.ones(len(A), bool)
    evals = {"A_augment_then_split": run(allrows, "row", True),
             "A0_image_split_train_aug": run(allrows, "image", False),
             "B_participant_split_dups": run(allrows, "participant", False),
             "C_participant_split_dedup": run(~dup, "participant", False)}
    res = cluster_boot(evals, a.n_boot, SEED)
    meta = {"augmentations": list(AUG), "rows_augmented": int(len(A)), "images": int((A.aug == "identity").sum()),
            "participants_with_dups": int(A.participant.nunique()), "participants_dedup": int(A[~dup].participant.nunique()),
            "share_of_augmented_rows_feature_identical_to_original": ident,
            "expansion_factor": len(AUG)}
    return res, meta


# ------------------------------------------------------------------------------------------------ Experiment 3
def experiment3(p, one, a):
    final = R.analysis_set(p)
    curve = R.prevalence_curve(final.hb_g_dl)
    curve_all = R.prevalence_curve(p.hb_g_dl).rename(columns={"n": "n_all", "n_below": "n_below_all", "prevalence": "prevalence_all"})
    curve = curve.merge(curve_all, on="cutoff")
    for a_, b_, pr in (("n", "n_below", "prevalence"), ("n_all", "n_below_all", "prevalence_all")):
        small = (curve[b_] < MIN) | (curve[a_] - curve[b_] < MIN)  # hard constraint 5: no cell under 10
        curve.loc[small, [b_, pr]] = np.nan
    c = curve.set_index("cutoff")
    cliff = {"prev_at_hb_lt_13_0": float(c.loc[13.0, "prevalence"]), "prev_at_hb_lt_13_1": float(c.loc[13.1, "prevalence"]),
             "jump_pp": float(100 * (c.loc[13.1, "prevalence"] - c.loc[13.0, "prevalence"])),
             "share_exactly_13_0": float((np.round(final.hb_g_dl, 2) == 13.0).mean()),
             "prev_at_12_0": float(c.loc[12.0, "prevalence"]), "prev_at_12_5": float(c.loc[12.5, "prevalence"]),
             "n": int(len(final)), "largest_other_jump_pp": float(100 * np.delete(np.diff(curve.prevalence.to_numpy()),
                                                                                  int(np.argmax(np.diff(curve.prevalence.to_numpy())))).max())}
    d = one[~one.excl_cross_participant_duplicate.astype(bool)].reset_index(drop=True)
    cols = CH.chromatic_columns(d.columns)
    g, X = d.participant.to_numpy(), d[cols].to_numpy(float)
    folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=SEED).split(X, d.y_hb_lt_12_5.astype(int), g))  # fixed
    evals = {}
    for lab in ("y_hb_lt_12_0", "y_hb_lt_12_5", "y_hb_lt_13_0"):
        y = d[lab].astype(int).to_numpy()
        evals[lab.replace("y_hb_lt_", "Hb<").replace("_", ".")] = (y, oof(X, y, folds), g)
    res = cluster_boot(evals, a.n_boot, SEED)
    return curve, cliff, res


# ------------------------------------------------------------------------------------------------ figures
def figures(curve, r1, r2, r3):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from pallorshift.utils.figures import save_figure
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                         "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none"})
    # prevalence cliff
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.step(curve.cutoff, 100 * curve.prevalence, where="post", color=BLUE, lw=2)
    for x, lab in ((12.0, "WHO women 12.0"), (12.5, "donor deferral 12.5"), (13.0, "WHO men 13.0")):
        ax.axvline(x, color=INK2, lw=0.8, ls=":")
        ax.text(x - 0.02, 45, lab, rotation=90, va="center", ha="right", fontsize=7, color=INK2)
    c = curve.set_index("cutoff")
    ax.annotate(f"Hb < 13.0: {100 * c.loc[13.0, 'prevalence']:.1f}%\nHb < 13.1: {100 * c.loc[13.1, 'prevalence']:.1f}%",
                xy=(13.1, 100 * c.loc[13.1, "prevalence"] * 0.6), xytext=(13.25, 100 * c.loc[13.1, "prevalence"] * 0.45),
                fontsize=8, color=INK, arrowprops={"arrowstyle": "-", "color": INK2, "lw": 0.8})
    ax.set_xlabel("Anaemia cutoff c (label = Hb < c), g/dL")
    ax.set_ylabel("Prevalence, %")
    ax.set_title("Girija et al. (deduplicated, n = %d): prevalence as a function of the cutoff" % int(curve.n.iloc[0]),
                 fontsize=9, color=INK, loc="left")
    ax.grid(axis="y", color=GRID, lw=0.8)
    save_figure(fig, "phase3_girija_prevalence_cliff", contains_imagery=False)
    plt.close(fig)
    # protocol / experiment dot-and-CI panels: AUROC and calibration slope
    panels = [("Exp. 1: which region carries the label", r1, ["tissue_only", "fill_only", "fill_geometry_only",
                                                               "fill_values_only"]),
              ("Exp. 2: protocol", r2, ["A_augment_then_split", "A0_image_split_train_aug", "B_participant_split_dups",
                                        "C_participant_split_dedup"]),
              ("Exp. 3: label cutoff", r3, ["Hb<12.0", "Hb<12.5", "Hb<13.0"])]
    fig, axes = plt.subplots(3, 2, figsize=(8.6, 6.4), gridspec_kw={"height_ratios": [4, 4, 3]})
    for (title, res, names), row in zip(panels, axes):
        for ax, metric, ref, col in ((row[0], "auroc", 0.5, BLUE), (row[1], "calibration_slope", 1.0, ORANGE)):
            t = res[(res.metric == metric) & res.name.isin(names)].set_index("name").loc[names[::-1]]
            yy = np.arange(len(t))
            ax.errorbar(t.value, yy, xerr=[t.value - t.ci_low, t.ci_high - t.value], fmt="o", color=col, ms=6,
                        mec="white", mew=1, ecolor=col, elinewidth=2, capsize=0)
            ax.axvline(ref, color=INK2, lw=0.8, ls=":")
            ax.set_yticks(yy, [n.replace("_", " ") for n in t.index] if ax is row[0] else [])
            ax.grid(axis="x", color=GRID, lw=0.8)
            if ax is row[0]:
                ax.set_title(title, fontsize=9, color=INK, loc="left")
        row[0].set_xlabel("AUROC (95% CI); dotted = chance")
        row[1].set_xlabel("Calibration slope (95% CI); dotted = ideal")
    fig.text(0.01, 0.005, "Diagnostics about the Girija dataset (excluded from analysis); not screening-accuracy estimates.",
             fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    save_figure(fig, "phase3_girija_diagnostics", contains_imagery=False)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--n-perm", type=int, default=200)
    ap.add_argument("--n-jobs", type=int, default=8)
    a = ap.parse_args()
    a.n_jobs = min(a.n_jobs, 8)
    p, im, one = load()
    r1, perm, chars, area, meta1 = experiment1(one, a)
    r2, meta2 = experiment2(im, a)
    curve, cliff, r3 = experiment3(p, one, a)
    for name, t in (("exp1_shortcut", r1), ("exp1_fill_by_class", chars), ("exp2_leakage", r2),
                    ("exp3_label_cutoff", r3), ("exp3_prevalence_curve", curve)):
        t.insert(0, "scope", SCOPE)
        t.round(5).to_csv(config.TABLES / f"phase3_{name}.csv", index=False)
    figures(curve, r1, r2, r3)
    S = {"scope": SCOPE, "exp1": {"permutation": perm, "fill_area": area, **meta1}, "exp2": meta2, "exp3_cliff": cliff,
         "n_boot": a.n_boot, "n_perm": a.n_perm}
    (config.LOGS / "phase3_diagnostics_summary.json").write_text(json.dumps(S, indent=1, default=float), encoding="utf-8")
    pd.set_option("display.width", 220)
    for name, t in (("EXP1", r1), ("EXP2", r2), ("EXP3", r3)):
        print(f"===== {name}")
        print(t[t.metric.isin(["auroc", "accuracy", "sensitivity", "specificity", "calibration_intercept",
                               "calibration_slope", "ici", "prevalence"])][["name", "metric", "value", "ci_low", "ci_high"]]
              .round(3).to_string(index=False))
    print(chars.round(3).to_string(index=False))
    print(json.dumps(S, indent=1, default=float))


if __name__ == "__main__":
    main()
