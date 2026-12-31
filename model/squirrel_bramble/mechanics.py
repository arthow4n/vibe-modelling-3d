"""Static reactions and blocked movements on the reopened Bramble solid."""
import json
from pathlib import Path
import sys

import cadquery as cq
import numpy as np

from assembly_geometry import PairRequirement
from execution.identity import digest
from model.squirrel_flick.operate import BLOCK, FREE, SEATED, meet
from model.squirrel_lookout.bed import foot_distance
from model.squirrel_lookout_flex.load import brush, supports
from model.squirrel_lookout_flex.loose import TALL
from model.squirrel_lookout_flex.motion import (
    DIR as FLEX, DRAW, FIT, PIVOT, PIVOT_LINE, UNLOCK, from_bed, installed, motion)
from model.squirrel_lookout_flex.operate import obstruction
from model.squirrel_lookout_flex.parts import components
from physical_analysis.statics import PointLoad, equilibrium

DIR = Path('model/squirrel_bramble')


def open_body():
    body, = cq.importers.importStep(str(DIR/'body.step')).solids().vals()
    if not body.isValid() or len(body.Shells()) != 1:
        raise ValueError('Check the Bramble solid')
    return body


def balance(plates):
    b = plates['body']
    t = json.loads((FLEX/'notes/beds.json').read_text())['tail']
    if (digest(DIR/'body.step') != b['step_sha256'] or digest(FLEX/'tail.step') != t['step_sha256']
            or t['stl_sha256'] != plates['tail']['stl_sha256']):
        raise ValueError('Repeat the load case with the matching slice')
    return reactions(open_body(), installed(components('tail')[0]), b, t)


def reactions(body, stem, b, t):
    ground, sole, pin = supports(body, stem)
    centre, (lo, hi) = brush(t['build'])
    still = np.array(b['body']['feed_centre_mm'])
    weight = t['part_g']*.00980665
    static = PointLoad('body', tuple(still), (0., 0., -b['part_g']*.00980665))
    hull = np.array(b['paw_hull'])

    def solve(cg, factor, control=False):
        loads = [static, PointLoad('tail', tuple(cg), (0., 0., -weight*factor))]
        result = equilibrium(loads, ground+sole+pin)
        forces = np.linalg.norm(result.forces_N, axis=1)
        total = t['part_g']*factor
        projected = (cg*total+still*b['part_g'])/(total+b['part_g'])
        margin = foot_distance(hull, projected[None, :])
        if result.status != 'possible' or margin <= 0 or cg[0] <= PIVOT_LINE[0]:
            raise ValueError('Check reactions, gravity direction and footprint')
        row = dict(cg_mm=cg.round(5).tolist(), tail_g=round(total, 6), paw_margin_mm=round(margin, 5),
                   moment_Nmm=round(float((cg[0]-PIVOT[0])*weight*factor), 5),
                   sole_N=round(float(forces[4:8].sum()), 5), each_journal_N=forces[8:].round(5).tolist())
        if control:
            row['no_ledge'] = equilibrium(loads, ground+sole).status
            row['no_heel'] = equilibrium(loads, ground+pin).status
            if row['no_ledge'] != 'impossible' or row['no_heel'] != 'impossible':
                raise ValueError('Missing negative control')
        return row

    cases = {}
    for key, bends in [*motion.POSES, ('as_printed', motion.PRINT),
                       ('upright_stress', TALL), ('all_stops', motion.TRAVEL)]:
        cg = centre(bends)
        if not lo <= cg[0] <= hi:
            raise ValueError('Angle bounds inconsistent')
        control = key in [1076, 1078, 'upright_stress', 'all_stops']
        cases[str(key)] = dict(bends_deg=list(bends), **solve(cg, 1., control))
    # With vertical gravity the wrench is affine in X at fixed Y.
    # Convex combinations of the two end reactions balance every
    # position between them. Also check the mass of the entire job.
    extremes = []
    for x in (lo, hi):
        cg = centre(motion.FOLD)
        cg[0] = x
        for factor in (1., 1.05, t['orca']['plate_estimates'][0]['filament_g']/t['part_g']):
            extremes.append(solve(cg, factor))
    return dict(body_g=b['part_g'], tail_g=t['part_g'], weight_N=round(weight, 6),
                cases=cases, continuous_bounds=extremes)


def root():
    body = open_body()
    parts = components('tail')
    stem = parts[0]
    gate = obstruction(body, installed(stem))
    # All tested stem positions have at least 0.2 mm to the clipping
    # planes. Extra stock outside these planes cannot affect the local
    # gap test or supply an interference. The full assembly is separate.
    stock, = body.intersect(cq.Solid.makeBox(60, 30, 90, (11, -15, 9))).Solids()

    def probe(angle, slide, rule, shift=(0., 0., 0.)):
        moving = installed(stem, angle, slide).translate(shift)
        b = moving.BoundingBox()
        if min(b.xmin-11, 71-b.xmax, b.zmin-9, 99-b.zmax, b.ymin+15, 15-b.ymax) <= .2:
            raise ValueError(f'Expand the test volume at {angle}, {slide}, {shift}')
        return meet(stock, moving, rule, f'Stem {angle}, {slide}, {shift}')

    seat = probe(0., 0., SEATED)
    gaps = [probe(UNLOCK, d, PairRequirement('Open slot', min_gap_mm=.15)).gap_mm
            for d in (0., 3.5, 6.5)]
    for y in (-.15, .15):
        probe(UNLOCK, 3.5, FREE, (0., y, 0.))
    blocked = {}
    for key, a, d, shift in [
        ('reverse_1_deg', -1., 0., (0., 0., 0.)), ('pull_back', 0., 0., (2., 0., 0.)),
        ('draw_without_rock', 0., 3., (0., 0., 0.)), ('lift_like_flick', 0., 0., (0., 0., 2.)),
        ('off_centre', UNLOCK, 3.5, (0., .45, 0.))]:
        blocked[key] = round(probe(a, d, BLOCK, shift).overlap_mm3, 5)
    rear = PIVOT[0]+FIT.land[1]
    z = PIVOT[2]-FIT.heel
    flick = installed(stem).rotate((rear, 0, z), (rear, 1, z), 1.).translate((.14, 0., 0.))
    blocked['flick_pitch'] = round(meet(stock, flick, BLOCK, 'Pitch off rear land').overlap_mm3, 5)
    folded = list(from_bed(parts, motion.FOLD))[-1]
    blocked['folded_tip'] = round(meet(body, installed(folded, UNLOCK, 0.), BLOCK,
                                       'Folded tip at the nape').overlap_mm3, 5)
    gap = meet(body, installed(stem, UNLOCK, DRAW),
               PairRequirement('Loose', min_gap_mm=8.), 'Removed brush').gap_mm
    return dict(gate=gate, seated_overlap_mm3=seat.overlap_mm3, seated_gap_mm=seat.gap_mm,
                gap_at_0_3p5_6p5_mm=np.round(gaps, 5).tolist(), lateral_mm=[-.15, .15], folded_test_draw_mm=0.,
                blocked_mm3=blocked, extracted_gap_mm=round(gap, 4))


if __name__ == '__main__':
    data = {'balance': lambda: balance(json.loads((DIR/'notes/beds.json').read_text())),
            'root': root}[sys.argv[1]]()
    print(json.dumps(data, indent=2))
