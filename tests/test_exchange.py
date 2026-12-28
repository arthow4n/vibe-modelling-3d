"""Use the actual ribbed sunglasses sample. Avoid rewriting the source files."""

import hashlib
import shutil
import struct
from pathlib import Path

import pytest

from cad_inspection.exchange import compare


@pytest.fixture
def plate(tmp_path):
    source = Path(__file__).resolve().parents[1] / "model/sunglasses_case_liner/bottom_sample.step"
    for path in (source, source.with_suffix(".stl")):
        shutil.copyfile(path, tmp_path / path.name)
    return tmp_path / source.name


def test_open_channels_and_sliced_hash(plate):
    sha = hashlib.sha256(plate.with_suffix(".stl").read_bytes()).hexdigest()
    result = compare(plate, mm=0.04, fraction=0.002, sliced_sha256=sha)
    assert result["solids"] == 1 and result["enclosed_voids"] == 0
    with pytest.raises(ValueError, match="sliced file"):
        compare(plate, mm=0.04, fraction=0.002, sliced_sha256="0" * 64)


@pytest.mark.parametrize(
    "damage,error",
    [("shift", "position"), ("hole", "edge"), ("flip", "edge"), ("truncate", "complete")],
)
def test_mismatched_delivery(plate, damage, error):
    stl = plate.with_suffix(".stl")
    data = bytearray(stl.read_bytes())
    if damage == "shift":
        # Equal signed volume and surface count, but wrong bed placement.
        for start in range(84, len(data), 50):
            for i in [start + 12, start + 24, start + 36]:
                x = struct.unpack_from("<f", data, i)[0]
                struct.pack_into("<f", data, i, x + 1)
    elif damage == "hole":
        del data[-50:]
        struct.pack_into("<I", data, 80, (len(data) - 84) // 50)
    elif damage == "flip":
        data[96:108], data[108:120] = data[108:120], data[96:108]
    else:
        data.pop()
    stl.write_bytes(data)
    with pytest.raises(ValueError, match=error):
        compare(plate, mm=0.04, fraction=0.002)


def test_full_liner_includes_enclosed_air():
    full = (
        Path(__file__).resolve().parents[1]
        / "model/sunglasses_case_liner/sunglasses_case_liner.step"
    )
    result = compare(full, mm=0.04, fraction=0.002)
    assert result["solids"] == 2 and result["enclosed_voids"] == 276
