"""Phase 8 formula gate for the Claim 1b decomposition (src/pallorshift/evaluation/decomposition.py).

The acceptance criteria and BOTH negative controls are plain assertions: the negative controls assert that the two
known-wrong readings (gamma_hat for gamma_eff; sample mean of s for mu_bar) are wrong by a clear margin, so neither bug
can come back unnoticed."""
import inspect
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import special

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pallorshift.config import RANDOM_SEED  # noqa: E402
from pallorshift.evaluation import decomposition as D  # noqa: E402
from pallorshift.evaluation.calibration import calibration_intercept_and_slope  # noqa: E402

SEEDS = (RANDOM_SEED, 7)


@pytest.fixture(scope="module")
def gate():
    return D.formula_gate(seeds=SEEDS, n=D.GATE_N)


def test_fit_displacement_takes_no_labels():
    assert list(inspect.signature(D.fit_displacement).parameters) == ["s_clean", "s_perturbed"]


def test_fit_displacement_recovers_exact_affine_map():
    s = np.random.default_rng(0).normal(size=500)
    a, b, r = D.fit_displacement(s, 0.3 + 1.4 * s)
    assert a == pytest.approx(0.3) and b == pytest.approx(0.4) and np.abs(r).max() < 1e-12


def test_mu_bar_is_unweighted_class_mean_not_sample_mean():
    s, y = np.array([0.0, 0.0, 0.0, 4.0]), np.array([0, 0, 0, 1])
    assert D.mu_bar(s, y) == 2.0 and s.mean() == 1.0


def test_gamma_eff_rejects_order_reversal():
    with pytest.raises(ValueError):
        D.gamma_eff(0.5, -1.0)


def test_logistic_ab_matches_project_calibration_fit():
    rng = np.random.default_rng(1)
    x = rng.normal(size=5000)
    y = (rng.random(5000) < special.expit(0.4 + 0.7 * x)).astype(int)
    r = calibration_intercept_and_slope(y, special.expit(x))
    a, b = D.logistic_ab(y, x)
    assert a == pytest.approx(r.slope.details["slope_model_intercept"], abs=1e-6)
    assert b == pytest.approx(r.slope.value, abs=1e-6)


def test_gate_clean_cohort_is_calibrated(gate):
    # truth (0, 1) within 4 Wald SE in all 72 cells (a fixed 0.02 on the joint intercept is ~2 SE at prevalence 0.05)
    assert (gate.clean_a.abs() / gate.clean_a_se).max() <= 4 and ((gate.clean_b - 1).abs() / gate.clean_b_se).max() <= 4
    assert gate.clean_a.abs().max() <= 0.05 and (gate.clean_b - 1).abs().max() <= 0.01


@pytest.mark.parametrize("seed", SEEDS)
def test_gate_acceptance(gate, seed):
    g = gate[gate.seed == seed]
    assert len(g) == 36
    assert g.err_auroc.max() <= 0.002
    assert g.err_slope.max() <= 0.010
    assert g.err_intercept.max() <= 0.020


def test_gate_negative_control_gamma_hat_for_gamma_eff_is_wrong(gate):
    assert gate.neg_err_auroc_gamma_hat.max() > 0.03


def test_gate_negative_control_sample_mean_for_mu_bar_is_wrong(gate):
    assert gate.neg_err_intercept_sample_mean.max() > 0.3


def test_monte_carlo_fallback_agrees_on_gaussian_grid(gate):
    assert gate.err_auroc_mc.max() <= 0.002
    assert (gate.auroc_mc - gate.auroc_pred).abs().max() <= 0.002
