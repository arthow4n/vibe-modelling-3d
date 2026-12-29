"""One-piece vertical bayonet on the rump and its matching blind socket.

All heights in the joint are relative to the annular seat. Positive
angles are counterclockwise from above. The pin stays still. Its single
lug points backwards, so turning the tail by a places the lug at 180-a
in the tail frame. Millimetres and degrees.
"""
from dataclasses import dataclass

import cadquery as cq


@dataclass(frozen=True)
class Joint:
    # Fit adjustments, independent of the animal's proportions.
    radial: float = .22
    rim: float = .36
    axial: float = .60
    pin: float = 5.0
    reach: float = 1.8
    height: float = 16.0
    low: float = 6.4
    high: float = 11.2
    half_lug: float = 15.
    swing: float = 40.
    lift: float = 2.6
    exit: float = 90.
    lead: float = 7.5

    def __post_init__(self):
        if not (0 < self.radial < self.rim < self.reach and self.radial < self.axial < self.lift
                and self.low - self.lift - self.axial > 2 and self.high - self.low > self.reach + 2
                and self.height - self.high > 3 and self.pin + self.reach + self.rim < 7.7
                and 0 < self.lead < self.half_lug < self.swing / 2
                and self.swing + 2 * self.half_lug + self.lead < self.exit < 120):
            raise ValueError('Check post, lug, bearing height and separation of the two stops')

    @property
    def outer(self):
        return self.pin + self.reach


FIT = Joint()
AXIS = -30.6
SEAT = 7.6
ORIGIN = (AXIS, 0, SEAT)
UP = (0, 0, 1)


def sector(profile, start=0, stop=360):
    turn = cq.Workplane("XZ").polyline(profile).close().revolve(stop - start, (0, 0), (0, 1))
    return turn.val().rotate((0, 0, 0), UP, start)


def post(joint=FIT):
    """Underside of the lug grows outwards at 1:1. Chamfer the post tip."""
    j = joint
    shaft = sector([(0, -.5), (j.pin + .65, -.5), (j.pin + .65, 0),
                    (j.pin, .65), (j.pin, j.height - .85), (j.pin - .85, j.height),
                    (0, j.height)])
    lug = sector([(j.pin - .2, j.low - .2), (j.outer, j.low + j.reach),
                  (j.outer, j.high), (j.pin - .2, j.high)],
                 180 - j.half_lug, 180 + j.half_lug)
    return shaft.fuse(lug)


def socket(joint=FIT):
    """Negative volume. Taper both the pocket ceilings and blind end.

    Unroll the cut at r = outer to see a stepped J. A cut includes the
    footprint of the whole lug, not just its centre. At the positive stop
    the tail can lift over the top of the lug to change tracks.
    """
    j = joint
    bore, outside = j.pin + j.radial, j.outer + j.rim
    mouth, roof = .95, j.height + .65
    core = sector([(0, -1), (bore + mouth, -1), (bore + mouth, 0), (bore, mouth),
                   (bore, roof), (1.2, roof + bore - 1.2), (0, roof + bore - 1.2)])

    def pocket(a0, a1, raised, *, open_bottom=False):
        def bottom(radius):
            return -1 if open_bottom else j.low - j.axial - raised + (radius - j.pin)

        def top(radius):
            return j.high + j.axial - raised + (j.outer - radius)

        return sector([(j.pin, bottom(j.pin)), (outside, bottom(outside)),
                       (outside, top(outside)), (j.pin, top(j.pin))],
                      180 - a1 - j.half_lug, 180 - a0 + j.half_lug)

    track = pocket(-j.swing, j.swing, 0)
    transfer = pocket(j.swing - j.lead, j.exit + j.lead, j.lift)
    keyway = pocket(j.exit - j.lead, j.exit + j.lead, j.lift, open_bottom=True)
    return core.fuse(track, transfer, keyway).clean()


def pose(turn, lift):
    return cq.Location((AXIS, 0, SEAT + lift), UP, turn)


def assembly(body, tail, *, turn, lift):
    return (cq.Assembly(name="squirrel").add(body, name="body")
            .add(tail, name="tail", loc=pose(turn, lift)))


def trial_parts(joint=FIT):
    foot = (cq.Workplane('XY').rect(31, 21).extrude(SEAT)
            .edges('|Z').fillet(6).edges('>Z or <Z').chamfer(.65).val())
    base = foot.fuse(post(joint).translate((0, 0, SEAT)))
    # An elongated handle makes orientation visible. The tab points
    # towards the squirrel's nose at rest. The opening faces the bed.
    shell = (cq.Workplane('XY').rect(21, 21).extrude(24).edges('|Z').fillet(8)
             .edges('<Z').chamfer(.6).edges('>Z').fillet(1.6).val())
    grip = (cq.Workplane('XY').center(12, 0).rect(12, 9).extrude(23)
            .edges('|Z').fillet(4).edges('>Z').fillet(1.4).val())
    return base, shell.fuse(grip).clean().cut(socket(joint))
