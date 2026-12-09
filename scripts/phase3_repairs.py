"""Phase 3 Task 2 (+ Task 3 extraction): apply the recorded repairs and extract chromatic features.

data/raw is read only; a (path, size, mtime) fingerprint is asserted identical before and after.
Private outputs (git-ignored, participant/image level):
  data/interim/phase3_masks_eyes_defy/<pid>_<kind>.png        repaired binary tissue masks
  data/processed/phase3_eyes_defy_masks.csv                    per mask: decode check, alignment, usability
  data/processed/eyes_defy_repaired_participants.csv           every participant + excl_* flags (reversible)
  data/processed/phase3_eyes_defy_chromatic_<kind>.csv          chromatic features, photo pixels inside the mask
  data/processed/girija_repaired_participants.csv              every participant + excl_* flags + 3 labels
  data/processed/phase3_girija_conjunctiva_images.csv           per image: fill validation, fill geometry,
                                                                tissue features (chr_*), fill features (fill_chr_*)
  results/figures_private/phase3_girija_fill_masks_seed42.png  overlay montage for the author (never viewed here)
Tracked, aggregate only: results/tables/phase3_repair_*.csv, logs/phase3_repairs_summary.json
Usage: python scripts/phase3_repairs.py [--n-jobs 8]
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

from pallorshift import config
from pallorshift.data import repairs as R
from pallorshift.features import chromatic as CH

SEED, MIN = config.RANDOM_SEED, config.MIN_CELL
ED_ROOT = config.DATA_RAW / "eyes_defy" / "dataset anemia"
GI_ROOT = config.DATA_RAW / "girija"
MASK_DIR = config.DATA_INTERIM / "phase3_masks_eyes_defy"
KINDS = ("palpebral", "forniceal", "forniceal_palpebral")


def jsonable(o):
    """Recursively stringify dict keys (tuples from groupby) for json."""
    if isinstance(o, dict):
        return {("|".join(map(str, k)) if isinstance(k, tuple) else str(k)): jsonable(v) for k, v in o.items()}
    if isinstance(o, list):
        return [jsonable(v) for v in o]
    return o


def fingerprint(root: Path) -> list:
    return sorted((str(p.relative_to(root)), p.stat().st_size, p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file())


# ------------------------------------------------------------------------------------------------ Eyes-Defy
def ed_folder(cohort: str, num: int):
    pid = f"ED-{cohort}-{num}"
    folder = ED_ROOT / cohort / str(num)
    rows = R.eyes_defy_folder_masks(folder, pid, MASK_DIR)
    feats = []
    photo_path = next((p for p in folder.iterdir() if p.suffix.lower() == ".jpg" and not p.name.startswith("._")), None)
    if photo_path is not None:
        photo = Image.open(photo_path)
        for kind in KINDS:
            try:
                mask, size = R.load_eyes_defy_mask(MASK_DIR, pid, kind)
            except FileNotFoundError:
                continue
            f = CH.extract(R.photo_at(photo, size), mask)
            feats.append({"participant": pid, "kind": kind, **f})
    return rows, feats


def eyes_defy(n_jobs):
    jobs = [(c, int(p.name)) for c in ("India", "Italy") for p in (ED_ROOT / c).iterdir() if p.is_dir() and p.name.isdigit()]
    res = Parallel(n_jobs=n_jobs)(delayed(ed_folder)(c, n) for c, n in sorted(jobs))
    masks = pd.DataFrame([r for rows, _ in res for r in rows])
    feats = pd.DataFrame([f for _, fs in res for f in fs])
    masks.to_csv(config.DATA_PROCESSED / "phase3_eyes_defy_masks.csv", index=False)
    for kind in KINDS:
        feats[feats.kind == kind].drop(columns="kind").to_csv(
            config.DATA_PROCESSED / f"phase3_eyes_defy_chromatic_{kind}.csv", index=False)

    p = pd.read_csv(config.DATA_PROCESSED / "eyes_defy_participants.csv")
    num = p.participant.str.split("-").str[2].astype(int)
    # Italy 1-31: the flattened-white-background mask batch (also a recruitment batch; see docs/repair_log.md)
    p["italy_batch"] = np.where(p.cohort == "Italy", np.where(num <= 31, "Italy_1_31", "Italy_32_123"), "India")
    used = masks[masks.used.fillna(False).astype(bool)]
    for kind in KINDS:
        ok = set(used[(used.kind == kind) & used.usable.astype(bool)].participant)
        p[f"mask_{kind}_usable"] = p.participant.isin(ok)
    p = R.flag(p, "missing_hb", p.hb_g_dl.isna(), "no Hb value; excluded from label-dependent analyses only")
    p = R.flag(p, "no_usable_palpebral", ~p.mask_palpebral_usable, "no usable palpebral mask (primary mask)")
    p.to_csv(config.DATA_PROCESSED / "eyes_defy_repaired_participants.csv", index=False)

    phase2 = pd.read_csv(config.DATA_PROCESSED / "phase2_mask_audit_eyes_defy.csv")
    old_bad = set(phase2[phase2.align_corr < 0.9].participant)
    u = used.assign(old_bad=used.participant.isin(old_bad))
    S = {
        "mask_files_total": int(len(masks)),
        "mask_files_decode_defect": int(masks.defect.astype(bool).sum()),
        "mask_files_pixel_identical_to_opencv": int(masks.pixel_identical_to_reference.sum()),
        "mask_files_not_identical": int((~masks.pixel_identical_to_reference.astype(bool)).sum()),
        "mask_png_bit_depths": masks.png_bit_depth.value_counts().to_dict(),
        "redundant_copies": int((~masks.used.fillna(False).astype(bool)).sum()),
        "redundant_copies_byte_identical": int(masks.byte_identical_to_used.fillna(False).astype(bool).sum()),
        "masks_used_by_kind": used.kind.value_counts().to_dict(),
        "masks_usable_by_kind": used[used.usable.astype(bool)].kind.value_counts().to_dict(),
        "masks_unusable": used[~used.usable.astype(bool)][["kind", "reason"]].value_counts().reset_index().astype(str).values.tolist(),
        "bg_rule_by_batch": used.merge(p[["participant", "italy_batch"]]).groupby(["italy_batch", "bg_rule"]).size().astype(int).to_dict(),
        "phase2_misaligned_participants": len(old_bad),
        "phase2_misaligned_now_usable_all_kinds": int(u[u.old_bad].groupby("participant").usable.all().sum()),
        "phase3_align_r_eroded": {k: [float(v.min()), float(v.median())] for k, v in used.groupby("kind").align_r},
        "phase3_best_shift_nonzero": int(((used.best_dy != 0) | (used.best_dx != 0)).sum()),
        "phase3_align_r_phase2_misaligned_min": float(u[u.old_bad].align_r.min()),
        "missing_hb": int(p.excl_missing_hb.sum()),
        "participants_with_usable_palpebral": int(p.mask_palpebral_usable.sum()),
        "participants_with_all_three_usable": int(p[[f"mask_{k}_usable" for k in KINDS]].all(axis=1).sum()),
        "feature_rows_by_kind": feats.kind.value_counts().to_dict(),
        "n_chromatic_features": len(CH.chromatic_columns(feats.columns)),
    }
    lab = p[p.hb_g_dl.notna()]
    S["italy_batch_label_audit"] = {b: {"n": int(len(g)), "who_anaemic": int(g.y_who_sex_specific.sum()),
                                        "prevalence": round(float(g.y_who_sex_specific.mean()), 3),
                                        "age_median": float(g.age_years.median()), "female": int((g.sex == "F").sum())}
                                    for b, g in lab.groupby("italy_batch")}
    return S


# ------------------------------------------------------------------------------------------------ Girija
def gi_image(path: Path, rel: str, pid: str, view: str):
    rgb = np.asarray(Image.open(path).convert("RGB"))
    fill = R.crop_fill(rgb)
    tissue = R.girija_tissue_mask(rgb)
    row = {"participant": pid, "view": view, "path": rel, "width": rgb.shape[1], "height": rgb.shape[0],
           **R.validate_fill_mask(rgb), **R.fill_geometry(fill)}
    fpx = rgb[fill]
    if len(fpx):
        mx = fpx.max(1)
        vals, cnt = np.unique(fpx, axis=0, return_counts=True)
        row.update(fill_mean_intensity=float(fpx.mean()), fill_frac_exact0=float((fpx == 0).all(1).mean()),
                   fill_max_intensity=float(mx.max()), fill_mode_value="-".join(map(str, vals[cnt.argmax()])),
                   fill_mode_is_000=bool((vals[cnt.argmax()] == 0).all()))
    try:
        row.update(CH.extract(rgb, tissue))
    except ValueError as e:
        row["tissue_feature_error"] = str(e)
    try:
        row.update({f"fill_{k}": v for k, v in CH.extract(rgb, fill, exclude_extremes=False).items()})
    except ValueError as e:
        row["fill_feature_error"] = str(e)
    return row


def girija(n_jobs):
    props = pd.read_csv(config.DATA_PROCESSED / "phase2_image_properties_girija.csv",
                        usecols=["role", "participant", "site", "view", "path", "bytes", "sha256", "readable"])
    props = props[props.role == "photo"]
    conj = props[props.site == "conjunctiva"]
    zero = conj[conj.bytes == 0]
    usable = conj[(conj.bytes > 0) & conj.readable.astype(bool)]
    rows = Parallel(n_jobs=n_jobs)(delayed(gi_image)(GI_ROOT / r.path, r.path, r.participant, r.view)
                                   for r in usable.itertuples())
    imgs = pd.DataFrame(rows)
    imgs.to_csv(config.DATA_PROCESSED / "phase3_girija_conjunctiva_images.csv", index=False)

    p = pd.read_csv(config.DATA_PROCESSED / "girija_participants.csv")
    p = pd.concat([p, R.girija_labels(p.hb_g_dl)], axis=1)
    p["n_conj_usable"] = p.participant.map(imgs.participant.value_counts()).fillna(0).astype(int)
    p["n_conj_zero_byte"] = p.participant.map(zero.participant.value_counts()).fillna(0).astype(int)
    dup_ids, n_groups = R.cross_participant_duplicate_ids(props)
    p = R.flag(p, "no_conjunctiva", p.n_conj_usable == 0,
               "no usable conjunctiva image (none supplied, or only zero-byte files)")
    p = R.flag(p, "cross_participant_duplicate", p.participant.isin(dup_ids),
               "in a group of byte-identical photos shared across participant IDs (any body site)")
    p = R.flag(p, "missing_hb", p.hb_g_dl.isna(), "no Hb value")
    p.to_csv(config.DATA_PROCESSED / "girija_repaired_participants.csv", index=False)

    def prev(d):
        return {c: {"n": int(d[c].notna().sum()), "cases": int(d[c].sum()), "prevalence": round(float(d[c].mean()), 4)}
                for c in ("y_hb_lt_12_0", "y_hb_lt_12_5", "y_hb_lt_13_0")}
    conj_set = R.analysis_set(p, ["no_conjunctiva", "missing_hb"])
    final = R.analysis_set(p)
    S = {
        "participants_in_csv": int(len(p)),
        "zero_byte_conjunctiva_files": int(len(zero)), "participants_with_zero_byte_file": int(zero.participant.nunique()),
        "participants_left_without_conjunctiva_by_zero_bytes": int(((p.n_conj_usable == 0) & (p.n_conj_zero_byte > 0)).sum()),
        "participants_without_conjunctiva_total": int(p.excl_no_conjunctiva.sum()),
        "cross_participant_byte_identical_groups_all_sites": n_groups,
        "dedup_ids": int(len(dup_ids)),
        "dedup_ids_with_conjunctiva": int((p.excl_cross_participant_duplicate & ~p.excl_no_conjunctiva).sum()),
        "prevalence_all_1479": prev(p),
        "prevalence_with_conjunctiva_before_dedup": prev(conj_set),
        "prevalence_after_dedup_final": prev(final),
        "prevalence_of_the_dedup_ids": prev(p[p.excl_cross_participant_duplicate]),
        "final_n": int(len(final)),
        "hb_heap_13_after_dedup": round(float((final.hb_g_dl == 13.0).mean()), 4),
        "images_processed": int(len(imgs)),
        "tissue_feature_errors": int(imgs.get("tissue_feature_error", pd.Series(dtype=object)).notna().sum()),
        "fill_feature_errors": int(imgs.get("fill_feature_error", pd.Series(dtype=object)).notna().sum()),
    }
    q = [0, 0.05, 0.25, 0.5, 0.75, 0.95, 1]
    val_cols = ["fill_frac_t5", "fill_frac_t10", "fill_frac_t20", "exact_black_frac", "exact_black_captured",
                "fill_exact_black_share", "tissue_frac", "tissue_near_black_frac", "fill_area_frac"]
    vt = imgs[val_cols].quantile(q).T.rename(columns=lambda x: f"q{int(x * 100):02d}")
    vt.insert(0, "mean", imgs[val_cols].mean())
    vt.insert(0, "n_images", imgs[val_cols].notna().sum())
    vt.round(4).to_csv(config.TABLES / "phase3_repair_girija_fill_mask_validation.csv")
    S["fill_threshold_sensitivity_median_abs_change_t5_t20"] = float((imgs.fill_frac_t20 - imgs.fill_frac_t5).abs().median())
    S["fill_threshold_sensitivity_p95_abs_change_t5_t20"] = float((imgs.fill_frac_t20 - imgs.fill_frac_t5).abs().quantile(0.95))
    S["images_with_no_fill"] = int((imgs.fill_area_frac == 0).sum())
    S["fill_mode_is_000_share"] = float(imgs.fill_mode_is_000.mean())

    # private overlay montage for the author's visual check (contains imagery; never displayed in a Claude session)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from pallorshift.utils.figures import save_figure
    sample = imgs.sample(12, random_state=SEED)
    fig, ax = plt.subplots(3, 4, figsize=(12, 6))
    for a, r in zip(ax.ravel(), sample.itertuples()):
        rgb = np.asarray(Image.open(GI_ROOT / r.path).convert("RGB")).copy()
        rgb[R.crop_fill(rgb)] = (0, 255, 255)
        a.imshow(rgb)
        a.axis("off")
    save_figure(fig, "phase3_girija_fill_masks_seed42", contains_imagery=True)
    plt.close(fig)
    return S


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-jobs", type=int, default=8)
    a = ap.parse_args()
    n_jobs = min(a.n_jobs, 8)
    config.ensure_dirs()
    before = {k: fingerprint(r) for k, r in (("eyes_defy", ED_ROOT), ("girija", GI_ROOT))}
    S = {"eyes_defy": eyes_defy(n_jobs), "girija": girija(n_jobs)}
    after = {k: fingerprint(r) for k, r in (("eyes_defy", ED_ROOT), ("girija", GI_ROOT))}
    assert before == after, "data/raw changed during the run"
    S["raw_unchanged"] = True
    S["constants"] = {"ERODE_PX": R.ERODE_PX, "ALIGN_R": R.ALIGN_R, "FILL_MAX": R.FILL_MAX, "FILL_ERODE_PX": R.FILL_ERODE_PX}
    (config.LOGS / "phase3_repairs_summary.json").write_text(json.dumps(jsonable(S), indent=1, default=str), encoding="utf-8")
    rows = []
    for ds, d in S.items():
        if isinstance(d, dict):
            for k, v in d.items():
                if isinstance(v, (int, float, str, bool)):
                    rows.append({"dataset": ds, "item": k, "value": v})
    pd.DataFrame(rows).to_csv(config.TABLES / "phase3_repair_summary.csv", index=False)
    print(json.dumps(jsonable(S), indent=1, default=str))


if __name__ == "__main__":
    main()
