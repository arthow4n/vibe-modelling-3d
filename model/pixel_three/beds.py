"""One Q2C comparison plate, and smaller subsets for repeat prints. Millimetres."""

import cadquery as cq

from model.pixel_three import arch, casework as c, hoops

SEATS = {"bow": c.SMALL, "glide": c.TRACK, "span": c.LARGE}
LOOPS = {"bow": hoops.BOW, "glide": hoops.GLIDE}


def centred(obj):
    b = obj.val().BoundingBox()
    return obj.translate((-(b.xmin+b.xmax)/2, -(b.ymin+b.ymax)/2, -b.zmin))


def arm_on_bed(inner):
    # Lay the long beam in XY with the stud pointing up.
    beam = arch.arm(inner)
    beam = beam.rotate((0,0,0), (1,0,0), arch.degrees(arch.atan2(arch.DROP, arch.FOOT))
                       * (1 if inner else -1))
    beam = beam.rotate((0,0,0), (0,1,0), -90 if inner else 90)
    return centred(c.turn(beam,90))


def rigid(model):
    if model in LOOPS:
        band = LOOPS[model]
        return dict(hub=centred(hoops.hub(band)), ring=centred(hoops.print_band(band)))
    inner, outer = arm_on_bed(True), arm_on_bed(False)
    return dict(hub=centred(arch.base()), roller=centred(c.invert(arch.barrel())),
                inside_1=inner, inside_2=inner, outside_1=outer, outside_2=outer)


def inserts(model, trial):
    seat = SEATS[model]
    parts = dict(shield=centred(c.skin(seat)))
    if trial:
        parts["frame"] = centred(c.frame(seat, trial=True))
    if seat.rest:
        parts["rest"] = centred(c.bridge(seat))
    return parts


def group(job, model, parts, layout, *, offset=0):
    for name,obj in parts.items():
        x,y,*a = layout[name]
        wp = c.turn(obj, a[0]) if a else obj
        job.add(wp, name=model+"_"+name, loc=cq.Location((x+offset, y+offset, 0)))
    return job


def comparison():
    job = cq.Assembly(name="three_grips")
    sets = {
        "bow": dict(frame=(-84,-76.8), shield=(-81.8,.5,-90), hub=(-96.5,96.1), ring=(-98,47.5)),
        "glide": dict(frame=(0,-67.3), shield=(6,19.65,-90), hub=(-.5,95), ring=(-48.5,100),
                      rest=(-60,55,90)),
        "span": dict(frame=(84,-78.8), shield=(87.8,6), hub=(87.5,85), roller=(38,52.4),
                     inside_1=(33,72,90), inside_2=(43,72,90),
                     outside_1=(33,104,90), outside_2=(43,104,90))}
    for model,positions in sets.items():
        group(job, model, {**inserts(model,True), **rigid(model)}, positions, offset=135)
    return job


def plate(model, *, trial=False, case=False):
    """Individual plate. A trial includes its own backed frame and mechanism."""
    kind = "case" if case else "trial" if trial else "grip"
    job = cq.Assembly(name=model+"_"+kind)
    if case:
        parts = dict(shell=centred(c.frame(SEATS[model], trial=False)), guard=centred(c.guard()))
        return group(job,model,parts,dict(shell=(0,-20), guard=(0,89)))
    x = 5 if trial else -43
    layout = dict(frame=(x-90,0), shield=(x,0), rest=(x,58))
    group(job,model,inserts(model,trial),layout)
    x += 86
    if model in LOOPS:
        layout = dict(hub=(x,-18), ring=(x,36))
    else:
        layout = dict(hub=(x,-30), roller=(x,57), inside_1=(x,16), inside_2=(x,26),
                      outside_1=(x,37), outside_2=(x,47))
    return group(job,model,rigid(model),layout)
