# PallorShift

**Research question.** Non-invasive anaemia screening models (smartphone photos of conjunctiva, tongue, nails) read *colour*,
the very channel that melanin, ambient lighting and camera white-balance corrupt. PallorShift tests whether that is why these
models fail across regions, devices and demographic groups. It measures how **calibration** (not just AUC) transfers across
sites and strata, decomposes shift into covariate, label-instrument and concept components, and compares matched
chromatic-only, structural-only and combined models on existing datasets (SEWA Rural, India; CP-AnemiC, Ghana).

## Privacy constraint (hard rule)

The datasets contain **identifiable patient photographs**. They must never be committed, pushed, uploaded, shared or pasted
anywhere. All image processing stays on the local machine. Only aggregate statistics, metrics and figures leave the project.
`data/` and all image, array and weight formats are git-ignored. Do not weaken `.gitignore`.

## Setup on a fresh machine

Requires Python 3.12 (3.10+ should work) and git.

```bash
git clone <repo> PallorShift && cd PallorShift
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
python -m pip install --upgrade pip
# 1) PyTorch FIRST, from the cu128 index only (covers sm_89 Ada and sm_120 Blackwell):
pip install -r requirements-torch.txt
# 2) Everything else (no torch, no index directives):
pip install -r requirements.txt
# 3) Verify hardware and a real CUDA matmul (must PASS); writes logs/phase0_environment.txt
python scripts/verify_environment.py
# 4) Install the privacy pre-commit guard (git hooks do not travel with a clone):
cp scripts/pre-commit-hook.sh .git/hooks/pre-commit
```

Recreate the venv from these files on every machine; never copy a `.venv` between machines.

Every figure is saved through `pallorshift.utils.figures.save_figure(fig, name, contains_imagery=...)`. Figures with any
patient image content go to the git-ignored `results/figures_private/`.

Copy `.env.example` to `.env` and add a Hugging Face read token for the gated SEWA dataset.

## Full context

See **[CLAUDE.md](CLAUDE.md)**: thesis, claims, datasets, known data issues, constraints, roadmap and changelog.
