"""Phase 12: synthetic end-to-end smoke test of scripts/phase12_claim1_v2.py (A, B, C, verdict); real loaders are
replaced by synthetic frames, so no real data is read."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]


def frame(n, prev, shift, seed, name):
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < prev).astype(int)
    X = rng.normal(0, 1, (n, 4)) + np.outer(y, [1.2, 0.5, 0, 0]) + shift
    f = pd.DataFrame(X, columns=[f"chr_f{i}" for i in range(4)]).assign(
        y=y, participant=[f"{name}{i}" for i in range(n)], stratum=np.where(np.arange(n) % 2, "India", "Italy_1_31"))
    f.attrs["name"] = name
    return f


@pytest.fixture
def S(tmp_path, monkeypatch):
    import phase12_claim1_v2 as S
    monkeypatch.setattr(S, "PRIV", tmp_path / "priv")
    monkeypatch.setattr(S, "TAB", tmp_path / "tab")
    monkeypatch.setattr(S, "FIG", tmp_path / "fig")
    (tmp_path / "priv").mkdir()
    return S


def test_analysis_a_and_b_synthetic(S, monkeypatch):
    cols = [f"chr_f{i}" for i in range(4)]
    D = {"Eyes-Defy": frame(200, 0.42, 0.0, 1, "Eyes-Defy"), "Girija eye": frame(400, 0.16, 0.3, 2, "Girija eye")}
    monkeypatch.setattr(S, "load_a", lambda: (D, cols))
    a = SimpleNamespace(n_boot=30, n_jobs=1)
    S.analysis_a(a)
    T = pd.read_csv(S.TAB / "T2a_transfer_summary.csv")
    assert set(T.regime) <= {"R1", "R2", "R3", "R4"} and T.gate_passed.all() and len(T) == 2
    import phase9_collings as P9
    rng = np.random.default_rng(3)
    y = (rng.random(94) < 0.4).astype(int)
    lx = rng.normal(25 - 6 * y, 4)
    monkeypatch.setattr(P9, "load", lambda: pd.DataFrame({"lx5": lx, "iph": 1.6 * lx + rng.normal(0, 2, 94), "y": y}))
    S.analysis_b(a)
    Bt = pd.read_csv(S.TAB / "T4a_collings_equivalence.csv").iloc[0]
    assert Bt.calibration_fails and Bt.regime in ("R1", "R4")
    Al = pd.read_csv(S.TAB / "T4b_collings_alignment_splits.csv")
    assert len(Al) == 40 and (Al.aligned_ici < Al.raw_ici).mean() > 0.9


def test_analysis_c_verdict_figures_synthetic(S, monkeypatch):
    import phase8_1_repairs as P81
    test_analysis_a_and_b_synthetic(S, monkeypatch)  # A and B tables first (20 alignment splits)
    rng = np.random.default_rng(4)
    n = 150
    y = (rng.random(n) < 0.4).astype(int)
    X = rng.normal(0, 1, (n, 4)) + np.outer(y, [1.5, 0.5, 0, 0])
    cols = [f"chr_f{i}" for i in range(4)]
    parts = []
    for p, lev, sh, noise in (("none", "identity", 0, 0), ("wb", "L1", 0.8, 0), ("wb", "L2", 0.8, 3.0)):
        Z = X + sh + rng.normal(0, noise, X.shape) if noise else X + sh
        parts.append(pd.DataFrame(Z, columns=cols).assign(participant=[f"p{i}" for i in range(n)], perturbation=p,
                                                          level=lev, magnitude=sh, y=y))
    F = pd.concat(parts, ignore_index=True)
    lab = pd.DataFrame({"participant": [f"p{i}" for i in range(n)], "y": y})
    monkeypatch.setattr(P81, "frame", lambda ds: (lab, F, cols))
    monkeypatch.setattr(S, "SEEDS", [42, 43])
    a = SimpleNamespace(n_boot=30, n_jobs=1)
    S.analysis_c(a)
    T = pd.read_csv(S.TAB / "T5_dose_response_fold_repeat.csv")
    assert set(T.perturbation) == {"none", "wb"} and (T.n_seeds_gate_passed == 2).all()
    l1 = T[T.level == "L1"].iloc[0]
    # a constant shift of every feature moves a linear logit by a constant: ranking identical, calibration-only
    assert l1.modal_regime == "R1" and bool(l1.shows_R1)
    S.verdict(a)
    V6 = pd.read_csv(S.TAB / "T6_verdict.csv")
    assert V6.iloc[-1].analysis == "OVERALL" and V6.iloc[-1].regime.startswith(("SUPPORTED", "PARTIALLY", "NOT"))
    import matplotlib
    matplotlib.use("Agg")
    from pallorshift import config
    monkeypatch.setattr(S, "FIG", config.RESULTS / "claim_1" / "v2" / "_smoke_figs")
    try:
        S.figures(a)
        assert len(list(S.FIG.glob("*.svg"))) == 4
    finally:
        import shutil
        shutil.rmtree(S.FIG, ignore_errors=True)
