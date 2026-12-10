"""Perturbation module: identity at magnitude 0, determinism, identical mask geometry, monotone magnitude->statistic."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pallorshift.features import perturbations as P  # noqa: E402

ALL = list(P.PERTURBATIONS)
MAG = {"white_balance": -1500.0, "illuminant_change": 0.6, "exposure": 0.5, "gamma": 0.3, "melanin": 0.2,
       "jpeg": 40.0, "rotation": 4.0, "translation": 7.0, "gaussian_blur": 1.5, "downsample": 4}


def scene(seed=0, shape=(64, 80)):
    rng = np.random.default_rng(seed)
    img = np.clip(rng.normal((170, 90, 80), 25, (*shape, 3)), 1, 254).astype(np.uint8)  # conjunctiva-like reds
    mask = np.zeros(shape, bool)
    mask[16:48, 20:60] = True
    return img, mask


@pytest.mark.parametrize("name", ALL)
def test_identity_at_zero_is_pixel_identical(name):
    img, mask = scene()
    out, m, prm = P.apply(name, img, 0.0, mask=mask)
    assert out.dtype == np.uint8 and np.array_equal(out, img) and np.array_equal(m, mask) and prm["identity"]
    assert out is not img  # a copy, never the input


@pytest.mark.parametrize("name", ALL)
def test_deterministic_given_seed_and_input_untouched(name):
    img, mask = scene()
    keep = img.copy()
    a = P.apply(name, img, MAG[name], mask=mask, seed=7)
    b = P.apply(name, img, MAG[name], mask=mask, seed=7)
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]) and a[2] == b[2]
    assert np.array_equal(img, keep)
    assert not np.array_equal(a[0], img)  # a non-zero magnitude does something


@pytest.mark.parametrize("name", ["rotation", "translation"])
def test_geometric_controls_move_mask_with_image(name):
    # an image whose colour encodes position inside the mask: after the transform, the mask must still cover
    # exactly the transformed tissue (marker colour), nothing else
    img = np.zeros((64, 80, 3), np.uint8)
    mask = np.zeros((64, 80), bool)
    mask[20:44, 25:55] = True
    img[mask] = (200, 60, 50)
    out, m, prm = P.apply(name, img, MAG[name], mask=mask, seed=3)
    marker = (out == (200, 60, 50)).all(-1)
    if name == "translation":
        assert np.array_equal(m, marker) and m.sum() == mask.sum()
    else:  # bilinear image vs nearest mask: agree except a one-pixel rim
        assert (m & marker).sum() / m.sum() > 0.9 and abs(int(m.sum()) - int(mask.sum())) / mask.sum() < 0.05
    other = P.apply(name, img, MAG[name], mask=mask, seed=4)[2]
    assert prm != other or name == "rotation"  # the seed picks the direction


@pytest.mark.parametrize("name,stat,direction", [("white_balance", "log_b_over_r", 1), ("illuminant_change", "log_g_over_rb", 1),
                                                 ("exposure", "L_mean", 1), ("gamma", "L_mean", -1), ("melanin", "L_mean", -1)])
def test_magnitude_maps_monotonically_to_its_statistic(name, stat, direction):
    img, mask = scene(shape=(48, 48))
    mags = {"white_balance": [-3000, -1500, 0, 1500, 4000], "illuminant_change": [-0.5, 0, 0.5, 1.0, 1.5],
            "exposure": [-1.0, -0.5, 0, 0.3, 0.6], "gamma": [-0.4, -0.2, 0, 0.2, 0.4], "melanin": [0, 0.1, 0.2, 0.4, 0.8]}[name]
    vals = [P.colour_statistics(P.apply(name, img, m)[0][mask])[stat] for m in mags]
    assert np.all(np.diff(vals) * direction > 0), vals


def test_jpeg_error_grows_as_quality_falls():
    img, _ = scene()
    err = [np.abs(P.jpeg(img, m)[0].astype(int) - img).mean() for m in (5, 25, 50, 90)]
    assert np.all(np.diff(err) > 0)


def test_physical_directions_and_known_values():
    g = P.wb_gains(-2000)  # warmer source than the camera assumes: red up, blue down
    assert g[0] > 1 > g[2] and g[1] == 1
    assert np.allclose(P.wb_gains(0), 1)
    assert np.allclose(P.bradford_matrix(P.XY_D65, P.XY_D65), np.eye(3))
    assert P.MELANIN_EPS[0] == 1 and P.MELANIN_EPS[0] < P.MELANIN_EPS[1] < P.MELANIN_EPS[2]
    x = np.array([[[128, 64, 32]]], np.uint8)
    assert np.array_equal(P.linear_to_srgb(P.srgb_to_linear(x)), x)  # 8-bit round trip is exact
    with pytest.raises(ValueError):
        P.melanin(x, -0.1)
