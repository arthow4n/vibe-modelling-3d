"""Piecewise translations shared by CAD preflight, solvers and saved evidence."""
from itertools import combinations
import math
from .case import positive


# CalculiX .dat prints seven significant figures on the unit interval.
TIME_ROUNDING = 5.1e-8


def motion_knots(curves):
    """Interior times at which an input can stop, reverse or change its rate."""
    return sorted({float(t) for curve in curves if curve for t, _ in curve[1:-1]})


def missed_motion_knots(curves, history):
    return [t for t in motion_knots(curves)
            if not any(abs(frame['load_fraction']-t) <= TIME_ROUNDING for frame in history)]


def progress_at(curve, time, *, rounding=0.):
    """Translation multiplier and signed rate. A turn belongs to the incoming leg."""
    points = curve or ((0, 0), (1, 1))
    for (a, x), (b, y) in zip(points, points[1:]):
        if a-rounding <= time <= b+rounding:
            rate = (y-x)/(b-a)
            return (y if abs(time-b) <= rounding else x+rate*(time-a)), rate
    raise ValueError(f'Load fraction {time} is outside the motion curve')


def rigid_driver_clearance(case, *, max_relative_step_mm=.25, volume_tolerance_mm3=1e-7):
    """Sampled mutual overlap of whole-part drivers only. Excludes flexible parts."""
    positive(max_relative_step_mm,'Rigid motion sample step')
    positive(volume_tolerance_mm3,'Rigid overlap tolerance')
    drivers={}
    for name,part in case.parts.items():
        axes=[None]*3
        ambiguous=False
        for constraint in case.constraints:
            region=constraint.selection.region
            if constraint.selection.part!=name or region.lower!=(-math.inf,)*3 or region.upper!=(math.inf,)*3:
                continue
            for axis,value in enumerate(constraint.displacement_mm):
                if value is None: continue
                definition=(value,(constraint.progress or ((0.,0.),(1.,1.))) if value else ((0.,0.),(1.,0.)))
                if axes[axis] is not None and axes[axis]!=definition: ambiguous=True
                axes[axis]=definition
        if not ambiguous and all(axis is not None for axis in axes):
            shape, = part.cad_shape().Solids()
            drivers[name]=(shape,axes)
    def position(axes,t):
        return [value*progress_at(progress,t)[0] for value,progress in axes]
    pairs=[]
    for first,second in combinations(drivers,2):
        a,aa=drivers[first];b,ba=drivers[second]
        bounds=[a.BoundingBox(),b.BoundingBox()]
        knots=sorted({t for axes in (aa,ba) for _,progress in axes for t,_ in progress})
        times={0.,1.};moving=False
        for t0,t1 in zip(knots,knots[1:]):
            rel0=[x-y for x,y in zip(position(aa,t0),position(ba,t0))]
            rel1=[x-y for x,y in zip(position(aa,t1),position(ba,t1))]
            travel=math.dist(rel0,rel1);moving|=travel>1e-12
            n=max(1,math.ceil(travel/max_relative_step_mm))
            times.add(t1)
            times.update(t0+(t1-t0)*i/n for i in range(1,n))
        if not moving: continue
        hit=None;minimum_gap=math.inf
        for t in sorted(times):
            pa,pb=position(aa,t),position(ba,t)
            sa=a.translate(pa);sb=b.translate(pb)
            # A strictly separated enclosing box proves zero intersection volume.
            # Keep exact booleans at contact/overlap and exact distance at every pose.
            separated=any(getattr(bounds[0],axis+'max')+pa[i]<getattr(bounds[1],axis+'min')+pb[i]-1e-7 or
                getattr(bounds[1],axis+'max')+pb[i]<getattr(bounds[0],axis+'min')+pa[i]-1e-7
                for i,axis in enumerate('xyz'))
            volume=0. if separated else sa.intersect(sb).Volume()
            if volume>volume_tolerance_mm3:
                hit=dict(time=t,intersection_mm3=volume);break
            minimum_gap=min(minimum_gap,sa.distance(sb))
        pairs.append(dict(first=first,second=second,samples_planned=len(times),
            first_sampled_overlap=hit,minimum_sampled_gap_mm=None if minimum_gap==math.inf else minimum_gap))
    return dict(ok=all(p['first_sampled_overlap'] is None for p in pairs),pairs=pairs,
        max_relative_step_mm=max_relative_step_mm,volume_tolerance_mm3=volume_tolerance_mm3,
        scope='Whole-part translations only; no overlap detected at sampled poses is not continuous-path proof. '
              'Static relative pairs and partial-region constraints are excluded. This does not test flexible contact.')
