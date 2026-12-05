"""Phase 1: CP-AnemiC ingestion and audit (read-only over data/raw).

DATASET DROPPED (Phase 1b, 2026-12-05): CP-AnemiC is withdrawn by its depositors, its image-to-Hb link is broken by
cross-participant duplicates, and its images are background-removed crops. This script is kept only as the audit record.
See docs/phase_reports/phase1_cp_anemic_closeout.md. Do not reuse its outputs for modelling.

Tracked outputs (docs/, results/, logs/) are aggregate-only: no participant IDs, no per-participant rows, and clinical
statistics are suppressed for any stratum with fewer than MIN_CELL participants.

No model training, no feature extraction, no augmentation. Writes:
  docs/phase_reports/phase1_raw_inventory.txt
  data/processed/cp_anemic_participants.csv, cp_anemic_issues.csv, cp_anemic_image_properties.csv,
                 cp_anemic_near_duplicates.csv                      (git-ignored: participant-level)
  results/tables/phase1_*.csv                                         (aggregates only)
  results/figures/phase1_*.svg|pdf (aggregate), results/figures_private/phase1_montage.png (imagery)
  logs/phase1_audit_summary.json
"""
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image, ImageCms

from pallorshift import config
from pallorshift.utils.figures import save_figure

RAW = config.CP_ANEMIC_RAW
XLSX = RAW / "Anemia_Data_Collection_Sheet.xlsx"
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp", ".gif"}
HB_THRESHOLD = 11.0  # WHO, children 6-59 months
NEAR_DUP_BITS = 10
MIN_CELL = 10  # small-cell suppression for tracked aggregate outputs
rng = np.random.default_rng(config.RANDOM_SEED)


def rel(p: Path) -> str:
    return p.relative_to(RAW).as_posix()  # paths stored relative to CP_ANEMIC_RAW: no absolute paths in outputs


# ---------------------------------------------------------------- Task 1: inventory
def inventory(files):
    out = [f"CP-AnemiC raw inventory  (generated {datetime.now().isoformat(timespec='seconds')})",
           f"Root: data/raw/{RAW.name}/  (read-only)", ""]
    out.append("== Directory tree (files directly in each directory) ==")
    for d in sorted({RAW, *(f.parent for f in files)}):
        n = sum(1 for f in files if f.parent == d)
        out.append(f"  {n:5d}  {d.relative_to(RAW.parent).as_posix()}/")
    total = sum(f.stat().st_size for f in files)
    out += ["", f"Total files: {len(files)}   Total size: {total:,} bytes ({total / 2**20:.2f} MiB)", "",
            "== Files by extension (case-insensitive) =="]
    for ext, n in sorted(Counter(f.suffix.lower() for f in files).items()):
        out.append(f"  {ext or '(none)'}: {n}")
    out += ["", "== File modification times as stored in the archive =="]
    mt = pd.Series([datetime.fromtimestamp(f.stat().st_mtime) for f in files])
    out.append(f"  range {mt.min()} .. {mt.max()}")
    out += ["", "== Non-image files =="]
    for f in files:
        if f.suffix.lower() in IMAGE_EXT:
            continue
        out.append(f"-- {rel(f)}  ({f.stat().st_size:,} bytes, mtime {datetime.fromtimestamp(f.stat().st_mtime)})")
        if f.suffix.lower() == ".xlsx":
            import openpyxl

            wb = openpyxl.load_workbook(f, read_only=True)
            p = wb.properties
            out.append(f"   sheets={wb.sheetnames} creator={p.creator!r} created={p.created} modified={p.modified} "
                       f"lastModifiedBy={'<personal name redacted>' if p.lastModifiedBy else None} title={p.title!r} version={p.version!r}")
            for name in wb.sheetnames:
                df = pd.read_excel(f, sheet_name=name)
                out.append(f"   sheet {name!r}: {len(df)} rows x {df.shape[1]} cols")
                out.append("   columns and dtypes (as read by pandas " + pd.__version__ + "):")
                out += [f"     {c!r}: {t}" for c, t in df.dtypes.items()]
                out.append("   example row structure (values redacted; per-participant data is never written here):")
                out.append("     " + " | ".join(f"{c}=<{t}>" for c, t in df.dtypes.items()))
            wb.close()
        else:
            try:
                out += ["     " + l for l in f.read_text(encoding="utf-8", errors="replace").splitlines()[:100]]
            except OSError as e:
                out.append(f"   unreadable: {e}")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- Task 3: participant table
def participants(images):
    issues = []

    def issue(pid, field, kind, detail):
        issues.append({"participant_id": pid, "field": field, "issue": kind, "detail": detail})

    raw = pd.read_excel(XLSX, dtype=object)  # dtype=object: keep cells exactly as stored, convert explicitly below
    df = pd.DataFrame({"participant_id": raw["IMAGE_ID"]})
    for col in raw.columns:  # trailing/leading whitespace is a real inconsistency: record, keep a stripped copy
        for pid, v in zip(raw["IMAGE_ID"], raw[col]):
            if isinstance(v, str) and v != v.strip():
                issue(pid, col, "surrounding_whitespace", repr(v))
            if v is None or (isinstance(v, float) and np.isnan(v)) or (isinstance(v, str) and not v.strip()):
                issue(pid, col, "missing", "")
    df["hb_g_dl"] = pd.to_numeric(raw["HB_LEVEL"], errors="coerce")
    df["age_months"] = pd.to_numeric(raw["Age(Months)"], errors="coerce")
    for src, dst in (("HB_LEVEL", "hb_g_dl"), ("Age(Months)", "age_months")):
        for pid, v, n in zip(raw["IMAGE_ID"], raw[src], df[dst]):
            if pd.isna(n) and not pd.isna(v):
                issue(pid, src, "non_numeric", repr(v))
    strip = lambda s: s.map(lambda v: v.strip() if isinstance(v, str) else v)
    df["sex"] = strip(raw["GENDER"])
    df["severity_distributed"] = strip(raw["Severity"])
    df["remark_distributed"] = strip(raw["REMARK"])
    df["hospital"] = strip(raw["HOSPITAL"])
    df["city_town"] = strip(raw["CITY/TOWN"])
    df["district"] = strip(raw["MUNICIPALITY/DISTRICT"])
    df["region"] = strip(raw["REGION"])
    df["country"] = strip(raw["COUNTRY"])

    # images: map stem -> paths
    by_stem = {}
    for f in images:
        by_stem.setdefault(f.stem, []).append(f)
    df["image_paths"] = df["participant_id"].map(lambda p: ";".join(rel(f) for f in by_stem.get(p, [])))
    df["n_images"] = df["participant_id"].map(lambda p: len(by_stem.get(p, [])))
    df["image_folder"] = df["participant_id"].map(
        lambda p: ";".join(sorted({f.parent.name for f in by_stem.get(p, [])})))

    # derived label vs distributed labels
    df["anaemic_derived"] = (df["hb_g_dl"] < HB_THRESHOLD).astype("boolean").mask(df["hb_g_dl"].isna())
    remark_map = {"Anemic": True, "Non-anemic": False}
    df["anaemic_remark"] = df["remark_distributed"].map(remark_map).astype("boolean")
    df["anaemic_folder"] = df["image_folder"].map({"Anemic": True, "Non-anemic": False}).astype("boolean")

    def who_severity(hb):  # WHO 2011/2024 cutoffs, children 6-59 months
        if pd.isna(hb):
            return pd.NA
        return "Non-Anemic" if hb >= 11 else "Mild" if hb >= 10 else "Moderate" if hb >= 7 else "Severe"

    df["severity_derived"] = df["hb_g_dl"].map(who_severity)

    for _, r in df.iterrows():
        pid = r["participant_id"]
        if r["remark_distributed"] not in remark_map:
            issue(pid, "REMARK", "unexpected_value", repr(r["remark_distributed"]))
        for name in ("anaemic_remark", "anaemic_folder"):
            if not pd.isna(r[name]) and not pd.isna(r["anaemic_derived"]) and r[name] != r["anaemic_derived"]:
                issue(pid, name, "label_disagrees_with_hb<11", f"hb={r['hb_g_dl']} {name}={r[name]}")
        if not pd.isna(r["anaemic_remark"]) and not pd.isna(r["anaemic_folder"]) and r["anaemic_remark"] != r["anaemic_folder"]:
            issue(pid, "image_folder", "folder_disagrees_with_REMARK", f"{r['image_folder']} vs {r['remark_distributed']}")
        if r["severity_derived"] is not pd.NA and r["severity_distributed"] != r["severity_derived"]:
            issue(pid, "Severity", "severity_disagrees_with_WHO_cutoffs",
                  f"hb={r['hb_g_dl']} distributed={r['severity_distributed']!r} derived={r['severity_derived']!r}")
        if not pd.isna(r["age_months"]) and not (6 <= r["age_months"] <= 59):
            issue(pid, "Age(Months)", "outside_6_59_months", str(r["age_months"]))
        if not pd.isna(r["hb_g_dl"]) and not (3 <= r["hb_g_dl"] <= 20):
            issue(pid, "HB_LEVEL", "implausible_hb", str(r["hb_g_dl"]))
        if r["n_images"] != 1:
            issue(pid, "image", "image_count_not_1", str(r["n_images"]))
    for pid, n in df["participant_id"].value_counts().items():
        if n > 1:
            issue(pid, "IMAGE_ID", "duplicate_identifier", f"{n} rows")
    for stem, fs in by_stem.items():
        if stem not in set(df["participant_id"]):
            issue(stem, "image", "image_without_metadata_row", ";".join(rel(f) for f in fs))
    # categorical spelling variants that differ only in case/whitespace
    for col in ("HOSPITAL", "CITY/TOWN", "MUNICIPALITY/DISTRICT", "REGION", "GENDER", "Severity", "REMARK"):
        vals = raw[col].dropna().astype(str).unique()
        groups = {}
        for v in vals:
            groups.setdefault(v.strip().lower(), set()).add(v)
        for key, variants in groups.items():
            if len(variants) > 1:
                issue("*", col, "spelling_variants_of_one_value", " | ".join(repr(v) for v in sorted(variants)))
    return df, pd.DataFrame(issues), raw.dtypes


# ---------------------------------------------------------------- Tasks 4, 6, 7: per-image audit
def dhash(img: Image.Image) -> int:
    g = np.asarray(img.convert("L").resize((9, 8), Image.Resampling.LANCZOS), dtype=np.int16)
    bits = (g[:, 1:] > g[:, :-1]).flatten()  # 8 rows x 8 comparisons = 64 bits
    return int("".join("1" if b else "0" for b in bits), 2)


def image_row(f: Path):
    data = f.read_bytes()
    with Image.open(f) as im:
        row = {"image_path": rel(f), "participant_id": f.stem, "folder": f.parent.name,
               "file_bytes": len(data), "format": im.format, "mode": im.mode,
               "width": im.width, "height": im.height,
               "mtime": datetime.fromtimestamp(f.stat().st_mtime).isoformat(timespec="seconds"),
               "icc_profile": "icc_profile" in im.info,
               "info_keys": ";".join(sorted(k for k in im.info if k != "icc_profile")),
               "sha256": hashlib.sha256(data).hexdigest()}
        if row["icc_profile"]:
            try:
                row["icc_description"] = ImageCms.getProfileDescription(
                    ImageCms.ImageCmsProfile(__import__("io").BytesIO(im.info["icc_profile"]))).strip()
            except Exception as e:  # noqa: BLE001 - record, don't fail the audit
                row["icc_description"] = f"unparseable: {e}"
        exif = im.getexif()
        tags = {Image.ExifTags.TAGS.get(k, str(k)): v for k, v in exif.items()}
        for ifd in (Image.ExifTags.IFD.Exif, Image.ExifTags.IFD.GPSInfo):
            try:
                tags.update({Image.ExifTags.TAGS.get(k, str(k)): v for k, v in exif.get_ifd(ifd).items()})
            except Exception:  # noqa: BLE001
                pass
        row["exif_n_tags"] = len(tags)
        row["exif_json"] = json.dumps({k: str(v)[:200] for k, v in tags.items()}) if tags else ""
        rgba = np.asarray(im.convert("RGBA"))
        row["pixel_sha256"] = hashlib.sha256(rgba.tobytes() + f"{im.size}".encode()).hexdigest()
        rgb, a = rgba[..., :3], rgba[..., 3]
        npx = rgb.shape[0] * rgb.shape[1]
        zero = (rgb == 0).all(-1)
        row["frac_zero_rgb"] = zero.sum() / npx
        row["frac_saturated_rgb"] = (rgb == 255).all(-1).sum() / npx
        row["frac_transparent"] = (a == 0).sum() / npx
        border = np.concatenate([zero[0], zero[-1], zero[:, 0], zero[:, -1]])
        row["frac_border_zero"] = border.mean()
        row["n_unique_colours"] = len(np.unique(rgb.reshape(-1, 3), axis=0))
        row["dhash"] = f"{dhash(im):016x}"
    return row


def jsonable(o):
    if isinstance(o, dict):
        return {(" / ".join(map(str, k)) if isinstance(k, tuple) else str(k)): jsonable(v) for k, v in o.items()}
    if isinstance(o, list):
        return [jsonable(v) for v in o]
    return o.item() if isinstance(o, np.generic) else o


def main():
    config.ensure_dirs()
    files = sorted(p for p in RAW.rglob("*") if p.is_file() and p.name != ".gitkeep")
    images = [f for f in files if f.suffix.lower() in IMAGE_EXT]
    summary = {}

    (config.PROJECT_ROOT / "docs" / "phase_reports" / "phase1_raw_inventory.txt").write_text(
        inventory(files), encoding="utf-8")

    parts, issues, raw_dtypes = participants(images)
    parts.to_csv(config.DATA_PROCESSED / "cp_anemic_participants.csv", index=False)
    issues.to_csv(config.DATA_PROCESSED / "cp_anemic_issues.csv", index=False)
    summary["participants"] = {
        "rows": len(parts), "unique_ids": int(parts["participant_id"].nunique()),
        "raw_dtypes": {k: str(v) for k, v in raw_dtypes.items()},
        "table_dtypes": {k: str(v) for k, v in parts.dtypes.items()},
        "anaemic_derived": parts["anaemic_derived"].value_counts(dropna=False).to_dict(),
        "anaemic_remark": parts["anaemic_remark"].value_counts(dropna=False).to_dict(),
        "anaemic_folder": parts["anaemic_folder"].value_counts(dropna=False).to_dict(),
        "sex": parts["sex"].value_counts(dropna=False).to_dict(),
        "age_months": parts["age_months"].describe().round(3).to_dict(),
        "age_values": parts["age_months"].map(lambda a: "6-11" if a < 12 else str(int(a))).value_counts().sort_index().to_dict(),
        "hb": parts["hb_g_dl"].describe().round(3).to_dict(),
        "hb_decimals": parts["hb_g_dl"].map(lambda v: len(repr(float(v)).split(".")[1])).value_counts().to_dict(),
        "severity_distributed": parts["severity_distributed"].value_counts(dropna=False).to_dict(),
        "severity_derived": parts["severity_derived"].value_counts(dropna=False).to_dict(),
        "issues_by_kind": issues.groupby(["issue", "field"]).size().to_dict() if len(issues) else {},
    }
    site = (parts.groupby(["region", "district", "city_town", "hospital"], dropna=False)
            .agg(n=("participant_id", "size"), n_anaemic=("anaemic_derived", "sum"),
                 hb_mean=("hb_g_dl", "mean"), age_mean=("age_months", "mean"),
                 n_female=("sex", lambda s: (s == "Female").sum()))
            .reset_index().sort_values("n", ascending=False))
    small = site["n"] < MIN_CELL
    site[["n_anaemic", "hb_mean", "age_mean", "n_female"]] = site[["n_anaemic", "hb_mean", "age_mean", "n_female"]].round(2).astype(object)
    site.loc[small, ["n_anaemic", "hb_mean", "age_mean", "n_female"]] = f"suppressed (n<{MIN_CELL})"
    site.round(2).to_csv(config.TABLES / "phase1_cp_anemic_sites.csv", index=False)

    rows = [image_row(f) for f in images]
    props = pd.DataFrame(rows)
    props.to_csv(config.DATA_PROCESSED / "cp_anemic_image_properties.csv", index=False)
    dims = props.groupby(["width", "height"]).size().sort_values(ascending=False)
    summary["images"] = {
        "n": len(props), "formats": props["format"].value_counts().to_dict(),
        "modes": props["mode"].value_counts().to_dict(),
        "n_distinct_resolutions": int(len(dims)), "top_resolutions": {f"{w}x{h}": int(n) for (w, h), n in dims.head(15).items()},
        "width": props["width"].describe().round(1).to_dict(), "height": props["height"].describe().round(1).to_dict(),
        "megapixels": (props["width"] * props["height"] / 1e6).describe().round(4).to_dict(),
        "file_bytes": {**props["file_bytes"].describe().round(1).to_dict(), "median": float(props["file_bytes"].median())},
        "n_with_exif": int((props["exif_n_tags"] > 0).sum()),
        "exif_fields": dict(Counter(k for j in props["exif_json"] if j for k in json.loads(j))),
        "n_with_icc": int(props["icc_profile"].sum()),
        "icc_descriptions": props.get("icc_description", pd.Series(dtype=str)).value_counts().to_dict(),
        "png_info_keys": props["info_keys"].value_counts().to_dict(),
        "mtime_range": [props["mtime"].min(), props["mtime"].max()],
        "frac_zero_rgb": props["frac_zero_rgb"].describe().round(4).to_dict(),
        "n_images_zero_gt_10pct": int((props["frac_zero_rgb"] > 0.10).sum()),
        "n_images_zero_gt_30pct": int((props["frac_zero_rgb"] > 0.30).sum()),
        "frac_saturated_rgb": props["frac_saturated_rgb"].describe().round(4).to_dict(),
        "n_images_saturated_gt_10pct": int((props["frac_saturated_rgb"] > 0.10).sum()),
        "frac_transparent": props["frac_transparent"].describe().round(4).to_dict(),
        "n_images_any_transparent": int((props["frac_transparent"] > 0).sum()),
        "frac_border_zero": props["frac_border_zero"].describe().round(4).to_dict(),
        "n_images_border_mostly_zero": int((props["frac_border_zero"] > 0.5).sum()),
        "aspect_ratio": (props["width"] / props["height"]).describe().round(3).to_dict(),
    }
    # binned, not per-resolution: most resolutions are unique to one image
    wb = pd.cut(props["width"], [0, 100, 150, 200, 250, 300, 400, 600], right=False)
    hb_ = pd.cut(props["height"], [0, 50, 75, 100, 150, 200, 300], right=False)
    pd.crosstab(wb, hb_).rename_axis(index="width_px", columns="height_px").to_csv(
        config.TABLES / "phase1_cp_anemic_resolutions.csv")

    # mtimes (archive-preserved) by hospital: the only timestamp-like signal if EXIF is absent
    m = props.merge(parts[["participant_id", "hospital"]], on="participant_id", how="left")
    m["mdate"] = pd.to_datetime(m["mtime"]).dt.date
    mt = (m.groupby("hospital").agg(n=("mdate", "size"), first=("mdate", "min"), last=("mdate", "max"),
                                    n_distinct_dates=("mdate", "nunique")).reset_index())
    mt[["first", "last", "n_distinct_dates"]] = mt[["first", "last", "n_distinct_dates"]].astype(object)
    mt.loc[mt["n"] < MIN_CELL, ["first", "last", "n_distinct_dates"]] = f"suppressed (n<{MIN_CELL})"
    mt.to_csv(config.TABLES / "phase1_cp_anemic_mtime_by_hospital.csv", index=False)
    by_date = m.groupby("mdate").agg(n=("hospital", "size"), n_hospitals=("hospital", "nunique"))
    summary["mtime"] = {"n_distinct_dates": int(len(by_date)),
                        "dates_with_single_hospital": int((by_date["n_hospitals"] == 1).sum()),
                        "images_on_single_hospital_dates": int(by_date.loc[by_date["n_hospitals"] == 1, "n"].sum()),
                        "by_month": m.groupby(pd.to_datetime(m["mtime"]).dt.strftime("%Y-%m")).size().to_dict()}

    # Task 7: exact + perceptual duplicates
    sha_dups = props[props.duplicated("sha256", keep=False)].groupby("sha256")["participant_id"].apply(list)
    h = np.array([int(x, 16) for x in props["dhash"]], dtype=np.uint64)
    x = h[:, None] ^ h[None, :]
    ham = np.unpackbits(x.view(np.uint8).reshape(len(h), len(h), 8), axis=-1).sum(-1)
    iu = np.triu_indices(len(h), 1)
    d = ham[iu]
    lab = props.merge(parts[["participant_id", "hospital", "anaemic_derived", "hb_g_dl", "age_months", "sex"]],
                      on="participant_id", how="left")
    near = []
    for i, j in zip(*iu):
        if ham[i, j] < NEAR_DUP_BITS:
            a, b = lab.iloc[i], lab.iloc[j]
            near.append({"id_a": a["participant_id"], "id_b": b["participant_id"], "hamming": int(ham[i, j]),
                         "same_hospital": a["hospital"] == b["hospital"],
                         "same_label": a["anaemic_derived"] == b["anaemic_derived"],
                         "same_hb_age_sex": (a["hb_g_dl"], a["age_months"], a["sex"]) == (b["hb_g_dl"], b["age_months"], b["sex"]),
                         "same_resolution": (a["width"], a["height"]) == (b["width"], b["height"]),
                         "sha_equal": a["sha256"] == b["sha256"]})
    near = pd.DataFrame(near, columns=["id_a", "id_b", "hamming", "same_hospital", "same_label",
                                       "same_hb_age_sex", "same_resolution", "sha_equal"])
    near.to_csv(config.DATA_PROCESSED / "cp_anemic_near_duplicates.csv", index=False)
    hist = np.bincount(d, minlength=65)
    pd.DataFrame({"hamming_bits": range(65), "n_pairs": hist}).to_csv(
        config.TABLES / "phase1_cp_anemic_dhash_hamming_hist.csv", index=False)
    summary["duplicates"] = {
        "n_pairs": int(len(d)), "sha256_duplicate_groups": len(sha_dups),
        "sha256_group_sizes": sha_dups.map(len).value_counts().sort_index().to_dict(),
        "distinct_pixel_images": int(props["pixel_sha256"].nunique()),
        "hamming": {"min": int(d.min()), "p01": float(np.percentile(d, 1)), "p05": float(np.percentile(d, 5)),
                    "median": float(np.median(d)), "mean": round(float(d.mean()), 2), "max": int(d.max())},
        "pairs_lt_threshold": int(len(near)),
        "pairs_by_distance": near["hamming"].value_counts().sort_index().to_dict(),
        "n_images_in_near_pairs": int(len(set(near["id_a"]) | set(near["id_b"]))),
        "near_same_hospital": int(near["same_hospital"].sum()), "near_same_label": int(near["same_label"].sum()),
        "near_same_hb_age_sex": int(near["same_hb_age_sex"].sum()),
        "near_same_resolution": int(near["same_resolution"].sum()),
    }

    # figures: aggregate (vector, tracked) and imagery (private png)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    ax[0].bar(range(65), hist, color="#4c72b0", width=1)
    ax[0].axvline(NEAR_DUP_BITS - 0.5, color="#c44e52", ls="--", lw=1, label=f"< {NEAR_DUP_BITS} bits")
    ax[0].set(xlabel="dHash Hamming distance (bits)", ylabel="image pairs", title=f"All {len(d):,} pairs")
    ax[0].legend(frameon=False)
    ax[1].scatter(props["width"], props["height"], s=6, alpha=0.5, color="#4c72b0")
    ax[1].set(xlabel="width (px)", ylabel="height (px)", title=f"{len(dims)} distinct resolutions, n={len(props)}")
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save_figure(fig, "phase1_cp_anemic_hamming_and_resolution", contains_imagery=False)
    plt.close(fig)

    sample = rng.choice(len(images), size=12, replace=False)
    fig, axes = plt.subplots(3, 4, figsize=(12, 9))
    for a, k in zip(axes.flat, sample):
        with Image.open(images[k]) as im:
            a.imshow(np.asarray(im.convert("RGBA")))
            a.set_title(f"{images[k].stem}  {im.width}x{im.height}", fontsize=8)
        a.set_facecolor("#ff00ff")  # magenta behind transparent pixels makes background removal visible
        a.set_xticks([]); a.set_yticks([])
    fig.tight_layout()
    save_figure(fig, "phase1_cp_anemic_montage_seed42", contains_imagery=True)
    plt.close(fig)

    text = json.dumps(jsonable(summary), indent=1, default=str)
    (config.LOGS / "phase1_audit_summary.json").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
