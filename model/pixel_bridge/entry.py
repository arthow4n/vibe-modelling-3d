"""Replay the second opening on the same two arms. No claim about carrying."""
import argparse
import json
from pathlib import Path

from model.pixel_arc import handling as arm
from model.pixel_bridge.handling import read


def openings(images):
    script = Path(__file__).with_suffix('.mjs')
    native = arm.NativeArm()
    common = None
    for heading in (0, -15, 15):
        study = read(script, 'input', str(heading))
        assert study['heading'] == heading
        rows = study['rows']
        assert len(rows) == 136 and all(r['phase'] == 'reach' for r in rows[:40])
        assert [r['p']['a'] for r in rows[40:]] == list(range(96))
        if common is None:
            common = rows[55:]
        assert common == rows[55:]
        solutions = arm.fit(native, study['targets'], arm.SETUP)
        reach = arm.replay(native, study, solutions, images and not heading, script=script)
        assert not reach['crossings'] and min(reach['bound'], reach['drive'], study['nail']) > 0
        yield dict(heading=heading, first=study['first'], nail_mm=study['nail'], **reach)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--images', action='store_true')
    args = parser.parse_args()
    args.output.write_text(json.dumps(list(openings(args.images)), indent=2)+'\n')
