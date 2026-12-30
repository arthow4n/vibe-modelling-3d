"""Private diagnostic meshes and exact, pre-STEP-first slice inputs.

The archive is the last paired tree. Never substitute a STEP remesh for an
old slice input. Require identical STEP bytes before consulting its Git blob.
"""

import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from execution.identity import ROOT, digest

PAIRED_REVISION = "65969f9f7aa9ecfcf3f6eff5bab9758cd2644275"


def mesh_path(source):
    """Managed scratch destination shared by the evaluator and custom layouts."""
    source = Path(source)
    return source.parent / ".execution" / source.with_suffix(".stl").name


def mesh_record(report):
    """Portable provenance for a single CAD export and its actual slice input."""
    step, mesh = report["exports"]
    return {
        "source_sha256": report["source_sha256"],
        "versions": report["versions"],
        "artifact_identity": report["reuse"]["artifact_identity"],
        "step_sha256": step["sha256"],
        "stl_sha256": mesh["sha256"],
        "tessellation": mesh["tessellation"],
    }


def _blob(path):
    name = path.relative_to(ROOT).as_posix()
    revision = f"{PAIRED_REVISION}:{name}"
    result = subprocess.run(
        ["git", "--no-replace-objects", "cat-file", "blob", revision],
        cwd=ROOT, capture_output=True,
    )
    if result.returncode:
        raise FileNotFoundError(
            f"Missing paired Git object {revision}. For a historical check fetch "
            f"{PAIRED_REVISION} in the original repository. For new CAD use --mesh or --slice."
        )
    return result.stdout


def archived_mesh(step):
    """Read the exact old mesh, including for the three compressed study layouts."""
    step = Path(step).resolve(strict=True)
    if not step.is_relative_to(ROOT / "model") or not step.name.endswith((".step", ".step.gz")):
        raise ValueError(f"Expected a repository model STEP or STEP.gz, got {step}")
    if step.read_bytes() != _blob(step):
        raise ValueError(f"{step.name} differs from the paired revision. Rebuild with --mesh or --slice.")
    return _blob(step.with_name(step.name.removesuffix(".gz")).with_suffix(".stl"))


def artifact_bytes(path):
    """Read a named artifact. Only missing historical STL inputs can use Git.

    Honour an existing file, even if damaged. Receipt and exchange checks
    must see that damage, never silently replace it with a passing example.
    """
    path = Path(path)
    if path.suffix != ".stl" or path.parent.name == ".execution":
        return path.read_bytes()
    step = path.with_suffix(".step")
    private = mesh_path(path)
    if private.exists() or private.is_symlink() or private.with_suffix(".mesh.json").exists():
        # A STEP-only publication may have replaced the old layout. Never
        # silently reuse its stale mesh, even for shapes with equal bounds.
        record = json.loads(private.with_suffix(".mesh.json").read_text())
        data = private.read_bytes()
        if digest(step) != record["step_sha256"] or hashlib.sha256(data).hexdigest() != record["stl_sha256"]:
            raise ValueError(f"Stale diagnostic mesh for {step.name}. Rebuild with --mesh or --slice.")
        if (path.exists() or path.is_symlink()) and path.read_bytes() != data:
            raise ValueError(f"Conflicting local mesh {path}. Select the intended input explicitly.")
        return data
    if path.exists() or path.is_symlink():
        return path.read_bytes()
    if not step.exists() and path.with_suffix(".step.gz").exists():
        step = path.with_suffix(".step.gz")
    return archived_mesh(step)


@contextmanager
def temporary_mesh(path):
    """Supply an exact, read-only snapshot to a tool that needs a filename."""
    path = Path(path)
    with TemporaryDirectory() as work:
        snapshot = Path(work) / path.name
        snapshot.write_bytes(artifact_bytes(path))
        yield snapshot


def artifact_digest(path):
    if Path(path).suffix == ".stl":
        return hashlib.sha256(artifact_bytes(path)).hexdigest()
    return digest(path)


def publication_hashes(root, stem, receipt, sliced_sha256):
    """Bind the physical layout to the exact input from a completed review."""
    names = (stem + ".step", stem + ".stl", receipt)
    values = {name: artifact_digest(root / name) for name in names}
    if values[stem + ".stl"] != sliced_sha256:
        raise ValueError(f"{stem} STL differs from the sliced file")
    return values


def restore(step):
    """Opt in to the old sibling path for source-frozen scripts. Never overwrite."""
    step = Path(step).resolve(strict=True)
    data = archived_mesh(step)
    path = step.with_name(step.name.removesuffix(".gz")).with_suffix(".stl")
    if path.is_symlink() or (path.exists() and path.read_bytes() != data):
        raise FileExistsError(f"Refusing to overwrite {path}")
    if not path.exists():
        with path.open("xb") as output:
            output.write(data)
    name = path.relative_to(ROOT).as_posix()
    return {
        "path": name,
        "sha256": hashlib.sha256(data).hexdigest(),
        "step_sha256": digest(step),
        "archive": f"https://github.com/arthow4n/vibe-modelling-3d/blob/{PAIRED_REVISION}/{name}",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", nargs="+", type=Path, help="Restore ignored sibling STL for a legacy tool")
    print(json.dumps([restore(step) for step in parser.parse_args().step], indent=2))
