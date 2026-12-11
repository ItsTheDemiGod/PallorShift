"""Single entry point for saving figures.

RULE: every figure in this project is saved through save_figure(). Direct calls to fig.savefig() / plt.savefig() are not
permitted. Any figure containing patient image content (crops, segmentation overlays, vessel maps, heatmaps or attention
maps drawn over images, montages) MUST be saved with contains_imagery=True, which routes it to FIGURES_PRIVATE
(git-ignored, never committed). Only purely aggregate figures go to FIGURES (git-tracked).

FORMATS: non-imagery figures are written as vector .svg AND .pdf by default and may never be .png (the pre-commit guard
blocks .png everywhere and journals want vector plots). Imagery figures default to .png (their directory is untracked).
"""
from datetime import datetime

from pallorshift import config


def save_figure(fig, name, contains_imagery, dpi=300, formats=None, directory=None):
    """Save `fig` as `name.<fmt>` for each format; return the list of paths written. `directory` (non-imagery only)
    redirects an aggregate figure to another folder under results/, e.g. results/claim_1/figures."""
    if not isinstance(contains_imagery, bool):  # no truthy strings/None: the caller must decide explicitly
        raise TypeError("contains_imagery must be True or False")
    if formats is None:
        formats = ("png",) if contains_imagery else ("svg", "pdf")
    if not contains_imagery and any(f.lower() == "png" for f in formats):
        raise ValueError("non-imagery figures are vector-only (svg/pdf); .png is blocked by the pre-commit guard")
    if directory is not None:
        directory = config.RESULTS.joinpath(directory).resolve()  # absolute paths pass through joinpath unchanged
        if contains_imagery or config.RESULTS.resolve() not in directory.parents or \
                config.FIGURES_PRIVATE.resolve() in (directory, *directory.parents):
            raise ValueError("directory is for aggregate figures under results/ (not figures_private)")
    target = config.FIGURES_PRIVATE if contains_imagery else (directory or config.FIGURES)
    target.mkdir(parents=True, exist_ok=True)
    config.LOGS.mkdir(parents=True, exist_ok=True)
    paths = []
    for fmt in formats:
        path = (target / f"{name}.{fmt}").resolve()
        fig.savefig(path, dpi=dpi, bbox_inches="tight")
        paths.append(path)
        with open(config.LOGS / "figure_saves.log", "a", encoding="utf-8") as log:
            log.write(f"{datetime.now().isoformat(timespec='seconds')}\t{path}\tcontains_imagery={contains_imagery}\n")
    return paths
