<!-- CLAUDE.md section "Environment and hardware". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## Environment and hardware (LIVING SECTION)

This section records the machine the project is currently being developed on. It WILL change over the project's lifetime.
Whenever work resumes on a different machine, re-run `python scripts/verify_environment.py` (writes
`logs/phase0_environment.txt`) and **add a new dated entry below; do not overwrite old ones.**

Note: **NVIDIA RTX 50-series (Blackwell, compute capability 12.0 / sm_120) requires PyTorch cu128 or newer wheels.** CUDA
12.1 wheels lack sm_120 kernels and fail at the first GPU op with "no kernel image is available". `torch.cuda.is_available()`
returns True even then, so always verify with a real matmul (the verification script does this).

### Entry 2026-12-05: Phase 0 machine

| Item | Detected |
|---|---|
| OS | Windows 11 (10.0.26300) |
| Python | 3.12.4 via the `py` launcher (venv at `.venv`; plain `python` on this machine is the Microsoft Store placeholder) |
| CPU | AMD Ryzen 9 8940HX with Radeon Graphics, 32 logical cores |
| RAM | 15.22 GB |
| GPU | NVIDIA GeForce RTX 5070 Laptop GPU, 7.96 GB VRAM, compute capability 12.0 (sm_120, Blackwell) |
| NVIDIA driver | 596.13 (nvidia-smi reports driver CUDA 13.2) |
| PyTorch wheel | `torch 2.11.0+cu128`, `torchvision 0.26.0+cu128` from `https://download.pytorch.org/whl/cu128` |
| CUDA runtime (torch build) | 12.8; arch list sm_75, sm_80, sm_86, sm_90, sm_100, sm_120 |
| CUDA matmul verification | **PASSED** (512x512 on GPU, matches CPU result) |

Implications: about 8 GB VRAM and about 15 GB RAM on this machine, so batch sizes and shard processing must stay modest
here. Never hardcode these values; read them at runtime. (Phase 0.1 re-checked every value in this table against
`logs/phase0_environment.txt`, i.e. against detection, not assumption.)

### Planned second machine

A second machine with an **NVIDIA RTX 4060 Laptop GPU (Ada Lovelace, compute capability 8.9 / sm_89)** will be used later.
sm_89 is already covered by the installed cu128 wheels (arch list includes sm_80/sm_86/sm_90; sm_89 runs the sm_86 kernels
natively by binary compatibility within major version 8, and verification on that machine will confirm it). Add a new
dated entry for it when work moves there.

### Machine-switch checklist

1. Recreate the venv from scratch; **never copy `.venv` between machines.** `py -3.12 -m venv .venv`.
2. `pip install -r requirements-torch.txt` FIRST (it uses `--index-url` for cu128 only, so pip cannot fall back to a
   CPU-only torch), then `pip install -r requirements.txt` (no torch, no index directives).
3. `python scripts/verify_environment.py`; the CUDA matmul check must PASS. Add a dated entry above.
4. Reinstall the privacy pre-commit hook: `cp scripts/pre-commit-hook.sh .git/hooks/pre-commit`. Git hooks live in
   `.git/hooks`, which is **not** versioned and does **not** travel with a clone. Confirm it runs on a test commit.

Key library versions (full pins in `requirements.txt`): numpy 2.5.4, pandas 3.1.2, pyarrow 26.0.1, scipy 1.18.1,
scikit-learn 1.9.1, scikit-image 0.26.0, opencv-python 5.1.0.95, pillow 13.0.0, matplotlib 3.11.2, seaborn 0.13.2,
statsmodels 0.15.0, timm 1.0.31, tqdm 4.70.1, pyyaml 6.0.4, huggingface_hub 2.6.0, datasets 5.2.0, psutil 7.2.2,
pytest 9.2.0, pypdf 7.3.1 (added 2026-12-09, Phase 7.1, for PDF text extraction in source verification).
