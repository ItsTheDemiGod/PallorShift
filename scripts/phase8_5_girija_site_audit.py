"""Phase 8.5: Girija site audit (eye, palm, nail bed) and the Claim 3 resolution gate.

Read-only on data/raw (fingerprint asserted before/after). No model, no features; labels only for the 3.4 consistency
check. Participant-level outputs -> data/processed/phase8_5_*.csv (git-ignored); aggregates -> results/tables/phase8_5_*.csv;
histogram -> results/figures via save_figure. The pre-specified gate and repeats test: docs/phase_reports/phase8_5_girija_site_audit.md S1.
"""
import hashlib
import json
import sys
from itertools import combinations
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from PIL import Image
from scipy.stats import mannwhitneyu

from pallorshift import config
from pallorshift.data import site_audit as sa
from pallorshift.data.repairs import crop_fill, fill_geometry

GIRIJA = config.DATA_RAW / "girija"
MASKS = config.DATA_INTERIM / "phase3_masks_eyes_defy"
OUT_P, OUT_T = config.DATA_PROCESSED, config.TABLES
SITES = ("eye", "palm", "nail")


def fingerprint(root: Path) -> list:
    return sorted((str(p.relative_to(root)), p.stat().st_size, p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file())


def image_row(path: Path) -> tuple[dict, np.ndarray | None]:
    raw = path.read_bytes()
    row = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "zero_byte": len(raw) == 0, "readable": False}
    if not raw:
        return row, None
    try:
        im = Image.open(path)
        im.load()
    except Exception as e:  # counted as corrupt, never fatal
        row["error"] = type(e).__name__
        return row, None
    rgb = np.asarray(im.convert("RGB"))
    gray = np.asarray(im.convert("L"))
    fill = crop_fill(rgb)
    box = sa.tissue_bbox(~fill)
    row.update(readable=True, width=im.width, height=im.height, jpeg_quality=sa.jpeg_quality(im),
               exif_n_tags=len(im.getexif()), fill_frac=float(fill.mean()), tissue_short_side=sa.short_side(box),
               tissue_h=0 if box is None else box[1] - box[0], tissue_w=0 if box is None else box[3] - box[2],
               gray_sd=float(gray.std()), dhash=f"{sa.dhash64(gray):016x}", dhash_mirror=f"{sa.dhash64(gray[:, ::-1]):016x}")
    if fill.any():
        g = fill_geometry(fill)
        row.update(fill_n_components=g["fill_n_components"], nonfill_solidity=g["nonfill_solidity"])
    row["_box"] = box
    return row, gray


def participant_worker(pid: str, items: list[tuple[str, dict]]) -> tuple[list, list]:
    rows, grays = [], {}
    for rel, meta in items:
        r, g = image_row(GIRIJA / rel)
        rows.append({"path": rel, **meta, **r})
        grays[rel] = g
    pairs = []
    for site in SITES:
        site_rows = sorted([r for r in rows if r["site"] == site and r["readable"]],
                           key=lambda r: (r["side"] or "", r["nail"] or 0))
        for a, b in combinations(site_rows, 2):
            d_direct = int(sa.hamming(int(a["dhash"], 16), int(b["dhash"], 16)))
            d_mirror = int(sa.hamming(int(a["dhash"], 16), int(b["dhash_mirror"], 16)))
            hit = sa.shared_pixel_hit(grays[a["path"]], a["_box"], grays[b["path"]])
            pairs.append({"participant": pid, "site": site, "a": a["side"] or a["nail"], "b": b["side"] or b["nail"],
                          "byte_identical": a["sha256"] == b["sha256"], "ham": d_direct, "ham_mirror": d_mirror,
                          "same_dims": (a["width"], a["height"]) == (b["width"], b["height"]),
                          "n_patches": hit["n_patches"], "shared_pixel_hit": hit["hit"], "best_corr": hit["best_corr"]})
    for r in rows:
        r.pop("_box", None)
    return rows, pairs


def dist(s: pd.Series) -> dict:
    s = s.dropna()
    return {"n": len(s), "min": s.min(), "p10": s.quantile(0.1), "median": s.median(), "p90": s.quantile(0.9), "max": s.max()}


def auroc(x: pd.Series, y: pd.Series) -> float:
    """Descriptive single-property AUROC for the class (Mann-Whitney), not a model."""
    x, y = x.astype(float), y.astype(bool)
    ok = x.notna()
    x, y = x[ok], y[ok]
    if y.sum() < config.MIN_CELL or (~y).sum() < config.MIN_CELL:
        return np.nan
    return float(mannwhitneyu(x[y], x[~y]).statistic / (y.sum() * (~y).sum()))


def main():
    config.ensure_dirs()
    fp0 = fingerprint(GIRIJA)
    summary = {}

    # ---------------------------------------------------------------- 3.1 / 3.2 inventory and naming rule
    all_files = sorted(p for p in (GIRIJA / "Dataset").rglob("*") if p.is_file())
    parsed, nonconforming = [], []
    for p in all_files:
        rel = p.relative_to(GIRIJA).as_posix()
        if rel == "Dataset/Patient_Info.csv":
            continue
        m = sa.parse_girija_path(rel)
        (parsed if m else nonconforming).append((rel, m))
    summary["n_files_total"] = len(all_files)
    summary["extensions"] = pd.Series([p.suffix.lower() for p in all_files]).value_counts().to_dict()
    summary["n_nonconforming_names"] = len(nonconforming)
    summary["nonconforming_examples"] = [r for r, _ in nonconforming[:10]]  # paths only, structure

    by_pid = {}
    for rel, m in parsed:
        by_pid.setdefault(m["participant"], []).append((rel, m))
    res = Parallel(n_jobs=8)(delayed(participant_worker)(pid, items) for pid, items in sorted(by_pid.items()))
    img = pd.DataFrame([r for rows, _ in res for r in rows])
    pairs = pd.DataFrame([p for _, ps in res for p in ps])
    img.to_csv(OUT_P / "phase8_5_girija_images.csv", index=False)
    pairs.to_csv(OUT_P / "phase8_5_girija_within_pairs.csv", index=False)
    img["sub"] = img["side"].fillna(img["nail"].astype("Int64").astype(str))
    img["corrupt"] = ~img["readable"] & ~img["zero_byte"]

    # consistency with the Phase 2 per-image table (same files, same bytes)
    p2 = pd.read_csv(OUT_P / "phase2_image_properties_girija.csv", usecols=["path", "sha256", "width", "height"])
    j = img.merge(p2, on="path", how="outer", suffixes=("", "_p2"), indicator=True)
    summary["phase2_crosscheck"] = {"only_now": int((j._merge == "left_only").sum()), "only_phase2": int((j._merge == "right_only").sum()),
                                    "sha_mismatch": int((j._merge == "both").sum() - (j.sha256 == j.sha256_p2).sum()),
                                    "dims_mismatch_readable": int(((j.width != j.width_p2) & j.readable.fillna(False).astype(bool) & j.width_p2.notna()).sum())}

    inv = (img.groupby(["site", "folder_class", "sub"]).agg(files=("path", "size"), zero_byte=("zero_byte", "sum"),
                                                            corrupt=("corrupt", "sum"), participants=("participant", "nunique"))
           .reset_index())
    inv.to_csv(OUT_T / "phase8_5_inventory.csv", index=False)

    # ---------------------------------------------------------------- 3.3 participant reconciliation
    csv = pd.read_csv(GIRIJA / "Dataset/Patient_Info.csv")
    csv.columns = ["id", "hb", "cls"]
    csv["participant"] = "P" + csv["id"].str[1:].astype(int).astype(str)
    ids = set(csv.participant)
    nums = sorted(int(x[1:]) for x in ids)
    site_sets = {s: set(img.loc[(img.site == s) & img.readable, "participant"]) for s in SITES}
    site_sets_any = {s: set(img.loc[img.site == s, "participant"]) for s in SITES}
    img_ids = set(img.participant)
    rec = {"csv_rows": len(csv), "csv_unique_ids": len(ids), "id_min": nums[0], "id_max": nums[-1],
           "id_gaps": [n for n in range(nums[0], nums[-1] + 1) if n not in set(nums)],
           "image_ids": len(img_ids), "image_ids_not_in_csv": len(img_ids - ids), "csv_ids_without_any_image": len(ids - img_ids),
           **{f"{s}_any_file": len(site_sets_any[s]) for s in SITES},
           **{f"{s}_readable": len(site_sets[s]) for s in SITES},
           "eye_palm_nail": len(site_sets["eye"] & site_sets["palm"] & site_sets["nail"]),
           "eye_palm": len(site_sets["eye"] & site_sets["palm"]), "eye_nail": len(site_sets["eye"] & site_sets["nail"]),
           "palm_nail": len(site_sets["palm"] & site_sets["nail"]),
           "hb_lt_12": int((csv.hb < 12).sum()), "hb_ge_12": int((csv.hb >= 12).sum()),
           "hb_lt_12_5": int((csv.hb < 12.5).sum()), "class_anemia": int((csv.cls.str.strip() == "Anemia").sum())}
    summary["reconciliation"] = rec
    pd.DataFrame([{"quantity": k, "value": v if not isinstance(v, list) else len(v)} for k, v in rec.items()]).to_csv(
        OUT_T / "phase8_5_participant_reconciliation.csv", index=False)

    # ---------------------------------------------------------------- 3.4 label consistency
    lab = img.merge(csv[["participant", "hb", "cls"]], on="participant", how="left")
    lab["folder_anemia"] = lab.folder_class == "Anemia"
    lab["csv_anemia"] = lab.cls.str.strip() == "Anemia"
    rows = []
    for s in SITES + ("all",):
        d = lab if s == "all" else lab[lab.site == s]
        per = d.groupby("participant").agg(f=("folder_anemia", "first"), fn=("folder_anemia", "nunique"),
                                           c=("csv_anemia", "first"), hb=("hb", "first"))
        rows.append({"site": s, "images": len(d), "participants": len(per),
                     "images_folder_eq_csv_class": int((d.folder_anemia == d.csv_anemia).sum()),
                     "participants_mixed_folders_within_site": int((per.fn > 1).sum()),
                     "participants_folder_eq_hb_lt_12_5": int((per.f == (per.hb < 12.5)).sum()),
                     "participants_folder_eq_hb_lt_12": int((per.f == (per.hb < 12.0)).sum()),
                     "participants_without_csv_row": int(per.hb.isna().sum())})
    lc = pd.DataFrame(rows)
    cross = lab.groupby("participant").folder_anemia.nunique()
    summary["participants_class_differs_between_sites"] = int((cross > 1).sum())
    summary["csv_class_eq_hb_lt_12_5"] = int(((csv.cls.str.strip() == "Anemia") == (csv.hb < 12.5)).sum())
    summary["csv_class_max_hb_anemia"] = float(csv.loc[csv.cls.str.strip() == "Anemia", "hb"].max())
    summary["csv_class_min_hb_non_anemia"] = float(csv.loc[csv.cls.str.strip() != "Anemia", "hb"].min())
    lc.to_csv(OUT_T / "phase8_5_label_consistency.csv", index=False)

    # ---------------------------------------------------------------- 3.5 / 3.6 pixel properties and fill
    ok = img[img.readable]
    prop_rows = []
    for s in SITES:
        d = ok[ok.site == s]
        for col in ("width", "height", "bytes", "jpeg_quality", "tissue_short_side", "fill_frac"):
            prop_rows.append({"site": s, "property": col, **dist(d[col])})
        prop_rows.append({"site": s, "property": "exif_present", "n": len(d), "median": int((d.exif_n_tags > 0).sum())})
    pd.DataFrame(prop_rows).to_csv(OUT_T / "phase8_5_image_properties.csv", index=False)

    fb = []
    for s in SITES:
        d = ok[ok.site == s].copy()
        d["aspect"] = d.width / d.height
        y = d.folder_class == "Anemia"
        for col in ("fill_frac", "width", "height", "aspect", "tissue_short_side", "bytes", "nonfill_solidity"):
            r = {"site": s, "property": col, "auroc_anemia_descriptive": auroc(d[col], y)}
            for cls, g in d.groupby("folder_class"):
                v = g[col].dropna()
                r[f"{cls}_n"] = len(v)
                r[f"{cls}_median"] = v.median() if len(v) >= config.MIN_CELL else np.nan
                r[f"{cls}_mean"] = v.mean() if len(v) >= config.MIN_CELL else np.nan
            fb.append(r)
        for cls, g in d.groupby("folder_class"):
            fb.append({"site": s, "property": f"share_any_fill_{cls}", f"{cls}_n": len(g), f"{cls}_mean": float((g.fill_frac > 0).mean())})
    pd.DataFrame(fb).to_csv(OUT_T / "phase8_5_fill_by_class.csv", index=False)

    # ---------------------------------------------------------------- 3.7 duplicates
    good = ok[ok.bytes > 0].reset_index(drop=True)
    grp = good.groupby("sha256").agg(n=("path", "size"), n_pid=("participant", "nunique"), n_site=("site", "nunique"),
                                     sites=("site", lambda x: "+".join(sorted(set(x)))))
    grp = grp[grp.n > 1]
    dup = {"exact_groups": len(grp), "exact_files": int(grp.n.sum()),
           "exact_groups_cross_participant": int((grp.n_pid > 1).sum()),
           "exact_groups_within_participant_only": int((grp.n_pid == 1).sum()),
           "exact_groups_cross_site": int((grp.n_site > 1).sum()),
           "exact_groups_by_sites": grp.sites.value_counts().to_dict(),
           "participants_in_cross_participant_groups": int(good[good.sha256.isin(grp[grp.n_pid > 1].index)].participant.nunique())}
    # near duplicates: 64-bit dHash, Hamming <= 5, degenerate (near-uniform, grey SD < 3) images excluded
    nd = good[good.gray_sd >= 3].reset_index(drop=True)
    dup["near_dup_images_excluded_degenerate"] = int(len(good) - len(nd))
    P = sa.near_pairs(np.array([int(h, 16) for h in nd.dhash], np.uint64), max_ham=5)
    pr = pd.DataFrame({"i": P[:, 0], "j": P[:, 1], "ham": P[:, 2]})
    for k in ("participant", "site", "sha256", "path"):
        pr[f"{k}_i"], pr[f"{k}_j"] = nd[k].to_numpy()[pr.i], nd[k].to_numpy()[pr.j]
    pr["same_participant"] = pr.participant_i == pr.participant_j
    pr["byte_identical"] = pr.sha256_i == pr.sha256_j
    pr["site_pair"] = [("+".join(sorted((a, b)))) for a, b in zip(pr.site_i, pr.site_j)]
    pr.drop(columns=["i", "j"]).to_csv(OUT_P / "phase8_5_girija_near_duplicates.csv", index=False)
    nds = (pr.groupby(["site_pair", "same_participant", "byte_identical"]).agg(pairs=("ham", "size"),
           participants=("participant_i", "nunique")).reset_index())
    nds.to_csv(OUT_T / "phase8_5_near_duplicates.csv", index=False)
    dup["near_pairs_total"] = len(pr)
    dup["near_pairs_not_byte_identical_cross_participant"] = int((~pr.byte_identical & ~pr.same_participant).sum())
    dup["near_pairs_not_byte_identical_within_participant"] = int((~pr.byte_identical & pr.same_participant).sum())
    summary["duplicates"] = dup
    pd.DataFrame([{"quantity": k, "value": json.dumps(v) if isinstance(v, dict) else v} for k, v in dup.items()]).to_csv(
        OUT_T / "phase8_5_duplicates.csv", index=False)

    # ---------------------------------------------------------------- 3.8 repeats
    rng = np.random.default_rng(config.RANDOM_SEED)
    base = {}
    for s in SITES:  # identical-dimension rate between random images of different participants, same site
        d = ok[ok.site == s][["participant", "width", "height"]].to_numpy()
        i, k = rng.integers(0, len(d), 20000), rng.integers(0, len(d), 20000)
        m = d[i, 0] != d[k, 0]
        base[s] = float(((d[i, 1] == d[k, 1]) & (d[i, 2] == d[k, 2]))[m].mean())
    pairs["kind"] = np.where(pairs.site == "nail", "finger_i_vs_j", "left_vs_right")
    rp = []
    for (s, kind), d in pairs.groupby(["site", "kind"]):
        nb = d[~d.byte_identical]
        tested = nb[nb.n_patches > 0]
        rp.append({"site": s, "pair_kind": kind, "pairs": len(d), "participants": d.participant.nunique(),
                   "byte_identical": int(d.byte_identical.sum()),
                   "near_dup_ham_le5_not_identical": int((nb[["ham", "ham_mirror"]].min(1) <= 5).sum()),
                   "same_dims_rate": float(nb.same_dims.mean()), "same_dims_rate_between_participants": base[s],
                   "shared_pixel_tested": len(tested), "shared_pixel_hits": int(tested.shared_pixel_hit.sum()),
                   "shared_pixel_participants": int(tested[tested.shared_pixel_hit].participant.nunique()),
                   "best_corr_median": tested.best_corr.median()})
    pd.DataFrame(rp).to_csv(OUT_T / "phase8_5_repeats.csv", index=False)
    summary["repeats"] = rp

    # ---------------------------------------------------------------- 3.9 resolution gate (pre-specified, report S1)
    gate = []
    for s in SITES:
        v = ok[ok.site == s].tissue_short_side.astype(float)
        gate.append({"site": f"girija_{s}", "scale": "native", "n": len(v), "median": v.median(), "p10": v.quantile(0.1),
                     "share_lt_128": float((v < 128).mean()), "classification": sa.gate_class(v.median())})
    ph = pd.read_csv(OUT_P / "phase2_image_properties_eyes_defy.csv", usecols=["role", "participant", "width", "height"])
    ph = ph[ph.role == "photo"].set_index("participant")
    ed, ed_missing = [], 0
    for pid in ph.index:
        f = MASKS / f"{pid}_forniceal_palpebral.png"
        if not f.exists():
            ed_missing += 1
            continue
        m = np.asarray(Image.open(f)).astype(bool)
        ss = sa.short_side(sa.tissue_bbox(m))
        scale = max(ph.loc[pid, "width"], ph.loc[pid, "height"]) / max(m.shape)
        ed.append((ss * scale, ss))
    ed = np.array(ed)
    for col, scale in ((0, "native_photo"), (1, "mask_scale")):
        v = pd.Series(ed[:, col])
        gate.append({"site": "eyes_defy_conjunctiva", "scale": scale, "n": len(v), "median": v.median(), "p10": v.quantile(0.1),
                     "share_lt_128": float((v < 128).mean()), "classification": sa.gate_class(v.median())})
    summary["eyes_defy_without_combined_mask"] = ed_missing
    gdf = pd.DataFrame(gate)
    gdf.to_csv(OUT_T / "phase8_5_resolution_gate.csv", index=False)
    summary["gate"] = gate

    # figure: tissue short side per site with the 128 / 256 lines
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from pallorshift.utils.figures import save_figure

    series = [(f"Girija {s}", ok[ok.site == s].tissue_short_side.astype(float).to_numpy()) for s in SITES]
    series.append(("Eyes-Defy conjunctiva (native photo px)", ed[:, 0]))
    fig, axes = plt.subplots(1, 4, figsize=(13, 3), sharey=False)
    bins = np.logspace(np.log10(8), np.log10(4000), 50)
    for ax, (name, v) in zip(axes, series):
        ax.hist(np.clip(v, 8, None), bins=bins, color="#5b7fa6")
        for x, ls in ((128, "--"), (256, "-")):
            ax.axvline(x, color="#333333", ls=ls, lw=1)
        ax.axvline(np.median(v), color="#c0504d", lw=1.5)
        ax.set_xscale("log")
        ax.set_title(f"{name}\nmedian {np.median(v):.0f} px, n={len(v)}", fontsize=9)
        ax.set_xlabel("tissue short side (px)")
    axes[0].set_ylabel("images")
    fig.suptitle("Phase 8.5 resolution gate (dashed 128 px, solid 256 px, red median)", fontsize=10)
    save_figure(fig, "phase8_5_resolution_gate", contains_imagery=False)

    assert fingerprint(GIRIJA) == fp0, "data/raw/girija changed during the audit"
    summary["raw_fingerprint_unchanged"] = True
    (config.LOGS / "phase8_5_summary.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
    print(json.dumps(summary, indent=1, default=str))


if __name__ == "__main__":
    main()
