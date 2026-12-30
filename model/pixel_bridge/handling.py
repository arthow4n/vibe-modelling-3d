"""Reproduce the full unscaled pickup and independently seated finger probes."""
import argparse
import json
from pathlib import Path
import subprocess

from model.pixel_arc import handling as arm

HERE = Path(__file__).parent


def read(*args):
    return json.loads(subprocess.check_output(['node', *args]))


def report(images):
    script = HERE/'arms.mjs'
    study = read(script, 'input','105')
    loads = arm.loads(study)
    native = arm.NativeArm()
    solutions = arm.fit(native,study['targets'],arm.SETUP)
    reach = arm.replay(native,study,solutions,images,script=script)
    return dict(reach=reach, first=study['trials'], lost_mm=study['lost'],
                loads=loads, probes=read(HERE/'pickup.mjs'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--images', action='store_true')
    args = parser.parse_args()
    args.output.write_text(json.dumps(report(args.images),indent=2)+'\n')
