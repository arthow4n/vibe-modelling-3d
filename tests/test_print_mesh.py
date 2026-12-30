"""Private diagnostics and byte-exact access to older print evidence."""

from hashlib import sha256
import json
import subprocess

import pytest

from execution import print_mesh as meshes
from execution.identity import ROOT, digest
from product_verification.mesh_migration import _REVIEWED, matches_source


def test_print_tree_and_ignore_policy():
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).splitlines()

    assert not [p for p in git("ls-files", "model") if p.lower().endswith(".stl")]
    examples = ["model/sample/test.stl", "model/sample/test.StL", "model/sample/.execution/test.mesh.json"]
    assert git("check-ignore", "--no-index", *examples) == examples


def test_retained_orca_exception_and_compressed_study():
    folder = ROOT / "model/tpu_coil_cord"
    receipt = json.loads((folder / "notes/r8_cad_slice_review.json").read_text())
    path = folder / "coil_r8_soft_octagon.step"
    data = meshes.archived_mesh(path)
    assert sha256(data).hexdigest() == receipt["slice"]["input_sha256"]
    assert sha256(data).hexdigest().startswith("b7697ea7c35a6584")
    study = ROOT / "model/tpu_damping_box/tie_surface_n2_blend.step.gz"
    assert sha256(meshes.archived_mesh(study)).hexdigest() == (
        "1e11e7e3079456cbeaa5415dc66263b61f3b66d0dab7ab9f5b56dc3fb59c457a"
    )


@pytest.mark.parametrize("suffix", [".step", ".step.gz"])
def test_historical_read_is_exact_read_only_and_refuses_changed_files(tmp_path, monkeypatch, suffix):
    monkeypatch.setattr(meshes, "ROOT", tmp_path)
    folder = tmp_path / "model"
    folder.mkdir()
    step = folder / ("part" + suffix)
    mesh = folder / "part.stl"
    step.write_bytes(b"archived layout")
    original = b"original slice input"
    monkeypatch.setattr(meshes, "_blob", {step: step.read_bytes(), mesh: original}.__getitem__)
    assert meshes.artifact_bytes(mesh) == original
    with meshes.temporary_mesh(mesh) as snapshot:
        assert snapshot.name == mesh.name and snapshot.read_bytes() == original
    assert not snapshot.exists() and not mesh.exists()
    step.write_bytes(b"changed")
    with pytest.raises(ValueError, match="paired revision"):
        meshes.artifact_bytes(mesh)
    step.write_bytes(b"archived layout")
    result = meshes.restore(step)
    assert result["sha256"] == digest(mesh) == sha256(original).hexdigest()
    assert result["step_sha256"] == digest(step)
    assert result["archive"].endswith("/" + meshes.PAIRED_REVISION + "/model/part.stl")
    assert result == meshes.restore(step)
    mesh.write_bytes(b"damaged")
    with pytest.raises(FileExistsError):
        meshes.restore(step)
    assert meshes.artifact_bytes(mesh) == b"damaged"
    mesh.unlink()
    mesh.symlink_to(step)
    with pytest.raises(FileExistsError):
        meshes.restore(step)
    assert step.read_bytes() == b"archived layout"


def test_archived_mesh_refuses_unknown_inputs_and_missing_history(tmp_path, monkeypatch):
    example = tmp_path / "outside.step"
    example.write_text("external")
    with pytest.raises(ValueError, match="repository model"):
        meshes.archived_mesh(example)
    monkeypatch.setattr(meshes, "PAIRED_REVISION", "0" * 40)
    with pytest.raises(FileNotFoundError, match="Missing paired Git object"):
        meshes.archived_mesh(ROOT / "model/sunglasses_case_liner/bottom_sample.step")


def test_only_the_reviewed_verifier_changes_can_read_the_old_receipts(monkeypatch):
    from product_verification import mesh_migration

    for name, (old, new) in _REVIEWED.items():
        path = ROOT / name
        archived = subprocess.check_output(
            ["git", "cat-file", "blob", f"{meshes.PAIRED_REVISION}:{name}"], cwd=ROOT
        )
        assert sha256(archived).hexdigest() == old
        assert digest(path) == new and matches_source(path, old)
        assert not matches_source(path, "0" * 64)
        with monkeypatch.context() as patch:
            patch.setattr(mesh_migration, "digest", lambda _: "1" * 64)
            assert not matches_source(path, old)
        assert not matches_source(ROOT / "evaluate_model.py", old)


def test_publication_requires_the_exact_sliced_input(tmp_path):
    layout = tmp_path / "part.step"
    mesh = tmp_path / "part.stl"
    receipt = tmp_path / "report.json"
    layout.write_bytes(b"CAD")
    mesh.write_bytes(b"reviewed mesh")
    receipt.write_text("{}")
    sliced = digest(mesh)
    assert meshes.publication_hashes(tmp_path, "part", receipt.name, sliced) == {
        p.name: digest(p) for p in (layout, mesh, receipt)
    }
    mesh.write_bytes(b"different triangles")
    with pytest.raises(ValueError, match="sliced file"):
        meshes.publication_hashes(tmp_path, "part", receipt.name, sliced)
