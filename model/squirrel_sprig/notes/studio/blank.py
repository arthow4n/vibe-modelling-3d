"""Model the seated animal with uncut feet and no incised features."""
from pathlib import Path
import sys
from expression import Clay, sprig


def seated(step):
    clay = Clay(step)
    sprig(clay, tail=False, detail=False)
    # Carry the weight under both thighs. Round the hip where the coat
    # will flow up into the brush. Keep the two forefeet staggered.
    clay.ell((10, 0, 10), (15.8, 15, 13.5), 6)
    clay.ell((18, 0, 18), (11.4, 12, 12.1), 5, 28)
    return clay


if __name__ == '__main__':
    seated(.48).write(Path(sys.argv[1]) / 'blank.ply', floor=-8)
