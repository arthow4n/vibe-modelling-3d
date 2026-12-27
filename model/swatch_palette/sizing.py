"""Size a three-card comparator from the press and the space under the raised edge."""

from dataclasses import dataclass, replace
from math import asin, atan, cos, degrees, hypot, inf, sin


@dataclass(frozen=True)
class Design:
    pivot: float  # from back of card toward the reader
    seat: float   # from desk to underside
    stop: float   # from desk to bottom of rear well
    ledge: float = 19.0  # from front edge to seat
    play: float = 0.6    # one end, card centred


@dataclass(frozen=True)
class Trial:
    weight: float = 0.09  # N
    mass_centre: float = 25.0  # mm from back
    thickness: float = 2.0
    tip: float = 8.0       # radius
    aim: float = 7.0       # from nominal back of card
    thumb: float = 9.0     # radius
    bite: float = 6.0      # under the front edge
    slide: bool = False    # rear corner slides down back wall
    shift: float = 0.0     # forward shift before sticking at the pivot


@dataclass(frozen=True)
class Pick:
    angle: float
    rise: float
    pad_arm: float
    restoring_arm: float
    force: float
    desk: float
    shelf: float

    @property
    def room(self):
        return min(self.desk, self.shelf)


def tipped(frame: Design, hand: Trial) -> Pick:
    """Static section at the stop. Free normal press, no tangential help.

    At a sticking fulcrum the distance d along the card to the rear stays
    constant. With smooth supports the rear slides against the vertical wall.
    Project weight onto the card to find the wall reaction W tan(a), then
    subtract its assisting moment about the fulcrum. Use the actual line
    through the round driver, which moves towards the pivot as the card turns.
    """
    p, h = frame.pivot, frame.seat
    drop = h - frame.stop
    if hand.slide:
        angle = atan(drop / (p + frame.play))
        d = (p + frame.play) / cos(angle)
    else:
        d = p - hand.shift
        angle = asin(drop / d)
    s, c = sin(angle), cos(angle)
    assist = d*s*s/c if hand.slide else 0
    restoring = (hand.mass_centre-d)*c - hand.thickness*s/2 - assist
    arm = (p-hand.aim-(hand.tip+hand.thickness)*s)/c
    force = hand.weight * restoring / arm if arm > 0 else inf

    # Thumb centre at tangency to the underside. Along a horizontal
    # approach, the closest point of the ledge is at the final position.
    u = 50-hand.bite-d
    x = p + u*c + hand.thumb*s
    z = h + u*s - hand.thumb*c
    desk = z-hand.thumb
    shelf = hypot(max(0, x-(50-frame.ledge)), max(0, z-h))-hand.thumb
    return Pick(degrees(angle), (50-d)*s, arm, restoring, force, desk, shelf)


def trials(f):
    """Three deliberately unfavourable setups. These are design choices."""
    loose = replace(f, pivot=f.pivot+.25, play=.95)
    smooth = Trial(slide=True, thickness=2.2, thumb=10.5)
    pickup = tipped(replace(loose, seat=f.seat-.2, stop=f.stop+.2), smooth)
    release = tipped(replace(loose, seat=f.seat+.2, stop=f.stop-.2),
                     replace(smooth, mass_centre=23))
    drive = tipped(replace(f, pivot=f.pivot-.25, seat=f.seat+.2, stop=f.stop-.2),
                   Trial(shift=.95, aim=10, tip=10, weight=.12, mass_centre=27, thickness=2.2))
    return pickup, release, drive


def options():
    for pivot in range(28, 43):
        for seat in range(40, 81):
            for stop in range(8, seat-15):
                f = Design(pivot/2, seat/5, stop/5)
                # In the shifted trial, the rear must reach the stop before
                # the card stands on end. Compare in hundredths of a mm.
                if (seat-stop)*20+40 >= pivot*50-25-95:
                    continue
                pickup, release, drive = trials(f)
                if (pickup.room >= 1 and release.restoring_arm >= .8 and
                        drive.pad_arm > 0 and 0 < drive.force <= .45 and drive.angle < 28):
                    yield f


def choose():
    return min(options(), key=lambda f: (f.seat, -trials(f)[0].room))


if __name__ == "__main__":
    print(sum(1 for _ in options()), "candidates")
    winner = choose()
    print(winner)
    for result in trials(winner):
        print(result)
    for slide in (False, True):
        print(tipped(winner, Trial(slide=slide)))
