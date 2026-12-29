"""Eastern gray squirrel. X points to the nose, Z is up. All dimensions in mm."""
from math import cos, sin, tau

from model.squirrel.anatomy import both, head
from model.squirrel.lock import AXIS, FIT, ORIGIN, SEAT, post
from model.squirrel.skin import oval, skin, vertical


def glance(part):
    """Turn towards one side, keeping the paws directly beneath the mouth."""
    return part.rotate((18, 0, 0), (18, 0, 1), -7)


def torso():
    # Keep one silhouette from the seated rump to the back of the skull.
    return vertical([
        (0, -13, 11, 12), (1.2, -15.1, 13, 13.6), (5, -17.9, 17.2, 15),
        (11, -18.85, 20.2, 17.9), (19, -18.65, 22.4, 18.1),
        (26, -17.9, 23.3, 17.9), (35, -15.5, 27.1, 16.6),
        (43, -11.9, 32.8, 16.3), (51, -2.6, 28.3, 14.4),
        (55, 6.2, 27, 12.8), (57, 14, 26, 8.7), (58, 19, 23, 3)
    ])


def skull():
    # Wide through the cheekbones. The nose dips towards the nut.
    def cheeks(j, angle, y, z):
        return y * (1 - .14 * z), z

    return oval([
        (10, 0, 52, 1, 1.5), (11.4, 0, 53, 6.7, 6.5),
        (16.5, 0, 54, 11.1, 9.3), (22, 0, 51.3, 13.2, 13.6),
        (28, 0, 50.65, 12.3, 13.32), (34, 0, 51.1, 9.8, 9.35),
        (37.5, 0, 50.2, 7.3, 5.82), (41, 0, 47.4, 5.6, 5.1),
        (43.8, 0, 46.9, 3.7, 3.6), (44.2, 0, 46.9, .8, .8)
    ], axis='x', contour=cheeks)


def leg(side):
    return oval([
        (0, -.8, side * 12.4, 10.1, 5.3), (1.8, -1.6, side * 12.8, 11.7, 6.9),
        (8, -3.1, side * 12.9, 13.5, 8.6), (18, -1, side * 13.6, 15.9, 9.5),
        (26, 1.4, side * 13.4, 15.3, 8.3), (31, 3.2, side * 12.7, 12.5, 7.1),
        (34.45, 5.2, side * 11.6, 7.5, 4.4), (35.6, 6, side * 10.8, .7, .4)
    ])


def hind_foot():
    # Spread the toes slightly and tuck their backs under the instep.
    sole = oval([
        (0, 10.2, -12.9, 12.3, 5.6), (1.2, 10.2, -13, 13.1, 6.1),
        (3, 10.4, -13.1, 13, 5.6), (5.5, 8.8, -13, 10.6, 4.8),
        (6.2, 5.7, -12.9, 7.8, 3.2), (7.4, 3, -12.2, 2, 1)
    ])
    toes = []
    for i, end in enumerate((24.9, 27.7, 28.2, 26.9, 24.3)):
        y = -13.4 + 2.36*(i-2)
        mid = (end + 13)/2
        half = (end - 13)/2
        toes.append(oval([
            (0, mid, y, half-.42, 1.38), (1, mid, y, half+.4, 1.59),
            (2.8, mid-.42, y, half+.1, 1.54), (3.9, mid-1, y, half-1.1, 1.31),
            (4.28, mid-1.9, y, half-2.6, .55)
        ]))
    return sole.fuse(*toes).clean().rotate((4, -12.9, 0), (4, -12.9, 1), -7)


def foreleg():
    # Grow the elbow out of the side of the chest. The wrist leans
    # inwards as it goes forwards, meeting its mate below the nut.
    upper = oval([
        (18.5, 14.7, -7.4, .8, .7), (22.3, 17.2, -9.1, 4.35, 3.45),
        (26.3, 19.1, -10.2, 6.6, 5.1), (30, 20, -11.2, 8, 5.8),
        (34, 19.6, -11.8, 8.7, 6.2), (38, 17.2, -11.6, 8.6, 6.4),
        (42, 14.7, -11, 8.6, 6.1), (46.7, 12.5, -9.1, 7.1, 4.1),
        (50, 11.4, -6.8, 1, 1)
    ])

    return upper.fuse(paw())


def paw():
    # A continuous forearm narrows into four rounded finger pads.
    # Each pad is grown into the one below it. The joins rise towards
    # the tips that wrap around the front of the nut.
    sections = [
        # z, rear/front, centre, offset at front, breadth, pad, tilt
        (20.5, 15.4, 18.9, -8.4, .26, 1.1, 0, 0),
        (25.1, 16.8, 25.53, -10.05, 2.81, 4.42, 0, 0),
        (28.6, 17.24, 29.73, -8.87, 4.42, 5.17, 0, 0),
        (30.9, 19.23, 32.69, -7.89, 4.72, 5.33, 0, .29),
        (32, 20.5, 34.54, -7.27, 4.79, 5.34, .12, .76),
    ]
    for digit in range(4):
        for jump, bulge in ((0, -.47), (.35, .16), (1.03, .59), (1.8, .23)):
            h = digit*2.08 + jump
            sections.append((32.7+h, 21.75+1.21*h, 35.94+1.24*h-.036*h**2,
                             -6.75+.20*h, 4.64-.40*h, 5.46-.19*h,
                             bulge, 1.27))
    sections.extend([
        (41.05, 33.1, 43.15, -5.44, 1.27, 2.71, .14, .81),
        (41.6, 34.88, 42.26, -4.92, 1.14, 1.84, 0, .47),
        (41.91, 36.5, 41.4, -4.14, .77, .86, 0, .17),
        (42., 38, 40, -3.98, .34, .42, 0, 0)
    ])
    rings = []
    for z, rear, front, mid, offset, width, bulge, tilt in sections:
        ring = []
        for i in range(16):
            a = tau * i / 16
            u, v = cos(a), sin(a)
            finger = min(1, max(0, (mid + offset*u - .5*v + 7.7)*.46))
            x = (rear+front)/2 + (front-rear)*.513*u
            y = mid + offset*u + width*1.026*v
            ring.append((x + .19*bulge*max(0, u)**2,
                         y - bulge*finger*max(0, -v),
                         z + tilt*(u - .56*(1 - u*u))))
        rings.append(ring)
    return skin(rings)


def acorn():
    # Tilt the nut towards the incisors. Keep its cup below the bite.
    return oval([
        (33.5, 32.94, 0, .66, .89), (34.4, 33.84, 0, 2.48, 2.94),
        (36.21, 35.08, 0, 3.78, 4.66), (38.28, 36.74, 0, 5.08, 5.84),
        (39.01, 37.38, 0, 5.51, 6.24), (39.52, 37.67, 0, 5.79, 6.43),
        (39.89, 37.72, 0, 5.01, 5.43), (40.73, 38.48, 0, 5.59, 5.82),
        (42.6, 39.44, 0, 6.67, 6.04), (44.75, 39.57, 0, 5.96, 5.29),
        (46.5, 40.39, 0, 2.6, 2.35), (47.2, 40.56, 0, .58, .5)
    ])


def stump(joint):
    # The start of the brush doubles as the foot supporting the post.
    base = vertical([
        (0, AXIS-7.6, -7.4, 8.77), (1.55, AXIS-9.4, -7, 10.02),
        (4.85, AXIS-10.82, -6.7, 11.35), (SEAT-.9, AXIS-10.7, -8, 11.49),
        (SEAT, AXIS-9.75, -9.5, 10.98)
    ])
    return base.fuse(post(joint).translate(ORIGIN))


def body(joint=FIT):
    seat = torso().fuse(stump(joint), *both(leg(-1)), *both(hind_foot())).clean()
    paw = foreleg()
    food = acorn().fuse(*both(paw))
    return seat.fuse(glance(food), glance(head(skull())))
