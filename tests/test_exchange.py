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


def _write_import(plate, fault):
    """Put the actual liner trial into the layout used by a fresh Q2C project."""
    from zipfile import ZipFile

    import numpy as np

    stl = plate.with_suffix(".stl").read_bytes()
    tri = np.frombuffer(stl, dtype="3<f4,(3,3)<f4,<u2", offset=84)["f1"]
    pts, ids = np.unique(tri.reshape(-1, 3), axis=0, return_inverse=True)
    mid = (pts.max(axis=0) + pts.min(axis=0)) / 2
    pts -= mid
    faces = ids.reshape(-1, 3).copy()
    if fault == "split":
        # Identical vertex coordinates. A second index breaks two seams.
        pts = np.vstack((pts, pts[faces[0, 0]]))
        faces[0, 0] = len(pts) - 1
    xyz = "".join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in pts)
    abc = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in faces)
    transform = "1 0 0 0 1 0 0 0 1"
    shift = 1 if fault == "shift" else 0
    x = 100 if fault == "bed" else 135
    project = plate.with_suffix(".3mf")
    with ZipFile(project, "w") as z:
        z.writestr(
            "3D/3dmodel.model",
            f"""
          <model unit="millimeter" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06">
          <resources><object id="2"><components>
          <component objectid="1" transform="{transform} {shift} 0 0" p:path="/3D/trial.model"/>
          </components></object></resources>
          <build><item objectid="2" transform="{transform} {x} 135 {mid[2]}" printable="1"/></build></model>""",
        )
        z.writestr(
            "3D/trial.model",
            f"""
          <model unit="millimeter"><resources><object id="1"><mesh>
          <vertices>{xyz}</vertices><triangles>{abc}</triangles>
          </mesh></object></resources></model>""",
        )
        z.writestr(
            "Metadata/model_settings.config",
            f"""
          <config><object id="2"><part id="1"><metadata key="source_file" value="{plate.name}"/>
          <mesh_stat edges_fixed="{int(fault == "repair")}"/></part></object></config>""",
        )
    return project


def test_imported_trial(plate):
    result = compare(plate, mm=0.04, fraction=0.002, orca_project=_write_import(plate, None))
    assert result["orca_import"]["triangles"] == result["triangles"]


@pytest.mark.parametrize(
    "fault,reason",
    [("split", "edge"), ("bed", "Q2C"), ("repair", "repairs"), ("shift", "position")],
)
def test_bad_import(plate, fault, reason):
    with pytest.raises(ValueError, match=reason):
        compare(plate, mm=0.04, fraction=0.002, orca_project=_write_import(plate, fault))
