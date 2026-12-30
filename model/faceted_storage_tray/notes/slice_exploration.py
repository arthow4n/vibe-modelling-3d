"""Reference smoke slice each final alternative; run from the repository root."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
import sys
from execution.print_mesh import temporary_mesh
root = Path(__file__).resolve().parent.parent
repo = root.parents[1]
configs = json.loads((root/'notes/variants.json').read_text())
def run(config):
    name = config['name']
    folder = root/'variants'/name
    with temporary_mesh(folder / (name + '.stl')) as mesh:
        command = [sys.executable, str(repo / 'evaluate_model.py'), '--slice-existing', str(mesh)]
        job = subprocess.run(command, capture_output=True, text=True)
    print(name,job.returncode,job.stdout.strip(),job.stderr.strip(),flush=True)
    if job.returncode not in (0, 2):
        raise RuntimeError(name)
with ThreadPoolExecutor(max_workers=2) as pool:
    list(pool.map(run,configs))
