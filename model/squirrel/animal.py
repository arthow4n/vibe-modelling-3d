"""Eastern gray squirrel. X points to the nose, Z is up. All dimensions in mm."""
from model.squirrel.skin import oval, vertical


def torso():
    # Keep one silhouette from the seated rump to the back of the skull.
    return vertical([
        (0, -13, 11, 12), (1.2, -15.1, 13, 13.6), (5, -17.9, 17.2, 15),
        (11, -19.2, 20.2, 17.9), (19, -19.1, 22.4, 18.1),
        (26, -18.4, 23.1, 16.8), (35, -15.4, 23.6, 14.5),
        (43, -9.5, 25.8, 14.9), (51, 2.8, 27.1, 14),
        (53.5, 12.5, 27, 11.6), (55.7, 19, 26, 6), (56, 23, 24, .6)
    ])


def skull():
    # Wide through the cheekbones. The nose dips towards the nut.
    def cheeks(j, angle, y, z):
        return y * (1 - .14 * z), z

    return oval([
        (10, 0, 52, 1, 1.5), (11.4, 0, 53, 6.7, 6.5),
        (16.5, 0, 54, 11.1, 9.3), (22, 0, 53, 13.2, 11.9),
        (28, 0, 52, 12.3, 11.9), (34, 0, 50.8, 9.8, 9.6),
        (37.5, 0, 48.8, 7.3, 7.7), (41, 0, 47.4, 5.6, 5.1),
        (43.8, 0, 46.9, 3.7, 3.6), (44.2, 0, 46.9, .8, .8)
    ], axis='x', contour=cheeks)


def leg(side):
    return oval([
        (0, -.8, side * 12.4, 10.1, 5.3), (1.8, -1.6, side * 12.8, 11.7, 6.9),
        (8, -3.1, side * 12.9, 13.5, 8.6), (18, -1, side * 13.6, 15.9, 9.5),
        (25, 1.9, side * 13.4, 14.3, 8.3), (30, 2.5, side * 12.7, 11.4, 6.8),
        (32, 4.2, side * 11.2, 6.5, 3.5), (32.6, 5, side * 10, .7, .4)
    ])


def foot(side):
    return oval([
        (0, 12, 12.9 * side, 14.2, 5.2), (.9, 12.2, 13 * side, 14.9, 5.8),
        (2.9, 12.5, 13.1 * side, 14.7, 5.7), (5.5, 9.2, 13 * side, 11.6, 4.4),
        (6.2, 5.7, 12.9 * side, 7.8, 3.2), (7.4, 3, 12.2 * side, 2, 1)
    ])


def arm(side):
    return oval([
        (23, 17, 7.3 * side, 1, .7), (24.5, 17.8, 8.9 * side, 4.2, 3.6),
        (27, 18.5, 10.8 * side, 6.2, 5.5), (30, 20, 11.7 * side, 8.8, 6.1),
        (34, 21.3, 11.4 * side, 10.5, 6.6), (38, 19.3, 11.5 * side, 9.2, 6.9),
        (42, 16.4, 10.9 * side, 8.3, 6.3), (46.7, 14.5, 9 * side, 6.1, 4),
        (49, 13.7, 7 * side, 1, 1)
    ])


def wrist(side):
    return oval([
        (20, 10.5 * side, 32, 1, 1), (23, 11 * side, 32.5, 4.9, 4.9),
        (26.5, 10.8 * side, 33, 5.4, 5.3), (30.4, 8.4 * side, 34, 4.6, 4.5),
        (34.8, 6.4 * side, 35, 3.7, 4), (37, 5.4 * side, 36, 3.1, 3.8),
        (39, 5 * side, 37, .9, 1.8)
    ], axis='x')


def ear(side):
    return oval([
        (56, 20, 7 * side, 2, 1.2), (58, 19.9, 8.3 * side, 4.7, 3.2),
        (62, 18.8, 9 * side, 4.5, 3.7), (66.5, 17.7, 9.6 * side, 3.2, 3.2),
        (69.9, 17.2, 10.2 * side, 2, 2.1), (70.6, 17.2, 10.2 * side, .5, .5)
    ])


def food():
    return oval([
        (32, 33.2, 0, .8, .8), (33, 34.2, 0, 3.7, 3.7),
        (35, 35, 0, 5.1, 5.1), (39.5, 36.2, 0, 5.7, 5.6),
        (42.5, 37.6, 0, 4.2, 4.2), (44.9, 38.5, 0, 1, 1)
    ])


def study():
    yield torso()
    yield skull()
    yield food()
    for side in (-1, 1):
        for part in (leg, foot, arm, wrist, ear):
            yield part(side)
