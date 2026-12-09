"""Phase 8.1 validation of the generalised decomposition (docs/claim1b_registration_v2.md section 6).
Thresholds are the registered ones; do not edit them after seeing results."""
import inspect
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pallorshift.config import RANDOM_SEED  # noqa: E402
from pallorshift.evaluation import decomposition as D  # noqa: E402

SEEDS = (RANDOM_SEED, 7)


@pytest.fixture(scope="module")
def gate():
    return D.generalised_gate(seeds=SEEDS)


def test_spline_fit_takes_no_labels():
    assert list(inspect.signature(D.fit_displacement_spline).parameters) == ["s_clean", "s_perturbed", "knots"]


def test_spline_nests_affine():
    s = np.random.default_rng(0).normal(size=1000)
    fit = D.fit_displacement_spline(s, 0.3 + 1.4 * s)
    assert np.abs(fit["residual"]).max() < 1e-9 and np.allclose(D.m_of_s(fit, s), 0.3 + 1.4 * s)


@pytest.mark.parametrize("seed", SEEDS)
def test_affine_gaussian_reproduces_closed_forms(gate, seed):
    A = gate[0][gate[0].seed == seed]
    assert len(A) == 36
    assert A.err_auroc.max() <= 0.002
    assert A.err_slope.max() <= 0.010
    assert A.err_intercept.max() <= 0.020


@pytest.mark.xfail(strict=True, reason="Phase 8.1 REGISTERED VALIDATION FAILED: D1 FAILS on curved_monotone at pi1 0.15 "
                   "(spline misfit, delta_y1 0.24/0.23 > 0.2), both seeds. Thresholds unchanged; PI decision pending.")
def test_hard_cases_hold_by_construction(gate):
    H = gate[1][gate[1].expect == "ok"]
    assert (H.d1 == "HOLDS").all() and (H.d2 == "HOLDS").all()
    assert H.err_auroc.max() <= 0.005
    assert H.err_slope.max() <= 0.025
    assert H.err_intercept.max() <= 0.050


def test_score_dependent_noise_detected_by_d1(gate):
    H = gate[1][gate[1].expect == "D1"]
    assert len(H) == 4 and (H.d1 == "FAILS").all()


def test_monotonicity_breaks_detected_by_d2(gate):
    H = gate[1][gate[1].expect == "D2"]
    assert len(H) == 8 and (H.d2 == "FAILS").all()
