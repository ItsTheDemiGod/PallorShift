"""Percentile bootstrap for any metric, and PAIRED bootstrap of a difference between two statistics (Phase 4).

A statistic is any callable taking the resampled arrays (in the order passed) and returning a float or a
MetricResult. Resampling is by row, so every array is indexed with the same indices, and that pairing is what a
paired comparison needs. With `strata`, rows are resampled within each stratum and stratum sizes are kept fixed, e.g.
strata = domain label (source/target) for a two-domain degradation statistic in Phase 5.
Resamples on which the statistic is NaN (e.g. a single class drawn) are counted in n_failed and excluded; check
n_failed before trusting the interval.
"""
from dataclasses import dataclass

import numpy as np

from pallorshift.config import RANDOM_SEED


@dataclass(frozen=True)
class BootstrapResult:
    point: float
    lower: float
    upper: float
    ci_level: float
    n_resamples: int
    n_failed: int
    n: int

    def contains(self, x: float) -> bool:
        return self.lower <= x <= self.upper


def _value(r) -> float:
    return float(getattr(r, "value", r))


def _indices(n, strata, rng):
    if strata is None:
        return rng.integers(0, n, n)
    return np.concatenate([rng.choice(g, len(g), replace=True) for g in strata])


def _run(stat, arrays, n_resamples, ci, seed, strata):
    arrays = [np.asarray(a) for a in arrays]
    n = len(arrays[0])
    if any(len(a) != n for a in arrays):
        raise ValueError("all arrays must have the same length")
    if not 0 < ci < 1 or n_resamples < 1:
        raise ValueError("need 0 < ci < 1 and n_resamples >= 1")
    groups = None if strata is None else [np.flatnonzero(np.asarray(strata) == s) for s in np.unique(strata)]
    rng = np.random.default_rng(seed)
    point = stat(*arrays)
    draws = np.empty(n_resamples)
    for i in range(n_resamples):
        idx = _indices(n, groups, rng)
        draws[i] = stat(*(a[idx] for a in arrays))
    ok = draws[np.isfinite(draws)]
    a = (1 - ci) / 2
    lo, hi = (np.quantile(ok, [a, 1 - a]) if len(ok) else (np.nan, np.nan))
    return BootstrapResult(float(point), float(lo), float(hi), ci, n_resamples, int(n_resamples - len(ok)), n)


def bootstrap_ci(statistic, *arrays, n_resamples: int = 2000, ci: float = 0.95, seed: int = RANDOM_SEED,
                 strata=None) -> BootstrapResult:
    """Point estimate on the full data and a percentile CI."""
    return _run(lambda *a: _value(statistic(*a)), arrays, n_resamples, ci, seed, strata)


def paired_bootstrap_difference(statistic_a, statistic_b, *arrays, n_resamples: int = 2000, ci: float = 0.95,
                                seed: int = RANDOM_SEED, strata=None) -> BootstrapResult:
    """a(arrays) - b(arrays), with both statistics computed on the SAME resample each time. The CI is therefore for
    the difference itself and accounts for the correlation between a and b, which two separate CIs would ignore."""
    return _run(lambda *a: _value(statistic_a(*a)) - _value(statistic_b(*a)), arrays, n_resamples, ci, seed, strata)
