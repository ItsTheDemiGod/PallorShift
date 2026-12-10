"""Phase 11 runner on SYNTHETIC phantoms: complete run, skip-on-restart, interruption recovery."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("phase11_claim3_run", ROOT / "scripts" / "phase11_claim3_run.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

LEVELS = {"levels": {"white_balance": {"mild": 378.2, "moderate": 807.7, "strong": 1300.5},
                     "exposure": {"mild": 0.1471, "moderate": 0.2942, "strong": 0.4413},
                     "gamma": {"mild": -0.1087, "moderate": -0.2175, "strong": -0.3262},
                     "gaussian_blur": {"mild": 0.5, "moderate": 1.5, "strong": 3.5},
                     "downsample": {"mild": 2, "moderate": 4, "strong": 8},
                     "jpeg": {"mild": 10, "moderate": 25, "strong": 50}}}


def test_interrupted_run_resumes_to_identical_complete_output(tmp_path):
    lv = tmp_path / "levels.json"
    lv.write_text(json.dumps(LEVELS))
    out = tmp_path / "units"
    cmd = [sys.executable, str(ROOT / "scripts" / "phase11_claim3_run.py"), "--sites", "synthetic", "--workers", "4",
           "--out", str(out), "--levels", str(lv)]
    # returns only once every worker has released the pipes, i.e. no orphan survives the hard stop
    first = subprocess.run(cmd + ["--stop-after", "10"], capture_output=True, text=True, timeout=600)
    assert first.returncode == 3, first.stderr  # simulated hard interruption
    partial = {p: p.read_text() for p in out.rglob("*.json")}
    assert 10 <= len(partial) < 4 * 19
    second = subprocess.run(cmd, capture_output=True, text=True, timeout=900)  # restart
    assert second.returncode == 0, second.stderr
    assert f"{4 * 19 - len(partial)} units to run" in second.stdout
    assert f"done {4 * 19 - len(partial)}, failed 0" in second.stdout
    files = sorted(out.rglob("*.json"))
    assert len(files) == 4 * 19
    assert not list(out.rglob("*.tmp"))
    assert all(p.read_text() == txt for p, txt in partial.items())  # nothing recomputed
    recs = [json.loads(p.read_text()) for p in files]
    assert all(r["status"] in ("ok", "blocked") and r["commit"] for r in recs)
    ok = [r for r in recs if r["status"] == "ok"]
    assert all(len(r["features"]) == 73 + 191 + 1 and "chr_n_pixels" in r["features"] for r in ok)  # + pixel count
    blocked = [r for r in recs if r["status"] == "blocked"]
    assert all(r["perturbation"] == "downsample" for r in blocked)  # 256-px phantoms: k = 8 leaves < 64 px
    third = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    assert "0 units to run" in third.stdout and "done 0, failed 0" in third.stdout
