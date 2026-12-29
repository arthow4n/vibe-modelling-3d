"""Reproduce the observations in pump.md from pinned, local recordings.

BrainCo CoMaR RevoHuman, by BrainCo, CC BY 4.0. Read the released human
camera and sensor streams, never a preview or a rendered mesh. This small
reader supports only the nine verified files, not arbitrary MCAP uploads.
"""
import argparse
from compression import zstd
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from
import subprocess
from xml.etree import ElementTree

import numpy as np
from scipy.spatial.transform import Rotation

from examples.fit.contact_pose import palm_axes
from examples.fit.posture import profile


HERE = Path(__file__).parent
# Zero-based head-camera frame, crop x, crop y. The crops show no faces.
FRAMES = {
    0: [(122, 760, 210), (144, 760, 210), (163, 760, 210)],
    3: [(135, 760, 210)], 20: [(142, 760, 210)],
    60: [(169, 590, 650)], 100: [(231, 590, 650)],
    140: [(100, 670, 440)], 180: [(68, 690, 440)],
}


def count(data, offset):
    return unpack_from('<I', data, offset)[0]


def skip_string(data, offset):
    return (offset + 4 + count(data, offset) + 3) & ~3


def records(data, offset=0):
    while offset < len(data):
        code, size = unpack_from('<BQ', data, offset)
        offset += 9
        yield code, data[offset:offset+size]
        offset += size


def messages(data):
    channels = {}
    for code, payload in records(data, 8):
        if code == 15:  # Data end
            return
        if code == 4:
            channels[unpack_from('<H', payload)[0]] = payload[8:8+count(payload, 4)].decode()
        if code == 6:
            # Release uses Zstandard or uncompressed chunks.
            block = zstd.decompress(payload[44:]) if count(payload, 28) else payload[40:]
            for item, b in records(block):
                if item == 5:
                    channel, _, ns, _ = unpack_from('<HIQQ', b)
                    # Skip message envelope and the CDR encapsulation header.
                    yield channels[channel], ns * 1e-9, b[26:]


def glove(model, positions):
    """Right glove FK, measured angles keyed by their published names."""
    points = []
    for digit in ('index', 'middle', 'ring', 'little'):
        chain = {}
        origin, basis = np.zeros(3), np.eye(3)
        for key in ('MPR', 'MCP', 'PIP', 'DIP'):
            name = f'right_{digit}_{key}_joint'
            joint = model.find(f'.//joint[@name="{name}"]')
            pos = joint.find('origin').attrib
            axis = np.fromstring(joint.find('axis').get('xyz'), sep=' ')
            origin = origin + basis @ np.fromstring(pos['xyz'], sep=' ')
            chain[key] = origin
            basis = (basis @ Rotation.from_euler('xyz', np.fromstring(pos['rpy'], sep=' ')).as_matrix()
                     @ Rotation.from_rotvec(axis * positions[name]).as_matrix())
        points.append(list(chain.values()))
    return np.array(points)


def observe(model, data, episode, write):
    pressure, poses, joints, video, camera = [], [], [], [], []
    for topic, t, b in messages(data):
        if topic == '/revohuman/pair/tactile_right':
            j = skip_string(b, 8)
            pressure.append((t, unpack_from('<241f', b, j+4)))
        elif topic == '/eef/right/pose_world':
            j = (skip_string(b, 8) + 7) & ~7
            poses.append((t, unpack_from('<7d', b, j)[3:]))
        elif topic == '/revohuman/pair/joint_states':
            j = skip_string(b, 8) + 4
            names = []
            for _ in range(42):
                names.append(b[j+4:j+3+count(b, j)].decode())
                j = skip_string(b, j)
            values = unpack_from('<42d', b, (j+11) & ~7)
            joints.append((t, dict(zip(names, values, strict=True))))
        elif topic == '/ego_e6/left/image_raw/h264':
            camera.append(t)
            j = skip_string(b, 8)
            video.append(b[j+4:j+4+count(b, j)])
        elif topic == '/camera/rgb2/image_raw/compressed' and episode == 0 and write:
            j = skip_string(b, skip_string(b, 8))
            if abs(t - 4.8) < .016:
                (HERE / 'recorded-wrist.jpg').write_bytes(b[j+4:j+4+count(b, j)])
                print('Original right wrist JPEG at', t)

    force = np.array([f for t, f in pressure])
    channels = np.add.reduceat(force, [0, 57, 106, 155, 204], axis=1)
    digit = np.argmax(channels.max(axis=0))
    peak = channels[:, digit].argmax()
    time = pressure[peak][0]

    def closest(series):
        return min(series, key=lambda row: abs(row[0]-time))[1]

    points = glove(model, closest(joints))
    axes = palm_axes(np.zeros(3), *points[[0, 1, 3], 0], 'r')
    up = axes @ Rotation.from_quat(closest(poses)).as_matrix()[2]
    frame = np.argmin(np.abs(np.array(camera) - time))
    print(episode, round(time, 4), 'frame', frame, 'max sensor sums', channels.max(axis=0).round(2),
          'peak point', force[peak].argmax(), 'up', up.round(4))
    if episode < 4:
        print('  distal, proximal, other max', np.round([force[peak, :33].sum(),
              force[peak, 33:57].sum(), force[:, 57:].sum(axis=1).max()], 2))
        shape = profile(np.zeros(3), points[:, 1:], 'r', bases=points[:, 0])
        print('  fingers', np.rad2deg(shape).round(1).ravel())
    if write:
        for i, x, y in FRAMES.get(episode, []):
            dest = HERE / f'recorded-{episode}-{i}.jpg'
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-threads', '2', '-f', 'h264',
                            '-i', 'pipe:0', '-vf', f"select='eq(n,{i})',crop=780:510:{x}:{y}",
                            '-frames:v', '1', '-q:v', '2', '-y', str(dest)],
                           input=b''.join(video), check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--frames', action='store_true')
    args = parser.parse_args()
    digest = json.loads((HERE / 'source.json').read_text())

    def read(name):
        data = (args.directory / name).read_bytes()
        if sha256(data).hexdigest() != digest[name]:
            raise ValueError(f'Unexpected recording or calibration {name}')
        return data

    urdf = ElementTree.fromstring(read('hands.urdf'))
    for filename in digest:
        if filename.endswith('.mcap'):
            observe(urdf, read(filename), int(filename[8:14]), args.frames)
