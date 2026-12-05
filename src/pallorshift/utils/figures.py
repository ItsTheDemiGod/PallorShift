"""Single entry point for saving figures.

RULE: every figure in this project is saved through save_figure(). Direct calls to fig.savefig() / plt.savefig() are not
permitted. Any figure containing patient image content (crops, segmentation overlays, vessel maps, heatmaps or attention
maps drawn over images, montages) MUST be saved with contains_imagery=True, which routes it to FIGURES_PRIVATE
(git-ignored, never committed). Only purely aggregate figures go to FIGURES (git-tracked).
"""
from datetime import datetime

from pallorshift import config


def save_figure(fig, name, contains_imagery, dpi=300, formats=("png",)):
    """Save `fig` as `name.<fmt>` for each format; return the list of paths written."""
    if not isinstance(contains_imagery, bool):  # no truthy strings/None: the caller must decide explicitly
        raise TypeError("contains_imagery must be True or False")
    target = config.FIGURES_PRIVATE if contains_imagery else config.FIGURES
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
