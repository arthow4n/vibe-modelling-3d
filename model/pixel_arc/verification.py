"""Pixel family. Preserve the archived folded accessory regression. Glass Z=0, USB −Y."""
from dataclasses import replace
from functools import cache
import json
from pathlib import Path
import subprocess

from product_verification import Check, Evidence, Question, Status, cli
from product_verification.acceptance import reviewed

ROOT = Path(__file__).resolve().parent
VARIANTS = ('arc', 'bridge', 'roll', 'key', 'harbour')
BANK = (('pixel.seat', 'bank'),)
DISC = (('pixel.seat', 'aligned-disc'),)
EPS = 1e-5  # mm, CAD roundoff only


def rectangles():
    """Comparison assumption from Pixel Three. The owner's bank was not measured."""
    import cadquery as cq
    pairs = json.loads(subprocess.check_output(
        ['node', ROOT.parent / 'pixel_three/access.mjs', '--bank-faces']))
    for x, y in sorted(pairs, reverse=True):
        yield cq.Face.makeFromWires(cq.Workplane('XY').center(x, y).rect(65, 100).val())


def first_contact(parts, face):
    """Lower the entire face onto all installed parts at the archived 0° pose."""
    import cadquery as cq
    from scipy.spatial import ConvexHull

    b = face.BoundingBox()
    if b.zlen > EPS or not face.isValid() or face.geomType() != 'PLANE':
        raise ValueError('Expected a level, solid comparison face')
    x, y = b.center.x, b.center.y
    # Measure the actual face used in the Boolean, including holes. Neither
    # a label nor a bounding box distinguishes a rectangle from a relieved pad.
    fixture = dict(width_mm=b.xlen, length_mm=b.ylen, area_mm2=round(face.Area(), 6),
                   x_mm=x, y_mm=y, swivel_deg=0)
    low = min(p.BoundingBox().zmin for p in parts.values()) - 1
    high = max(p.BoundingBox().zmax for p in parts.values()) + 1
    base = face.translate((0, 0, low - b.zmin))
    column = cq.Solid.extrudeLinear(base.outerWire(), base.innerWires(), (0, 0, high - low))
    cuts = {name: p.intersect(column) for name, p in parts.items()}
    cuts = {name: p for name, p in cuts.items() if p.Solids()}
    top = max(p.BoundingBox().zmax for p in cuts.values())
    first = {name: p for name, p in cuts.items() if p.BoundingBox().zmax >= top - EPS}
    near = [f for p in first.values() for f in p.Faces() if f.BoundingBox().zmax >= top - EPS]
    lands = [f for f in near if f.geomType() == 'PLANE' and f.BoundingBox().zmin >= top - EPS]
    points = {(v.X, v.Y) for f in lands for v in f.Vertices()}
    margin = None
    status = Status.INCONCLUSIVE
    # A load inside the hull of actual contact points can balance. Outside
    # that inner hull, require a separating bound even allowing the entire
    # curved faces which reach first contact. Otherwise leave it unresolved.
    if len(points) >= 3:
        hull = ConvexHull(list(points))
        margin = float(min(-a*x-b*y-c for a, b, c in hull.equations))
        if margin > EPS:
            status = Status.PASS
    y_limit = max(f.BoundingBox().ymax for f in near)
    if y > y_limit + EPS:
        status = Status.FAIL
    return dict(fixture=fixture, first_mm=round(top, 6), parts=sorted(first),
                lands=len(lands), margin_mm=margin, support_y_bound_mm=y_limit,
                status=status.value)


def bank_evidence(parts, faces, scope, cases):
    observations = tuple(first_contact(parts, face) for face in faces)
    tested = [o['fixture'] for o in observations]
    if any(o['status'] == Status.FAIL and o['fixture'] in cases for o in observations):
        status = Status.FAIL
    elif (cases and all(case in tested for case in cases)
          and all(o['status'] == Status.PASS for o in observations)):
        status = Status.PASS
    else:
        status = Status.INCONCLUSIVE
    return Evidence('bank', BANK, status, 'Centre load at first contact, rigid faces, no preload',
                    'model/pixel_arc/verification.py', scope, observations)


def make_plan(variant):
    if variant not in VARIANTS:
        raise ValueError(variant)
    plan, _, fixtures = reviewed(ROOT, variant)
    cases = fixtures['pixel.seat/bank']['cases']

    if variant == 'harbour':
        from model.pixel_harbour.checks import provide
        return provide(plan, cases)

    if variant == 'key':
        from model.pixel_key.checks import provide
        return provide(plan, cases)

    if variant != 'arc':
        from model.pixel_arc.family import provide
        return provide(plan, cases)

    @cache
    def fitted():
        from model.pixel_arc import arc
        return {key: part.val() for key, part in arc.installed().items()}

    def aligned():
        from model.pixel_arc.fit import puck
        gap, overlap = puck(fitted())['0deg_0_0']
        status = Status.PASS if gap > 0 and overlap == 0 else Status.FAIL
        yield Evidence('disc', DISC, status, f'Centred Ø56 at 0°, grip gap {gap:.3f} mm',
                       'model/pixel_arc/fit.py#puck', plan.scope)

    return replace(plan, questions=plan.questions + (
        Question('aligned-disc', 'pixel.seat', 'A centred Ø56 disc clears the aligned grip.', 'CAD'),),
        checks=(Check('disc', DISC, aligned),
                Check('bank', BANK, lambda: (bank_evidence(fitted(), rectangles(), plan.scope, cases),))))


if __name__ == '__main__':
    raise SystemExit(cli(make_plan, VARIANTS))
