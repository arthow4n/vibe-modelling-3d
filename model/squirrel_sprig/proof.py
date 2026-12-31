"""Reopen both final beds and the actual runs. Derive the review and evidence."""
import argparse
import json
from pathlib import Path

import numpy as np
from cad_inspection.exchange import compare
from bending import DIRECTION, ROOT, N, START, FINISH, PRESS, flex, installed, mapped, section_data
from clear import flight, mesh, pair
from loadcase import balance, edge_clearance, unbraced
from paths import digest, model_points, surface_screen, socket_paths

HERE = Path(__file__).resolve().parent


def plain(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value))


def solve_plate(part, report, out):
    info = json.loads(report.read_text())
    run = Path(info['slice']['kept_run_directory'])
    if not (info['ok'] and info['geometry']['valid'] and info['slice']['ok']):
        raise ValueError(f'Unsuccessful CAD or slice of {part}')
    exchange = compare(HERE/f'{part}.step', mm=.03, fraction=.001, slice_run=run)
    rows, tags, centres, grams, bounds = model_points(run)
    if np.max(abs(bounds)) > .4:
        raise ValueError('Check centred placement and model path coverage')
    supports, foot, spans = surface_screen(rows,tags)
    if part == 'tail':
        centres = installed(centres)
    exposure = [s for s in spans if s['kind']=='open']
    relevant = sorted(exposure, key=lambda x:-x['mm'])
    letter = 'plume' if part == 'tail' else 'seat'
    expected = HERE/'profiles'/f'{letter}.json'
    if Path(info['slice']['profiles']['process']).resolve() != expected:
        raise ValueError(f'Unexpected process for {part}')
    record = dict(exchange=exchange, profiles={k:digest(Path(v)) for k,v in info['slice']['profiles'].items()},
                  settings=digest(run/'effective-settings.json'),
                  notices=info['slice']['log_notices'], overall_grams=rows[:,7].sum(),
                  model_grams=grams.sum(), centre_mm=np.average(centres,weights=grams,axis=0),
                  gcode_inset_mm=bounds, path_roles=tags, support_layers=len(supports),
                  largest_open_mm=max((s['mm'] for s in exposure), default=0.),
                  open_runs=len(exposure), whole_open_runs=sum(s['start'] and s['end'] for s in exposure),
                  longest_examples=relevant[:5])
    if part == 'body':
        record['channel'] = socket_paths(rows,tags)
    (out/f'{part}-paths.json').write_text(json.dumps(spans,indent=2,allow_nan=False)+'\n')
    return record, (grams.sum(),record['centre_mm']), (rows,tags), (centres,grams), foot


def assembly(report):
    data = json.loads(report.read_text())
    if data['assembly']['steps'] != {'seat':'passed'} or not data['review']['ok']:
        raise ValueError('Inspect the rigid insertion before generating the study')
    step, = data['inspections']
    ev = step['evidence']
    return dict(revision=data['review']['revision'],
                html_sha256=digest(Path(data['review']['path'])),
                source_sha256=data['source_sha256'], separated=ev['separated_start'],
                moves=ev['moves'], poses=[
                    dict(index=i,at=p['at'],offset=[r[3] for r in p['delta']],
                         status=p['status'],overlap_mm3=p['pairs'][0]['overlap_mm3'])
                    for i,p in enumerate(ev['poses'])])


def recheck(reports,guide,out):
    out.mkdir(parents=True,exist_ok=True)
    b,body,bpaths,_,foot = solve_plate('body',reports/'body.json',out)
    t,tail,tpaths,(centres,grams),_ = solve_plate('tail',reports/'tail.json',out)
    brush = section_data(*tpaths,density=1.21)
    # Check that a second part of the curl never crosses the chosen slices.
    if min(brush['inertia'])<1 or max(brush['inertia'])>1000:
        raise ValueError('Review the section placement or material distribution')
    sculpture,plume = pair(HERE)
    B,T = mesh(sculpture),mesh(plume)
    fitted=assembly(guide)
    wrong = plume.rotate(tuple(ROOT), tuple(ROOT+DIRECTION),180)
    fitted['upside_down_mm3'] = sculpture.intersect(wrong).Volume()
    fitted['off_axis_mm3'] = sculpture.intersect(plume.translate((0.,.55,0.))).Volume()
    fitted['overtravel_mm3'] = sculpture.intersect(plume.translate(tuple(-.5*DIRECTION))).Volume()
    # Read the actual socket planes. The guide reaction model stops before
    # every outside lip edge. Bound the depth by the shorter end of each wall.
    lengths = []
    for face in sculpture.Faces():
        if face.geomType()=='PLANE' and abs(np.dot(face.normalAt().toTuple(),DIRECTION))<1e-5:
            ends = [(np.array(x.toTuple())-ROOT)@DIRECTION for x in face.Vertices()]
            outer = [x for x in ends if x>1.]
            if outer:
                lengths.append(min(outer))
    fitted['lip_ends_mm']=sorted(lengths)
    if len(lengths)!=10 or min(lengths)<17.5:
        raise ValueError('Recheck the guide contact stations')
    info=dict(plates={'body':b,'tail':t}, assembly=fitted,
              section=brush, support_polygon_mm=foot, states={})
    neutral=balance(body,tail,foot)
    info['rest']=neutral
    info['model_size_mm'] = np.ptp(np.vstack([B[0],T[0]]),axis=0)
    info['surfaces'] = {name:dict(faces=len(part.Faces()),kinds=sorted({f.geomType() for f in part.Faces()})) for name,part in [('body',sculpture),('tail',plume)]}
    info['body_only_margin_mm']=edge_clearance(body[1],foot)
    info['removal']=[]
    for p in fitted['poses']:
        cb = (body[0]*body[1]+tail[0]*(tail[1]+p['offset'])) / (body[0]+tail[0])
        info['removal'].append(dict(index=p['index'], unsupported_margin_mm=edge_clearance(cb,foot)))
    for k in PRESS:
        check=flex(brush,k)
        view=flight(B,T,check['curvature'],neutral['angular_play_deg'])
        for pose in view:
            moved=mapped(centres,check['curvature']*pose['fraction'])
            state=balance(body,(tail[0],np.average(moved,weights=grams,axis=0)),foot)
            pose['gravity']=state
        for row in check['cases']:
            row['unbraced_margin_mm']=unbraced(body,(tail[0],np.average(moved,weights=grams,axis=0)),
                                            foot,k,row['touch_N'])
        info['states'][k]=dict(**check,poses=view)
    # Chart and mesh data are derived from the same two reopened parts.
    from prints import plate_figure
    plate_figure(bpaths,tpaths,out)
    model = {name:dict(points=p.round(5),faces=f) for name,(p,f) in [('body',B),('brush',T)]}
    model.update(axis=DIRECTION,root=ROOT,normal=N,start=START,end=FINISH,
                 curves={k:v['curvature'] for k,v in info['states'].items()})
    for path, obj, indent in [('review.json',model,None),('evidence.json',info,2)]:
        (out/path).write_text(json.dumps(obj,default=plain,allow_nan=False,indent=indent,
            separators=(',',':') if indent is None else None)+'\n')
    print('Wrote',out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reports',type=Path)
    parser.add_argument('guide',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    recheck(args.reports,args.guide,args.out)
