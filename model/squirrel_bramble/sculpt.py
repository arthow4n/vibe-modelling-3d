"""Bramble, an alert squirrel in a low stride. Nose left, paws down.

Edit the half-cage in mm. Each opening in a sheet grows another region
of the same skin, including the eyelids, ear cups, bent legs and toes.
The head turn follows the edit so the midline remains continuous.
"""
from math import cos, radians, sin

import numpy as np


def border(sheet):
    """Walk clockwise around a block in row order, starting at its top left."""
    return [*sheet[0][:-1], *(row[-1] for row in sheet[:-1]),
            *sheet[-1][:0:-1], *(row[0] for row in sheet[:0:-1])]


class Cage:
    def __init__(self):
        self.faces = []

    def sheet(self, rows, holes=()):
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            for j in range(len(a)-1):
                if not any(r <= i < r+h and c <= j < c+w for r, c, h, w in holes):
                    self.faces.append((a[j], a[j+1], b[j+1], b[j]))
        return [border([row[c:c+w+1] for row in rows[r:r+h+1]]) for r, c, h, w in holes]

    def grow(self, rim, loops, holes=()):
        return self.sheet([row+[row[0]] for row in [rim, *loops]], holes)

    def close(self, rim, width, centre):
        """Close a branch with a quad grid. Centre supplies the interior points."""
        height = len(rim)//2 - width
        rows = [rim[:width+1]]
        for i in range(1, height):
            rows.append([rim[-i], *(centre(i, j) for j in range(1, width)), rim[width+i]])
        rows.append(rim[width+height:2*width+height+1][::-1])
        self.sheet(rows)


# Control polygon from the crown down one cheek to the chin, then the
# shoulders, saddle, rise over the haunches and the roll under the rump.
# Each pair gives distance from the midline and height. The last row
# turns onto the rear face around the uncut receiver stock.
BACK = [
    (-52.3, (0,26.8), (1.85,26.6), (3.85,26.1), (5.1,24.7), (6.27,22.74), (5.3,21), (4.48,19.5), (2.12,18.86), (0,18.8)),
    (-50.8, (0,27.7), (2.2,27.3), (4.2,26.7), (6.3,25.3), (7.73,23.13), (6.8,21), (5.68,18.8), (2.6,17.92), (0,17.7)),
    (-49, (0,29), (2.7,28.5), (4.7,27.6), (6.9,25.9), (8.7,23.03), (7.9,21), (6.5,18.7), (3.43,17), (0,16.9)),
    (-46.8, (0,31), (3.55,30.5), (5.84,29.9), (7.9,26.8), (9.73,23.8), (9.2,21.5), (7.92,18.7), (4.6,17.1), (0,17.14)),
    (-42, (0,34.2), (4,33.5), (7.4,32.4), (9.5,27.5), (11.4,23.4), (12.1,21.3), (10.15,18.1), (5.7,16.4), (0,16.33)),
    (-36.4, (0,36), (4.6,35.8), (9.2,32.6), (11.5,28), (12.7,23.2), (12.4,21), (10.1,17.4), (5.7,15.59), (0,15.25)),
    (-34.4, (0,36.4), (4.9,35.7), (9.9,33.1), (12.4,29.4), (13.3,24.7), (13.45,20.7), (10.45,17.5), (6.4,15.35), (0,15.1)),
    (-31, (0,36.3), (5.5,35.8), (9.5,32.9), (12.5,30.1), (11.3,24.5), (10.85,21), (8.8,16.3), (5,13.6), (0,14.2)),
    (-27.4, (0,34.8), (5.9,34.4), (10,32.1), (12,28.5), (12.4,23.9), (10.6,19), (8.4,16), (4.3,12.85), (0,14.9)),
    (-25, (0,34.3), (5.8,34), (10,31.7), (12.8,27.4), (13.7,22.1), (12.9,18.1), (9.4,13.9), (4.9,11.8), (0,15.2)),
    (-21, (0,33.5), (6.1,33.1), (10.6,30.8), (13.9,27), (14.2,21), (13,19), (10.8,14), (3.6,11.8), (0,14.7)),
    (-16.8, (0,32.8), (6.6,32.2), (11.7,30), (14.2,25.1), (15.2,21), (14,19), (10.9,14), (3,12.1), (0,14.6)),
    (-13.3, (0,32.9), (6.6,32.4), (11.7,30.1), (14.1,24.8), (14.9,21), (12,19), (10,14), (4.7,12.4), (0,15.4)),
    (-10, (0,33.4), (6.4,33), (11.8,30.4), (13.4,25), (13.9,20.4), (12.9,16.6), (9.9,14), (5.5,14.4), (0,17.1)),
    (-6, (0,34.7), (6.4,34), (11.9,31.6), (13.55,25.9), (12.65,20.5), (11.4,16.8), (8.7,14.4), (4.6,16.5), (0,16.8)),
    (0, (0,35.8), (6.9,35.4), (13.5,32.6), (17.2,27.6), (16.9,20), (14,13), (8.5,11.3), (4.4,12.7), (0,11.2)),
    (6, (0,36.3), (7.6,36), (14.9,33.8), (18.7,29.3), (18.1,20), (15,12), (8.9,9.36), (5.4,7.3), (0,4.6)),
    (13, (0,35.7), (7.9,35.6), (13.6,33), (18.9,28.1), (19,21), (16,12), (8.4,7.3), (6.7,-.15), (0,-1.62)),
    (19, (0,33.7), (8,33.1), (13.6,30.8), (17.7,26), (18,21), (16,10), (8.85,6.6), (7.4,-1.2), (0,-1.91)),
    (24.4, (0,29.5), (7.6,29), (12.3,26.4), (14.8,22.2), (15.6,16.1), (13.6,8.7), (9.2,7.13), (7.7,.8), (0,-.96)),
    (28.8, (0,24), (5.3,24), (8.9,22.3), (10.1,19.9), (10.6,16.6), (9.4,12.4), (8.2,8.6), (4.5,5.2), (0,4.3))
]


def eye(cage, rim):
    # The upper lid sweeps back further than the inner corner. The
    # surface dives into a narrow shadow then rolls out over the globe.
    origin = np.array([-41.67, -9.42, 27.44])
    normal = np.array([-.422, -.88, .22])
    along = np.array([.899, -.438, -.005])
    up = np.cross(normal, along)
    loops = []
    for width, height, stand, arch in [
        (4.44, 4.08, 1.05, .6), (4.14, 3.73, 1.93, .74),
        (3.82, 3.36, 1.52, .57), (3.45, 2.94, .64, .47),
        (3.19, 2.77, .77, .28), (3.04, 2.61, 1.97, .22),
        (2.46, 2.18, 2.47, .12), (1.98, 1.86, 2.68, .06),
        (1.68, 1.53, 2.69, .03), (1.55, 1.4, 1.54, .05)]:
        loop = []
        for u, v in [(-.87,.67), (-1.12,-.13), (-.7,-.85), (.08,-1.05),
                     (.85,-.73), (1.13,.14), (.73,.95), (-.11,1.13)]:
            # Carve a crescent of shade under the leading edge of the lid.
            inner = max(0., min(1., (2.5-width)*1.6))
            if u < -.5 and v > .5:
                u += .43*inner
                v -= .4*inner
            p = origin + (width*u-.39*inner)*along + height*v*up + (stand+arch*v)*normal
            loop.append(tuple(p))
        loops.append(loop)
    cage.grow(rim, loops)
    cage.close(loops[-1], 2, lambda i, j: tuple(origin+1.46*normal-.24*along))


def ear(cage, rim, far):
    # Roll each rim into a hollow. The far ear turns towards the sound.
    angle = radians(12 if far else 43)
    def turn(z, q, r):
        t = (z-33.4)/14.6
        x = -31.4+3.6*t*t
        y = 8.5+4.4*t
        if far:
            x -= 4*t
            y -= 1.7*t
            z -= .85*t
        return (x+cos(angle)*q+sin(angle)*r, -y+sin(angle)*q-cos(angle)*r, z-.32*r)

    loops = []
    for z, width, length in [
        (36.8, 3.75,4.6), (38.2, 4.1,4.66), (41.3, 4.1,4.4),
        (43.8, 3.1,3.8), (46, 1.7,2.65), (48, .91,1.2)]:
        loops.append([turn(z, width*u, length*v) for u, v in [
            (-.63,-.85), (-.87,0), (-.57,.79), (.07,1.08),
            (.89,.67), (1.,0), (.76,-.8), (.04,-1.05)]])
    edge, = cage.grow(rim, loops, [(1,0,4,2)])
    cavity = []
    for w, height, q in [(3.2,4.31,-3.3), (2.53,3.57,-3.0),
                          (2.14,3.23,-.71), (1.56,2.58,1.03)]:
        ring = []
        for i in range(-1,11):
            a = radians(i*30)
            h = -cos(a)
            ring.append(turn(41.1+h*height, q+.34*h+.61*h*h, w*sin(a)*(1-.3*h)))
        cavity.append(ring)
    cage.grow(edge, cavity)
    cage.close(cavity[-1], 2, lambda i, j: turn(41.1+(i-2)*1.48, 1.53, 0))
    cage.close(loops[-1], 2, lambda i, j: turn(48.6, .24, .19))


def leg(cage, rim, *, back, far):
    # The elbow trails the wrist. The stifle is forward of the long
    # folded ankle. Each foot stays planted as the shoulders turn.
    if back:
        front, side = 5, 3
        shift = -2 if far else 0
        rim = rim[-1:]+rim[:-1]
        folds = [
            [(-1.6,19.6,26), (-5.6,18.9,24.3), (-7.15,17.7,20.2), (-6.36,15.1,15.9),
             (-3.6,11.2,11.4), (1.3,9.9,9.5), (6.8,9.6,7.6), (13,9.7,6.9),
             (19,10.5,6.1), (23,11,6.3), (25,14.1,9), (25,17,14),
             (24.5,18.5,20), (20,19.6,23.5), (13,20.4,27.1), (5.1,20.9,29.3)],
            [(-2.2,21.9,22.9), (-4.97,21.4,20), (-6.0,19.4,17.4), (-4.2,15.3,12.8),
             (-2.2,12.6,10.2), (2,11,8.3), (7.7,10.5,6.6), (13,10.4,5.8),
             (18.7,10.2,5.7), (22,11,5.7), (24.5,13.9,6.7), (24.7,17,10.3),
             (23.3,19.1,15.3), (18.6,21,19.6), (11.4,22,22.4), (4,22.3,23.6)],
            [(.7,21.3,16.5), (-1.3,20,14.1), (-1.7,17.5,12.7), (-.8,15.4,10.5),
             (1.5,13.2,8.7), (4.7,11.8,7.4), (9.5,11.3,5.7), (14,10.8,5.15),
             (19,10,5.2), (22.5,10.5,5.2), (24.6,13.7,5.6), (24.4,16.9,7.8),
             (21.5,19.4,11.7), (17.2,21.4,15), (10.4,22.2,18.7), (5.,21.9,18.9)],
            [(5.6,20,11.7), (4,19.2,10.3), (4.2,17.6,9.1), (5.5,15.5,7.7),
             (7.5,13.4,6.4), (9.3,12.1,5.6), (12,11,4.2), (16,10.1,4.8),
             (20,9.7,4.7), (22.5,10.4,4.7), (24.1,13.6,4.8), (23.8,17,5.8),
             (20.6,19.3,8.6), (16.3,20.7,11.4), (11.8,21.1,13.5), (8,20.9,13.9)],
            [(10.5,19.5,7), (10.2,18.4,6.3), (10,16.9,5.7), (10.4,14.8,5.1),
             (11.1,13.1,4.7), (12,11.7,4), (14,10.3,4.3), (17.4,9.3,4.4),
             (20.8,9,4.1), (22.6,10.1,4.1), (24.3,13.7,4.15), (23.3,17.1,4.5),
             (20.8,19,6), (17.7,19.8,7.3), (14.2,20,8.4), (11.7,20.1,8.5)]]
        bends = [
            (8+shift*.5, 25.7, 14.8, 5.9, 3.74, .55),
            (2.2+shift, 26.4, 14.8, 6.0, 2.92, .17),
            (1.6+shift, 26, 14.7, 6.2, -1.5, 0.)]
    else:
        front, side = 4, 4
        shift = 4.5 if far else -.65
        folds = [
            [(-24,15,24), (-25.5,15,20), (-26,12.6,16), (-26,10,12),
             (-24.5,6.6,9.7), (-21,5,9.1), (-17,4.7,9.3), (-14,5.5,10.1),
             (-11.6,7.7,10.6), (-11.1,10.4,11.5), (-10.9,13.2,14.2), (-10.7,15.5,17),
             (-11.8,16.7,20.6), (-14.6,17.35,24.3), (-18.7,17.9,27.5), (-22.1,16.5,25.25)],
            [(-24.4,16.8,19), (-25.3,15.4,16.9), (-26,12.9,13.8), (-25.8,10.1,11),
             (-24.5,7.1,8.3), (-21,5.6,7.5), (-18.1,5.5,7.3), (-15,6.6,8.3),
             (-13.3,8.3,9.1), (-12.6,10.8,10.4), (-12.3,13.5,12), (-12.6,15.5,14.3),
             (-12.8,16.7,17.1), (-15.9,17.55,18.2), (-19.5,18.65,20.8), (-22.5,17.8,22.2)],
            [(-24.4,16.9,14), (-25.2,15,12.9), (-25.7,13,11.3), (-25.7,10.2,9.1),
             (-24.8,7.6,7.4), (-22,6.1,6.3), (-19.9,6.2,6.1), (-17.9,7.1,6.7),
             (-16,8.9,7.6), (-14.4,11,8), (-13.3,13.2,9.5), (-13.7,15.4,11.3),
             (-15.1,16.5,12.7), (-18.1,16.9,14.9), (-21.5,17.35,16.8), (-23.5,17.6,16.7)]]
        bends = [
            (-27+shift*.48, -17.9+shift*.22, 11.6, 5.3, 8.3, 2.45),
            (-30+shift, -20.1+shift, 11.6, 4.15, 5.2, 1.1),
            (-33+shift, -22.4+shift, 11.3, 5.1, 3.58, .2),
            (-34+shift, -23.1+shift, 11.5, 5.45, -1.4, 0.)]
    loops = [[(x,-y,z) for x,y,z in fold] for fold in folds]
    for start, end, y, width, z, tilt in bends:
        def point(i, j):
            u, v = 2*i/side-1, 2*j/front-1
            x = (start+end)/2 + u*(end-start)/2*(1-.18*v*v)
            reach = y - width*v*(1-.19*u*u)
            height = z - tilt*v + (.27 if back else .12)*u*tilt
            return (x, -reach, height)
        grid = [[point(i, j) for j in range(front+1)] for i in range(side+1)]
        loops.append(border(grid))
    bases = cage.grow(rim, loops, [(len(loops)-1, j, 1, 1) for j in range(front)])
    cage.sheet(grid)
    for j, edge in enumerate(bases):
        length = ([6.6, 10, 11.7, 9.8, 6.1] if back else [6.1, 8.5, 8.55, 5.85])[j]
        splay = (.5+j-front/2)
        toes = []
        for t, w, top in [(.25, 1.08, 3.92), (.68, 1.22, 3.23), (.95, 1.19, 2.11), (1., .87, 1.54)]:
            x = start-length*t
            a = -y + splay*(2.51+.7*t) - .47*t
            toes.append([(x, a-w, top), (x, a+w, top),
                         (x, a+w, -.93), (x, a-w, -.93)])
        cage.grow(edge, toes)
        cage.faces.append(tuple(toes[-1]))


def mirror(points):
    return [(x, -y, z) for x, y, z in points]


def muzzle(cage, rows):
    # The upper muzzle projects over a tucked chin. Continue two
    # cheek loops across the centre to carry the mouth around the bend.
    a = rows[0]
    cheek = [a[1], (-53.6,-2.81,24.8), (-54.13,-2.69,22.4),
             (-53.8,-2.5,20.8), a[7]]
    centre = [a[0], (-53.8,0,24.9), (-54,0,22.22), (-53.6,0,20.92), a[8]]
    face = [mirror(a[2:7]), mirror(cheek), centre, cheek, a[2:7]]
    nose, _ = cage.sheet(face, [(1,0,2,2), (0,2,4,2)])
    pad = []
    for x, w, top, mid, low, tip in [
        (-54.06, 3.29,26.33,24.9,23.04,22.38),
        (-54.45, 3.38,26.11,25,23.09,22.29),
        (-55.96, 3.14,25.72,25,23.3,22.5),
        (-56.33, 1.74,25.41,24.91,23.74,22.85)]:
        side = [(x,.73*w,top-.24), (x-.07,w,mid), (x,.66*w,low)]
        pad.append(side+[(x-.13,0,tip)]+mirror(side[::-1])+[(x-.04,0,top)])
    nares = cage.grow(nose, pad, [(2,1,1,1), (2,4,1,1)])
    for rim in nares:
        mid = np.mean(rim, axis=0)
        inner = []
        for factor, depth in [(.83, -.09), (.67, .8), (.31, 1.2)]:
            p = (np.array(rim)-mid)*factor+mid+[.21*depth,-np.sign(mid[1])*depth,.44*depth]
            inner.append([tuple(x) for x in p])
        cage.grow(rim, inner)
        cage.faces.append(tuple(inner[-1]))
    cage.close(pad[-1], 2, lambda i, j: (-56.61,0,24.17))

    side = [r[4:7] for r in rows[:4]]
    strip = [mirror(r) for r in side[::-1]] + [r[2:5] for r in face[1:4]] + side
    rim = border(strip)
    loops = []
    # Centres of the closed lips, then local outward vectors.
    path = [(-53.94,0,21.05, -1,0), (-54.03,-2.53,20.27, -.94,-.35),
            (-53.12,-4.73,20.34, -.72,-.70), (-51.59,-6.39,20.59, -.56,-.83),
            (-49.61,-7.42,20.71, -.49,-.87), (-47.79,-8.56,21.12, -.47,-.88)]
    for depth, radius, length in [(.47,.78,1), (.31,.38,.97), (-.69,.13,.9)]:
        lip = []
        for i, (x, y, z, u, v) in enumerate(path):
            if i == 5:
                x -= (1-length)*5.
                y += (1-length)*3.
            d = depth*(.45 if i==5 else 1)
            lip.append([(x+d*u,y+d*v,z+radius),
                        (x+.5*d*u,y+.5*d*v,z),
                        (x+(d-.47)*u,y+(d-.47)*v,z-radius)])
        fill = [mirror(r) for r in lip[:0:-1]] + lip
        loops.append(border(fill))
    cage.grow(rim, loops)
    cage.sheet(fill)


def cage():
    both = []
    for far in [False, True]:
        side = Cage()
        rows = [[(x, -y, z) for y, z in row] for x, *row in BACK]
        orbit, pinna, fore, hind, _ = side.sheet(rows, [
            (3, 2, 2, 2), (6, 1, 2, 2), (9, 3, 4, 4), (14, 3, 5, 3), (0, 4, 3, 2)])
        eye(side, orbit)
        ear(side, pinna, far)
        leg(side, fore, back=False, far=far)
        leg(side, hind, back=True, far=far)
        if far:
            both.extend([[(x, -y, z) for x, y, z in reversed(face)] for face in side.faces])
        else:
            both.extend(side.faces)
    ends = Cage()
    muzzle(ends, rows)
    # Round off the remaining stock behind the joint.
    row = rows[-1]
    ring = row + mirror(row[-2:0:-1])
    ring = ring[2:] + ring[:2]
    def fill(i, j):
        a = np.array(ring[-i])
        b = np.array(ring[4+i])
        p = a+(b-a)*j/4
        p[0] += 1.45*(1-((i-2)**2+(j-2)**2)/7)
        return tuple(p)
    ends.close(ring, 4, fill)
    both.extend(ends.faces)
    points, inverse = np.unique(np.array(both).reshape(-1, 3), axis=0, return_inverse=True)
    # Turn at the neck and tilt one ear. Keep the four ankles on the ground.
    for p in points:
        x, y, z = p
        w = min(1., max(0., (-x-15)/16))*min(1., max(0., (z-7)/9))
        a = radians(16)*w
        p[0] = -24+(x+24)*cos(a)-y*sin(a)
        p[1] = (x+24)*sin(a)+y*cos(a)
        p[2] += .066*y*w
    return points, inverse.reshape(-1, 4)
