"""Phase 0 environment check: hardware, package versions, and a real CUDA matmul. Writes logs/phase0_environment.txt.

Re-run on every new machine:  python scripts/verify_environment.py
"""
import datetime
import json
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pallorshift.config import LOGS, ensure_dirs  # noqa: E402
from pallorshift.utils.hardware import describe_hardware  # noqa: E402

PACKAGES = ["torch", "torchvision", "numpy", "pandas", "pyarrow", "scipy", "scikit-learn", "scikit-image",
            "opencv-python", "pillow", "matplotlib", "seaborn", "statsmodels", "timm", "tqdm", "pyyaml",
            "huggingface_hub", "datasets", "psutil", "pytest"]


def cuda_matmul_check() -> str:
    """is_available() is not enough: a wheel without kernels for this GPU's arch only fails on first real op."""
    import torch

    if not torch.cuda.is_available():
        return "SKIPPED: CUDA not available, running on CPU"
    try:
        a = torch.randn(512, 512, device="cuda")
        c = a @ a
        torch.cuda.synchronize()
        ref = (a.cpu() @ a.cpu())
        ok = torch.allclose(c.cpu(), ref, rtol=1e-3, atol=1e-2)
        return f"PASSED: 512x512 matmul on {torch.cuda.get_device_name(0)}, matches CPU result: {ok}"
    except Exception as e:  # report exact error with compute capability
        cc = torch.cuda.get_device_capability(0)
        return (f"FAILED: {type(e).__name__}: {e}\n  compute capability sm_{cc[0]}{cc[1]}; "
                f"torch {torch.__version__} built for CUDA {torch.version.cuda}, arch list {torch.cuda.get_arch_list()}")


def main() -> None:
    ensure_dirs()
    lines = [f"PallorShift environment check  {datetime.datetime.now().isoformat(timespec='seconds')}",
             "", "== describe_hardware() ==", json.dumps(describe_hardware(), indent=2), "", "== packages =="]
    for p in PACKAGES:
        try:
            lines.append(f"{p:18s} {version(p)}")
        except PackageNotFoundError:
            lines.append(f"{p:18s} NOT INSTALLED")
    import torch

    lines += ["", "== CUDA ==", f"torch arch list: {torch.cuda.get_arch_list()}",
              f"matmul verification: {cuda_matmul_check()}"]
    text = "\n".join(lines) + "\n"
    print(text)
    (LOGS / "phase0_environment.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
