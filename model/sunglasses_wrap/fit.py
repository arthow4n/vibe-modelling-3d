"""Match the exported parts, test the trial and check the proposed wrap.

Run ./execute.py model/sunglasses_wrap/fit.py from the repository root.
"""
from pathlib import Path
from assembly_geometry import Configuration, assembly_steps
from model.sunglasses_slide.fit import ZERO, X, parts, match, clear, gauge, save
from model.sunglasses_wrap import assembly_guide as guide, roll, wrap as w

HERE = Path(__file__).resolve().parent


def compare(short):
    base, roof, face = parts(HERE, 'button_trial' if short else 'sunglasses_wrap')
    sheet, *cup = parts(HERE, 'loop_trial' if short else 'wrap_lining')

    def stand(plate, shift):
        p = plate.translate((0, -shift, -w.ARMOUR)).rotate(ZERO, X, 180)
        return w.upright(p)

    fitted = w.opened(short=short)
    actual = dict(cradle=base, sheet=w.upright(sheet), roof=stand(roof, 63.-w.ROOF),
                  visor=stand(face,147.-w.FACE))
    if not short:
        actual['cup'] = cup[0].translate((0, -49, w.SEAT))
    delta = {k: match(fitted[k].val(), p) for k,p in actual.items()}
    print('Trial' if short else 'Full', 'exterior differences, cubic mm', delta, flush=True)


def trial():
    cfg = Configuration.explicit(guide.assembled(True), name='trial')
    route = assembly_steps(cfg, guide.joins(short=True), requirement=guide.clear)
    for name, step in route.items():
        result = step.check().require_passed()
        print('Trial', name, len(result.poses), result.status, flush=True)


def path(short):
    fixed = w.cradle(short=short).val()
    still = (fixed,) if short else (fixed, w.liner(hollow=False).val(), gauge())
    for i, part in enumerate(still):
        for other in still[:i]:
            clear(part, other)
    maximum = 0.
    # First unfold the front, then finish it while raising the roof.
    poses = [(90., a) for a in range(90, 77, -1)]+[(90.,a) for a in (64.,48.,26.)]
    poses += [(90.*i/9,26.*i/9) for i in reversed(range(9))]
    for rear, front in poses:
        pieces = roll.curled(rear, front, short=short)
        for key, part in pieces.items():
            if rear==90 and front!=90 and key in ('anchor','heel','pad','roof'):
                continue
            if short and key not in ('face','visor','curl') and front!=90:
                continue
            for other in still:
                overlap = other.intersect(part.val()).Solids()
                for s in overlap:
                    if s.Volume()<1.e-5:
                        continue
                    assert key=='face' and other is fixed and rear==90 and 78<front<90
                    b = s.BoundingBox()
                    assert b.xmax < 9 and b.xmin > -9 and b.zmin>17 and b.zmax<31
                    assert b.xmin>7.9 or b.xmax<-7.9
                maximum = max(maximum, sum(p.Volume() for p in overlap))
        if front==90:
            gap = fixed.distance(pieces['face'].val())
            print('Closed face clearance', round(gap,3), flush=True)
            assert gap>.19
    assert maximum>1
    print('Trial' if short else 'Full', len(poses), 'poses. Peak rigid overlap at button',
          round(maximum,3), flush=True)


def run():
    for short in (True,False):
        compare(short)
        if short:
            trial()
        path(short)
    fitted = roll.curled()
    save('wrap', dict(cradle=w.cradle().val(),cup=w.liner(hollow=False).val(),
                      **{k:p.val() for k,p in fitted.items() if k not in ('heel','curl')}))


if __name__=='__main__':
    run()
