"""Install the historical STEP plates in their original operating coordinates, mm."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[2] / "model/dental_travel_case"
# Source revisions, including the replacement axle for both wheels, in protocol.md.
PLATES = {
    "inset_mini": "2b6f6058eeac27363d96be3250f96f74d899a9e7ea907241b5d0448779f38b0a",
    "rotary_r1_test": "55e6a8b8700663440095b394cd4734ce0ee57eaf62c6f19bf8263e2e6276dcec",
    "rotary_quick_test": "f377c4d349e60465a51a13369579957404d58b676f88562212821079e4b24a0d",
    "rotary_index_test": "7b3f983b3479d10e4a0c2bbb3ef9603471179b707d7896de1997f2ca4cc38bcf",
    "rotary_printed_fasteners": "6c052a6b3256bfd6036bccb94e768afa6c90efda281c9607156625787fdf172c",
    "slider_b_test": "5d7338fa51ee1182e755ce3b48c607767a8f053226ad659234fa304bfce567a0",
}


def plate(name):
    path = ROOT / (name + ".step")
    if sha256(path.read_bytes()).hexdigest() != PLATES[name]:
        raise ValueError(f"{name} no longer matches the historical plate")
    parts = cq.importers.importStep(str(path)).solids().vals()
    if not all(p.isValid() for p in parts):
        raise ValueError(f"Invalid solid on {name}")
    return parts


def roll(part, degrees):
    return part.rotate((0, 0, 0), (1, 0, 0), degrees)


@dataclass
class Sample:
    name: str
    body: cq.Shape
    lid: cq.Shape
    control: cq.Shape
    guide: float  # sleeve overlap at seating
    stroke: float  # measured from lock, in mm or degrees
    pivot: float | None = None
    axle: cq.Shape | None = None

    @property
    def carried(self):
        return self.name == "yoke"  # the only control that leaves with the lid

    def pose(self, part, q, play, out=0.):
        """Control relative to its carrier. Positive play is in the pull direction."""
        if self.pivot is not None:
            p = self.pivot
            return part.rotate((0, 0, p), (0, 1, p), q).translate((0, -out, play))
        if self.carried:
            return part.translate((q - self.stroke, 0, -play))
        return part.translate((-q, 0, play))


def mini():
    body, lid, bolt = plate("inset_mini")
    body = body.translate((-55, -60, 0))
    # Flush clip at y=35.1 as in the assembly instructions. Nothing else relieved.
    for x in (-8., -1.):
        body = body.cut(cq.Solid.makeBox(2.2, 3, 7.6, (x-1.1, 35.1, 9.2)))
    lid = roll(lid.translate((-150, -60, -55)), 180)
    return Sample("mini", body, lid, bolt.translate((-100, -95, 7.4)), 27, 16.65)


def tab():
    body, lid, tab = plate("rotary_r1_test")
    # Nominal stock M3 shaft and head from rotary_r1_design.hardware().
    shaft = cq.Solid.makeCylinder(1.5, 12, (0, -29.7, 8), (0, 1, 0))
    head = cq.Solid.makeCylinder(2.75, 2, (0, -31.7, 8), (0, 1, 0))
    return Sample("tab", body, lid.translate((-100, 0, 17)),
                  roll(tab.translate((-50, -88, -29.4)), -90), 27, 90, 8, shaft.fuse(head))


def wheel(name):
    if name == "short":
        body, lid, rotor = plate("rotary_quick_test")
        height, guide = 50, 15
    elif name == "tall":
        body, lid, rotor, _superseded_m6 = plate("rotary_index_test")
        height, guide = 70, 27
    else:
        raise ValueError(name)
    axle, _installed_nut = plate("rotary_printed_fasteners")
    return Sample(name, body, roll(lid.translate((-100, 0, -height)), 180),
                  roll(rotor.translate((-50, -100.5, -36.8)), -90), guide, 90, 20.5,
                  roll(axle, 90).translate((0, 36.5, 20.5)).mirror("XZ"))


def yoke():
    body, lid, slide = plate("slider_b_test")
    return Sample("yoke", roll(body.translate((0, 0, -34)), 180),
                  roll(lid.translate((-100, 0, -42)), 180),
                  slide.translate((-50, -80, 15.7)), 19, 10)
