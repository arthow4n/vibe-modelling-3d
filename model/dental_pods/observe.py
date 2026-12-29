"""Inspect cap resets in GigaHands camera recordings. See notes/turn.md."""
import argparse
import json
from pathlib import Path

import numpy as np

from examples.fit.recordings import crop_frame, observed, verify
from examples.fit.regrip import describe


STILLS = Path(__file__).parent / 'notes' / 'recordings'
SOURCES = json.loads((STILLS / 'sources.json').read_text())


def read(folder, frames, download=False):
    verify(SOURCES, folder, download=download)
    for clip in SOURCES['clips']:
        if frames:
            for frame in clip['frames']:
                crop_frame(clip, frame, folder, STILLS)
        if len(clip['frames']) < 4:
            continue  # second view of the same gesture
        s, j = clip['session'], clip['sequence']
        points = []
        for side in ('right', 'left'):
            ids, p = observed(folder, s, j, side)
            phases = []
            for f in clip['frames'][:4]:
                rows = p[abs(ids-f) <= 2]
                if len(rows) < 3:
                    raise ValueError(f'Insufficient tracked frames at {s} {f}')
                phases.append(np.median(rows[:, [0, 5, 9, 17, 4, 8]], axis=0))
            points.append(phases)
        print(s, j, clip['frames'][:4], describe(np.array(points)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--download', action='store_true', help='Get missing CC BY-NC 4.0 sources')
    parser.add_argument('--frames', action='store_true', help='Regenerate the crops with ffmpeg')
    args = parser.parse_args()
    args.folder.mkdir(exist_ok=True, parents=True)
    read(args.folder, args.frames, args.download)
