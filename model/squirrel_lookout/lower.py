"""Reproduce the alternate work height through approach, release and withdrawal."""
import json
import subprocess

from examples.fit.check import replay
from examples.fit.trajectory import task


if __name__ == '__main__':
    js = """
        import {review,exercise} from './model/squirrel_lookout/action.mjs'
        import {study} from './examples/fit/scene.mjs'
        const run=study(review.step)
        exercise(run.action,true)
        console.log(JSON.stringify({step:review.step,...run.finish()}))
    """
    data = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', js]))
    replay(data['limbs'], data['results'], data['step'])
    print(json.dumps(dict(results=data['results'], posture=task(data['limbs'], ['Brush'])), indent=2))
