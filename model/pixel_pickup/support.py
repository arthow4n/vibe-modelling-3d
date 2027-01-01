"""Would a solid flat fill around the moving part suffice? mm, degrees.

An ideal test coupon around the SAME folded hoop. No joint, fasteners, wall
thickness, corner styling or load from a magnet. Never add this material to
the pickup simulation and then silently reuse those pickup forces.
"""
from itertools import product
from math import asin, atan, degrees, pi, radians, sin, tan

import cadquery as cq
import numpy as np

from model.pixel_bridge import seating as s
from model.pixel_pickup.rig import CENTRE_Y, DEPTH, FLOOR, LENGTH, PIVOT_Z, RADIUS, TUBE, WIDTH

TOP, BASE, HOLE = 6.50, 3.40, 18.
CAMERA = (73., 40.7, 69.8)  # unobstructed rectangular window, guard below at 5.1
HEIGHT = s.SPEC['land_spread_mm']
PLAY = .20
ROOM = TOP-PIVOT_Z-TUBE-2*s.SPEC['height_each_mm']-PLAY
EXTRA = ((70.6, 102.), (70.6, 104.), (72., 103.))


def blank(crest=None, runs=None, *, bottom=BASE):
    """Continuous coupon. Truncate at the profile datum for the volume check."""
    w, lo, hi = CAMERA
    yz = [(-LENGTH/2, bottom), (LENGTH/2, bottom), (LENGTH/2, TOP)]
    if crest is not None:
        left, right = runs
        if not -LENGTH/2 < crest-left < crest < crest+right < LENGTH/2:
            raise ValueError('Ridge outside coupon')
        yz[-1:] = [(LENGTH/2, TOP-HEIGHT), (crest+right, TOP-HEIGHT), (crest, TOP),
                   (crest-left, TOP-HEIGHT), (-LENGTH/2, TOP-HEIGHT)]
    else:
        yz.append((-LENGTH/2, TOP))
    face = cq.Workplane('YZ', origin=(-WIDTH/2,0,0)).polyline(yz).close().extrude(WIDTH)
    camera = cq.Workplane('XY').center(0,(lo+hi)/2).rect(w,hi-lo).extrude(10)
    grip = cq.Workplane('XY').center(0,CENTRE_Y).circle(HOLE).extrude(10)
    plate = face.cut(camera).cut(grip).val()
    if not plate.isValid() or len(plate.Solids()) != 1:
        raise ValueError('Invalid support coupon')
    return plate


def placements():
    for face in s.fixtures():
        yield ('bank' if face.bank else 'disc'), face
    offsets = s.SPEC['xy_offsets_mm']
    for d, x, y in product(s.SPEC['disc_diameters_mm'], offsets, offsets):
        yield 'USB disc', s.Face(d, 0, x, y-15, 0)
    for (w, h), base, x, y, yaw in product(EXTRA, (0,-15), offsets, offsets,
                                          s.SPEC['bank_yaw_deg']):
        yield 'envelope', s.Face(w, h, x, y+base, yaw)


def ridges(sites, face):
    """Same three finite ridge fields as Key, evaluated for every extra footprint too."""
    for name, axis, centre in [('Y', [0,1], 5.), ('X', [1,0], 5.),
                               ('diagonal', np.full(2, 2**-.5), 0.)]:
        heights = -HEIGHT*np.minimum(1., abs(sites@axis-centre)/20.)
        slopes = s.upper(sites, heights, face)[:, :2]
        yield dict(axis=name, rise_mm=max(face.span(slopes)),
                   tilt_deg=degrees(atan(np.linalg.norm(slopes, axis=1).max())))


def witness(face, crest, runs, arm):
    """Two equilibria on the very same surface. Check both rigid solids.

    Test a rectangle around each load with its corners on the loaded facet.
    The two strips at ±arm support equal reactions. No line at a hole edge
    or a single unstable point is needed.
    """
    plate = blank(crest, runs)
    row = dict(centre_y=face.y, width=face.width, length=face.length,
               crest=crest, runs=runs, arm=arm, states=[])
    for sign, run in zip((-1,1), runs, strict=True):
        a = -sign*atan(HEIGHT/run)
        gauge = face.gauge(TOP).rotate((0,crest,TOP), (1,crest,TOP), degrees(a))
        load = face.y + sign*face.load
        if sign*(load-crest) < .99:
            raise ValueError('Load must cross the crest')
        overlap = gauge.intersect(plate).Volume()
        down = gauge.translate((0,0,-.01)).intersect(plate).Volume()
        if overlap > 1e-6 or down < .001:
            raise ValueError(f'No seated gauge at {face.label}')
        for x, y in product((-arm,arm), (load-.5,load+.5)):
            point = cq.Vertex.makeVertex(x, y, TOP+(y-crest)*tan(a))
            if max(point.distance(p) for p in (plate, gauge)) > 1e-6:
                raise ValueError('Missing fixed support under load')
        span = face.length or face.width
        row['states'].append(dict(load_y=load, tilt_deg=degrees(a), rise_mm=span*abs(sin(a)),
                                  lower_001_mm3=down, intersection_mm3=overlap))
    row['reversal_mm'] = max(abs(y-crest) for y in (face.y-span/2,face.y+span/2))*sum(
        abs(sin(radians(state['tilt_deg']))) for state in row['states'])
    return row


def display(landing):
    from cad_inspection.review import compact_surface
    from scipy.spatial import ConvexHull

    shapes = {'bank':blank(bottom=FLOOR)}
    for name, row in landing['witnesses'].items():
        shapes[name] = blank(row['crest'],row['runs'], bottom=FLOOR)
    meshes = {name:compact_surface(part,tolerance=.005,angular=.08)
              for name,part in shapes.items()}
    xy = s.land(shapes['bank'], TOP)
    contact = []
    for _, face in placements():
        sites, margin = s.contact(xy,face)
        hull = sites[ConvexHull(sites).vertices]
        contact.append(dict(width=face.width, length=face.length, x=face.x, y=face.y, yaw=face.yaw,
                            load=face.load, hull=hull.tolist(), residual=margin['residual_mm']))
    return meshes, contact


def survey():
    placements_list = list(placements())
    s.coverage(list(product([face for family, face in placements_list if family in ('bank','disc')],
                            s.TURN)))
    slab = blank()
    volume = (WIDTH*LENGTH-CAMERA[0]*(CAMERA[2]-CAMERA[1])-pi*HOLE**2)*(TOP-BASE)
    if abs(slab.Volume()-volume) > 1e-5 or HOLE <= RADIUS+TUBE or ROOM <= 0.:
        raise ValueError('Folded clearance or volume error')
    xy = s.land(slab, TOP)
    groups = {}
    examples = []
    for family, face in placements_list:
        area = s.measure(face, TOP)
        sites, margin = s.contact(xy, face)
        if margin is None:
            raise ValueError(f'No nominal margin on {face.label}')
        entry = groups.setdefault(family, dict(count=0, fields=0))
        entry['count'] += 1
        residual = margin['residual_mm']
        if 'margin_mm' not in entry or residual < entry['margin_mm']:
            entry.update(margin_mm=residual, at=face.label)
        for field in ridges(sites, face):
            entry['fields'] += 1
            for key in ('rise_mm', 'tilt_deg'):
                if key not in entry or field[key] > entry[key]['value']:
                    entry[key] = dict(value=field[key], axis=field['axis'], at=face.label)
        if face.x == 0 and face.y in (0,-15,-20) and face.yaw == 0:
            gauge = face.gauge(TOP)
            if (slab.intersect(gauge).Volume() > 1e-6 or
                    slab.intersect(gauge.translate((0,0,-.01))).Volume() <= .001):
                raise ValueError('Flat gauge failed to seat')
            examples.append(dict(width=face.width, length=face.length, y=face.y,
                                 residual_mm=residual, area_mm2=area))
    # The USB-side part of the shifted disc projects no farther than the
    # circle intersection chord. Even less survives under the tilted ellipse.
    d = -20.-CENTRE_Y
    chord = (d*d+20**2-HOLE**2)/(2*d)
    if chord >= 12. or CAMERA[1]-12. >= 29.:
        raise ValueError('A ridge could bottom on the outer land')
    usb = witness(s.Face(40,0,0,-20,0), -20., (12.,20.), 16.)
    bank = witness(s.Face(65,100,0,5,0), 12., (57.,29.), 22.)
    comparable = witness(s.Face(40,0,0,5,0), 5., (20.,20.), 10.)
    return dict(top_mm=TOP, window_mm=CAMERA, hole_mm=HOLE, thickness_mm=DEPTH+TOP+1.3,
                solid_above_cm3=volume/1000, room_mm=ROOM, yaw_count=len(s.TURN),
                limit_deg=degrees(asin(ROOM/(2*RADIUS))), chord_mm=chord,
                groups=groups, examples=examples, continuous=s.continuous(xy),
                witnesses=dict(shift=usb, full=bank, disc=comparable))


def overlay(case, frames):
    """Spheres on the traced capsule against the hypothetical *added* fill.

    Negative gap at one sphere refutes reuse of that trace. A nonnegative
    sampled minimum does not certify continuous clearance or solve a new path.
    Include the volume down to the sheet when testing a solid fill.
    """
    from scipy.spatial.transform import Rotation

    origins = np.array([frame[1:4] for frame in frames])
    turns = Rotation.from_quat([frame[4:8] for frame in frames], scalar_first=True)
    tips = np.array([frame[10:13] for frame in frames])
    centres = tips[:,None,:]+np.linspace(0.,1.,25)[None,:,None]*case.stem
    relative = np.einsum('ijk,ilk->ilj',turns.inv().as_matrix(),centres-origins[:,None,:])
    # The nearest point in the rectangular solid, with both windows removed.
    near = np.clip(relative, [-WIDTH/2,-LENGTH/2,FLOOR], [WIDTH/2,LENGTH/2,TOP])
    w, lo, hi = CAMERA
    x,y,z = near.transpose(2,0,1)
    if np.any((abs(x)<w/2)&(y>lo)&(y<hi)):
        raise ValueError('Overlay would need the camera cut-out')
    delta = near[:,:,:2]-[0.,CENTRE_Y]
    r = np.linalg.norm(delta,axis=2)
    # On axis any radial direction works.
    delta[r<1e-10] = [1.,0.]
    hit = r < HOLE
    near[:,:,:2][hit] = [0., CENTRE_Y]+HOLE*delta[hit]/np.linalg.norm(delta[hit],axis=1)[:,None]
    gap = np.linalg.norm(near-relative,axis=2)-case.radius
    i,j = np.unravel_index(gap.argmin(),gap.shape)
    collisions = np.flatnonzero(gap.min(axis=1)<-1e-5)
    return dict(min_sample_mm=gap[i,j], at_ms=frames[i][0], station=int(j),
                first_ms=frames[collisions[0]][0] if collisions.size else None)
