"""Short Biltema grip trials, in mm. Retain the original grip.py beside this file."""

import cadquery as cq

import grip

DIGIT_HEIGHT = 5.8
DIGIT_WIDTH = 3.4
STROKE = 0.90
DOT = 1.0
SPACING = 0.75
DEPTH = 0.38


def marking(length: float) -> cq.Workplane:
    """Block digits read from -Y, with a cylindrical floor at constant depth."""
    width, height = DIGIT_WIDTH, DIGIT_HEIGHT
    offset = width / 2 + SPACING + DOT / 2
    if not (0 < DEPTH < grip.SEAT_WIDTH and 0 < 3 * STROKE < height < length
            and 2 * STROKE < width and offset + width / 2 < grip.outer - DEPTH):
        raise ValueError("Check engraving depth, face margins and digit openings.")

    def bar(x, z, w, h):
        return cq.Workplane("XZ").center(x, length / 2 + z).rect(w, h).extrude(grip.outer + 1)

    mask = bar(0, (DOT - height) / 2, DOT, DOT)
    for x, digit in zip((-offset, offset), f"{length:.1f}".split(".")):
        for z in (0, (height - STROKE) / 2, (STROKE - height) / 2):
            mask = mask.union(bar(x, z, width, STROKE))
        # Side strokes for the engraved block digits, read from -Y.
        sides = {
            "3": ((1, -1), (1, 1)),
            "5": ((-1, 1), (1, -1)),
            "6": ((-1, 1), (1, -1), (-1, -1)),
            "8": ((-1, 1), (1, -1), (-1, -1), (1, 1)),
        }
        for side, half in sides[digit]:
            mask = mask.union(bar(x + side * (width - STROKE) / 2,
                                  half * height / 4, STROKE, height / 2))
    core = cq.Workplane("XY").circle(grip.outer - DEPTH).extrude(length)
    return mask.cut(core)


def build(length: float) -> cq.Workplane:
    """Remove a central slice, preserving both original ramps and the body recess."""
    if length not in (8.3, 8.5, 8.6):
        raise ValueError("The engraved trials are 8.3, 8.5 or 8.6 mm.")
    trim = grip.length - length
    middle = grip.height / 2
    if not 0 < trim < middle - grip.LEAD_HEIGHT:
        raise ValueError("The cut must stay in the straight section of the grip.")
    def below(z):
        return cq.Workplane("XY").circle(grip.outer + 1).extrude(z)

    lower = grip.result.intersect(below(middle))
    upper = grip.result.cut(below(middle + trim)).translate((0, 0, -trim))
    return lower.union(upper).cut(marking(length))
