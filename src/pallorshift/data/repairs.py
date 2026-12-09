"""Phase 3 repairs of the audited datasets (Eyes-Defy-Anemia, Girija et al.).

Every repair is a recorded decision that FLAGS rows; nothing is deleted from the tables and nothing under data/raw is
ever written. A repaired table keeps every input row plus `excl_<repair>` boolean columns and a `repair_reason` text;
`analysis_set(table, ...)` applies the chosen flags, and `reverse(table)` returns the unrepaired rows and columns.
Binary masks derived here go to data/interim (git-ignored). Decision record: docs/repair_log.md.

Eyes-Defy:
  R-ED-a  corrupt iCCP chunk: decode ignoring ancillary-chunk CRCs, verified pixel-identical to an OpenCV decode.
  R-ED-b  mask geometry: binary tissue mask = non-background pixels of the depositor cut-out, eroded by
          ERODE_PX; alignment re-measured on the eroded interior; usable if r >= ALIGN_R and the best shift is (0, 0).
  R-ED-c  missing Hb: excluded from label-dependent analyses only.
Girija:
  R-GI-a  zero-byte conjunctiva files dropped; a participant left with no usable image of a site is excluded for it.
  R-GI-b  every participant in a cross-participant byte-identical image group is excluded (no attribution attempted).
  R-GI-c  tissue mask = complement of the border-connected near-black crop fill.
  R-GI-d  labels recomputed from HbValue at 12.0, 12.5 and 13.0 g/dL (shipped class column never used).
"""
from __future__ import annotations

import re
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageFile, ImageOps
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None

ERODE_PX = 3          # removes cut-out edge pixels blended into a flattened white/black background
ALIGN_R = 0.9         # analysis plan v2 section 6
FILL_MAX = 10         # Girija crop fill: max(R, G, B) <= FILL_MAX and connected to the image border
FILL_ERODE_PX = 2     # tissue mask eroded away from the fill boundary (JPEG ringing)
CUTOFFS = (12.0, 12.5, 13.0)
PNG_IEND = bytes.fromhex("49454e44ae426082")
PNG_SIG = bytes.fromhex("89504e470d0a1a0a")


# ================================================================================================ decoding (R-ED-a)
def decode_tolerant(raw: bytes) -> tuple[Image.Image, str]:
    """Strict Pillow decode; on failure, retry skipping ancillary-chunk CRC checks. PNGs must still end in IEND, so a
    truncated file is never accepted. Returns (image, defect description or "")."""
    try:
        im = Image.open(BytesIO(raw))
        im.load()
        return im, ""
    except Exception as e:  # noqa: BLE001 - the failure type is recorded
        first = type(e).__name__
    if raw[:8] == b"\x89PNG\r\n\x1a\n" and not raw.endswith(PNG_IEND):
        raise ValueError("truncated PNG (no IEND chunk)")
    old = ImageFile.LOAD_TRUNCATED_IMAGES
    ImageFile.LOAD_TRUNCATED_IMAGES = True
    try:
        im = Image.open(BytesIO(raw))
        im.load()
    finally:
        ImageFile.LOAD_TRUNCATED_IMAGES = old
    return im, f"strict decode failed ({first}); decoded ignoring ancillary-chunk CRC"


def reference_rgba(raw: bytes) -> np.ndarray:
    """Independent reference decode (OpenCV/libpng ignores the bad ancillary CRC), as RGBA uint8."""
    import cv2

    a = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_UNCHANGED)
    if a is None:
        raise ValueError("OpenCV could not decode")
    if a.ndim == 2:
        a = cv2.cvtColor(a, cv2.COLOR_GRAY2BGRA)
    elif a.shape[2] == 3:
        a = cv2.cvtColor(a, cv2.COLOR_BGR2BGRA)
    a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)
    return (a >> 8).astype(np.uint8) if a.dtype == np.uint16 else a  # 16-bit PNG: compare at 8 bits (high byte)


def verify_decode(raw: bytes) -> dict:
    """Decode tolerantly and compare with the reference decode pixel for pixel (8-bit RGBA)."""
    im, defect = decode_tolerant(raw)
    a = np.asarray(im.convert("RGBA"))
    ref = reference_rgba(raw)
    same = a.shape == ref.shape and bool(np.array_equal(a, ref))
    bitdepth = raw[24] if raw[:8] == PNG_SIG else 8  # IHDR bit depth
    return {"defect": defect, "pixel_identical_to_reference": same, "png_bit_depth": int(bitdepth)}


# ================================================================================================ Eyes-Defy masks (R-ED-b)
def mask_kind(name: str) -> str | None:
    """Mask kind from a depositor filename, tolerating the misspellings found in the release ('papebral',
    'palplebral'). Returns None for non-mask files."""
    n = name.lower()
    if not n.endswith(".png") or n.startswith("._"):
        return None
    stem = re.sub(r"\(\d+\)$", "", n[:-4])
    if "forniceal" in stem and re.search(r"pa[lp]+l?e?bral$", stem):
        return "forniceal_palpebral"
    if stem.endswith("forniceal"):
        return "forniceal"
    if re.search(r"pa[lp]+l?e?bral$", stem):
        return "palpebral"
    return None


def is_copy_name(name: str) -> bool:
    return bool(re.search(r"\(\d+\)\.png$", name.lower()))


def cutout_tissue(mask_img: Image.Image) -> tuple[np.ndarray, str]:
    """Binary tissue mask from a depositor cut-out: alpha > 0 when the PNG has transparency, otherwise every pixel
    that is not exactly white or exactly black (the flattened-background batch). Eroded by ERODE_PX."""
    a = np.asarray(mask_img.convert("RGBA"))
    transparent = a[..., 3] == 0
    if transparent.any():
        fg, rule = ~transparent, "alpha"
    else:
        rgb = a[..., :3]
        fg, rule = ~((rgb == 255).all(-1) | (rgb == 0).all(-1)), "flattened_white_or_black"
    return ndimage.binary_erosion(fg, iterations=ERODE_PX), rule


def photo_at(photo: Image.Image, size: tuple[int, int]) -> np.ndarray:
    """EXIF-oriented photo resampled (box filter) to `size`, RGB uint8."""
    return np.asarray(ImageOps.exif_transpose(photo).convert("RGB").resize(size, Image.BOX))


def alignment(photo_rgb: np.ndarray, cut_rgb: np.ndarray, tissue: np.ndarray, max_shift: int = 6) -> dict:
    """Agreement between the cut-out pixels and the photo inside the eroded tissue mask: Pearson r and MAE (grey
    levels, RGB) at zero shift, and the integer shift within +-max_shift px that MAXIMISES r. Correlation is used for
    the search because it ignores gain and offset (one participant's masks are 16-bit exports at a constant intensity
    offset, which made an MAE search wander to the search boundary)."""
    if tissue.sum() < 100:
        return {"align_r": np.nan, "align_mae": np.nan, "best_dy": np.nan, "best_dx": np.nan, "best_r": np.nan}
    p, c = photo_rgb.astype(np.float32), cut_rgb.astype(np.float32)
    ys, xs = np.nonzero(tissue)
    y = c[ys, xs].ravel()
    best = (-np.inf, 0, 0)
    for dy in range(-max_shift, max_shift + 1):
        for dx in range(-max_shift, max_shift + 1):
            yy, xx = np.clip(ys - dy, 0, p.shape[0] - 1), np.clip(xs - dx, 0, p.shape[1] - 1)
            r = float(np.corrcoef(p[yy, xx].ravel(), y)[0, 1])
            if r > best[0] + 1e-12:
                best = (r, dy, dx)
    x = p[tissue].ravel()
    return {"align_r": float(np.corrcoef(x, y)[0, 1]), "align_mae": float(np.abs(x - y).mean()),
            "best_dy": best[1], "best_dx": best[2], "best_r": best[0]}


def mask_usable(row: dict) -> tuple[bool, str]:
    if not np.isfinite(row.get("align_r", np.nan)):
        return False, "mask has < 100 interior pixels"
    if row["align_r"] < ALIGN_R:
        return False, f"eroded-interior r = {row['align_r']:.3f} < {ALIGN_R}"
    if (row["best_dy"], row["best_dx"]) != (0, 0):
        return False, f"best alignment at shift ({row['best_dy']}, {row['best_dx']}) px, not (0, 0)"
    return True, ""


def eyes_defy_folder_masks(folder: Path, participant: str, out_dir: Path | None = None) -> list[dict]:
    """All masks of one Eyes-Defy participant folder: decode verification, tissue mask, alignment, usability.
    Writes each tissue mask as a 1-bit PNG to out_dir/<participant>_<kind>.png when out_dir is given. When a
    '(1)' copy and the original exist for one kind, the original is used and the copy recorded as redundant."""
    photos = [p for p in folder.iterdir() if p.suffix.lower() == ".jpg" and not p.name.startswith("._")]
    if len(photos) != 1:
        return [{"participant": participant, "kind": None, "usable": False, "reason": f"{len(photos)} photos"}]
    photo = Image.open(photos[0])
    files = sorted((p for p in folder.iterdir() if mask_kind(p.name)), key=lambda p: (is_copy_name(p.name), p.name))
    seen, rows = {}, []
    for f in files:
        kind, raw = mask_kind(f.name), f.read_bytes()
        row = {"participant": participant, "kind": kind, "file": f.name, **verify_decode(raw)}
        if kind in seen:
            row.update(usable=False, used=False, reason=f"redundant copy of {seen[kind]}",
                       byte_identical_to_used=raw == (folder / seen[kind]).read_bytes())
            rows.append(row)
            continue
        seen[kind] = f.name
        im, _ = decode_tolerant(raw)
        tissue, rule = cutout_tissue(im)
        cut = np.asarray(im.convert("RGB"))
        row.update(bg_rule=rule, mask_w=im.width, mask_h=im.height, tissue_frac=float(tissue.mean()),
                   **alignment(photo_at(photo, im.size), cut, tissue))
        ok, why = mask_usable(row)
        row.update(usable=ok, used=True, reason=why)
        if out_dir is not None and ok:
            out_dir.mkdir(parents=True, exist_ok=True)
            Image.fromarray(tissue).save(out_dir / f"{participant}_{kind}.png")
        rows.append(row)
    return rows


def load_eyes_defy_mask(mask_dir: Path, participant: str, kind: str) -> tuple[np.ndarray, tuple[int, int]]:
    """A repaired Eyes-Defy tissue mask and its (width, height). Raises FileNotFoundError if the mask is missing or
    was excluded, so callers cannot silently fall back to the whole image."""
    p = mask_dir / f"{participant}_{kind}.png"
    if not p.exists():
        raise FileNotFoundError(f"no usable {kind} mask for {participant}")
    m = Image.open(p)
    return np.asarray(m).astype(bool), m.size


# ================================================================================================ Girija (R-GI-a/b)
def cross_participant_duplicate_ids(images: pd.DataFrame) -> tuple[set, int]:
    """Participant IDs in any group of byte-identical readable images that spans more than one participant.
    `images` needs participant, sha256, readable. Returns (ids, number of groups)."""
    ok = images[images["readable"].astype(bool) & (images["bytes"] > 0)]
    dup = ok[ok.sha256.duplicated(keep=False)]
    n_part = dup.groupby("sha256").participant.nunique()
    groups = n_part[n_part > 1].index
    return set(dup[dup.sha256.isin(groups)].participant), int(len(groups))


def girija_labels(hb: pd.Series, cutoffs=CUTOFFS) -> pd.DataFrame:
    """Binary labels Hb < cutoff for each cutoff; NaN where Hb is missing."""
    out = {}
    for c in cutoffs:
        y = (hb < c).astype(float)
        out[f"y_hb_lt_{str(c).replace('.', '_')}"] = y.where(hb.notna())
    return pd.DataFrame(out, index=hb.index)


def prevalence_curve(hb: pd.Series, lo: float = 10.0, hi: float = 14.0, step: float = 0.1) -> pd.DataFrame:
    """Prevalence of Hb < c for c from lo to hi (inclusive). Cutoffs are rounded to 0.01 so that 0.1-g/dL data are
    compared exactly (no floating-point edge effects at the heap)."""
    h = np.round(hb.dropna().to_numpy(float), 2)
    cs = np.round(np.arange(lo, hi + step / 2, step), 2)
    return pd.DataFrame({"cutoff": cs, "n": len(h), "n_below": [int((h < c).sum()) for c in cs],
                         "prevalence": [float((h < c).mean()) for c in cs]})


# ================================================================================================ Girija tissue mask (R-GI-c)
def crop_fill(rgb: np.ndarray, fill_max: int = FILL_MAX) -> np.ndarray:
    """Crop-fill mask: pixels with max(R, G, B) <= fill_max that are connected (8-connectivity) to the image border.
    Dark tissue that does not touch the border is never called fill."""
    dark = rgb.max(-1) <= fill_max
    lab, _ = ndimage.label(dark, structure=np.ones((3, 3), bool))
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    return np.isin(lab, border[border > 0])


def girija_tissue_mask(rgb: np.ndarray, fill_max: int = FILL_MAX, erode_px: int = FILL_ERODE_PX) -> np.ndarray:
    """Tissue = not crop fill, eroded by erode_px away from the fill (JPEG ringing at the crop boundary)."""
    fill = crop_fill(rgb, fill_max)
    return ndimage.binary_erosion(~fill, iterations=erode_px, border_value=1)


def fill_geometry(fill: np.ndarray) -> dict:
    """Shape descriptors of the fill region alone (no pixel values): area fraction, number of components, boundary
    length (fill pixels 4-adjacent to non-fill, per sqrt(image area)), the fraction of each image edge covered by
    fill, and the solidity of the non-fill region (area / convex-hull area)."""
    from skimage.measure import regionprops

    h, w = fill.shape
    inner = ndimage.binary_erosion(fill, border_value=1)
    tissue = ~fill
    out = {"fill_area_frac": float(fill.mean()),
           "fill_n_components": int(ndimage.label(fill, structure=np.ones((3, 3), bool))[1]),
           "fill_boundary_len": float((fill & ~inner).sum() / np.sqrt(h * w)),
           "fill_edge_top": float(fill[0].mean()), "fill_edge_bottom": float(fill[-1].mean()),
           "fill_edge_left": float(fill[:, 0].mean()), "fill_edge_right": float(fill[:, -1].mean())}
    props = regionprops(tissue.astype(np.uint8))
    out["nonfill_solidity"] = float(props[0].solidity) if props else np.nan
    return out


def validate_fill_mask(rgb: np.ndarray) -> dict:
    """Quantitative checks of the fill mask on one image (no pixels returned):
    - share of exactly-black pixels that the fill captures, and share of fill pixels that are exactly black;
    - fill fraction at FILL_MAX 5 / 10 / 20 (threshold sensitivity);
    - near-black pixels left inside the tissue mask (dark tissue not connected to the border)."""
    exact = (rgb == 0).all(-1)
    out = {}
    for t in (5, FILL_MAX, 20):
        out[f"fill_frac_t{t}"] = float(crop_fill(rgb, t).mean())
    fill = crop_fill(rgb)
    tissue = girija_tissue_mask(rgb)
    out["exact_black_frac"] = float(exact.mean())
    out["exact_black_captured"] = float(fill[exact].mean()) if exact.any() else np.nan
    out["fill_exact_black_share"] = float(exact[fill].mean()) if fill.any() else np.nan
    out["tissue_frac"] = float(tissue.mean())
    out["tissue_near_black_frac"] = float((rgb.max(-1) <= FILL_MAX)[tissue].mean()) if tissue.any() else np.nan
    return out


# ================================================================================================ flags
def flag(table: pd.DataFrame, repair: str, mask, reason: str) -> pd.DataFrame:
    """Return a copy with boolean column excl_<repair> set where mask is True and the reason appended."""
    t = table.copy()
    m = pd.Series(mask, index=t.index).fillna(False).astype(bool)
    t[f"excl_{repair}"] = m
    if "repair_reason" not in t:
        t["repair_reason"] = ""
    t.loc[m, "repair_reason"] = (t.loc[m, "repair_reason"] + f" {repair}: {reason};").str.strip()
    return t


def analysis_set(table: pd.DataFrame, repairs: list[str] | None = None) -> pd.DataFrame:
    """Rows not excluded by any of `repairs` (all excl_* columns if None)."""
    cols = [f"excl_{r}" for r in repairs] if repairs is not None else [c for c in table if c.startswith("excl_")]
    keep = ~table[cols].any(axis=1) if cols else pd.Series(True, index=table.index)
    return table[keep]


def reverse(table: pd.DataFrame) -> pd.DataFrame:
    """Undo every repair flag: the input rows and columns as they were before flagging."""
    return table.drop(columns=[c for c in table if c.startswith("excl_")] + ["repair_reason"], errors="ignore")
