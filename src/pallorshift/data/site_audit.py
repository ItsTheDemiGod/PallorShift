"""Phase 8.5: Girija site audit helpers (eye, palm, nail bed) and the Claim 3 resolution gate.

Pure functions on arrays and paths; the runner is scripts/phase8_5_girija_site_audit.py. Fill uses the Phase 2/3 rule
(`repairs.crop_fill`). Nothing here reads labels except `parse_girija_path`, which returns the class FOLDER name for
the 3.4 consistency check only.
"""
from __future__ import annotations

import re
from pathlib import PurePosixPath

import numpy as np

from pallorshift.data.repairs import crop_fill

GATE_FEASIBLE = 256
GATE_MARGINAL = 128
IJG_LUMA_SUM = 3688  # sum of the IJG quality-50 luminance table (as in scripts/phase2_dual_dataset_audit.py)

_NAME = re.compile(r"^P(\d+)\.jpg$")
_EYE_SIDE = {"left_crop": "left", "right_crop": "right", "left_conjunctiva": "left", "right_conjunctiva": "right"}
_PALM_SIDE = {"Left Palm": "left", "Right Palm": "right"}


def parse_girija_path(rel: str) -> dict | None:
    """Map `Dataset/<site>/<class>/<sub>/P<n>.jpg` to site, folder class, side, nail index and participant id
    ("P" + the integer, unpadded, so P008 and P8 are one person). None if the path does not fit the rule."""
    parts = PurePosixPath(str(rel).replace("\\", "/")).parts
    if len(parts) != 5 or parts[0] != "Dataset" or parts[2] not in ("Anemia", "Non_Anemia"):
        return None
    m = _NAME.match(parts[4])
    if not m:
        return None
    site, cls, sub = parts[1], parts[2], parts[3]
    out = {"folder_class": cls, "participant": f"P{int(m.group(1))}", "side": None, "nail": None}
    if site == "Eye" and sub in _EYE_SIDE:
        out.update(site="eye", side=_EYE_SIDE[sub])
    elif site == "Palm" and sub in _PALM_SIDE:
        out.update(site="palm", side=_PALM_SIDE[sub])
    elif site == "Nail Beds" and sub.isdigit() and 1 <= int(sub) <= 10:
        out.update(site="nail", nail=int(sub))
    else:
        return None
    return out


def dhash64(gray: np.ndarray) -> int:
    """64-bit difference hash: 9×8 area-resampled grey image, bit = left pixel > right pixel."""
    from PIL import Image

    small = np.asarray(Image.fromarray(np.asarray(gray, np.uint8)).resize((9, 8), Image.BOX), dtype=np.int16)
    bits = (small[:, :-1] > small[:, 1:]).ravel()
    return int(np.packbits(bits).view(">u8")[0])


def hamming(a, b) -> np.ndarray:
    """Bitwise Hamming distance between uint64 hashes (broadcasts)."""
    return np.bitwise_count(np.bitwise_xor(np.asarray(a, np.uint64), np.asarray(b, np.uint64)))


def near_pairs(hashes: np.ndarray, max_ham: int = 5, chunk: int = 1024) -> np.ndarray:
    """All index pairs i < j with hamming(h_i, h_j) <= max_ham, as an (n, 3) array [i, j, distance]."""
    h = np.asarray(hashes, np.uint64)
    out = []
    for s in range(0, len(h), chunk):
        d = hamming(h[s:s + chunk, None], h[None, :])
        i, j = np.nonzero(d <= max_ham)
        i = i + s
        keep = i < j
        out.append(np.column_stack([i[keep], j[keep], d[i[keep] - s, j[keep]]]))
    return np.concatenate(out) if out else np.empty((0, 3), int)


def fill_fraction(rgb: np.ndarray) -> float:
    return float(crop_fill(rgb).mean())


def tissue_bbox(mask: np.ndarray) -> tuple[int, int, int, int] | None:
    """(row0, row1, col0, col1), end-exclusive, of the True pixels; None if there are none."""
    rows, cols = np.nonzero(np.asarray(mask, bool).any(1))[0], np.nonzero(np.asarray(mask, bool).any(0))[0]
    if not len(rows):
        return None
    return int(rows[0]), int(rows[-1]) + 1, int(cols[0]), int(cols[-1]) + 1


def short_side(box) -> int:
    return 0 if box is None else min(box[1] - box[0], box[3] - box[2])


def gate_class(median_short_side: float) -> str:
    if median_short_side >= GATE_FEASIBLE:
        return "FEASIBLE"
    return "MARGINAL" if median_short_side >= GATE_MARGINAL else "INFEASIBLE"


def jpeg_quality(im) -> float:
    """IJG quality estimated from the luminance quantisation table (NaN when there is none)."""
    q = getattr(im, "quantization", None) or {}
    if 0 not in q:
        return float("nan")
    s = sum(q[0]) / IJG_LUMA_SUM * 100
    return round((200 - s) / 2 if s <= 100 else 5000 / s, 1)


def shared_pixel_hit(gray_a: np.ndarray, box_a, gray_b: np.ndarray, patch: int = 24, min_sd: float = 8.0,
                     min_corr: float = 0.98, max_mad: float = 4.0, exclude_dark: int | None = None) -> dict:
    """Pre-specified test (phase report section 1): do A and B share pixels? Four patch×patch patches of A, centred at
    25%/75% of A's tissue box height and width, are matched into B. Returns tested patches and whether any hit.
    exclude_dark (post hoc, Phase 8.5 S5): skip patches containing any pixel <= exclude_dark (crop-fill edges)."""
    import cv2

    a, b = np.asarray(gray_a, np.float32), np.asarray(gray_b, np.float32)
    out = {"n_patches": 0, "hit": False, "best_corr": np.nan}
    if box_a is None or short_side(box_a) < 2 * patch or min(b.shape) < patch:
        return out
    r0, r1, c0, c1 = box_a
    h = patch // 2
    best = -1.0
    for fr in (0.25, 0.75):
        for fc in (0.25, 0.75):
            r, c = int(r0 + fr * (r1 - r0)), int(c0 + fc * (c1 - c0))
            p = a[r - h:r + h, c - h:c + h]
            if p.shape != (patch, patch) or p.std() < min_sd or (exclude_dark is not None and p.min() <= exclude_dark):
                continue
            out["n_patches"] += 1
            res = cv2.matchTemplate(b, p, cv2.TM_CCOEFF_NORMED)
            _, mx, _, (x, y) = cv2.minMaxLoc(res)
            best = max(best, mx)
            if mx >= min_corr and np.abs(b[y:y + patch, x:x + patch] - p).mean() <= max_mad:
                out["hit"] = True
    out["best_corr"] = best if out["n_patches"] else np.nan
    return out


def exclusion_reason(df) -> "pd.Series":
    """Phase 8.6 pre-specified manifest rule (report S1.4) on a frame with path, participant, sha256, readable.
    'unreadable'; 'cross_participant_duplicate' (byte group spans >= 2 participants: ownership unknown, all copies out);
    'within_participant_copy' (same participant, same bytes: keep the first path in sorted order); '' = kept."""
    import pandas as pd

    d = df.sort_values("path")
    reason = pd.Series("", index=d.index, dtype=object)
    ok = d["readable"].astype(bool)
    reason[~ok] = "unreadable"
    r = d[ok]
    n_owners = r.groupby("sha256")["participant"].transform("nunique")
    reason[n_owners[n_owners > 1].index] = "cross_participant_duplicate"
    single = r[n_owners == 1]
    reason[single.index[single.duplicated("sha256", keep="first")]] = "within_participant_copy"
    return reason.reindex(df.index)
