"""One orientation for the case and the small Arc test. No loose hardware."""
import cadquery as cq
from model.pixel_arc import arc as a


FRAME_RADIUS = a.BEAD+3.45
FRAME_MID = (a.Y+FRAME_RADIUS-a.phone.H/2)/2


def sample(plate):
    # Keep both ends of the approach, the entire bearing, the full shoulder,
    # and room to pinch both sides against flat scrap. No stand-in for a rim.
    seat = a.wheel(FRAME_RADIUS, -1, 5)
    strip = a.rounded(2*(a.APRON+3.4), -84., a.Y-14, -1, 5, 6.)
    return plate.intersect(seat.union(strip))


def centred(shape):
    b = shape.val().BoundingBox()
    return shape.translate((-(b.xmin+b.xmax)/2, -(b.ymin+b.ymax)/2, -b.zmin))


# The beds are centred as whole groups. Place the trial's left edge at
# the same X as the full back. Its USB end balances the swivel in Y.
# This keeps all three reusable parts in the same machine coordinates.
CENTRES = dict(plate=(-67.,0.), shield=(8.,0.), rotor=(75.,23.), ring=(75.,-33.))

TRIAL_FRAME = (CENTRES["plate"][0]-a.phone.W/2+FRAME_RADIUS,
               FRAME_MID+a.phone.H/2-CENTRES["rotor"][1]-a.BEAD)


def bed(job):
    if job not in ("trial", "back", "full", "rim"):
        raise ValueError(f"Unknown Arc bed {job}")
    parts = {}
    if job == "rim":
        parts["sleeve"] = a.invert(a.sleeve())
    else:
        plate = a.plate()
        parts["plate"] = a.invert(sample(plate) if job == "trial" else plate)
        if job != "back":
            parts.update(shield=a.shield(), rotor=a.rotor(),
                         ring=a.invert(a.lift(a.loop(), -a.PITCH)))
    group = cq.Assembly(name="arc_"+job)
    for name,obj in parts.items():
        assert obj.val().isValid() and len(obj.val().Solids()) == 1, name
        x,y = (0.,0.) if len(parts)==1 else CENTRES[name]
        if job == "trial" and name == "plate":
            x, y = TRIAL_FRAME
        group.add(a.move(centred(obj), x, y), name=name, color=cq.Color(a.COLORS[name]))
    return group
