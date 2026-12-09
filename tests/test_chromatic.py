"""Phase 3: chromatic features against analytic values on synthetic images; mask rules."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from skimage.color import rgb2hsv, rgb2lab  # noqa: E402

from pallorshift.features import chromatic as ch  # noqa: E402

COL = (200, 80, 60)


def img(colour, shape=(40, 50)):
    return np.broadcast_to(np.array(colour, np.uint8), (*shape, 3)).copy()


def test_constant_colour_matches_analytic_values():
    rgb = img(COL)
    rgb[:10] = (10, 200, 30)  # outside the mask: must not leak in
    mask = np.zeros(rgb.shape[:2], bool)
    mask[10:] = True
    f = ch.extract(rgb, mask)
    R, G, B = COL
    assert f["chr_n_pixels"] == 30 * 50
    for c, v in zip("rgb", COL):
        for s in ("mean", "median", "p05", "p25", "p75", "p95"):
            assert f[f"chr_rgb_{c}_{s}"] == v
        for s in ("sd", "skew", "kurt"):
            assert f[f"chr_rgb_{c}_{s}"] == 0.0
    # ratios are means of per-pixel ratios: exact up to floating-point rounding of the mean
    assert f["chr_idx_r_chroma"] == pytest.approx(R / (R + G + B), rel=1e-12, abs=0)
    assert f["chr_idx_g_chroma"] == pytest.approx(G / (R + G + B), rel=1e-12, abs=0)
    assert f["chr_idx_erythema"] == pytest.approx(np.log10(R) - np.log10(G), rel=1e-12, abs=0)
    L, a, b = rgb2lab(np.array([[COL]], float) / 255)[0, 0]
    assert f["chr_lab_L_mean"] == pytest.approx(L, abs=1e-12)
    assert f["chr_lab_a_mean"] == pytest.approx(a, abs=1e-12)
    assert f["chr_lab_b_mean"] == pytest.approx(b, abs=1e-12)
    assert f["chr_idx_a_over_L"] == pytest.approx(a / L, abs=1e-12)
    assert f["chr_idx_chroma_ab"] == pytest.approx(np.hypot(a, b), abs=1e-12)
    assert f["chr_idx_hue_ab"] == pytest.approx(np.degrees(np.arctan2(b, a)), abs=1e-9)
    assert f["chr_idx_red_frac"] == float(a > 20)
    h, s, v = rgb2hsv(np.array([[COL]], float) / 255)[0, 0]
    assert f["chr_hsv_hshift_mean"] == pytest.approx((h + 0.5) % 1, abs=1e-12)
    assert f["chr_hsv_s_mean"] == pytest.approx(s, abs=1e-12)
    assert f["chr_hsv_v_mean"] == pytest.approx(v, abs=1e-12)
    # histogram: everything in one bin, entropy 0
    assert f[f"chr_hist_r_b{200 // 16 + 1:02d}of16"] == 1.0
    assert f["chr_ent_r"] == 0.0


def test_two_colour_mixture_analytic():
    rgb = img(COL)
    rgb[:, 25:] = (100, 40, 30)  # half and half
    f = ch.extract(rgb, np.ones(rgb.shape[:2], bool), bins=8)
    assert f["chr_rgb_r_mean"] == 150.0
    assert f["chr_rgb_r_sd"] == 50.0
    assert f["chr_ent_r"] == pytest.approx(1.0)  # two equal bins
    assert f["chr_idx_r_chroma"] == pytest.approx((200 / 340 + 100 / 170) / 2)


def test_extremes_excluded_by_default_and_kept_on_request():
    rgb = img(COL)
    rgb[0] = 0
    rgb[1] = (255, 10, 10)
    m = np.ones(rgb.shape[:2], bool)
    assert ch.extract(rgb, m)["chr_n_pixels"] == 38 * 50
    assert ch.extract(rgb, m)["chr_rgb_r_mean"] == 200.0
    assert ch.extract(rgb, m, exclude_extremes=False)["chr_n_pixels"] == 40 * 50


@pytest.mark.parametrize("mask", [None, np.ones((3, 3), bool), np.ones((40, 50), int), np.zeros((40, 50), bool)])
def test_bad_or_missing_mask_raises(mask):
    with pytest.raises(ValueError):
        ch.extract(img(COL), mask)


def test_families_and_stable_columns():
    f = ch.extract(img(COL), np.ones((40, 50), bool), bins=4)
    fam = ch.feature_families(list(f) + ["str_vessel_density"])
    assert fam["chr_n_pixels"] == "meta" and np.isnan(fam["str_vessel_density"])
    assert set(fam.dropna()) == {"meta", "rgb_stats", "hsv_stats", "lab_stats", "index", "histogram", "entropy"}
    cols = ch.chromatic_columns(f)
    assert "chr_n_pixels" not in cols and len(cols) == len(f) - 1
    assert list(ch.extract(img((90, 60, 50)), np.ones((40, 50), bool), bins=4)) == list(f)  # same names, same order
    assert len(ch.chromatic_columns(f, ["histogram"])) == 6 * 4
