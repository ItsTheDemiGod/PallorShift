"""Phase 8.6: Yakimov audit (Step 2), Girija donor-deferral test H-DEF (Step 3), Girija palm/eye exclusion manifests
(Step 4). Pre-specified rules: docs/phase_reports/phase8_6_inputs_for_claim3.md S1.

Read-only on data/raw: (path, size, mtime) fingerprint asserted before/after for yakimov, girija, eyes_defy, and the
girija / eyes_defy bytes re-hashed against the Phase 2 manifests. Participant-level outputs -> data/processed/phase8_6_*
and data/interim/phase8_6_*_manifest_*.csv (git-ignored); aggregates -> results/tables/phase8_6_*.csv; figures via
save_figure. No model, no features.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from statsmodels.stats.proportion import proportion_confint

from pallorshift import config
from pallorshift.data import hb_audit, site_audit as sa, yakimov as yk
from pallorshift.utils.figures import save_figure

RAW = config.DATA_RAW
YAK, GIR, EYD, COL = RAW / "yakimov", RAW / "girija", RAW / "eyes_defy", RAW / "collings"
OUT_P, OUT_T, OUT_I = config.DATA_PROCESSED, config.TABLES, config.DATA_INTERIM
MIN_CELL = config.MIN_CELL


def fingerprint(root: Path) -> list:
    return sorted((str(p.relative_to(root)), p.stat().st_size, p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file())


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hashes_match_phase2(root: Path, manifest: Path) -> dict:
    m = pd.read_csv(manifest)
    absent = [p for p in m["path"] if not (root / p).is_file()]  # Phase 2 also listed the archives (gone, D-072)
    bad = [p for p, s in zip(m["path"], m["sha256"]) if p not in absent and sha256(root / p) != s]
    on_disk = sum(1 for p in root.rglob("*") if p.is_file())
    return {"manifest_files": len(m), "files_on_disk": on_disk, "absent_from_disk": absent, "hash_mismatches": len(bad)}


def tab(name: str, df: pd.DataFrame):
    df.to_csv(OUT_T / f"phase8_6_{name}.csv", index=False)


# ------------------------------------------------------------------ Step 2: Yakimov
def yakimov_audit() -> dict:
    files = sorted(p for p in YAK.rglob("*") if p.is_file())
    inv = Counter(p.suffix.lower() for p in files)
    rows = []
    for p in files:
        if p.suffix.lower() != ".jpg":
            continue
        raw = p.read_bytes()
        r = {"file": p.name, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "zero_byte": not raw,
             "readable": False, "name_ok": p.stem.isdigit() and p.parent.name == "photo"}
        try:
            im = Image.open(p)
            im.load()
            exif = im.getexif()
            g = np.asarray(im.convert("L"))
            r.update(readable=True, format=im.format, width=im.width, height=im.height, mode=im.mode, jpeg_quality=sa.jpeg_quality(im),
                     exif_n_tags=len(exif), camera_make=exif.get(271), camera_model=exif.get(272),
                     dhash=f"{sa.dhash64(g):016x}", dhash_mirror=f"{sa.dhash64(g[:, ::-1]):016x}")
        except Exception as e:  # counted, never fatal
            r["error"] = type(e).__name__
        rows.append(r)
    img = pd.DataFrame(rows)
    img["patient_id"] = pd.to_numeric(img["file"].str.removesuffix(".jpg"), errors="coerce")

    meta = pd.read_csv(YAK / "metadata.csv")
    meta["hb_gdl"] = yk.gl_to_gdl(pd.to_numeric(meta["HB_LEVEL_GperL"], errors="coerce"))
    hb = meta["hb_gdl"].dropna()

    # reconciliation
    ids_meta, ids_img = set(meta["PATIENT_ID"]), set(img["patient_id"].dropna().astype(int))
    recon = {"metadata_rows": len(meta), "unique_patient_ids": meta["PATIENT_ID"].nunique(), "images": len(img),
             "image_ids": len(ids_img), "images_without_metadata": len(ids_img - ids_meta),
             "metadata_without_image": len(ids_meta - ids_img), "names_off_rule": int((~img["name_ok"]).sum())}

    # boxes
    size = img.set_index("patient_id")[["width", "height"]]
    box_rows, malformed = [], Counter()
    for _, m in meta.iterrows():
        w, h = size.loc[m["PATIENT_ID"]] if m["PATIENT_ID"] in size.index else (np.nan, np.nan)
        for kind, col in (("nail", "NAIL_BOUNDING_BOXES"), ("skin", "SKIN_BOUNDING_BOXES")):
            boxes = yk.parse_boxes(m[col])
            if boxes is None:
                malformed[kind] += 1
                continue
            if len(boxes) != 3:
                malformed[f"{kind}_not_3"] += 1
            for i, b in enumerate(boxes):
                c = yk.box_check(b, int(w), int(h)) if not np.isnan(w) else {"short_side": 0, "valid": False}
                box_rows.append({"patient_id": m["PATIENT_ID"], "kind": kind,
                                 "finger": yk.FINGERS[i] if i < 3 else f"extra{i}", "top": b[0], "left": b[1],
                                 "bottom": b[2], "right": b[3], **c})
    boxes = pd.DataFrame(box_rows)

    gate = []
    for kind, g in boxes.groupby("kind"):
        v = g[g["valid"]]["short_side"]
        gate.append({"kind": kind, "boxes": len(g), "invalid": int((~g["valid"]).sum()),
                     "in_bounds_alt_reading": int(g["in_bounds_alt"].sum()), "median": float(v.median()),
                     "p10": float(v.quantile(.1)), "p90": float(v.quantile(.9)), "min": int(v.min()),
                     "max": int(v.max()), "share_lt_128": float((v < 128).mean()), "class": sa.gate_class(v.median()),
                     **{f"median_{f}": float(v[g.loc[v.index, "finger"] == f].median()) for f in yk.FINGERS}})
    gate = pd.DataFrame(gate)

    # repeats and sessions
    per_id = meta["PATIENT_ID"].value_counts()
    sessions = meta["MEASUREMENT_DATE"].value_counts()
    repeats = {"patient_ids_on_more_than_one_row": int((per_id > 1).sum()),
               "images_per_patient_max": int(img["patient_id"].value_counts().max()),
               "measurement_date_hashes": int(len(sessions)),
               "patients_per_hash_median": float(sessions.median()), "patients_per_hash_max": int(sessions.max()),
               "hashes_with_lt_10_patients": int((sessions < MIN_CELL).sum())}

    # duplicates
    ok = img[img["readable"]].reset_index(drop=True)
    exact = ok.groupby("sha256")["patient_id"].nunique()
    h = np.array([int(x, 16) for x in ok["dhash"]], np.uint64)
    hm = np.array([int(x, 16) for x in ok["dhash_mirror"]], np.uint64)
    pairs = sa.near_pairs(h, 5)
    mir = [(i, j, int(sa.hamming(h[i], hm[j]))) for i in range(len(h)) for j in range(i + 1, len(h))
           if sa.hamming(h[i], hm[j]) <= 5]
    near = {(int(i), int(j)) for i, j, _ in pairs} | {(i, j) for i, j, _ in mir}
    dup = {"exact_groups_size_gt1": int((ok.groupby("sha256").size() > 1).sum()),
           "exact_groups_cross_patient": int((exact > 1).sum()), "dhash_pairs_le5_incl_mirror": len(near),
           "dhash_pairs_cross_patient": int(sum(ok.at[i, "patient_id"] != ok.at[j, "patient_id"] for i, j in near))}

    # Hb
    pre = []
    for t in (12.0, 12.5, 13.0):
        k = int((hb < t).sum())
        lo, hi = proportion_confint(k, len(hb), method="wilson")
        pre.append({"threshold_gdl": t, "n": len(hb), "below": k, "prevalence": k / len(hb), "wilson_lo": lo,
                    "wilson_hi": hi})
    gl = pd.to_numeric(meta["HB_LEVEL_GperL"], errors="coerce").dropna()
    hb_desc = {**hb_audit.describe_hb(hb), "missing_or_malformed": int(meta["hb_gdl"].isna().sum()),
               "gl_values_integer": bool((gl == gl.round()).all()), "distinct_gl_values": int(gl.nunique())}

    # inventory table
    inv_t = pd.DataFrame([{"item": f"files_{k or 'noext'}", "value": v} for k, v in inv.items()] + [
        {"item": "jpg_total_bytes", "value": int(img["bytes"].sum())},
        {"item": "zero_byte", "value": int(img["zero_byte"].sum())},
        {"item": "undecodable", "value": int((~img["readable"]).sum())},
        {"item": "exif_present", "value": int((img["exif_n_tags"] > 0).sum())},
        *[{"item": f"size_{w}x{h}", "value": n} for (w, h), n in img.groupby(["width", "height"]).size().items()],
        *[{"item": f"mode_{m}", "value": n} for m, n in img["mode"].value_counts().items()],
        *[{"item": f"decoded_format_{m}", "value": n} for m, n in img["format"].value_counts().items()],
        *[{"item": f"jpeg_quality_{q}", "value": n} for q, n in img["jpeg_quality"].value_counts().items()],
        *[{"item": f"camera_{a}|{b}", "value": n} for (a, b), n in
          img.fillna({"camera_make": "none", "camera_model": "none"}).groupby(["camera_make", "camera_model"]).size().items()],
        *[{"item": f"recon_{k}", "value": v} for k, v in recon.items()],
        *[{"item": f"malformed_{k}", "value": v} for k, v in malformed.items()],
        *[{"item": f"repeats_{k}", "value": v} for k, v in repeats.items()],
        *[{"item": f"dup_{k}", "value": v} for k, v in dup.items()],
        *[{"item": f"hb_{k}", "value": v} for k, v in hb_desc.items()],
    ])
    tab("yakimov_inventory", inv_t)
    tab("yakimov_resolution_gate", gate)
    tab("yakimov_prevalence", pd.DataFrame(pre))
    tab("yakimov_box_short_side_hist", boxes[boxes["valid"]].assign(
        bin=lambda d: (d["short_side"] // 8) * 8).groupby(["kind", "bin"]).size().rename("n").reset_index())
    img.drop(columns=["name_ok"]).to_csv(OUT_P / "phase8_6_yakimov_images.csv", index=False)
    boxes.to_csv(OUT_P / "phase8_6_yakimov_boxes.csv", index=False)

    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
    for ax, kind in zip(axes, ("nail", "skin")):
        v = boxes[(boxes["kind"] == kind) & boxes["valid"]]["short_side"]
        ax.hist(v, bins=np.arange(0, max(300, v.max() + 8), 8), color="#4a6fa5")
        for x, ls in ((128, "--"), (256, "-")):
            ax.axvline(x, color="k", ls=ls, lw=1)
        ax.set(title=f"Yakimov {kind} boxes (n = {len(v)}), median {v.median():.0f} px",
               xlabel="box short side (native px)")
    axes[0].set_ylabel("boxes")
    fig.tight_layout()
    save_figure(fig, "phase8_6_yakimov_box_short_side", contains_imagery=False)
    plt.close(fig)
    return {"inventory": dict(inv), "recon": recon, "malformed": dict(malformed), "repeats": repeats, "dup": dup,
            "hb": hb_desc, "prevalence": pre, "gate": gate.to_dict("records")}


# ------------------------------------------------------------------ Step 3: H-DEF
def hdef() -> dict:
    pi = pd.read_csv(GIR / "Dataset" / "Patient_Info.csv")
    hb = pd.to_numeric(pi["HbValue"], errors="raise").to_numpy(float)
    low, high = hb[hb < 12.5], hb[hb >= 12.5]
    res = []
    for name, g in (("LOW_lt_12.5", low), ("HIGH_ge_12.5", high)):
        k, n = hb_audit.whole_number_share(g)
        lo, hi = proportion_confint(k, n, method="wilson")
        res.append({"group": name, "n": n, "whole_number": k, "share": k / n, "wilson_lo": lo, "wilson_hi": hi,
                    "n_at_13.0": int(np.isclose(g, 13.0).sum()), "n_distinct": int(len(np.unique(np.round(g, 1)))),
                    "min": g.min(), "max": g.max(), "distinct_per_gdl": hb_audit.distinct_per_gdl(g)})
    r = pd.DataFrame(res)
    L, H = r.iloc[0], r.iloc[1]
    p1 = bool(H["wilson_lo"] > L["wilson_hi"])
    p2 = bool(L["n_at_13.0"] == 0 and H["n_at_13.0"] > 0)
    p3 = bool(L["distinct_per_gdl"] > H["distinct_per_gdl"])
    win = {f"window_{a}_{b}": hb_audit.distinct_per_gdl(hb[(hb >= a - 1e-9) & (hb < b - 1e-9)])
           for a, b in ((10.5, 12.5), (12.5, 14.5))}
    t10 = np.round(hb * 10).astype(int)
    bins = pd.DataFrame({"hb_gdl": np.arange(115, 140) / 10, "n": [int((t10 == t).sum()) for t in range(115, 140)]})
    p4 = {"below_12.0_12.4": int(((t10 >= 120) & (t10 < 125)).sum()),
          "above_12.5_12.9": int(((t10 >= 125) & (t10 < 130)).sum())}
    verdict = "SUPPORTED" if (p1 and p2 and p3) else "NOT SUPPORTED"
    tab("hdef_groups", r)
    tab("hdef_bins_11.5_13.9", bins.assign(n=bins["n"].where(bins["n"] >= MIN_CELL)))  # cells < 10 suppressed (HC 5)
    tab("hdef_summary", pd.DataFrame([{"P1": p1, "P2": p2, "P3": p3, **p4, **win, "verdict": verdict,
                                       "n_total": len(hb), "share_exactly_13.0": float(np.isclose(hb, 13.0).mean())}]))
    full = pd.Series(t10).value_counts().sort_index()
    tab("hdef_value_counts", pd.DataFrame({"hb_gdl": full.index / 10, "n": full.values}).query("n >= @MIN_CELL"))

    fig, ax = plt.subplots(figsize=(8, 3.4))
    edges = np.arange(np.floor(hb.min()) - 0.05, hb.max() + 0.15, 0.1)
    ax.hist(low, bins=edges, color="#b5543c", label=f"Hb < 12.5 (n = {len(low)})")
    ax.hist(high, bins=edges, color="#4a6fa5", label=f"Hb ≥ 12.5 (n = {len(high)})")
    ax.axvline(12.5, color="k", lw=1, ls="--")
    ax.set_yscale("log")
    ax.set(xlabel="Hb (g/dL), 0.1 g/dL bins", ylabel="participants (log)",
           title=f"Girija Hb: {np.isclose(hb, 13.0).sum()} of {len(hb)} at exactly 13.0")
    ax.legend(frameon=False)
    fig.tight_layout()
    save_figure(fig, "phase8_6_girija_hb_split_12_5", contains_imagery=False)
    plt.close(fig)
    return {"groups": r.to_dict("records"), "P1": p1, "P2": p2, "P3": p3, "P4": p4, "windows": win, "verdict": verdict}


# ------------------------------------------------------------------ Step 4: manifests
def manifests() -> dict:
    img = pd.read_csv(OUT_P / "phase8_5_girija_images.csv")
    cls = pd.read_csv(GIR / "Dataset" / "Patient_Info.csv").rename(columns=lambda c: c.split("(")[0])
    cls["participant"] = "P" + cls["id"].str[1:].astype(int).astype(str)
    cls = cls.set_index("participant")["Class"]
    out, summ = {}, []
    for site in ("palm", "eye"):
        d = img[img["site"] == site].copy()
        d["readable"] = d["readable"].fillna(False).astype(bool)
        d["exclusion_reason"] = sa.exclusion_reason(d)
        d["csv_class"] = d["participant"].map(cls)
        # near-duplicate candidates for PI review (not excluded)
        ok = d[d["readable"]].reset_index(drop=True)
        h = np.array([int(x, 16) for x in ok["dhash"]], np.uint64)
        hm = np.array([int(x, 16) for x in ok["dhash_mirror"]], np.uint64)
        cand = {(int(i), int(j)): int(k) for i, j, k in sa.near_pairs(h, 5)}
        for s in range(0, len(h), 512):
            dm = sa.hamming(h[s:s + 512, None], hm[None, :])
            for i, j in zip(*np.nonzero(dm <= 5)):
                a, b = sorted((int(i) + s, int(j)))
                if a != b:
                    cand.setdefault((a, b), int(dm[i, j]))
        rev = pd.DataFrame([{"ham": k, "path_i": ok.at[i, "path"], "path_j": ok.at[j, "path"],
                             "participant_i": ok.at[i, "participant"], "participant_j": ok.at[j, "participant"]}
                            for (i, j), k in cand.items()
                            if ok.at[i, "participant"] != ok.at[j, "participant"] and ok.at[i, "sha256"] != ok.at[j, "sha256"]])
        d[["path", "participant", "side", "csv_class", "sha256", "readable", "exclusion_reason"]].to_csv(
            OUT_I / f"phase8_6_exclusion_manifest_girija_{site}.csv", index=False)
        rev.to_csv(OUT_I / f"phase8_6_near_duplicate_review_girija_{site}.csv", index=False)
        kept = d[d["exclusion_reason"] == ""]
        for c in ("Anemia", "Non-Anemia", "ALL"):
            dd, kk = (d, kept) if c == "ALL" else (d[d["csv_class"] == c], kept[kept["csv_class"] == c])
            summ.append({"site": site, "class": c, "images_before": len(dd), "participants_before": dd["participant"].nunique(),
                         **{f"excluded_{r}": int((dd["exclusion_reason"] == r).sum()) for r in
                            ("unreadable", "cross_participant_duplicate", "within_participant_copy")},
                         "participants_losing_all_images": dd["participant"].nunique() - kk["participant"].nunique(),
                         "images_after": len(kk), "participants_after": kk["participant"].nunique(),
                         "participants_both_sides_after": int((kk.groupby("participant")["side"].nunique() == 2).sum()),
                         "near_dup_pairs_for_review": len(rev) if c == "ALL" else np.nan,
                         "near_dup_participants_for_review": (len(set(rev.get("participant_i", [])) | set(rev.get("participant_j", [])))
                                                              if c == "ALL" else np.nan)})
        out[site] = {"cross_groups": int(d[d["exclusion_reason"] == "cross_participant_duplicate"]["sha256"].nunique())}
    s = pd.DataFrame(summ)
    tab("girija_exclusions", s)
    # both palm AND eye kept, per class
    pm = pd.read_csv(OUT_I / "phase8_6_exclusion_manifest_girija_palm.csv").query("exclusion_reason.isna()", engine="python")
    ey = pd.read_csv(OUT_I / "phase8_6_exclusion_manifest_girija_eye.csv").query("exclusion_reason.isna()", engine="python")
    both = set(pm["participant"]) & set(ey["participant"])
    out["palm_and_eye_after"] = {c: sum(cls.get(p) == c for p in both) for c in ("Anemia", "Non-Anemia")}
    out["summary"] = s.to_dict("records")
    return out


# ------------------------------------------------------------------ Step 5: Collings (tabular, CC0)
def collings() -> dict:
    """Paired per-patient palpebral erythema index (EI) from two cameras, lab Hb in g/L. Aggregates only; the
    3-volunteer lighting sheet is structure-only (n < MIN_CELL, hard constraint 5)."""
    from scipy.stats import spearmanr, wilcoxon

    d = pd.read_csv(COL / "conjunctival_pallor_data_2753898.tab", sep="	")
    a, b = "PalpebralconjunctivalEI(LX5)", "PalpebralconjunctivalEI(Iphone)"
    p = d.dropna(subset=[a, b, "Haemoglobin"])
    sheets = pd.read_excel(COL / "conjunctival_pallor_data_2753898.xlsx", sheet_name=None, header=None)
    rep = sheets["Reproducibility"]
    s = {"rows": len(d), "unique_ids": d["StudyNumber"].nunique(), "paired_complete": len(p),
         "excluded_listed": len(sheets["Excluded participants"]) - 1,
         "hb_lt_110_gl": int((p["Haemoglobin"] < 110).sum()), "hb_lt_120_gl": int((p["Haemoglobin"] < 120).sum()),
         "ei_lx5_mean": p[a].mean(), "ei_lx5_sd": p[a].std(), "ei_iphone_mean": p[b].mean(), "ei_iphone_sd": p[b].std(),
         "spearman_lx5_iphone": spearmanr(p[a], p[b]).statistic, "wilcoxon_p_lx5_vs_iphone": wilcoxon(p[a], p[b]).pvalue,
         "spearman_hb_lx5": spearmanr(p["Haemoglobin"], p[a]).statistic,
         "spearman_hb_iphone": spearmanr(p["Haemoglobin"], p[b]).statistic,
         "hours_photo_to_blood_median": p["Hoursbetween"].median(),
         "lighting_sheet_volunteers": int(pd.to_numeric(rep[0], errors="coerce").nunique()),
         "lighting_sheet_conditions": "fluorescent, daylight, incandescent; 5 repeats; pre/post standardisation (LX5)"}
    tab("collings_summary", pd.DataFrame([s]))
    return s


if __name__ == "__main__":
    config.ensure_dirs()
    before = {r.name: fingerprint(r) for r in (YAK, GIR, EYD, COL)}
    res = {"yakimov": yakimov_audit(), "hdef": hdef(), "manifests": manifests(), "collings": collings()}
    after = {r.name: fingerprint(r) for r in (YAK, GIR, EYD, COL)}
    assert before == after, "data/raw changed during the run"
    res["raw_hash_check"] = {"girija": hashes_match_phase2(GIR, OUT_I / "phase2_sha256_manifest_girija.csv"),
                             "eyes_defy": hashes_match_phase2(EYD, OUT_I / "phase2_sha256_manifest_eyes_defy.csv"),
                             "yakimov_fingerprint_files": len(before["yakimov"])}
    (config.LOGS / "phase8_6_audit_summary.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, indent=1, default=str))
