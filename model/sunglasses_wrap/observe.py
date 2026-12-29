"""Reproduce the camera crops and aperture comparison in notes/comparison.md.

See notes/recordings/ATTRIBUTION.md for rights and how to get just these
clips. The ordinary review check works offline from the committed stills.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tarfile

import numpy as np


STILLS = Path(__file__).parent / 'notes' / 'recordings'
SOURCES = json.loads((STILLS / 'sources.json').read_text())
BASE = SOURCES['source'].replace('/tree/', '/resolve/')


def inputs():
    for session, digest in SOURCES['poses'].items():
        yield f'hand_poses/{session}.tar.gz', session+'.tar.gz', digest, None
    for clip in SOURCES['clips']:
        name = f"{clip['session']}_{clip['sequence']}_{clip['camera'][13:]}.mp4"
        begin = clip['offset']
        yield (f"multiview_rgb_vids/{clip['session']}.tar", name, clip['sha256'],
               f"{begin}-{begin + clip['size'] - 1}")


def verify(folder, download):
    for remote, name, digest, portion in inputs():
        file = folder / name
        if download and not file.exists():
            extra = ['--range', portion] if portion else []
            subprocess.run(['curl', '-fsSL', '--max-filesize',
                            str(5_000_000 if portion else 50_000_000), *extra,
                            BASE+'/'+remote, '-o', file], check=True)
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Source changed or incomplete download at {file}')


def observed(folder, session, sequence):
    root = f'{session}/keypoints_3d/{sequence:03}/'
    with tarfile.open(folder / (session+'.tar.gz')) as archive:
        def read(name):
            return archive.extractfile(root+name).read()

        ids = np.asarray(json.loads(read('chosen_frames_right.json')))
        points = np.array([json.loads(r) for r in read('right.jsonl').splitlines()])
        assert points.shape == (len(ids), 21, 4)
        return ids, 1000 * points[:, :, :3]


def spans(thumb, index, little, wrist, knuckle):
    def length(x):
        return np.linalg.norm(x, axis=-1)

    size = length(wrist - knuckle)
    aperture = length(thumb - index)
    return np.column_stack([size, aperture, aperture/size, length(index-little)/size])


def replay(folder, frames):
    print('Right hand. Wrist to MCP3, aperture in mm, normalized aperture, index to little / MCP3 length')
    for clip in SOURCES['clips']:
        s, j, cam = clip['session'], clip['sequence'], clip['camera'][13:]
        ids, p = observed(folder, s, j)
        metrics = spans(p[:, 4], p[:, 8], p[:, 20], p[:, 0], p[:, 9])
        for frame in clip['frames']:
            key = f'{s[1:4]}-{j}-{cam}-{frame}'
            rows = metrics[abs(ids-frame) <= 2]
            if len(rows) < 3:
                raise ValueError('Insufficient tracked frames at '+key)
            print(key, len(rows), np.median(rows, axis=0).round(3))
            if frames:
                x, y, width, height = clip['crop']
                crop = f'{width}:{height}:{x}:{y}'
                subprocess.run([
                    'ffmpeg', '-v', 'error', '-y', '-i', folder / f'{s}_{j}_{cam}.mp4',
                    '-vf', f'select=eq(n\\,{frame}),crop={crop},scale=480:-2',
                    '-frames:v', '1', '-q:v', '2', STILLS / (key+'.jpg'),
                ], check=True)
    js = """
      import {position} from './docs/objects/sunglasses-use.mjs'
      import {flexor} from './docs/objects/myohand.mjs'
      for(const at of [0,12,32,46,55,75,92,100]){
        const {right:h}=position('wrap','open',at)
        const points=[...[0,1,4].map(d=>flexor(h,d).b),h.P[1],h.P[17]]
        console.log(JSON.stringify({at,points}))
      }
    """
    for line in subprocess.check_output(['node', '--input-type=module', '-e', js]).splitlines():
        row = json.loads(line)
        print('wrap', row['at'], spans(*np.array(row['points'])).round(3))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--download', action='store_true', help='Fetch missing sources under CC BY-NC 4.0')
    parser.add_argument('--frames', action='store_true', help='Regenerate the crops with ffmpeg')
    args = parser.parse_args()
    args.folder.mkdir(exist_ok=True, parents=True)
    verify(args.folder, args.download)
    replay(args.folder, args.frames)
