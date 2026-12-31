"""Section sensitivity using actual deposited material in the flexible waist."""
import numpy as np
from brush import BASE, BED, C, S, DIRECTION, SOLE

START = 26.
FINISH = 40.
CELLS = 14
N = np.array([-S,0.,C])
Y = np.array([0.,1.,0.])
ROOT = BASE + SOLE*np.array([0.,0.,1.])
PUSH = np.array([46.,-4.,77.])
PRESS = {'tuck': np.array([-1.,0.,0.]), 'open': np.array([.45,0.,-np.sqrt(1-.45**2)])}
DEGREES = {'tuck': 7., 'open': -9.}


def installed(points):
    x,y,z = points.T
    return np.column_stack([x+36, BED-z, y+62+SOLE])


def split(plate, tags, density):
    # Subdivide long moves before slicing them into 1 mm stations.
    from paths import EXCLUDE
    included = np.array([t not in EXCLUDE for t in tags])[plate[:,8].astype(int)]
    rows = plate[included]
    distance = np.linalg.norm(rows[:,2:4]-rows[:,:2],axis=1)
    count = np.maximum(1,np.ceil(distance/.15).astype(int))
    ix = np.repeat(np.arange(len(count)),count)
    fraction = (np.arange(len(ix)) - (count.cumsum()-count)[ix] + .5)/count[ix]
    p = rows[ix,:2] + fraction[:,None]*(rows[ix,2:4]-rows[ix,:2])
    volume = rows[ix,7] / count[ix] * 1000 / density
    return installed(np.column_stack([p,rows[ix,4]-rows[ix,5]/2])), volume


def section_data(plate, tags, density):
    pts,volume = split(plate,tags,density)
    u = (pts-ROOT) @ DIRECTION
    v = (pts-ROOT) @ N
    cell = (FINISH-START)/CELLS
    stations = START+cell*(np.arange(CELLS)+.5)
    inertia, extreme, gravity = [], [], []
    offsets, datum_distance = [], []
    for at in stations:
        use = abs(u-at)<cell*.5
        neutral = np.average(v[use],weights=volume[use])
        inertia.append((volume[use]*(v[use]-neutral)**2).sum()/cell)
        # A tapered section shifts the centroid away from the straight
        # reference line used for the imposed animation.
        offsets.append(neutral)
        extreme.append(max(abs(v[use]-neutral)))
        datum_distance.append(max(abs(v[use])))
        ahead = u>at
        lever = pts[ahead,0]-(ROOT[0]+C*at)
        gravity.append(-9.80665e-6*density*np.dot(lever,volume[ahead]))
    return dict(u=stations, inertia=np.array(inertia), extreme=np.array(extreme),
                neutral_offset=np.array(offsets), datum_distance=np.array(datum_distance),
                sag_moment=np.array(gravity))


def flex(section,key):
    # Treat neighbouring sections as bonded and linearly elastic, use the
    # centreline in the undeformed pose for the lever and bending plane.
    points = ROOT + section['u'][:,None]*DIRECTION
    force = PRESS[key]
    moment = np.cross(PUSH-points,force) @ -Y
    k = moment/section['inertia']
    ds = (FINISH-START)/CELLS
    turn = np.deg2rad(DEGREES[key])
    curvature = k * (turn / (ds*sum(k)))
    estimates = []
    for E in [8.,25.,62.6]:
        gravity = section['sag_moment']/section['inertia']
        sag = ds*sum(gravity)/E
        touch = (turn-sag)*E/(sum(k)*ds)
        estimates.append(dict(E_MPa=E,sag_deg=np.rad2deg(sag),touch_N=touch,
                              seating_component_N=-touch*(force@DIRECTION)))
    return dict(turn=turn,curvature=curvature,
                peak_strain=max(abs(curvature)*section['extreme']),
                datum_peak_strain=max(abs(curvature)*section['datum_distance']), cases=estimates)


def mapped(points, curvature):
    """Piecewise circular centreline. Cross sections remain plane and normal."""
    p = points-ROOT
    u, v = p @ DIRECTION, p @ N
    ds = (FINISH-START)/len(curvature)
    # Integrated rotations at slice boundaries.
    angle = np.r_[0.,np.cumsum(curvature)*ds]
    mid = .5*(angle[1:]+angle[:-1])
    length = ds*np.sinc(curvature*ds/(2*np.pi))
    x0 = START+np.r_[0.,np.cumsum(length*np.cos(mid))]
    z0 = np.r_[0.,np.cumsum(length*np.sin(mid))]
    cell = np.clip(np.floor((u-START)/ds).astype(int),0,len(curvature)-1)
    advance = np.clip(u-(START+cell*ds),0,ds)
    inc = curvature[cell]*advance
    chord = advance*np.sinc(inc/(2*np.pi))
    a = angle[cell] + inc
    end = np.maximum(u-FINISH,0.)
    x = x0[cell]+chord*np.cos(a-inc/2)-v*np.sin(a)+end*np.cos(a)
    z = z0[cell]+chord*np.sin(a-inc/2)+v*np.cos(a)+end*np.sin(a)
    return points+np.where((u>=START)[:,None],
                          (x-u)[:,None]*DIRECTION+(z-v)[:,None]*N,0.)
