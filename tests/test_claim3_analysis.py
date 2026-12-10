"""Claim 3 analysis (Phase 11a) on SYNTHETIC features with planted answers; runner options --only / --synthetic-n;
one end-to-end run (runner on synthetic phantoms -> analysis -> verdict file). No real image or label is used."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pallorshift.evaluation import claim3_analysis as A  # noqa: E402
from pallorshift.evaluation.device_agreement import icc_two_condition_weighted  # noqa: E402
from pallorshift.features import structural as S  # noqa: E402

CHROM = [f"chr_x{j:03d}" for j in range(191)]
NB = 300
CROSS = {**{m: (0.3, 1.5) for m in A.ARMS["photo"]}, **{m: (1.5, 0.3) for m in A.ARMS["res"]}}
EQUAL = {m: (0.7, 0.7) for m in A.MEMBERS}
STRUCT_DOM = {m: (0.3, 1.5) for m in A.MEMBERS}


def make_site(name, n_part, sig, per_part=1, seed=0, rho=0.9):
    """Clean = participant effect + image noise (SD 0.1); perturbed = clean + sigma * e, e with a share rho common to
    all features of one family in an image. sig: member -> (sigma_structural, sigma_chromatic)."""
    rng = np.random.default_rng(seed)
    n, F = n_part * per_part, 191 + 73
    part = np.repeat([f"p{i}" for i in range(n_part)], per_part)
    clean = rng.normal(size=(n_part, F))[np.repeat(np.arange(n_part), per_part)] + 0.1 * rng.normal(size=(n, F))
    X, status = {A.CLEAN: clean}, {A.CLEAN: np.full(n, "ok", dtype=object)}
    for m, lv in A.SETTINGS:
        ss, sc = sig[m]
        shock = np.repeat(rng.normal(size=(n, 2)), [191, 73], axis=1)  # one common shock per family and image
        e = np.sqrt(rho) * shock + np.sqrt(1 - rho) * rng.normal(size=(n, F))
        X[(m, lv)] = clean + np.r_[np.full(191, sc), np.full(73, ss)] * e
        status[(m, lv)] = np.full(n, "ok", dtype=object)
    side = np.tile(np.array(["left", "right"]), n_part) if per_part == 2 else None
    return A.Site(name, [f"img{i}" for i in range(n)], part, side, CHROM, X, status)


def true_icc(sigma, v=1.01):
    """ICC(A,1) of clean x (variance v) against x + e, var(e) = sigma^2, no level shift: E[MSR] = 2v + sigma^2/2,
    E[MSE] = E[MSC] = sigma^2/2."""
    return v / (v + sigma ** 2 / 2)


def analyse(tmp_path, ed_sig, gi_sig, **kw):
    sites = {"eyes_defy_conjunctiva": make_site("eyes_defy_conjunctiva", 200, ed_sig, 1, seed=1),
             "girija_palm": make_site("girija_palm", 200, gi_sig, 2, seed=2)}
    return A.run_all(tmp_path, list(sites), tmp_path, n_boot=NB, labels=False, figures=False, site_data=sites, **kw)


# ------------------------------------------------------------------------------------------------ ICC primitives
def test_icc_masked_matches_device_agreement_and_never_sets_undefined_to_one():
    rng = np.random.default_rng(0)
    a, b = rng.normal(size=(50, 4)), rng.normal(size=(50, 4))
    b[:, 1] = a[:, 1] + 0.3
    W = rng.integers(0, 3, (7, 50)).astype(float)
    ia, ic = A.icc_masked(a, b, W)
    ra, rc = icc_two_condition_weighted(a, b, W)
    assert np.allclose(ia, ra) and np.allclose(ic, rc)
    const = np.full((50, 1), 7.25)
    assert np.isnan(A.icc_masked(const, const)[0]).all()          # 0/0: undefined, not 1
    a2 = a.copy()
    a2[:5, 0] = np.nan                                             # rows with NaN left out for that feature only
    assert np.isclose(A.icc_masked(a2, b)[0][0, 0], A.icc_masked(a[5:, :1], b[5:, :1])[0][0, 0])
    assert np.isclose(A.icc_masked(a2, b)[0][0, 2], A.icc_masked(a[:, 2:3], b[:, 2:3])[0][0, 0])


def test_auroc_and_joint_ab_match_reference_implementations():
    from sklearn.metrics import roc_auc_score

    from pallorshift.evaluation.calibration import calibration_intercept_and_slope

    rng = np.random.default_rng(3)
    y = rng.integers(0, 2, 300)
    x = np.round(y + rng.normal(size=300), 1)  # ties
    assert np.isclose(A.auroc_w(x, y)[0], roc_auc_score(y, x))
    w = rng.integers(0, 3, 300)
    idx = np.repeat(np.arange(300), w)
    assert np.isclose(A.auroc_w(x, y, w[None])[0], roc_auc_score(y[idx], x[idx]))
    p = 1 / (1 + np.exp(-(0.4 + 1.3 * (x - 0.5))))
    yy = rng.binomial(1, 1 / (1 + np.exp(-(0.2 + 0.7 * np.log(p / (1 - p))))))
    a, b = A.joint_ab(yy, p)
    s = calibration_intercept_and_slope(yy, p).slope
    assert np.isclose(a[0], s.details["slope_model_intercept"], atol=1e-6) and np.isclose(b[0], s.value, atol=1e-6)


# ------------------------------------------------------------------------------------------------ verdicts
def test_planted_crossover_on_both_sites_is_confirmed(tmp_path):
    v = analyse(tmp_path, CROSS, CROSS)["verdict"]["verdict_strong"]
    assert v["verdict"] == "CONFIRMED"
    assert all(h["status"] == "holds" for s in v["halves"].values() for h in s.values())
    assert json.loads((tmp_path / "phase11_verdict.json").read_text())["verdict_strong"]["verdict"] == "CONFIRMED"


def test_planted_crossover_on_one_site_is_partial_and_names_the_site(tmp_path):
    v = analyse(tmp_path, EQUAL, CROSS)["verdict"]["verdict_strong"]
    assert v["verdict"] == "PARTIALLY CONFIRMED"
    assert v["partial_which"] == ["both halves at girija_palm"]


def test_equal_robustness_is_not_confirmed_and_inconclusive_with_mde(tmp_path):
    v = analyse(tmp_path, EQUAL, EQUAL)["verdict"]["verdict_strong"]
    assert v["verdict"] == "NOT CONFIRMED"
    for s, halves in v["halves"].items():
        for h in halves.values():
            assert h["lo"] < 0 < h["hi"] and abs(h["delta"]) < A.MDE[s]
            assert h["status"] == "INCONCLUSIVE" and h["mde"] == A.MDE[s]


def test_structural_more_robust_in_both_families_is_structural_dominance(tmp_path):
    v = analyse(tmp_path, STRUCT_DOM, STRUCT_DOM)["verdict"]["verdict_strong"]
    assert v["named_outcomes"] == {"eyes_defy_conjunctiva": "structural dominance",
                                   "girija_palm": "structural dominance"}
    assert v["verdict"] == "PARTIALLY CONFIRMED" and v["partial_which"] == ["photo half at every primary site"]


def test_delta_recovers_planted_value_within_its_ci():
    site = make_site("girija_palm", 300, CROSS, 2, seed=5)
    r = A.robustness(site, NB)
    d = A.deltas(r, *A.default_sets(r, site.chrom))
    truth = {"photo": true_icc(0.3) - true_icc(1.5), "res": true_icc(1.5) - true_icc(0.3)}
    for arm, t in truth.items():
        x = d[(d.arm == arm) & (d.level == "strong")].iloc[0]
        assert x.lo <= t <= x.hi, (arm, x.delta, x.lo, x.hi, t)


def test_undefined_icc_is_listed_and_excluded_never_one():
    site = make_site("eyes_defy_conjunctiva", 150, CROSS, seed=6)
    j = site.features.index("st3_frangi_width")
    for k in site.X:
        site.X[k][:, j] = 3.0
    r = A.robustness(site, NB)
    rows = r.icc[r.icc.feature == "st3_frangi_width"]
    assert rows.icc_a1.isna().all() and (rows.zwanenburg_class == "undefined").all()
    d = A.deltas(r, *A.default_sets(r, site.chrom))
    x = d[(d.member == "downsample") & (d.level == "strong")].iloc[0]
    assert x.n_struct == 72
    pos = [site.features.index(f) for f in S.FEATURES if f != "st3_frangi_width"]
    assert np.isclose(x.median_struct, np.median(r.point[("downsample", "strong")][pos]))


def test_eligible_feature_sets_exactly_as_clarified():
    t1 = {f for f in S.FEATURES if S.TIERS[f] == 1}
    assert set(A.eligible_structural("white_balance")) == set(S.LUMINANCE) and len(S.LUMINANCE) == 18
    for m in ("exposure", "gamma"):
        assert len(A.eligible_structural(m)) == 49 and not t1 & set(A.eligible_structural(m))
    for m in A.ARMS["res"]:
        assert len(A.eligible_structural(m)) == 73
    # functional: wrecking ineligible features changes no photometric Δ
    base = make_site("eyes_defy_conjunctiva", 120, CROSS, seed=7)
    r0 = A.robustness(base, 100)
    d0 = A.deltas(r0, *A.default_sets(r0, base.chrom))
    rng = np.random.default_rng(1)
    for (m, lv), X in base.X.items():
        bad = {"white_balance": S.GREEN, "exposure": t1, "gamma": t1}.get(m, ())
        for f in bad:
            X[:, base.features.index(f)] = rng.normal(size=len(X)) * 50
    r1 = A.robustness(base, 100)
    d1 = A.deltas(r1, *A.default_sets(r1, base.chrom))
    photo = d0.member.isin(A.ARMS["photo"]) | (d0.arm == "photo")
    assert np.allclose(d0[photo].delta, d1[photo].delta) and np.allclose(d0[photo].lo, d1[photo].lo)
    assert d0[d0.member.isin(A.ARMS["res"])].n_struct.eq(73).all() and d0[photo & d0.member.notna()].n_chrom.eq(191).all()


def test_nan_rule_and_floor_block_follow_k6_and_k9(tmp_path):
    site = make_site("eyes_defy_conjunctiva", 100, CROSS, seed=8)
    site.X[("jpeg", "mild")][:6, site.features.index("chr_x005")] = np.nan       # 6% NaN at one setting -> dropped
    site.status[("downsample", "strong")][:11] = "blocked"                       # 11% blocked -> level not evaluated
    site.X[("downsample", "strong")][:11] = np.nan
    r = A.robustness(site, 100)
    assert r.dropped == {"chr_x005"} and not r.evaluated[("downsample", "strong")]
    assert r.evaluated[("downsample", "moderate")]
    d = A.deltas(r, *A.default_sets(r, site.chrom))
    arm = d[(d.arm == "res") & (d.level == "strong")].iloc[0]
    assert np.isnan(arm.delta) and "K2" in arm.status
    assert d[d.member.isin(A.ARMS["photo"])].n_chrom.dropna().eq(190).all()
    v = A.verdict(d, ("eyes_defy_conjunctiva",))
    assert v["halves"]["eyes_defy_conjunctiva"]["res"]["status"] == "undefined"


# ------------------------------------------------------------------------------------------------ informativeness
@pytest.fixture(scope="module")
def girija_labelled(tmp_path_factory):
    out = tmp_path_factory.mktemp("gi")
    site = make_site("girija_palm", 120, CROSS, 2, seed=9)
    rng = np.random.default_rng(10)
    clean_p = site.X[A.CLEAN][::2]
    score = clean_p[:, 0] + clean_p[:, 200] + 0.5 * rng.normal(size=120)
    y = pd.Series((score > np.quantile(score, 0.7)).astype(int), index=site.participant[::2])
    res = A.run_all(out, ["girija_palm"], out, n_boot=50, labels=True, figures=False, primary=("girija_palm",),
                    site_data={"girija_palm": site}, label_data={"girija_palm": y})
    return out, res, site


def test_informativeness_cv_has_no_participant_leakage(girija_labelled):
    _, res, site = girija_labelled
    for fam, cv in res["info"]["girija_palm"]["cv"].items():
        part = site.participant[cv["rows"]]
        assert len(cv["folds"]) == 5
        for (tr, te), inner in zip(cv["folds"], cv["inner"]):
            assert not set(part[tr]) & set(part[te])
            assert set(tr) | set(te) == set(range(len(part)))
            for itr, ite in inner:
                assert not set(part[itr]) & set(part[ite]) and set(itr) | set(ite) == set(tr)
    with pytest.raises(AssertionError):
        A._assert_disjoint(np.array(["a", "a", "b"]), [(np.array([0]), np.array([1, 2]))])


def test_every_girija_output_carries_the_caveat_verbatim(girija_labelled):
    out, res, _ = girija_labelled
    for k in ("informativeness_features", "informativeness_families", "matched_information"):
        df = pd.read_csv(out / f"phase11_{k}.csv")
        assert len(df) and (df.caveat == A.CAVEAT).all(), k
    v = json.loads((out / "phase11_verdict.json").read_text())
    assert v["informativeness"]["girija_palm"]["caveat"] == A.CAVEAT
    assert A.CAVEAT == ("H-DEF supported by the pre-registered rule, but resting mainly on P1 (whole-number heaping); "
                        "class = probable donor-deferral label at Hb <12.5; continuous Hb unusable.")
    families = pd.read_csv(out / "phase11_informativeness_families.csv")
    assert {"chromatic", "structural", "structural_tier1"} <= set(families.family)
    md = pd.read_csv(out / "phase11_matched_information.csv")
    wb = md[(md.member == "white_balance")].features_struct.iloc[0].split(";")
    assert len(wb) == 10 and set(wb) <= set(S.LUMINANCE)


def test_eyes_defy_shaped_site_runs_every_registered_analysis(tmp_path, monkeypatch):
    """Italy strata (from IDs), model-level secondary, H3-S, India vs Italy, figure: all on synthetic data."""
    from pallorshift import config

    monkeypatch.setattr(config, "FIGURES", tmp_path / "fig")
    monkeypatch.setattr(config, "LOGS", tmp_path / "logs")
    site = make_site("eyes_defy_conjunctiva", 160, CROSS, seed=11)
    ids = [f"ED-India-{i + 1}" for i in range(60)] + [f"ED-Italy-{i + 1}" for i in range(100)]
    site.images, site.participant, site.stratum = ids, np.array(ids), A._stratum("eyes_defy_conjunctiva", ids)
    rng = np.random.default_rng(12)
    c = site.X[A.CLEAN]
    y = pd.Series(((c[:, 3] + c[:, 210] + 0.5 * rng.normal(size=160)) > 0.3).astype(int), index=ids)
    folds = pd.Series(rng.permutation(np.arange(160) % 5), index=ids)
    res = A.run_all(tmp_path, ["eyes_defy_conjunctiva"], tmp_path, n_boot=50, labels=True, figures=True,
                    primary=("eyes_defy_conjunctiva",), site_data={"eyes_defy_conjunctiva": site},
                    label_data={"eyes_defy_conjunctiva": y}, fold_map=folds)
    T = res["tables"]
    assert set(T["delta"].stratum) == {"all", "India", "Italy_1_31", "Italy_32_123"}
    assert {"tier1", "tier2", "tier3", "primary"} == set(T["delta"].set)
    ml = T["model_level"]
    mla = ml[ml.stratum == "all"]
    assert len(mla) == 36 and mla.status.eq("ok").all() and mla.d_auroc.notna().all() and mla.b_perturbed.notna().all()
    assert np.allclose(mla.auroc_clean[mla.family == "chromatic"], mla.auroc_clean.iloc[0])  # same clean model
    assert set(ml.stratum) == {"all", "India", "Italy_1_31", "Italy_32_123"}
    assert ml[ml.stratum != "all"].status.isin(["ok", A.NOT_COMPUTABLE]).all()
    h = T["h3s"].set_index("stratum").loc["all"]
    assert h.lo <= h.difference <= h.hi and h.n_participants == 160 and len(T["h3s"]) == 4
    # strata inherit the site-level §3 drops and floor decisions (K6 i, K9)
    d = T["delta"][(T["delta"].set == "primary") & T["delta"].member.notna()]
    assert (d.groupby(["member", "level"]).n_chrom.nunique() == 1).all()
    assert set(T["icc"].stratum) == set(T["h3t1"].stratum) == {"all", "India", "Italy_1_31", "Italy_32_123"}
    assert set(T["matched_information"].stratum) == {"all", "India", "Italy_1_31", "Italy_32_123"}
    assert set(T["india_italy_domain"].comparison) == {"India vs Italy (pooled)", "India vs Italy_1_31",
                                                       "India vs Italy_32_123"}
    assert T["india_italy_smd"].median_abs_hedges_g.notna().any()
    fam = T["informativeness_families"]
    assert set(fam.stratum) >= {"all", "India"} and (fam.caveat.fillna("") == "").all()
    assert (tmp_path / "fig" / "phase11_delta.svg").exists() and (tmp_path / "fig" / "phase11_delta.pdf").exists()
    assert len(T["h3t1"][T["h3t1"].stratum == "all"]) == 9


# ------------------------------------------------------------------------------------------------ runner options
def _runner():
    spec = importlib.util.spec_from_file_location("phase11_claim3_run", ROOT / "scripts" / "phase11_claim3_run.py")
    M = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(M)
    return M


LEVELS = {"levels": {"white_balance": {"mild": 378.2, "moderate": 807.7, "strong": 1300.5},
                     "exposure": {"mild": 0.1471, "moderate": 0.2942, "strong": 0.4413},
                     "gamma": {"mild": -0.1087, "moderate": -0.2175, "strong": -0.3262},
                     "gaussian_blur": {"mild": 0.5, "moderate": 1.5, "strong": 3.5},
                     "downsample": {"mild": 2, "moderate": 4, "strong": 8},
                     "jpeg": {"mild": 10, "moderate": 25, "strong": 50}}}


def test_synthetic_n_defaults_to_the_original_four_ids():
    M = _runner()
    assert M.SYNTHETIC_SEEDS == range(1000, 1004)
    assert M.image_ids("synthetic") == ["1000", "1001", "1002", "1003"]
    assert M.image_ids("synthetic", 6) == [str(i) for i in range(1000, 1006)]


def test_only_raises_on_an_unknown_id(tmp_path):
    (tmp_path / "only.json").write_text(json.dumps({"synthetic": ["1001", "9999"]}))
    with pytest.raises(ValueError, match="9999"):
        _runner().main(["--sites", "synthetic", "--out", str(tmp_path / "u"), "--only", str(tmp_path / "only.json")])
    assert not list((tmp_path / "u").rglob("*.json"))


def test_only_restricts_the_run_and_unit_format_is_unchanged(tmp_path):
    lv = tmp_path / "levels.json"
    lv.write_text(json.dumps(LEVELS))
    (tmp_path / "only.json").write_text(json.dumps({"synthetic": ["1002"]}))
    out = tmp_path / "u"
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "phase11_claim3_run.py"), "--sites", "synthetic",
                        "--workers", "4", "--out", str(out), "--levels", str(lv), "--only",
                        str(tmp_path / "only.json")], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr
    files = list(out.rglob("*.json"))
    assert len(files) == 19 and {p.parent.name for p in files} == {"1002"}
    keys = {"site", "image", "perturbation", "level", "magnitude", "tissue_short_side", "commit", "python", "numpy",
            "scipy", "skimage", "gudhi", "pillow", "status", "seconds"}
    for p in files:
        rec = json.loads(p.read_text())
        assert set(rec) == keys | ({"features"} if rec["status"] == "ok" else set())


# ------------------------------------------------------------------------------------------------ end to end
def test_end_to_end_runner_then_analysis_writes_the_verdict(tmp_path):
    lv = tmp_path / "levels.json"
    lv.write_text(json.dumps(LEVELS))
    units = tmp_path / "units"
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "phase11_claim3_run.py"), "--sites", "synthetic",
                        "--workers", "4", "--out", str(units), "--levels", str(lv)],
                       capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stderr
    res = A.run_all(units, ["synthetic"], tmp_path / "tables", n_boot=50, labels=False, figures=False,
                    primary=("synthetic",))
    v = json.loads((tmp_path / "tables" / "phase11_verdict.json").read_text())  # strict JSON (no NaN tokens)
    assert v["verdict_strong"]["verdict"] in ("CONFIRMED", "PARTIALLY CONFIRMED", "NOT CONFIRMED")
    assert set(v["verdict_strong"]["halves"]["synthetic"]) == {"photo", "res"}
    flow = pd.read_csv(tmp_path / "tables" / "phase11_flow.csv")
    assert (flow.stage == "listed for the run").any()
    icc = res["tables"]["icc"]
    assert set(icc.feature) == set(res["robustness"]["synthetic"].names) and len(set(icc.feature)) == 264
    assert not res["robustness"]["synthetic"].evaluated[("downsample", "strong")]  # 256-px phantoms: k = 8 blocked


def test_analysis_script_refuses_dry_run_output(tmp_path):
    spec = importlib.util.spec_from_file_location("phase11_analyse", ROOT / "scripts" / "phase11_analyse.py")
    M = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(M)
    with pytest.raises(SystemExit, match="refused"):
        M.main(["--units", str(tmp_path / "phase11_dryrun")])
