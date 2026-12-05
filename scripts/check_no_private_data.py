"""Pre-commit guard: refuse to commit data, private figures, images, arrays, weights or .env.

Inspects only the files currently STAGED. Exits 1 and lists offenders, else exits 0. Works from any directory.
Installed as .git/hooks/pre-commit (not versioned: reinstall on every new machine, see CLAUDE.md).
"""
import subprocess
import sys
from pathlib import PurePosixPath

BLOCKED_EXT = {
    # images / video / DICOM
    ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp", ".gif", ".mp4", ".avi", ".mov", ".dcm",
    # arrays / tables / weights
    ".parquet", ".arrow", ".h5", ".hdf5", ".npz", ".npy", ".pkl", ".pt", ".pth", ".ckpt", ".safetensors",
}


def reason(path: str):
    p = PurePosixPath(path)  # git always reports forward-slash paths relative to the repo root
    if p.name == ".gitkeep":
        return None
    if p.parts[0] == "data":
        return "under data/"
    if p.parts[:2] == ("results", "figures_private"):
        return "under results/figures_private/"
    if p.suffix.lower() in BLOCKED_EXT:
        return f"blocked extension {p.suffix}"
    if p.name == ".env":
        return ".env file"
    return None


def staged_files():
    # -z: NUL-separated, no quoting of unusual names; --diff-filter=d: deletions are fine to commit
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "-z", "--diff-filter=d"],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout
    return [f for f in out.split("\0") if f]


def main() -> int:
    bad = [(f, r) for f in staged_files() if (r := reason(f))]
    if bad:
        print("BLOCKED: staged files that must never be committed:")
        for f, r in bad:
            print(f"  {f}  ({r})")
        print("Unstage them with: git restore --staged <path>")
        return 1
    print("check_no_private_data: staged set is clean.")
    return 0


if __name__ == "__main__":
    # self-check of the rules, run on every invocation (cheap)
    assert reason("data/raw/x.csv") and reason("results/figures_private/a.svg") and reason("x/IMG.JPG")
    assert reason(".env") and reason("w/model.SafeTensors") and not reason("data/raw/.gitkeep")
    assert not reason("results/figures/plot.svg") and not reason(".env.example")
    sys.exit(main())
