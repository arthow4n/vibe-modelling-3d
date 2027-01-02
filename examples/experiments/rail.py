"""Compare the two archived pans using the same actual rolling head, no new geometry."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys

from execution.experiment import Experiment, Limit, Span
from execution.identity import digest
from model.dental_duo import contents, design


def compare(archive):
    path = Path(archive).resolve()/'model/dental_duo/design.py'
    if digest(path) != '7030b1d9961ed6125b98b6ee19b21bdab7ef7b5d350e8cd39617198d5e248fef':
        raise ValueError('Supply the detached 10f9747a worktree')
    spec = spec_from_file_location('earlier', path)
    earlier = module_from_spec(spec)
    spec.loader.exec_module(earlier)
    if (earlier.BRUSH_Z, earlier.BRUSH_Y) != (design.BRUSH_Z, design.BRUSH_Y):
        raise ValueError('The seated axis changed')

    def build(pan):
        return {'before': earlier, 'after': design}[pan].rail_pan().val()

    return Experiment(
        question='Does a brush clear the pan through a quarter turn?', mode='CAD',
        action='Roll the gauge at the forward stop.',
        assumptions='Centred on V seats. Head vs pan only. Check full sweep separately.',
        design={'pan': ('before', 'after')}, build=build,
        vary={'angle_deg': Span(0, 90, 3), 'advance_mm': (0, .95), 'handle_mm': (27, 30)},
        measure=roll, limits={'gap': Limit('mm', minimum=.1, parts=('head', 'pan')),
                              'overlap': Limit('mm³', maximum=.001, parts=('head', 'pan'))}).run()


def roll(pan, *, angle_deg, advance_mm, handle_mm):
    handle, head = contents.brush_gauge(handle_mm)
    h = handle.Center().z
    start, end = (0, design.BRUSH_Y, h), (1, design.BRUSH_Y, h)
    moved = head.rotate(start, end, angle_deg).translate((advance_mm, 0, 0))
    gap = moved.distance(pan)
    return dict(gap=gap, overlap=abs(pan.intersect(moved).Volume()) if gap < 1e-5 else 0)


if __name__ == '__main__':
    print(json.dumps(compare(sys.argv[1]), indent=2))
