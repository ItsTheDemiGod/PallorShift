"""Runtime hardware detection. Describes the current machine; never asserts anything about it."""
import os
import platform
import subprocess


def _cpu_model() -> str:
    system = platform.system()
    try:
        if system == "Windows":
            import winreg

            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        if system == "Linux":
            with open("/proc/cpuinfo") as f:
                for line in f:
                    if line.startswith("model name"):
                        return line.split(":", 1)[1].strip()
        if system == "Darwin":
            return subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True).strip()
    except Exception:
        pass
    return platform.processor() or "unknown"


def describe_hardware() -> dict:
    """Return a dict describing the current machine, detected at runtime. Safe without a GPU or torch."""
    info = {
        "platform": platform.platform(),
        "os": platform.system(),
        "os_version": platform.version(),
        "python": platform.python_version(),
        "cpu_model": _cpu_model(),
        "cpu_logical_cores": os.cpu_count(),
        "ram_total_gb": None,
        "torch_version": None,
        "cuda_available": False,
        "cuda_runtime_version": None,
        "gpus": [],
    }
    try:
        import psutil

        info["ram_total_gb"] = round(psutil.virtual_memory().total / 1024**3, 2)
    except ImportError:
        pass
    try:
        import torch
    except ImportError:
        return info
    info["torch_version"] = torch.__version__
    info["cuda_runtime_version"] = torch.version.cuda  # CUDA version the wheel was built against; None for CPU builds
    info["cuda_available"] = torch.cuda.is_available()
    if info["cuda_available"]:
        for i in range(torch.cuda.device_count()):
            p = torch.cuda.get_device_properties(i)
            info["gpus"].append({
                "index": i,
                "name": p.name,
                "vram_total_gb": round(p.total_memory / 1024**3, 2),
                "compute_capability": f"{p.major}.{p.minor}",
            })
    return info


if __name__ == "__main__":
    import json

    print(json.dumps(describe_hardware(), indent=2))
