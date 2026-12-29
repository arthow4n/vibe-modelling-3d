"""Verify GigaHands sources and index camera frames and triangulated landmarks.

Use the per-study manifests for provenance and attribution. Only the
noncommercial recording studies need these files, never the viewer.
"""
from hashlib import sha256
import json
import subprocess
import tarfile

import numpy as np


def inputs(sources):
    for session, digest in sources['poses'].items():
        yield f'hand_poses/{session}.tar.gz', session+'.tar.gz', digest, None
    for clip in sources['clips']:
        name = f"{clip['session']}_{clip['sequence']}_{clip['camera'][13:]}.mp4"
        begin = clip['offset']
        yield (f"multiview_rgb_vids/{clip['session']}.tar", name, clip['sha256'],
               f"{begin}-{begin + clip['size'] - 1}")


def verify(sources, folder, download):
    base = sources["source"].replace("/tree/", "/resolve/")
    for remote, name, digest, portion in inputs(sources):
        file = folder / name
        if download and not file.exists():
            extra = ['--range', portion] if portion else []
            subprocess.run(['curl', '-fsSL', '--max-filesize',
                            str(5_000_000 if portion else 50_000_000), *extra,
                            base+'/'+remote, '-o', file], check=True)
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Source changed or incomplete download at {file}')


def observed(folder, session, sequence, side='right'):
    root = f'{session}/keypoints_3d/{sequence:03}/'
    with tarfile.open(folder / (session+'.tar.gz')) as archive:
        def read(name):
            return archive.extractfile(root+name).read()

        ids = np.asarray(json.loads(read(f'chosen_frames_{side}.json')))
        points = np.array([json.loads(r) for r in read(side+'.jsonl').splitlines()])
        assert points.shape == (len(ids), 21, 4)
        return ids, 1000 * points[:, :, :3]


def crop_frame(clip, frame, folder, stills):
    s, j, cam = clip['session'], clip['sequence'], clip['camera'][13:]
    key = f'{s[1:4]}-{j}-{cam}-{frame}'
    x, y, width, height = clip['crop']
    crop = f'{width}:{height}:{x}:{y}'
    subprocess.run([
        'ffmpeg', '-v', 'error', '-y', '-i', folder / f'{s}_{j}_{cam}.mp4',
        '-vf', f'select=eq(n\\,{frame}),crop={crop},scale=480:-2',
        '-frames:v', '1', '-q:v', '2', stills / (key+'.jpg'),
    ], check=True)
