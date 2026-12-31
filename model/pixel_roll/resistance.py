"""Read drive.mjs and compare actual pitch leverage with the bow's weight."""
import json
from math import cos, hypot, radians, sin
from pathlib import Path
import sys

from model.pixel_roll import roll


def evaluate(rows, ring):
    # Solid PETG at an assumed 1.30 g/cm³. Phone camera end down.
    gravity = 9.81 * 1.30e-6 * ring.Volume()
    cog = ring.Center()
    out = dict(weight_N=gravity, centroid_mm=cog.toTuple(), samples=len(rows))
    for key in ('skin','rigid'):
        states = []
        for row in rows:
            r = row[key]
            a = radians(r['a'])
            z = (cog.y-roll.AXIS)*sin(a)+(cog.z-roll.HEIGHT)*cos(a)
            resistance = z*gravity
            # At the first edge both surfaces move together. The force
            # can be steered along the pivot axis without changing pitch
            # torque. On the ramp use the actual sliding direction.
            still = r['speed'] < 1.e-7
            lever = r['lever'] if still else r['slide']
            assert still or r['speed'] > .01
            # Residual torque at a 12 N normal load. A load cannot
            # clear a dead centre just because the lever is positive.
            states.append(dict(angle_deg=r['a'], stuck=still, normal_mm=r['lever'],
                               drive_mm=lever, pitch_Nmm=12*lever-resistance,
                               friction_cone_mm=None if still else r['fullCone'],
                               gravity_Nmm=resistance,
                               normal_N=resistance/lever if lever > 0 else None,
                               yaw_per_N_mm=0. if still else r['yaw']))
        assert [r['angle_deg'] for r in states] == [
            *[i*.25 for i in range(1,482)],120.281909]
        gaps = [v for row in rows for v in (row['mid'],row['ends'])]
        values = [v[0 if key=='skin' else 1] for v in gaps]
        slide = [r for r in states if not r['stuck']]
        minimum = min(states,key=lambda r:r['pitch_Nmm'])
        out[key] = dict(pad_gap_mm=[min(values),max(values)], contacts=len(values),
                        sticking=len(states)-len(slide), sliding=len(slide),
                        worst_torque=minimum,
                        min_sliding_cone_mm=min(r['friction_cone_mm'] for r in slide),
                        worst_yaw=max(slide,key=lambda r:abs(r['yaw_per_N_mm'])),
                        negative_drive=sum(r['drive_mm']<=0 for r in states),
                        peak_N=max((r['normal_N'] or 0) for r in states),
                        insufficient_at_12N=sum(r['pitch_Nmm']<=0 for r in states),
                        # Sensitivity only. Model a 0.05 mm effective
                        # journal lever, about 0.028 friction at R1.80.
                        stalls_with_005_mm=sum(r['pitch_Nmm']<=.05*12 for r in states))
    return out


if __name__ == '__main__':
    root = Path(sys.argv[1])
    study = evaluate(json.loads((root/'drive.json').read_text()), roll.loop().val())
    (root/'resistance.json').write_text(json.dumps(study,indent=2,allow_nan=False)+'\n')
