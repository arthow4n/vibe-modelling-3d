"""Re-read one archived instrument trace. No new grip, hand pose or dynamics."""
import json
from hashlib import sha256
from math import sqrt
from pathlib import Path

import cadquery as cq
from scipy.spatial.transform import Rotation

from cad_inspection import Camera, Frame, Inspection, PoseSeries, Region, View
from execution.experiment import Experiment, Limit, Span

# Same public frames as b9e561ed, immediately before the handling correction.
source = Path(__file__).resolve().parents[2]/'docs/objects/pixel-pickup.json'
data = source.read_bytes()
if sha256(data).hexdigest() != '3483bd6a1a95fb45b0da2c0b9b0fd0d0c53a9d20ae237b58dbe59cf24fd46474':
    raise ValueError('Recheck the archived fixture and coordinates before interpreting another trace')
record = json.loads(data)
trials, geo = record['trials'], record['geometry']
trace = trials['return']
frames = {f[0]: f for f in trace['frames']}
touch = round(trace['result']['first']['time_s']*1000, 4)
colors = (('block', '#25475c'), ('loop', '#e3a342'), ('probe', '#2682bd'),
          ('runners', '#b6c1bd'), ('face', '#a43d44'))


def box(half, centre):
    return cq.Workplane().box(*(2*x for x in half)).val().translate(centre)


result = box(geo['half'], geo['mid'])
guide = cq.Compound.makeCompound([box(h, p) for _, h, p in geo['guides']])


def scene(ms, full):
    f = frames[ms]
    axes = Rotation.from_quat(f[4:8], scalar_first=True).as_matrix().T
    pose = cq.Location(cq.Plane(f[1:4], tuple(axes[0]), tuple(axes[2])))
    # Smooth centreline for display. Simulation used 32 capsules.
    c, r, h = geo['centre'], geo['radius'], geo['pivot']
    hoop = (cq.Solid.makeTorus(r, geo['tube'], (0,c,h))
            .rotate((0,c+r,h), (1,c+r,h), -f[9]).rotate((0,c,h), (0,c,h+1), f[8]))
    tip = cq.Vector(*f[10:13])
    stem = cq.Vector(*trace['stem'])
    radius = trace['trial']['radius']
    probe = cq.Solid.makeSphere(radius, tip, angleDegrees1=-90)
    if full:
        probe = probe.fuse(cq.Solid.makeCylinder(radius, stem.Length, tip, stem.normalized()),
                           cq.Solid.makeSphere(radius, tip+stem, angleDegrees1=-90))
    return (cq.Assembly(name='rig').add(result, name='block', loc=pose)
            .add(hoop, name='loop', loc=pose).add(probe, name='probe').add(guide, name='runners'))


def front(full):
    return Inspection(scene(touch, full), View(Camera((0,0,1), (0,-1,0)), colors=colors[:-1],
                      frame=Frame(Region.around((0,0,15),(104,180,70)))),
                      title='Whole probe' if full else 'Tip only',
                      purpose='First contact on the same recorded return trial. USB end up.')


inspections = {'local': lambda: front(False), 'whole': lambda: front(True)}


def profile(ms, full, *, context=False):
    # Looking across the runners. Narrow front marker starts at the guide mouth.
    subject = scene(ms, full).add(box((49, 70, .5), (0, 12, 40.5)), name='face')
    if context:
        view = View(Camera((1, 0, 0)), colors=colors,
                    frame=Frame(Region.around((0, -113, 15), (104, 428, 180))))
    else:
        view = View(Camera((1, 0, 0), (0, -1, 0)), colors=colors,
                    frame=Frame(Region.around((0, -43, 23), (104, 115, 82))))
    return Inspection(subject, view, title='Whole probe' if full else 'Tip only',
                      purpose='Red marks a hypothetical front at z = 40 mm. It exerts no force.')


moments = (100, touch, 3980, 4799.8)
inspections.update(
    before=PoseSeries(lambda t: profile(t, False), 'time', 'ms', moments),
    after=PoseSeries(lambda t: profile(t, True), 'time', 'ms', moments),
    transfer=PoseSeries(lambda t: profile(t, True, context=True), 'time', 'ms',
                        (0, touch, 990, 1582, 2480, 2980, 3980, 4470, 4799.8)))


def clearance(model, *, phase, mouth_mm, front_mm):
    """Largest outward coordinate under the front, beyond the open end."""
    _, dy, dz = trace['stem'] if model['include_stem'] else (0, 0, 0)
    radius = trace['trial']['radius']
    heights = []
    for f in {'touch': (frames[touch],), 'loaded return': (frames[3980],),
              'cycle': frames.values()}[phase]:
        # Both Y and Z increase along this capsule. Its far cap always
        # reaches furthest if any part is within the half-space Y >= mouth.
        inset = max(0, mouth_mm - (f[11] + dy))
        if inset <= radius:
            heights.append(f[12] + dz + sqrt(radius**2 - inset**2))
    return {'reserve': front_mm - max(heights) if heights else None}


experiment = Experiment(
    question='Can the recorded probe stay behind a continuous front?',
    mode='calculation', action='Approach, lift, return and withdraw through the same opening.',
    assumptions='Archived return samples. Rigid plane from mouth toward cameras. No cloth or human.',
    design={'include_stem': (True, False)},
    vary={'phase': ('touch', 'loaded return', 'cycle'), 'mouth_mm': (-58, -48, -38),
          'front_mm': Span(40, 60)},
    nominal={'phase': 'touch', 'mouth_mm': -58, 'front_mm': 40},
    measure=clearance, limits={'reserve': Limit('mm', minimum=0, parts=('probe', 'face'))},
    view='after')
