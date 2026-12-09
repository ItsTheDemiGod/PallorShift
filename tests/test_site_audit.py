"""Phase 8.5 site-audit helpers, on small synthetic arrays only (no real images)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pallorshift.data import site_audit as sa  # noqa: E402


def test_parse_girija_path():
    assert sa.parse_girija_path("Dataset/Eye/Anemia/left_crop/P008.jpg") == {
        "folder_class": "Anemia", "participant": "P8", "side": "left", "nail": None, "site": "eye"}
    assert sa.parse_girija_path("Dataset/Eye/Non_Anemia/right_conjunctiva/P1234.jpg")["side"] == "right"
    assert sa.parse_girija_path("Dataset/Palm/Non_Anemia/Left Palm/P12.jpg")["site"] == "palm"
    r = sa.parse_girija_path("Dataset\\Nail Beds\\Anemia\\10\\P0101.jpg")
    assert (r["site"], r["nail"], r["participant"]) == ("nail", 10, "P101")
    for bad in ("Dataset/Nail Beds/Anemia/11/P1.jpg", "Dataset/Eye/Anemia/left_crop/X1.jpg",
                "Dataset/Palm/Other/Left Palm/P1.jpg", "Dataset/Eye/Anemia/P1.jpg", "Dataset/Eye/Anemia/left_crop/P1.png"):
        assert sa.parse_girija_path(bad) is None


def test_dhash_and_hamming():
    ramp = np.tile(np.arange(90, dtype=np.uint8), (80, 1))  # increasing left to right: no "left > right" bit
    assert sa.dhash64(ramp) == 0
    assert sa.dhash64(ramp[:, ::-1]) == 2**64 - 1
    assert int(sa.hamming(0, 2**64 - 1)) == 64
    assert int(sa.hamming(0b1011, 0b0001)) == 2
    pairs = sa.near_pairs(np.array([0, 1, 2**64 - 1, 3], np.uint64), max_ham=2, chunk=2)
    assert {tuple(p) for p in pairs.tolist()} == {(0, 1, 1), (0, 3, 2), (1, 3, 1)}


def test_fill_fraction_and_bbox():
    rgb = np.zeros((40, 60, 3), np.uint8)
    rgb[10:30, 5:50] = 120                     # tissue
    rgb[15:20, 20:25] = 0                      # dark hole inside tissue: not fill (not border-connected)
    fill = sa.crop_fill(rgb)
    assert sa.fill_fraction(rgb) == pytest.approx(1 - 20 * 45 / 2400)
    box = sa.tissue_bbox(~fill)
    assert box == (10, 30, 5, 50) and sa.short_side(box) == 20
    assert sa.tissue_bbox(np.zeros((4, 4), bool)) is None and sa.short_side(None) == 0


def test_gate_class():
    assert [sa.gate_class(x) for x in (300, 256, 255.5, 128, 127.9, 0)] == [
        "FEASIBLE", "FEASIBLE", "MARGINAL", "MARGINAL", "INFEASIBLE", "INFEASIBLE"]


def test_shared_pixel_hit():
    rng = np.random.default_rng(42)
    photo = rng.integers(20, 255, (200, 300)).astype(np.uint8)  # no dark pixels except where set
    a, b = photo[:, :180], photo[:, 120:]      # two crops of one "photograph" overlapping in columns 120-179
    box = (0, 200, 0, 180)
    assert sa.shared_pixel_hit(a, box, b)["hit"]   # patches at 75% width (col 135) lie in the overlap
    other = rng.integers(0, 255, (200, 180)).astype(np.uint8)
    r = sa.shared_pixel_hit(a, box, other)
    assert not r["hit"] and r["n_patches"] == 4
    flat = np.full((200, 180), 100, np.uint8)
    assert sa.shared_pixel_hit(flat, box, flat)["n_patches"] == 0  # flat patches are not tested
    edged = a.copy()
    edged[:60] = 0                                 # crop fill reaching the 25%-height patches
    assert sa.shared_pixel_hit(edged, box, b, exclude_dark=10)["n_patches"] == 2
