"""Location-independent support. Try three common feet or a shallow dish."""
from math import atan, degrees, sqrt
from itertools import product

import numpy as np
from model.pixel_bridge.seating import Face, upper


def three_points():
    # A point at (x,y) must remain inside a 20 mm disc even when the
    # centre moves to the opposite corner (±5,±5). Its radius R obeys
    # R² + 10 (|x|+|y|) + 50 <= 400 and |x|+|y| >= R.
    maximum=sqrt(375.)-5
    # The angular gap at the origin between some pair of consecutive feet
    # is >=120 degrees. Support along its bisector <= maximum * cos(60).
    # If the triangle misses the origin it already fails the centred load.
    print("common foot radius, best possible span, required",maximum,maximum*.5,5+4+2)


def study(diameter,radius,depth,pitch=1.):
    # Give the concept a continuous back under every disc, with no camera,
    # rim, grip or edge competing for contact. Sample support centres.
    n=int(diameter/2/pitch)
    local=pitch*np.mgrid[-n:n+.1,-n:n+.1].reshape(2,-1).T
    local=local[np.linalg.norm(local,axis=1)<=diameter/2-.5]
    for x,y in product((-5.,0.,5.),repeat=2):
        face=Face(diameter,0,x,y,0.)
        points=local+[x,y]
        base=-depth*np.maximum(0.,1.-np.sum(points**2,axis=1)/radius**2)
        for name,position in [('flat',np.full(len(local),20.)),
                ('along',points[:,0]-5.),('across',points[:,1]-5.),
                ('diagonal',points.sum(axis=1)/sqrt(2))]:
            h=base-.2*np.minimum(1.,abs(position)/20.)
            planes=upper(points,h,face)
            tilt=degrees(atan(np.linalg.norm(planes[:,:2],axis=1).max()))
            yield (tilt,x,y,name)


if __name__=="__main__":
    three_points()
    for radius,depth in product((12,18,24,36,50),(.05,.10,.20,.40)):
        results=list(study(40,radius,depth))
        print("radius depth fail/36 max position ridge",radius,depth,
              sum(row[0]>.5 for row in results),max(results),flush=True)
