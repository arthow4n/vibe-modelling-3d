"""Use the actual ribbed sunglasses sample. Avoid rewriting the source files."""

import hashlib
import json
import shutil
import struct
from pathlib import Path

import pytest

from cad_inspection.exchange import compare
from execution.print_mesh import archived_mesh, artifact_digest


@pytest.fixture
def plate(tmp_path):
    source = Path(__file__).resolve().parents[1] / "model/sunglasses_case_liner/bottom_sample.step"
    step = tmp_path / source.name
    shutil.copyfile(source, step)
    step.with_suffix(".stl").write_bytes(archived_mesh(source))
    return step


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


def test_unchanged_mesh_cannot_hide_a_changed_process(plate, tmp_path, monkeypatch):
    from execution import identity

    monkeypatch.setattr(identity, "ROOT", tmp_path)
    run = tmp_path / "run"
    run.mkdir()
    stl = plate.with_suffix(".stl")
    shutil.copyfile(stl, run / "input.stl")
    gcode = run / "plate_1.gcode"
    gcode.write_text("; primary slice\n")
    profiles = {}
    for key in ("printer", "process", "filament"):
        profile = tmp_path / (key + ".json")
        profile.write_text('{"bottom_shell_layers": "3"}' if key == "process" else "{}")
        profiles[key] = str(profile)
        shutil.copyfile(profile, run / profile.name)
    summary = {
        "model": str(stl),
        "input_sha256": identity.digest(stl),
        "primary_gcode_sha256": {gcode.name: identity.digest(gcode)},
        "placement": "center",
        "sliced_plates": [1],
        "profiles": profiles,
        "review_required": True,
        "log_notices": [str(tmp_path)],
        "support_probe": {"ok": False, "message": str(tmp_path)},
    }
    (run / "summary.json").write_text(json.dumps(summary))
    result = compare(plate, mm=0.04, fraction=0.002, slice_run=run)
    assert str(tmp_path) not in json.dumps(result)
    assert result["orca"]["notice_count"] == 1 and result["orca"]["review_required"]
    assert result["orca"]["profiles"]["process"]["file"] == "process.json"
    cad = {"step_sha256": identity.digest(plate), "stl_sha256": identity.digest(stl)}
    (run / "cad.json").write_text(json.dumps(cad))
    assert compare(plate, mm=.04, fraction=.002, slice_run=run)["orca"]["cad"] == cad
    (run / "cad.json").write_text(json.dumps({**cad, "step_sha256": "0"*64}))
    with pytest.raises(ValueError, match="sliced CAD export"):
        compare(plate, mm=.04, fraction=.002, slice_run=run)
    (run / "cad.json").write_text(json.dumps(cad))
    Path(profiles["process"]).write_text('{"bottom_shell_layers": "4"}')
    with pytest.raises(ValueError, match="sliced process profile"):
        compare(plate, mm=0.04, fraction=0.002, slice_run=run)


@pytest.mark.parametrize("name", ["dental_cup", "sunglasses_shell", "pixel_grip"])
def test_print_records_still_match_the_files(name):
    """A settings-only change can invalidate a path review with identical CAD."""
    from execution.identity import ROOT, digest

    folder = ROOT / "model" / name
    record = json.loads((folder / "beds.json").read_text())
    for source, sha in record["geometry_files"].items():
        assert digest(ROOT / source) == sha, source
    for plate in record["plates"]:
        for extension in ("step", "stl"):
            path = folder / (plate["name"] + "." + extension)
            assert artifact_digest(path) == plate[extension + "_sha256"], path
        profiles = plate["orca"]["profiles"]
        assert set(profiles) == {"printer", "process", "filament"}
        for item in profiles.values():
            assert digest(ROOT / item["file"]) == item["sha256"], item["file"]
