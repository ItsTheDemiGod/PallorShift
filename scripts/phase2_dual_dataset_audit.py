"""Phase 2: integrity audit of Eyes-Defy-Anemia and Girija et al. (IEEE DataPort), harmonisation measurements,
participant tables and participant-grouped splits. NO feature extraction, NO models.

data/raw is read only (a (path, size, mtime) fingerprint is asserted identical before and after).
Private (git-ignored) outputs, participant- or image-level:
  data/interim/phase2_sha256_manifest_<ds>.csv             every file, incl. the original archives if passed
  data/processed/phase2_image_properties_<ds>.csv          one row per file
  data/processed/<ds>_participants.csv, <ds>_issues.csv, combined_participants.csv, splits/<ds>_folds.csv
  results/figures_private/phase2_montage_<ds>.png          contains_imagery=True (never viewed in a Claude session)
Tracked outputs are aggregate only, cells < MIN_CELL suppressed: results/tables/phase2_*.csv, logs/phase2_audit_summary.json
Usage: python scripts/phase2_dual_dataset_audit.py [--archives PATH ...] [--n-jobs N]
"""
import hashlib
import json
import os
import re
import sys
import warnings
from io import BytesIO
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, [str(SRC), os.environ.get("PYTHONPATH")]))

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from PIL import Image, ImageOps

from pallorshift import config
from pallorshift.data.hb_audit import describe_hb, granularity, near_threshold

warnings.filterwarnings("ignore")
Image.MAX_IMAGE_PIXELS = None
SEED, MIN = config.RANDOM_SEED, config.MIN_CELL
ROOTS = {"eyes_defy": config.DATA_RAW / "eyes_defy", "girija": config.DATA_RAW / "girija"}
SPLITS = config.DATA_PROCESSED / "splits"
IMG_EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp", ".heic"}
# IJG standard luminance quantisation table (quality 50); quality estimated from the ratio of table sums
IJG_LUMA_SUM = sum([16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56,
                    14, 17, 22, 29, 51, 87, 80, 62, 18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113,
                    92, 49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99])
EXIF = {"make": 271, "model": 272, "software": 305, "datetime": 306, "orientation": 274}
EXIF_SUB = {"exposure_time": 33434, "iso": 34855, "datetime_original": 36867, "flash": 37385, "white_balance": 41987,
            "focal_length": 37386}


# ---------------------------------------------------------------- file-level helpers
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fingerprint(root: Path) -> list:
    return sorted((str(p.relative_to(root)), p.stat().st_size, p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file())


def is_junk(rel: Path) -> bool:
    return "__MACOSX" in rel.parts or rel.name == ".DS_Store" or rel.name.startswith("._")


def classify(ds: str, rel: Path) -> dict:
    """Participant, body site and role of one file, from the documented folder layout."""
    p = rel.parts
    if is_junk(rel):
        return {"role": "os_metadata"}
    if ds == "eyes_defy":
        if rel.suffix.lower() not in IMG_EXT or len(p) < 4:
            return {"role": "document"}
        n = rel.name.lower()
        role = ("mask_forniceal_palpebral" if n.endswith("_forniceal_palpebral.png") else "mask_forniceal"
                if n.endswith("_forniceal.png") else "mask_palpebral" if n.endswith("_palpebral.png") else
                "photo" if rel.suffix.lower() == ".jpg" else "other_image")
        return {"role": role, "participant": f"ED-{p[1]}-{p[2]}", "cohort": p[1], "site": "conjunctiva",
                "view": "eye", "folder_class": ""}
    if rel.suffix.lower() not in IMG_EXT:
        return {"role": "document"}
    site = {"Eye": "conjunctiva", "Palm": "palm", "Nail Beds": "nail_bed"}[p[1]]
    view = p[3].split("_")[0].split(" ")[0].lower() if site != "nail_bed" else f"finger_{p[3]}"
    return {"role": "photo", "participant": f"GI-{rel.stem}", "cohort": "Faridabad", "site": site, "view": view,
            "folder_class": p[2], "folder_name": p[3]}


def dhash_variants(gray72: np.ndarray) -> np.ndarray:
    """64-bit difference hash of the 8 dihedral transforms (rot 0/90/180/270 x horizontal flip)."""
    out = []
    for flip in (False, True):
        g = np.fliplr(gray72) if flip else gray72
        for k in range(4):
            t = np.ascontiguousarray(np.rot90(g, k))
            s = np.asarray(Image.fromarray(t).resize((9, 8), Image.BOX), dtype=np.int16)
            bits = (s[:, 1:] > s[:, :-1]).ravel()
            out.append(np.uint64(int("".join("1" if b else "0" for b in bits), 2)))
    return np.array(out, dtype=np.uint64)


def blockiness(gray: np.ndarray) -> float:
    """Mean |gradient| across 8-px block boundaries / elsewhere (1 = no JPEG blocking), both axes."""
    r = []
    for a in (gray, gray.T):
        d = np.abs(np.diff(a, axis=1))
        idx = np.arange(d.shape[1])
        b = (idx + 1) % 8 == 0
        r.append(d[:, b].mean() / max(d[:, ~b].mean(), 1e-9))
    return float(np.mean(r))


def open_tolerant(raw: bytes) -> tuple[Image.Image, str]:
    """Strict decode first; on failure retry with Pillow skipping CRC checks on ANCILLARY chunks only (the Eyes-Defy
    masks carry an iCCP colour-profile chunk with a bad CRC; their pixel data are intact). Returns (image, defect)."""
    from PIL import ImageFile
    try:
        im = Image.open(BytesIO(raw))
        im.load()
        return im, ""
    except Exception as e:
        first = type(e).__name__
    ImageFile.LOAD_TRUNCATED_IMAGES = True
    try:
        im = Image.open(BytesIO(raw))
        im.load()
    finally:
        ImageFile.LOAD_TRUNCATED_IMAGES = False
    if im.format == "PNG":  # make sure the image data were complete, not just tolerated
        assert raw.endswith(bytes.fromhex("49454e44ae426082")), "truncated PNG (no IEND chunk)"
    return im, f"strict decode failed ({first}); decoded ignoring ancillary-chunk CRC"


def image_row(path: Path, rel: Path) -> tuple[dict, np.ndarray | None, np.ndarray | None]:
    raw = path.read_bytes()
    row = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "magic": raw[:4].hex()}
    try:
        im, defect = open_tolerant(raw)
    except Exception as e:  # recorded, never fatal: the 2026-12-08 first run died on one such file
        return {**row, "readable": False, "error": type(e).__name__, "decode_defect": ""}, None, None
    row.update({"readable": True, "decode_defect": defect, "format": im.format, "width": im.width, "height": im.height, "mode": im.mode,
                "n_frames": getattr(im, "n_frames", 1), "icc_profile": bool(im.info.get("icc_profile")),
                "dpi": str(im.info.get("dpi", "")), "progressive": bool(im.info.get("progressive", False))})
    if im.format == "JPEG":
        q = getattr(im, "quantization", None) or {}
        if 0 in q:
            s = sum(q[0]) / IJG_LUMA_SUM * 100
            row["jpeg_quality_est"] = round((200 - s) / 2 if s <= 100 else 5000 / s, 1)
        row["n_quant_tables"] = len(q)
        try:
            from PIL import JpegImagePlugin
            row["chroma_subsampling"] = {0: "4:4:4", 1: "4:2:2", 2: "4:2:0"}.get(JpegImagePlugin.get_sampling(im), "other")
        except Exception:
            row["chroma_subsampling"] = "unknown"
    ex = im.getexif()
    sub = ex.get_ifd(0x8769) if ex else {}
    row["exif_n_tags"] = len(ex) + len(sub)
    for k, t in EXIF.items():
        row[f"exif_{k}"] = str(ex.get(t, "")).strip("\x00 ")
    for k, t in EXIF_SUB.items():
        row[f"exif_{k}"] = str(sub.get(t, "")).strip("\x00 ")
    a = np.asarray(im)
    row["bit_depth"] = int(a.dtype.itemsize * 8) if im.mode not in ("I;16", "I") else 16
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        alpha = np.asarray(im.convert("RGBA"))[..., 3]
        row.update(has_alpha=True, frac_transparent=float((alpha == 0).mean()))
    else:
        row.update(has_alpha=False, frac_transparent=0.0)
    rgb = np.asarray(im.convert("RGB"))
    row["frac_saturated_all"] = float((rgb == 255).all(-1).mean())  # pure white
    row["frac_clipped_any"] = float((rgb == 255).any(-1).mean())
    row["frac_black_all"] = float((rgb == 0).all(-1).mean())
    vals, cnt = np.unique(rgb.reshape(-1, 3)[:: max(1, rgb.shape[0] * rgb.shape[1] // 200000)], axis=0, return_counts=True)
    row["mode_colour"] = "-".join(map(str, vals[cnt.argmax()]))
    row["frac_mode_colour"] = float(cnt.max() / cnt.sum())
    m = rgb.reshape(-1, 3).mean(0)
    row.update(mean_r=m[0], mean_g=m[1], mean_b=m[2], r_chroma=m[0] / max(m.sum(), 1e-9))
    gray = np.asarray(im.convert("L"), dtype=np.float32)
    row["blockiness"] = blockiness(gray) if im.format == "JPEG" else np.nan
    small = np.asarray(im.convert("L").resize((512, max(1, round(512 * im.height / im.width)))), dtype=np.float32)
    lap = small[1:-1, 1:-1] * 4 - small[:-2, 1:-1] - small[2:, 1:-1] - small[1:-1, :-2] - small[1:-1, 2:]
    row["laplacian_var_512"] = float(lap.var())
    g72 = np.asarray(im.convert("L").resize((72, 72), Image.BOX))
    thumb = np.asarray(im.convert("L").resize((32, 32), Image.BOX), dtype=np.uint8)
    return row, dhash_variants(g72), thumb


# ---------------------------------------------------------------- duplicates
def near_duplicates(meta: pd.DataFrame, H: np.ndarray, T: np.ndarray, max_ham: int = 6) -> pd.DataFrame:
    """All pairs (i < j) whose identity dHash is within max_ham bits of ANY dihedral transform of j; confirmed by the
    Pearson correlation of 32x32 grey thumbnails under the best transform."""
    n = len(H)
    ident = H[:, 0]
    rows = []
    for s in range(0, n, 64):
        x = ident[s:s + 64, None, None] ^ H[None, :, :]  # (chunk, n, 8)
        ham = np.bitwise_count(x).astype(np.int16)
        best = ham.min(-1)
        ii, jj = np.nonzero(best <= max_ham)
        for i, j in zip(ii + s, jj):
            if j > i:
                rows.append((i, j, int(best[i - s, j]), int(ham[i - s, j].argmin())))
    out = []
    for i, j, h, k in rows:
        tj = T[j].astype(np.float32)
        tj = np.rot90(np.fliplr(tj) if k >= 4 else tj, k % 4)  # i matched transform k of j: apply it to j
        a, b = T[i].astype(np.float32).ravel(), tj.ravel()
        r = float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else np.nan
        out.append({"i": i, "j": j, "hamming": h, "transform_k": k, "thumb_corr": r})
    d = pd.DataFrame(out, columns=["i", "j", "hamming", "transform_k", "thumb_corr"])
    for c in ("participant", "site", "path", "sha256"):
        d[f"{c}_i"] = meta[c].to_numpy()[d.i] if len(d) else []
        d[f"{c}_j"] = meta[c].to_numpy()[d.j] if len(d) else []
    return d


# ---------------------------------------------------------------- labels
def load_labels(ds: str) -> tuple[pd.DataFrame, list]:
    """Participant label table straight from the supplied files (no imputation), plus the issues found while parsing."""
    issues = []
    if ds == "eyes_defy":
        frames = []
        for country in ("India", "Italy"):
            t = pd.read_excel(ROOTS[ds] / "dataset anemia" / country / f"{country}.xlsx", dtype=str)
            t.columns = [c.strip() for c in t.columns]
            raw = t["Hgb"].str.strip()
            hb = pd.to_numeric(raw.str.replace(",", ".", regex=False), errors="coerce")
            for i, r in t.iterrows():
                pid = f"ED-{country}-{int(r['Number'])}"
                if pd.notna(raw[i]) and "," in raw[i]:
                    issues.append((pid, "malformed_entry", "Hgb uses a decimal comma (parsed as a decimal point)"))
                if pd.isna(hb[i]):
                    issues.append((pid, "missing_value", f"Hgb not numeric/missing (raw shape {re.sub(r'[0-9]', '9', str(raw[i]))})"))
                if isinstance(r.get("Note"), str) and r["Note"].strip():
                    issues.append((pid, "note", f"Note column: {r['Note'].strip()}"))
                for c in [c for c in t.columns if c.startswith("Unnamed")]:
                    v = r[c]
                    if isinstance(v, str) and v.strip():
                        txt = "ELIMINATO (Italian: 'eliminated')" if v.strip() == "ELIMINATO" else \
                            "annotator attribution note (contains a personal name; not reproduced)" if "Michele" in v else "blank-string cell"
                        issues.append((pid, "unlabelled_column", f"{c}: {txt}"))
            frames.append(pd.DataFrame({"participant": [f"ED-{country}-{int(x)}" for x in t["Number"]],
                                        "cohort": country, "hb_g_dl": hb, "sex": t["Gender"].str.strip(),
                                        "age_years": pd.to_numeric(t["Age"], errors="coerce"),
                                        "supplied_label": pd.NA, "note": t["Note"].fillna("")}))
        lab = pd.concat(frames, ignore_index=True)
    else:
        t = pd.read_csv(ROOTS[ds] / "Dataset" / "Patient_Info.csv", dtype=str)
        hb = pd.to_numeric(t["HbValue"], errors="coerce")
        lab = pd.DataFrame({"participant": "GI-" + t["id"].str.strip(), "cohort": "Faridabad", "hb_g_dl": hb,
                            "sex": pd.NA, "age_years": np.nan, "supplied_label": t.iloc[:, 2].str.strip(), "note": ""})
        for pid, v in zip(lab.participant, t["HbValue"]):
            if isinstance(v, str) and len(v.split(".")[-1]) > 1 and "." in v:
                issues.append((pid, "malformed_entry", "HbValue has 2 decimals (all others 0-1)"))
    for p in lab.participant[lab.participant.duplicated(keep=False)]:
        issues.append((p, "duplicate_identifier", "participant ID appears more than once"))
    return lab, issues


def who_label(hb, sex):
    """WHO adult non-pregnant cutoffs: women < 12.0, men < 13.0. NaN if Hb or sex unknown."""
    cut = sex.map({"F": 12.0, "M": 13.0}).astype(float)
    y = (hb < cut).astype("float")
    return y.where(hb.notna() & cut.notna())


def sup(n):
    return n if n >= MIN else f"<{MIN}"


# ---------------------------------------------------------------- harmonisation experiment
def colour_stats(rgb: np.ndarray) -> dict:
    from skimage.color import rgb2lab
    lab = rgb2lab(rgb[::4, ::4] / 255.0)
    m = rgb.reshape(-1, 3).mean(0)
    return {"mean_r": m[0], "mean_g": m[1], "mean_b": m[2], "r_chroma": m[0] / m.sum(), "lab_L": lab[..., 0].mean(),
            "lab_a": lab[..., 1].mean(), "lab_b": lab[..., 2].mean()}


def recompress_effect(path: Path, quality: int, size: tuple | None) -> dict:
    im = Image.open(path).convert("RGB")
    base = colour_stats(np.asarray(im))
    out = {}
    for tag, (q, sz) in {"recompress": (quality, None), "resample": (None, size), "both": (quality, size)}.items():
        x = im.resize(sz, Image.LANCZOS) if sz else im
        if q:
            b = BytesIO()
            x.save(b, "JPEG", quality=int(q), subsampling=2)
            x = Image.open(b).convert("RGB")
        st = colour_stats(np.asarray(x))
        out.update({f"{tag}_d_{k}": st[k] - base[k] for k in st})
    return {**{f"base_{k}": v for k, v in base.items()}, **out}


# ---------------------------------------------------------------- mask audit (Eyes-Defy)
def mask_row(folder: Path) -> list[dict]:
    photos = [p for p in folder.iterdir() if p.suffix.lower() == ".jpg" and not p.name.startswith("._")]
    rows = []
    if len(photos) != 1:
        return [{"folder": str(folder), "error": f"{len(photos)} photos"}]
    ph = Image.open(photos[0])
    ph = ImageOps.exif_transpose(ph).convert("L")
    for m in sorted(folder.glob("*.png")):
        if m.name.startswith("._"):
            continue
        kind = "forniceal_palpebral" if m.stem.endswith("forniceal_palpebral") else "forniceal" if m.stem.endswith(
            "forniceal") else "palpebral"
        mi, _ = open_tolerant(m.read_bytes())
        a = np.asarray(mi.convert("RGB")).astype(np.int16)
        alpha0 = np.asarray(mi.convert("RGBA"))[..., 3] == 0
        bg = alpha0 if alpha0.any() else (a == 0).all(-1) | (a == 255).all(-1)  # transparent, else black/white
        fg = ~bg
        r = {"participant": f"ED-{folder.parent.name}-{folder.name}", "kind": kind, "mask_w": mi.width,
             "mask_h": mi.height, "mask_mode": mi.mode, "photo_w": ph.width, "photo_h": ph.height,
             "frac_transparent_bg": float(alpha0.mean()), "bg_rule": "alpha" if alpha0.any() else "black_or_white",
             "frac_black_bg": float((a == 0).all(-1).mean()), "frac_white_bg": float((a == 255).all(-1).mean()),
             "mask_area_frac": float(fg.mean())}
        g = np.asarray(ph.resize((mi.width, mi.height), Image.BILINEAR), dtype=np.float32)
        mg = np.asarray(mi.convert("L"), dtype=np.float32)
        if fg.sum() > 100:
            r["align_mae"] = float(np.abs(g[fg] - mg[fg]).mean())
            r["align_corr"] = float(np.corrcoef(g[fg], mg[fg])[0, 1])
            sh = np.roll(g, (40, 40), axis=(0, 1))  # control: same mask on a displaced photo
            r["control_mae_shift40"] = float(np.abs(sh[fg] - mg[fg]).mean())
            r["exact_pixel_frac"] = float((np.abs(g[fg] - mg[fg]) < 1).mean())
        rows.append(r)
    return rows


# ---------------------------------------------------------------- main
def main():
    n_jobs = min(8, int(sys.argv[sys.argv.index("--n-jobs") + 1]) if "--n-jobs" in sys.argv else 8)
    archives = []
    if "--archives" in sys.argv:
        archives = [Path(a) for a in sys.argv[sys.argv.index("--archives") + 1:] if not a.startswith("--")]
    config.ensure_dirs()
    SPLITS.mkdir(parents=True, exist_ok=True)
    fp_before = {ds: fingerprint(r) for ds, r in ROOTS.items()}
    summary, tables = {"date": "2026-12-08", "seed": SEED}, {}
    rng = np.random.default_rng(SEED)
    all_props = {}
    labels = {}

    for ds, root in ROOTS.items():
        S = summary[ds] = {"local_path": str(root.relative_to(config.PROJECT_ROOT)).replace("\\", "/")}
        files = sorted(p for p in root.rglob("*") if p.is_file())
        if os.environ.get("PHASE2_SMOKE"):  # smoke test only: every 40th file, outputs not for use
            files = files[::40]
        rels = [p.relative_to(root) for p in files]
        # ---- A. manifest
        man = pd.DataFrame({"path": [str(r).replace("\\", "/") for r in rels], "bytes": [p.stat().st_size for p in files]})
        man["sha256"] = Parallel(n_jobs=n_jobs)(delayed(sha256)(p) for p in files)
        arc = [a for a in archives if (ds == "eyes_defy") == (a.suffix.lower() == ".zip")]
        for a in arc:
            man.loc[len(man)] = [f"ARCHIVE/{a.name}", a.stat().st_size, sha256(a)]
            S.setdefault("archives", []).append({"name": a.name, "bytes": a.stat().st_size, "sha256": man.sha256.iloc[-1]})
        mpath = config.DATA_INTERIM / f"phase2_sha256_manifest_{ds}.csv"
        man.to_csv(mpath, index=False, lineterminator="\n")
        S["manifest_rows"], S["manifest_sha256"] = len(man), sha256(mpath)
        # ---- B. inventory (structure only)
        cls = [classify(ds, r) for r in rels]
        inv = pd.DataFrame({"rel": rels, "ext": [r.suffix.lower() or "(none)" for r in rels],
                            "dir": [str(r.parent).replace("\\", "/") for r in rels],
                            "bytes": man.bytes[:len(rels)], "role": [c["role"] for c in cls]})
        S["n_files"], S["total_bytes"] = len(files), int(inv.bytes.sum())
        S["ext_counts_all"] = inv.ext.value_counts().to_dict()
        S["ext_counts_excluding_os_metadata"] = inv[inv.role != "os_metadata"].ext.value_counts().to_dict()
        S["role_counts"] = inv.role.value_counts().to_dict()
        # directory tree, numbered participant folders collapsed into a pattern
        tree = inv.assign(d=inv.dir.str.replace(r"/\d+(?=/|$)", "/<n>", regex=True) if ds == "eyes_defy" else inv.dir)
        tables[f"inventory_{ds}"] = (tree.groupby(["d", "role", "ext"]).agg(files=("bytes", "size"), bytes=("bytes", "sum"),
                                                                            n_dirs=("dir", "nunique")).reset_index()
                                     .rename(columns={"d": "directory_pattern"}))
        # ---- E/I/H. per-image properties
        img_idx = [i for i, c in enumerate(cls) if c["role"] not in ("os_metadata", "document")]
        res = Parallel(n_jobs=n_jobs, batch_size=16)(delayed(image_row)(files[i], rels[i]) for i in img_idx)
        props = pd.DataFrame([{**cls[i], "path": str(rels[i]).replace("\\", "/"), **r} for i, (r, _, _) in zip(img_idx, res)])
        ok = props.readable.to_numpy()
        H = np.stack([h for (_, h, _), o in zip(res, ok) if o])
        T = np.stack([t for (_, _, t), o in zip(res, ok) if o])
        props.to_csv(config.DATA_PROCESSED / f"phase2_image_properties_{ds}.csv", index=False)
        all_props[ds] = props
        S["n_unreadable"] = int((~ok).sum())
        S["decode_defects"] = props.reindex(columns=["role", "decode_defect"]).loc[ok & (props.decode_defect.fillna("") != "")].value_counts().reset_index().to_dict("records")
        S["unreadable"] = props.reindex(columns=["role", "site", "error", "magic"]).loc[~ok].value_counts(dropna=False).reset_index().to_dict("records")
        # image reality, per role x site (x folder class for Girija: the crop/conjunctiva naming differs by class)
        rd = props[ok].copy()
        rd["wxh"] = rd.width.astype(int).astype(str) + "x" + rd.height.astype(int).astype(str)
        grp = ["role", "site", "folder_class", "folder_name"] if ds == "girija" else ["role", "cohort"]
        rd["folder_name"] = rd.get("folder_name", "").where(rd.get("site", "") != "nail_bed", "finger_k") if ds == "girija" else ""
        agg = rd.groupby(grp).agg(
            n=("path", "size"), n_distinct_resolutions=("wxh", "nunique"), top_resolution=("wxh", lambda s: s.mode().iat[0]),
            top_resolution_share=("wxh", lambda s: s.value_counts(normalize=True).iat[0]),
            width_median=("width", "median"), height_median=("height", "median"),
            width_min=("width", "min"), width_max=("width", "max"), height_min=("height", "min"), height_max=("height", "max"),
            modes=("mode", lambda s: ";".join(sorted(s.unique()))), formats=("format", lambda s: ";".join(sorted(s.unique()))),
            has_alpha=("has_alpha", "sum"), frac_transparent_mean=("frac_transparent", "mean"),
            frac_saturated_mean=("frac_saturated_all", "mean"), frac_saturated_max=("frac_saturated_all", "max"),
            frac_clipped_any_mean=("frac_clipped_any", "mean"), frac_black_mean=("frac_black_all", "mean"),
            frac_black_median=("frac_black_all", "median"), frac_black_max=("frac_black_all", "max"),
            frac_mode_colour_median=("frac_mode_colour", "median"),
            jpeg_quality_median=("jpeg_quality_est", "median") if "jpeg_quality_est" in rd else ("width", lambda s: np.nan),
            jpeg_quality_min=("jpeg_quality_est", "min") if "jpeg_quality_est" in rd else ("width", lambda s: np.nan),
            jpeg_quality_max=("jpeg_quality_est", "max") if "jpeg_quality_est" in rd else ("width", lambda s: np.nan),
            subsampling=("chroma_subsampling", lambda s: ";".join(sorted(s.dropna().astype(str).unique()))) if "chroma_subsampling" in rd else ("width", lambda s: ""),
            icc_profile=("icc_profile", "sum"), progressive=("progressive", "sum"),
            blockiness_median=("blockiness", "median"), laplacian_var_median=("laplacian_var_512", "median"),
            bytes_median=("bytes", "median"), exif_any=("exif_n_tags", lambda s: int((s > 0).sum())),
        ).reset_index()
        tables[f"image_reality_{ds}"] = agg
        # EXIF / acquisition
        ex = {}
        for c in [c for c in rd.columns if c.startswith("exif_") and c != "exif_n_tags"]:
            v = rd[c].fillna("").astype(str)
            ex[c] = {"n_present": int((v != "").sum())}
            if c in ("exif_make", "exif_model", "exif_software", "exif_white_balance", "exif_flash", "exif_orientation"):
                vc = v[v != ""].value_counts()
                ex[c]["values"] = {k: sup(int(n)) for k, n in vc.items()}
        S["exif"] = ex
        # ---- H. duplicates
        okp = rd.reset_index(drop=True)
        dup = okp[okp.sha256.duplicated(keep=False)].groupby("sha256")
        S["exact_duplicate_groups"] = int(dup.ngroups)
        S["exact_duplicate_files"] = int(sum(len(g) for _, g in dup))
        S["exact_duplicate_groups_cross_participant"] = int(sum(g.participant.nunique() > 1 for _, g in dup))
        S["exact_duplicate_groups_by_roles"] = pd.Series([";".join(sorted(g.role.unique())) for _, g in dup]).value_counts().to_dict()
        nd = near_duplicates(okp, H, T)
        nd.to_csv(config.DATA_PROCESSED / f"phase2_near_duplicates_{ds}.csv", index=False)
        lab, issues = load_labels(ds)
        labels[ds] = (lab, issues)
        hbmap = dict(zip(lab.participant, lab.hb_g_dl))
        nd["cross_participant"] = nd.participant_i != nd.participant_j
        nd["same_site"] = nd.site_i == nd.site_j
        nd["exact"] = nd.sha256_i == nd.sha256_j
        nd["hb_differs"] = [hbmap.get(a) != hbmap.get(b) for a, b in zip(nd.participant_i, nd.participant_j)]
        nd["confirmed"] = nd.thumb_corr >= 0.95
        nd["photo_pair"] = [("mask" not in a) and ("mask" not in b) for a, b in
                            zip(okp.role.to_numpy()[nd.i], okp.role.to_numpy()[nd.j])] if len(nd) else []
        t = nd[nd.photo_pair] if len(nd) else nd
        S["near_duplicates"] = {
            "method": "64-bit dHash on 72x72 grey, min Hamming over 8 dihedral transforms <= 6; confirmed if 32x32 thumbnail r >= 0.95",
            "candidate_pairs_photo": int(len(t)),
            "by_hamming": {str(k): int(v) for k, v in t.hamming.value_counts().sort_index().items()} if len(t) else {},
            "confirmed_pairs_photo": int(t.confirmed.sum()) if len(t) else 0,
            "confirmed_same_participant": int((t.confirmed & ~t.cross_participant).sum()) if len(t) else 0,
            "confirmed_cross_participant": int((t.confirmed & t.cross_participant).sum()) if len(t) else 0,
            "confirmed_cross_participant_hb_differs": int((t.confirmed & t.cross_participant & t.hb_differs).sum()) if len(t) else 0,
            "confirmed_cross_participant_by_site_pair": (t[t.confirmed & t.cross_participant].assign(sp=lambda d: d.site_i + "|" + d.site_j)
                                                         .sp.value_counts().to_dict()) if len(t) else {},
            "confirmed_cross_participant_transform": (t[t.confirmed & t.cross_participant].transform_k.value_counts().to_dict()) if len(t) else {},
            "cross_participant_candidates_any_corr": int(t.cross_participant.sum()) if len(t) else 0,
            "participants_in_confirmed_cross_pairs": int(pd.concat([t[t.confirmed & t.cross_participant].participant_i,
                                                                    t[t.confirmed & t.cross_participant].participant_j]).nunique()) if len(t) else 0,
        }
        # within-participant identity of left/right or finger views (exact)
        S["same_participant_exact_duplicate_pairs"] = int(sum(len(g) - 1 for _, g in dup if g.participant.nunique() == 1))

        # ---- G. images per participant (photos)
        ph = rd[rd.role == "photo"]
        ipp = ph.groupby(["site", "participant"]).size().rename("k").reset_index()
        tables[f"images_per_participant_{ds}"] = (ipp.groupby(["site", "k"]).size().rename("participants").reset_index()
                                                  .assign(participants=lambda d: d.participants.map(sup)))
        if ds == "girija":
            vv = ph.groupby(["site", "view"]).participant.nunique().rename("participants").reset_index()
            tables["views_per_site_girija"] = vv
        # ---- J/K. labels (participant level)
        lab = lab.copy()
        S["label_rows"], S["label_unique_ids"] = len(lab), int(lab.participant.nunique())
        S["participants_with_images"] = int(ph.participant.nunique())
        S["label_ids_without_images"] = int((~lab.participant.isin(ph.participant)).sum())
        S["image_participants_without_label_row"] = int((~ph.participant.drop_duplicates().isin(lab.participant)).sum())
        hb = lab.hb_g_dl.dropna()
        S["hb"] = describe_hb(hb)
        S["hb_granularity"] = granularity(hb)
        S["hb_frac_whole_number"] = float((np.round(hb * 10) % 10 == 0).mean())
        S["hb_missing"] = int(lab.hb_g_dl.isna().sum())
        S["prevalence"] = {}
        for cut in (12.0, 12.5, 13.0):
            S["prevalence"][f"hb_lt_{cut}"] = {"n_anaemic": int((hb < cut).sum()), "n": int(len(hb)), "prev": float((hb < cut).mean())}
            S.setdefault("near_cutoff", {})[f"{cut}"] = near_threshold(hb, cut, 0.5)
        if ds == "eyes_defy":
            y = who_label(lab.hb_g_dl, lab.sex)
            S["prevalence"]["who_sex_specific"] = {"n_anaemic": int(y.sum()), "n": int(y.notna().sum()), "prev": float(y.mean())}
            cut = lab.sex.map({"F": 12.0, "M": 13.0}).astype(float)
            d = (lab.hb_g_dl - cut).abs()
            S["near_cutoff"]["who_sex_specific"] = {"total": int((d <= 0.5 + 1e-9).sum()), "below": int(((lab.hb_g_dl < cut) & (d <= 0.5 + 1e-9)).sum()),
                                                    "frac": float((d <= 0.5 + 1e-9).sum() / y.notna().sum())}
            lab["age_band"] = pd.cut(lab.age_years, [17, 29, 44, 59, 74, 120], labels=["18-29", "30-44", "45-59", "60-74", "75+"])
            rows = []
            for keys, g in lab.groupby(["cohort", "sex", "age_band"], observed=False):
                n, gh = len(g), g.hb_g_dl.dropna()
                yy = who_label(g.hb_g_dl, g.sex).dropna()
                rows.append({"cohort": keys[0], "sex": keys[1], "age_band": keys[2], "n": sup(n),
                             "hb_mean": round(gh.mean(), 2) if len(gh) >= MIN else "suppressed",
                             "who_anaemic": sup(int(yy.sum())) if len(yy) >= MIN else "suppressed"})
            tables["label_by_sex_age_eyes_defy"] = pd.DataFrame(rows)
            for c, g in lab.groupby("cohort"):
                yy = who_label(g.hb_g_dl, g.sex).dropna()
                S.setdefault("by_cohort", {})[c] = {"n": len(g), "hb": describe_hb(g.hb_g_dl.dropna()), "female": int((g.sex == "F").sum()),
                                                    "male": int((g.sex == "M").sum()), "who_anaemic": int(yy.sum()), "who_prev": float(yy.mean()),
                                                    "age": describe_hb(g.age_years.dropna())}
            S["age"] = describe_hb(lab.age_years.dropna())
            S["sex_counts"] = lab.sex.value_counts().to_dict()
        else:
            sl = lab.supplied_label
            S["supplied_label_counts"] = sl.value_counts().to_dict()
            S["supplied_vs_hb_lt_12"] = pd.crosstab(sl, lab.hb_g_dl < 12).rename(columns=str).to_dict()
            S["supplied_vs_hb_lt_12_5"] = pd.crosstab(sl, lab.hb_g_dl < 12.5).rename(columns=str).to_dict()
            S["supplied_anaemia_rule"] = {"max_hb_labelled_anemia": float(lab.hb_g_dl[sl == "Anemia"].max()),
                                          "min_hb_labelled_non_anemia": float(lab.hb_g_dl[sl == "Non-Anemia"].min())}
            S["hb_distinct_values"] = int(hb.nunique())
            S["sex_counts"], S["age"] = "not recorded", "not recorded"
            # class-correlated technical properties: can the file format alone predict the label?
            from sklearn.metrics import roc_auc_score
            yy = (ph.folder_class == "Anemia").astype(int)
            fl = {}
            for site, g in ph.assign(y=yy).groupby("site"):
                fl[site] = {}
                for c in ("width", "height", "bytes", "jpeg_quality_est", "frac_black_all", "frac_mode_colour", "laplacian_var_512", "blockiness"):
                    x = pd.to_numeric(g[c], errors="coerce")
                    m = x.notna()
                    if m.sum() > 2 * MIN and g.y[m].nunique() == 2:
                        a = roc_auc_score(g.y[m], x[m])
                        fl[site][c] = round(max(a, 1 - a), 3)
            S["label_auroc_of_technical_property_by_site"] = fl
            tables["girija_technical_by_class"] = (ph.groupby(["site", "folder_class"]).agg(
                n=("path", "size"), width_median=("width", "median"), height_median=("height", "median"),
                n_resolutions=("width", lambda s: (ph.loc[s.index].width.astype(str) + "x" + ph.loc[s.index].height.astype(str)).nunique()),
                bytes_median=("bytes", "median"), jpeg_q_median=("jpeg_quality_est", "median"),
                frac_black_median=("frac_black_all", "median"), frac_mode_colour_median=("frac_mode_colour", "median"),
                laplacian_var_median=("laplacian_var_512", "median"), exif_any=("exif_n_tags", lambda s: int((s > 0).sum()))).reset_index())
        # ---- montage (private; never displayed in a Claude session)
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from pallorshift.utils.figures import save_figure
        pick = ph.iloc[rng.choice(len(ph), size=min(12, len(ph)), replace=False)]
        fig, axes = plt.subplots(3, 4, figsize=(12, 9))
        for ax, (_, r) in zip(axes.ravel(), pick.iterrows()):
            ax.imshow(Image.open(root / r.path).convert("RGB"))
            ax.set_title(f"{r.site} {r.view}", fontsize=7)
            ax.axis("off")
        save_figure(fig, f"phase2_montage_{ds}_seed{SEED}", contains_imagery=True)
        plt.close(fig)

    # ---- F. Eyes-Defy masks
    folders = sorted(p.parent for p in (ROOTS["eyes_defy"] / "dataset anemia").glob("*/*/*.jpg") if not p.name.startswith("._"))
    mrows = [r for rr in Parallel(n_jobs=n_jobs)(delayed(mask_row)(f) for f in folders) for r in rr]
    mk = pd.DataFrame(mrows)
    mk.to_csv(config.DATA_PROCESSED / "phase2_mask_audit_eyes_defy.csv", index=False)
    tables["masks_eyes_defy"] = mk.groupby("kind").agg(
        n=("participant", "size"), mask_sizes=("mask_w", lambda s: ";".join(sorted({f"{w}x{h}" for w, h in zip(s, mk.loc[s.index, "mask_h"])}))),
        modes=("mask_mode", lambda s: ";".join(sorted(s.unique()))), n_bg_black_or_white=("bg_rule", lambda s: int((s != "alpha").sum())), photo_sizes_distinct=("photo_w", lambda s: len({f"{w}x{h}" for w, h in zip(s, mk.loc[s.index, "photo_h"])})),
        frac_transparent_bg_median=("frac_transparent_bg", "median"), frac_black_bg_median=("frac_black_bg", "median"), frac_white_bg_median=("frac_white_bg", "median"),
        area_frac_median=("mask_area_frac", "median"), area_frac_q1=("mask_area_frac", lambda s: s.quantile(0.25)),
        area_frac_q3=("mask_area_frac", lambda s: s.quantile(0.75)), area_frac_min=("mask_area_frac", "min"),
        area_frac_max=("mask_area_frac", "max"), align_mae_median=("align_mae", "median"), align_mae_q3=("align_mae", lambda s: s.quantile(0.75)),
        align_corr_median=("align_corr", "median"), align_corr_min=("align_corr", "min"),
        n_align_corr_below_0_9=("align_corr", lambda s: int((s < 0.9).sum())),
        control_mae_median=("control_mae_shift40", "median"), exact_pixel_frac_median=("exact_pixel_frac", "median")).reset_index()
    summary["eyes_defy"]["participants_by_mask_kinds"] = mk.groupby("participant").kind.apply(lambda s: ";".join(sorted(s))).value_counts().to_dict()

    # ---- Task 3: recompression / resampling effect on colour statistics (conjunctiva photos)
    pr = {ds: all_props[ds][(all_props[ds].role == "photo") & (all_props[ds].site == "conjunctiva") & all_props[ds].readable] for ds in ROOTS}
    q = {ds: float(pr[ds].jpeg_quality_est.median()) for ds in ROOTS}
    sz = {ds: (int(pr[ds].width.median()), int(pr[ds].height.median())) for ds in ROOTS}
    hrows = []
    for src_ds, oth in (("eyes_defy", "girija"), ("girija", "eyes_defy")):
        smp = pr[src_ds].sample(n=min(60, len(pr[src_ds])), random_state=SEED)
        eff = Parallel(n_jobs=n_jobs)(delayed(recompress_effect)(ROOTS[src_ds] / p, round(q[oth]), sz[oth]) for p in smp.path)
        e = pd.DataFrame(eff)
        for stat in ("mean_r", "mean_g", "mean_b", "r_chroma", "lab_L", "lab_a", "lab_b"):
            between_sd = e[f"base_{stat}"].std()
            for tag in ("recompress", "resample", "both"):
                d = e[f"{tag}_d_{stat}"]
                hrows.append({"source": src_ds, "applied": f"{tag} to {oth} (q={round(q[oth])}, size={sz[oth][0]}x{sz[oth][1]})",
                              "statistic": stat, "n_images": len(e), "median_abs_change": d.abs().median(),
                              "max_abs_change": d.abs().max(), "mean_signed_change": d.mean(), "between_image_sd": between_sd,
                              "median_abs_change_over_sd": d.abs().median() / between_sd})
    tables["harmonisation_recompression"] = pd.DataFrame(hrows)

    # ---- Task 4: participant tables, issues, combined harness table, splits
    from sklearn.model_selection import StratifiedKFold
    combined = []
    for ds in ROOTS:
        lab, issues = labels[ds]
        ph = all_props[ds][(all_props[ds].role == "photo") & all_props[ds].readable]
        cnt = ph.groupby(["participant", "site"]).size().unstack(fill_value=0)
        cnt.columns = [f"n_img_{c}" for c in cnt.columns]
        t = lab.merge(cnt, left_on="participant", right_index=True, how="outer", indicator=True)
        for p in t.participant[t._merge == "right_only"]:
            issues.append((p, "image_without_label_row", "images present but no row in the label file"))
        for p in t.participant[t._merge == "left_only"]:
            issues.append((p, "label_row_without_images", "label row present but no photo"))
        for c in [c for c in t.columns if c.startswith("n_img_")]:
            t[c] = t[c].fillna(0).astype(int)
            site = c[6:]
            for p in t.participant[(t[c] == 0) & (t._merge != "right_only")]:
                issues.append((p, "missing_site", f"no {site} photo"))
        unread = all_props[ds][~all_props[ds].readable]
        for p, r in zip(unread.participant, unread.path):
            issues.append((p, "unreadable_file", f"{Path(r).name}: not decodable"))
        if ds == "eyes_defy":
            m = mk.groupby("participant").kind.apply(set)
            t["has_mask_palpebral"] = t.participant.map(lambda p: "palpebral" in m.get(p, set()))
            t["has_mask_forniceal"] = t.participant.map(lambda p: "forniceal" in m.get(p, set()))
            t["has_mask_forniceal_palpebral"] = t.participant.map(lambda p: "forniceal_palpebral" in m.get(p, set()))
        else:
            for p in t.participant[(t.hb_g_dl >= 12) & (t.supplied_label == "Anemia")]:
                issues.append((p, "label_inconsistency", "supplied 'Anemia' with Hb >= 12.0 (supplied rule is Hb < 12.5)"))
        t = t.drop(columns="_merge")
        t.insert(0, "dataset", ds)
        t["y_hb_lt_12"] = (t.hb_g_dl < 12).astype("Int8").where(t.hb_g_dl.notna())
        t["y_hb_lt_13"] = (t.hb_g_dl < 13).astype("Int8").where(t.hb_g_dl.notna())
        t["y_who_sex_specific"] = who_label(t.hb_g_dl, t.sex.astype("object")).astype("Int8")
        t.to_csv(config.DATA_PROCESSED / f"{ds}_participants.csv", index=False)
        iss = pd.DataFrame(issues, columns=["participant", "issue", "detail"]).drop_duplicates()
        iss.to_csv(config.DATA_PROCESSED / f"{ds}_issues.csv", index=False)
        summary[ds]["issues_by_type"] = iss.issue.value_counts().to_dict()
        summary[ds]["issue_details_aggregate"] = iss.groupby(["issue", "detail"]).size().map(sup).reset_index(name="n") \
            .query("issue != 'unreadable_file'").to_dict("records")
        # splits: participant-grouped (one row per participant), stratified on the primary harmonised label
        el = t[t.y_hb_lt_12.notna() & (t.get("n_img_conjunctiva", 0) > 0)].reset_index(drop=True)
        folds = np.full(len(el), -1)
        for k, (_, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=SEED).split(el, el.y_hb_lt_12.astype(int))):
            folds[te] = k
        sp = pd.DataFrame({"participant": el.participant, "dataset": ds, "fold": folds, "y_hb_lt_12": el.y_hb_lt_12})
        assert sp.participant.is_unique and (sp.fold >= 0).all()
        sp.to_csv(SPLITS / f"{ds}_folds.csv", index=False)
        summary[ds]["split"] = {"eligible": len(el), "excluded_no_hb_or_no_conjunctiva": int(len(t) - len(el)),
                                "fold_sizes": sp.fold.value_counts().sort_index().tolist(),
                                "fold_cases": sp.groupby("fold").y_hb_lt_12.sum().astype(int).tolist()}
        combined.append(el.assign(fold=folds))
    comb = pd.concat(combined, ignore_index=True)
    comb = comb.rename(columns={"participant": "participant_id"})
    comb["y_gold"] = comb.y_hb_lt_12.astype(int)  # the label_col name the Phase 5 harness defaults to
    comb["stratum"] = comb.dataset.astype(str)   # stratum_col default; LODO = leave-one-stratum-out
    # schema check against shift.evaluate_regimes / block_robustness_test (features are added in Phases 2-3)
    assert comb.participant_id.is_unique and comb.y_gold.isin([0, 1]).all() and comb.stratum.notna().all()
    comb.to_csv(config.DATA_PROCESSED / "combined_participants.csv", index=False)
    summary["combined"] = {"rows": len(comb), "by_dataset": comb.groupby("dataset").agg(n=("y_gold", "size"), cases=("y_gold", "sum"))
                           .assign(prev=lambda d: d.cases / d.n).to_dict("index"),
                           "columns": list(comb.columns)}
    summary["harmonisation_quality"] = {"jpeg_q_median": q, "median_size": {k: f"{w}x{h}" for k, (w, h) in sz.items()}}

    # ---- outputs
    for name, tb in tables.items():
        tb.to_csv(config.TABLES / f"phase2_{name}.csv", index=False)
    fp_after = {ds: fingerprint(r) for ds, r in ROOTS.items()}
    assert fp_before == fp_after, "data/raw changed during the audit"
    summary["raw_unchanged"] = True
    with open(config.LOGS / "phase2_audit_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps(summary, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


if __name__ == "__main__":
    main()
