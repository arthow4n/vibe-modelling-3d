"""Glide R2. Local millimetres from rear glass, +Y towards the camera.

The slot roof carries the transverse reaction. A blind end and a separate
key stop the smooth metal dowel walking along X, even off the case. Insert
the key from behind. Its ears bear against the carrier, two small heads
keep it in place while unbacked. The steel is never part of a print bed.
"""
import cadquery as cq

from model.pixel_three import assembly, beds, casework as c, hoops

BAND = hoops.GLIDE
Y, Z = BAND.hinge, hoops.HEIGHT
MID = Y + BAND.slide / 2
LENGTH, RADIUS = 40., 1.
BORE, SLOT, PLAY = 1.155, 1.205, .25
LEFT, RIGHT = -20.48, 20.02
AXIS_X = (LEFT + RIGHT) / 2
# Gate body, anti-loss posts and recessed heads, in the assembled frame.
FOOT, SHOULDER = .55, 5.85
KEY_GAP = .18
STUD_X, PITCH = 18.85, 6.40
STUD_R, HEAD_R = .70, 1.17
COUNTER, HEAD_H = 5.32, .55
PROJECTION = HEAD_H*(HEAD_R/STUD_R)**2


def dowel():
    # A full cylinder includes the space taken by any small end breaks.
    return c.xy(c.crossbar(RADIUS, LENGTH, Y, Z), AXIS_X, 0)


def ring():
    # Print flat face down. Relieve the last few courses of the horizontal
    # bearing towards a narrow flat without cutting through its lower skin.
    roof = (cq.Workplane("YZ", origin=(-20, Y, Z))
            .polyline([(-.87,-.76), (-.10,-1.53), (.10,-1.53), (.87,-.76)])
            .close().extrude(40))
    # Add clearance on the bed side only. A larger round opening loses
    # the backing under long roof strands on the opposite side.
    bore = c.crossbar(BORE,40,Y,Z)
    return hoops.band_blank(BAND).cut(bore.union(c.shift(bore,.065))
                                       .union(c.block(-20,20,Y-BORE,Y+BORE,Z,Z+.065)).union(roof))


def slot():
    length = 28-LEFT
    start = c.crossbar(SLOT, length, Y, Z).translate(((28+LEFT)/2, 0, 0))
    return (start.union(c.xy(start, 0, BAND.slide))
            .union(c.block(LEFT, 28, Y, Y+BAND.slide, Z-SLOT, Z+SLOT)))


def gate(*, tool, formed):
    """Sweep the unheaded key in from the back to make its socket."""
    if tool and formed:
        raise ValueError("The heads form after entry")
    g = KEY_GAP if tool else 0
    z0 = -1 if tool else FOOT
    z1 = 8 if tool else SHOULDER
    # A short wide bridge with an inboard ear at each end. The outboard
    # face clears the swivel mouth. Positive shoulders react an X push.
    # Grow the stop to the top at the outside. There is no shelf to
    # bridge over the full length of this opening when printed upright.
    length = PITCH-.60
    # Offset the angled socket too. Simply moving both X and Y by g
    # reduced the running gap on these two diagonal edges to .05 in Orca.
    edge = 18.95-1.45*g
    profile = [(23, -length-g), (edge,-length-g),
               (RIGHT-g,-3.22), (RIGHT-g,3.22),
               (edge,length+g), (23,length+g)]
    obj = (cq.Workplane("XY", origin=(0,MID,z0))
           .polyline(profile).close().extrude(z1-z0))
    if not tool:
        obj = obj.intersect(c.disc(21.54, 0, 7))
    for sign in (-1, 1):
        y = MID+sign*PITCH
        ear = c.block(17.90-g, 19.73+g, y-1.42-g, y+1.42+g, z0, z1)
        obj = obj.union(ear)
    obj = obj.edges("|Z").fillet(.18)
    # Taper the wings into the posts instead of bridging a ledge over
    # their entire footprint. Keep the flange as a hard lower backstop.
    # Allow for the opposite staircases on the way up past the posts.
    wing = PITCH+1.42+g
    tip, height = (4.70+g,4.75) if tool else (4.45,4.50)
    cap = [(-wing,z0-1), (wing,z0-1), (wing,1.10), (tip,height),
           (tip,9), (-tip,9), (-tip,height), (-wing,1.10)]
    obj = obj.intersect(cq.Workplane("YZ",origin=(16,MID,0)).polyline(cap).close().extrude(9))
    if tool:
        # Leave the full annular thrust surface up to the boss intact.
        obj = obj.cut(c.block(20,25,-10,10,-2,c.FILM+c.RIM+.02)
                      .cut(c.disc(21.54+g,-3,2)))
    else:
        obj = obj.edges(">Z").chamfer(.16)
    for sign in (-1, 1):
        y = MID+sign*PITCH
        end = 8 if tool else COUNTER if formed else COUNTER+PROJECTION
        peg = c.disc(STUD_R+g, 1.15, end)
        if tool:
            # Flatten the closing side. A round tangency printed a loose island.
            r = STUD_R+g
            peg = peg.union(c.block(-r,r,min(0,-sign*r),max(0,-sign*r),1.15,end))
        if tool or formed:
            head = c.disc(HEAD_R+g, COUNTER, 8 if tool else COUNTER+HEAD_H)
            peg = peg.union(head)
        obj = obj.union(c.xy(peg, STUD_X, y))
    if not tool:
        obj = obj.edges("<Z").chamfer(.13)
    return obj


def hub():
    obj = hoops.hub_blank(BAND, play=PLAY)
    # Bring the two overhanging fixed-pad corners inside the circular
    # land. Do not cut the bearing, its flange or the frame.
    edge = c.block(-10, 10, -22, -16, c.BACK, 6.8).cut(c.disc(c.TRACK.land, 3, 7))
    return (obj.cut(edge).cut(slot()).cut(gate(tool=True, formed=False)))


def swivel():
    return dict(hub=hub(), ring=ring(), axle=dowel(), keeper=gate(tool=False, formed=True))


def pose(parts, *, angle=0, fold=0, slide=None):
    """The keeper swivels with the carrier but never translates with the pin."""
    raised = assembly.pose("glide", {k:v for k,v in parts.items() if k != "keeper"},
                           angle=angle, fold=fold, slide=slide)
    return dict(raised, keeper=c.on_phone(c.TRACK, c.turn(parts["keeper"], angle)))


def plate(job):
    """Use identical spacing around the hinge in all three centred print jobs."""
    if job not in ("hinge", "grip", "trial"):
        raise ValueError(job)
    kit = cq.Assembly(name="glide_r2_"+job)
    if job != "hinge":
        inserts = beds.inserts("glide", job == "trial")
        beds.group(kit, "glide_r2", inserts, dict(frame=(-85, 0), shield=(5, 0), rest=(5, 58)))
    hinge = dict(hub=beds.centred(hub()), ring=beds.centred(c.invert(ring())),
                 keeper=beds.centred(gate(tool=False, formed=False)))
    x = 0 if job == "hinge" else 91
    return beds.group(kit, "glide_r2", hinge, dict(hub=(x,-18), ring=(x,36), keeper=(x+25,36)))


def installed():
    kit = cq.Assembly(name="glide_r2_assembled")
    for name,obj in {**assembly.case("glide"), **pose(swivel())}.items():
        kit.add(obj, name=name, color=cq.Color(assembly.TINTS.get(name,"#a34f32")))
    return kit
