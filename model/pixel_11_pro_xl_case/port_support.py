"""Temporary lower inserts and permanent pointed mic relief, V4 print coordinates."""
import cadquery as cq
from model.pixel_11_pro_xl_case import shell

CENTRES = (-17.5, 0, 17.5)
FEET = (-4., 0., 4.)
GAP = .32
BORE, INNER, SKIN = 16.8, 12., .76
NECK = .68
DEPTH = 1.8


def pointed(case):
    # Retain the original throat everywhere. The diamond extends beyond
    # both existing 45 degree roof faces to a single rounded apex.
    # Clear the old lower rim fillet. The previous 2.55, -2.12 corners
    # left a sliver that collapsed during STL export and STEP remeshing.
    r = 3.95
    relief = (cq.Workplane("XZ", origin=(25, shell.END+2, shell.PORT_Z))
              .polyline([(-r,0), (0,r), (r,0), (2.65,-2.20), (0,-3.2), (-2.65,-2.20)]).close()
              .extrude(7).edges("|Y").fillet(.25))
    return case.cut(relief)


def floor(x):
    return shell.PORT_Z - (3.6 if x == 0 else 2.2)


def insert(x):
    """Three clip points below a slotted skirt and a roof-following cap."""
    usb = x == 0
    z = floor(x)
    crown = shell.PORT_Z + (4.7 if usb else 4.25) - GAP - z
    flat = 2.95 if usb else 1.1
    half = 5.35
    slope = 2.1/4.05 if usb else 2.9/5.7
    edge = crown - (half-flat)*slope
    h = NECK/2
    outline = [(-half,edge), (-flat,crown), (flat,crown), (half,edge),
               (half,1.95)]
    for foot in reversed(FEET):
        outline.extend([(foot+h,.85), (foot+h,0), (foot-h,0), (foot-h,.85)])
        if foot != FEET[0]:
            outline.append((foot-2,2.55))
    outline.append((-half,1.95))
    front = -shell.END+.1
    web = (cq.Workplane("XZ", origin=(x,front+DEPTH,z))
           .polyline(outline).close().extrude(DEPTH))
    # Grow a grab ridge outwards at 45 degrees from the central stem.
    pull = (cq.Workplane("YZ", origin=(x-1.45,front,z))
            .polyline([(.25,2.1), (0,2.1), (-2.1,4.2), (-2.1,5.25), (.25,5.25)])
            .close().extrude(2.9))
    return web.union(pull)


def candidate():
    return shell.with_keys(skin=SKIN, air=.22, split=True, bore=BORE)


def supported():
    case = pointed(candidate())
    for x in CENTRES:
        case = case.union(insert(x))
    return case
