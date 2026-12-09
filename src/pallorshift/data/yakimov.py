"""Phase 8.6: Yakimov et al. 2024 (Sci Data 11:1070) metadata helpers. Pure functions; runner scripts/phase8_6_*.py.

Boxes per the paper's Data Records: [[top, left, bottom, right], ...] for index, middle, ring finger, image pixels.
"""
from __future__ import annotations

import json

FINGERS = ("index", "middle", "ring")


def gl_to_gdl(hb_gl: float) -> float:
    return hb_gl / 10.0


def parse_boxes(text) -> list | None:
    """Parse a metadata box cell into a list of 4-integer lists; None if malformed (not JSON, wrong shape, non-int)."""
    try:
        boxes = json.loads(text)
    except (TypeError, ValueError):
        return None
    if not isinstance(boxes, list) or not all(
            isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) and not isinstance(v, bool) for v in b)
            for b in boxes):
        return None
    return boxes


def box_check(box, width: int, height: int) -> dict:
    """Short side and validity of one [top, left, bottom, right] box. The short side is order-independent; the bounds
    check is reported for the paper's reading and for the alternative [left, top, right, bottom]."""
    t, l, b, r = box
    h, w = b - t, r - l
    positive = h > 0 and w > 0
    in_paper = positive and t >= 0 and l >= 0 and b <= height and r <= width
    in_alt = positive and l >= 0 and t >= 0 and r <= height and b <= width  # alt: (l,t,r,b) = (x0,y0,x1,y1) misread
    return {"short_side": min(h, w) if positive else 0, "positive": positive, "in_bounds_paper": in_paper,
            "in_bounds_alt": in_alt, "valid": in_paper}
