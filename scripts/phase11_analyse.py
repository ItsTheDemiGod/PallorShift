"""Phase 11 Claim 3 analysis on the runner's unit files (registration v2 §6-§10; all logic in
`pallorshift.evaluation.claim3_analysis`). Writes results/tables/phase11_*.csv, phase11_verdict.json and the figure
phase11_delta (svg, pdf). Committed before any real-image Claim 3 feature existed (D-117).

Usage:
  python scripts/phase11_analyse.py [--units data/processed/phase11_claim3_units]
      [--sites eyes_defy_conjunctiva girija_palm girija_eye] [--n-boot 2000] [--out results/tables] [--no-labels]

Refuses any units directory whose path contains "dryrun": no outcome is ever computed on dry-run output (Phase 11a).
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pallorshift import config  # noqa: E402
from pallorshift.evaluation import claim3_analysis as A  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--units", default=str(config.DATA_PROCESSED / "phase11_claim3_units"))
    ap.add_argument("--sites", nargs="+", default=list(A.PRIMARY + A.SECONDARY))
    ap.add_argument("--n-boot", type=int, default=A.N_BOOT)
    ap.add_argument("--out", default=str(config.TABLES))
    ap.add_argument("--no-labels", action="store_true", help="robustness only (no label is read)")
    a = ap.parse_args(argv)
    if "dryrun" in str(Path(a.units).resolve()).lower():
        raise SystemExit("refused: no ICC, Δ, AUROC or verdict is computed on dry-run output")
    res = A.run_all(a.units, a.sites, a.out, a.n_boot, labels=not a.no_labels)
    v = res["verdict"]["verdict_strong"]
    print("H3-X at the strong level:", v["verdict"], v["partial_which"], v["named_outcomes"])
    return res


if __name__ == "__main__":
    main()
