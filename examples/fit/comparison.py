"""Encode review snapshots directly from the standard viewer's buffer."""
from base64 import b64decode
from pathlib import Path

from PIL import Image


def save_views(directory, pictures):
    for name, image in pictures.items():
        if not name or Path(name).name != name or Path(name).suffix != '.webp':
            raise ValueError('Specify a comparison filename ending in .webp')
        size = image['width'], image['height']
        view = Image.frombytes('RGBA', size, b64decode(image['rgba'], validate=True))
        view.save(directory / name, lossless=True)
