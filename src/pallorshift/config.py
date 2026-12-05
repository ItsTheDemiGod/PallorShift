"""Project-wide paths and settings. All paths derive from this file's location, so the repo can be moved or cloned anywhere."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]  # src/pallorshift/config.py -> project root

DATA_RAW = PROJECT_ROOT / "data" / "raw"
CP_ANEMIC_RAW = DATA_RAW / "CP-AnemiC dataset"  # DROPPED dataset (Phase 1b); path kept only for the audit record, never for modelling
DATA_INTERIM = PROJECT_ROOT / "data" / "interim"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
RESULTS = PROJECT_ROOT / "results"
FIGURES = RESULTS / "figures"
FIGURES_PRIVATE = RESULTS / "figures_private"  # git-ignored: anything containing patient imagery
TABLES = RESULTS / "tables"
METRICS = RESULTS / "metrics"
LOGS = PROJECT_ROOT / "logs"

RANDOM_SEED = 42
MIN_CELL = 10  # hard constraint 5: statistics on fewer than this many observations are suppressed (NaN + reason)


def ensure_dirs() -> None:
    """Create any missing project directories."""
    for d in (DATA_RAW, DATA_INTERIM, DATA_PROCESSED, RESULTS, FIGURES, FIGURES_PRIVATE, TABLES, METRICS, LOGS):
        d.mkdir(parents=True, exist_ok=True)


def get_device():
    """Return a torch device: CUDA if available, else CPU. Assumes nothing about the hardware."""
    import torch  # lazy: config stays importable without torch

    return torch.device("cuda" if torch.cuda.is_available() else "cpu")
