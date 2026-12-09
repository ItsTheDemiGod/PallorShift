"""Phase 3: repairs are deterministic and reversible; dedup removes exactly the intended IDs; fill mask; labels."""
import sys
import zlib
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from PIL import Image
from sklearn.model_selection import StratifiedGroupKFold

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pallorshift.data import repairs as R  # noqa: E402


def _png_with_bad_iccp() -> bytes:
    """A valid RGBA PNG with an iCCP chunk whose CRC is wrong (the Eyes-Defy defect)."""
    b = BytesIO()
    a = np.random.default_rng(0).integers(0, 256, (20, 30, 4), dtype=np.uint8)
    Image.fromarray(a, "RGBA").save(b, "PNG")
    raw = b.getvalue()
    body = b"iCCP" + b"x\x00\x00" + zlib.compress(b"not a real profile")
    chunk = len(body[4:]).to_bytes(4, "big") + body + (zlib.crc32(body) ^ 1).to_bytes(4, "big")
    return raw[:33] + chunk + raw[33:]  # after the IHDR chunk


def test_bad_crc_png_decodes_pixel_identical_to_reference():
    raw = _png_with_bad_iccp()
    with pytest.raises(Exception):
        Image.open(BytesIO(raw)).load()
    v = R.verify_decode(raw)
    assert v["defect"] and v["pixel_identical_to_reference"]


def test_truncated_png_is_refused():
    raw = _png_with_bad_iccp()
    with pytest.raises(Exception):
        R.decode_tolerant(raw[:-20])


def test_mask_kind_tolerates_release_misspellings():
    assert R.mask_kind("20200124_202058_papebral.png") == "palpebral"
    assert R.mask_kind("T_64_20190612_092742_forniceal_palplebral.png") == "forniceal_palpebral"
    assert R.mask_kind("x_forniceal_palpebral(1).png") == "forniceal_palpebral"
    assert R.mask_kind("x_forniceal.png") == "forniceal"
    assert R.mask_kind("001_palpebral.png") == "palpebral"
    assert R.mask_kind("x.jpg") is None and R.mask_kind("._x_palpebral.png") is None


def test_cutout_tissue_handles_alpha_and_flattened_background():
    photo = np.random.default_rng(1).integers(1, 255, (60, 60, 3), dtype=np.uint8)
    inside = np.zeros((60, 60), bool)
    inside[15:45, 10:50] = True
    rgba = np.dstack([photo, np.where(inside, 255, 0).astype(np.uint8)])
    flat = np.where(inside[..., None], photo, 255).astype(np.uint8)
    for im, rule in ((Image.fromarray(rgba, "RGBA"), "alpha"), (Image.fromarray(flat, "RGB"), "flattened_white_or_black")):
        t, r = R.cutout_tissue(im)
        assert r == rule
        assert t.sum() == (30 - 2 * R.ERODE_PX) * (40 - 2 * R.ERODE_PX)
        a = R.alignment(photo, photo, t)
        assert a["align_r"] == pytest.approx(1.0) and (a["best_dy"], a["best_dx"]) == (0, 0)
    shifted = np.roll(photo, 3, axis=1)
    a = R.alignment(shifted, photo, t)
    assert (a["best_dy"], abs(a["best_dx"])) == (0, 3) and not R.mask_usable(a)[0]


def _images():
    # P1 and P2 share a photo; P3 and P4 and P5 share another; P6 has one unique photo and a zero-byte file.
    return pd.DataFrame({"participant": ["P1", "P2", "P3", "P4", "P5", "P6", "P6", "P1"],
                         "sha256": ["a", "a", "b", "b", "b", "c", "e3b0", "d"],
                         "readable": [True] * 6 + [False, True], "bytes": [9] * 6 + [0, 9]})


def test_dedup_removes_exactly_the_intended_ids_and_is_deterministic():
    ids, n = R.cross_participant_duplicate_ids(_images())
    assert ids == {"P1", "P2", "P3", "P4", "P5"} and n == 2
    assert R.cross_participant_duplicate_ids(_images()) == (ids, n)
    within = pd.DataFrame({"participant": ["P7", "P7"], "sha256": ["z", "z"], "readable": True, "bytes": 9})
    assert R.cross_participant_duplicate_ids(within)[0] == set()  # same-person copies are not cross-participant


def test_flags_are_reversible_and_partition_the_table():
    t = pd.DataFrame({"participant": [f"P{i}" for i in range(1, 7)], "hb": [11, 12, 12.5, 13, 13, 14.0]})
    ids, _ = R.cross_participant_duplicate_ids(_images())
    r = R.flag(t, "dedup", t.participant.isin(ids), "shared photo")
    r = R.flag(r, "lowhb", r.hb < 12, "test")
    kept = R.analysis_set(r)
    assert list(kept.participant) == ["P6"]
    assert list(R.analysis_set(r, ["lowhb"]).participant) == ["P2", "P3", "P4", "P5", "P6"]
    pd.testing.assert_frame_equal(R.reverse(r), t)
    assert r.loc[0, "repair_reason"] == "dedup: shared photo; lowhb: test;"


def test_labels_and_prevalence_curve_at_the_heap():
    hb = pd.Series([11.9, 12.0, 12.4, 12.5, 13.0, 13.0, 13.0, 13.1, np.nan])
    y = R.girija_labels(hb)
    assert list(y.y_hb_lt_12_0[:8]) == [1, 0, 0, 0, 0, 0, 0, 0]
    assert list(y.y_hb_lt_12_5[:8]) == [1, 1, 1, 0, 0, 0, 0, 0]
    assert list(y.y_hb_lt_13_0[:8]) == [1, 1, 1, 1, 0, 0, 0, 0] and np.isnan(y.y_hb_lt_13_0.iloc[8])
    c = R.prevalence_curve(hb, 12.9, 13.2).set_index("cutoff")
    assert c.loc[13.0, "n_below"] == 4 and c.loc[13.1, "n_below"] == 7  # the heap enters exactly between 13.0 and 13.1


def test_crop_fill_is_border_connected_only():
    rgb = np.full((50, 80, 3), 150, np.uint8)
    rgb[:, :20] = 0            # border fill
    rgb[:5] = (3, 2, 4)        # near-black JPEG-like fill, still border-connected
    rgb[20:30, 40:50] = 5      # dark tissue patch not touching the border
    fill = R.crop_fill(rgb)
    assert fill[:, :20].all() and fill[:5].all() and not fill[20:30, 40:50].any()
    v = R.validate_fill_mask(rgb)
    assert v["exact_black_captured"] == 1.0
    g = R.fill_geometry(fill)
    assert g["fill_edge_left"] == 1.0 and g["fill_edge_right"] == 0.1 and g["fill_n_components"] == 1
    t = R.girija_tissue_mask(rgb)
    assert not (t & fill).any() and t[20:30, 40:50].all()


def test_participant_grouped_split_integrity():
    groups = np.repeat(np.arange(100), 2)
    y = np.repeat(np.arange(100) % 3 == 0, 2).astype(int)
    folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=42).split(np.zeros(200), y, groups))
    seen = np.concatenate([te for _, te in folds])
    assert sorted(seen) == list(range(200))
    for tr, te in folds:
        assert not set(groups[tr]) & set(groups[te])
