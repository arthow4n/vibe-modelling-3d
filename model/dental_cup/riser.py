"""Choose the openings under the tube by comparing the actual stand shapes.

CalculiX, mm/N/MPa. Clamp just the foot of the riser. Spread 1 N among
the nodes at the top rim (side load) or landing (vertical). Ignore the
flexible floor and guidance from the surrounding shell. Linear sensitivity
and ideal buckling, not an impact rating. See packing.md.
"""

import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from boot import LIFT, SILL, TOOTH, TOTAL, stand

from physical_analysis.backends.mesh import mesh_part


def response(part, size):
    with tempfile.TemporaryDirectory() as work:
        path = Path(work) / "riser"
        part.exportStep(str(path.with_suffix(".step")))
        nodes, elements, _, _ = mesh_part(
            path.with_suffix(".step"), size, 0, 0, min_size=1.02, curvature_points=9
        )
        x, y, z = np.array(list(nodes.values())).T
        r = np.hypot(x - TOOTH[0], y - TOOTH[1])
        ids = np.array(list(nodes))
        seat = ids[(abs(z - TOTAL - LIFT) < 0.01) & (r < 14.12)]
        edge = ids[(abs(z - TOTAL - LIFT - SILL) < 0.01) & (r > 17.54)]
        root = ids[z < TOTAL - 0.19]
        assert min(map(len, (seat, edge, root))) > 20

        with path.with_suffix(".inp").open("w") as f:

            def line(*v):
                print(*v, sep=",", file=f)

            line("*NODE,NSET=N")
            for i, xyz in nodes.items():
                line(i, *np.round(xyz, 7))
            line("*ELEMENT,TYPE=C3D10,ELSET=S")
            for k, v in elements.items():
                line(k, *v)
            line(
                "*MATERIAL,NAME=T\n*ELASTIC\n26.,0.465\n*SOLID SECTION,ELSET=S,MATERIAL=T\n*BOUNDARY"
            )
            for i in root:
                line(i, 1, 3)
            for name, group in [("SEAT", seat), ("EDGE", edge)]:
                line("*NSET,NSET=" + name)
                for i in group:
                    line(i)
            for axis, step in [
                (1, "*STATIC"),
                (2, "*STATIC"),
                (3, "*STATIC"),
                (3, "*BUCKLE\n4,0.01"),
            ]:
                line("*STEP\n" + step + "\n*CLOAD,OP=NEW")
                group = edge if axis < 3 else seat
                for i in group:
                    line(i, axis, round(-1 / len(group), 10))
                if step == "*STATIC":
                    line("*NODE PRINT,NSET=" + ("EDGE" if axis < 3 else "SEAT") + "\nU")
                line("*END STEP")
        with path.with_suffix(".log").open("w") as log:
            subprocess.run(
                ["ccx", "-i", "riser"],
                cwd=work,
                stdout=log,
                stderr=log,
                env=dict(os.environ, OMP_NUM_THREADS="1"),
                check=True,
            )
        data = path.with_suffix(".dat").read_text()
        blocks = data.split("displacements")[1:4]
        values = []
        for axis, (b, group) in enumerate(zip(blocks, (edge, edge, seat)), 1):
            rows = b.strip().splitlines()[2 : 2 + len(group)]
            values.append(-np.mean([float(row.split()[axis]) for row in rows]))
        factor = float(data.split("FACTOR")[1].split()[1])
        assert len(values) == 3 and min(values) > 0 and factor > 0
        return np.round(values, 3), round(factor, 2)


if __name__ == "__main__":
    print("Shape, mesh target, cm³, mean mm/N (X Y Z), first ideal axial instability N")
    for title, params, sizes in [
        ("Four tall", (4, 8.6, 59.8), [3.29]),
        ("Two low", (2, 10.2, 32), [3.29]),
        ("Three low", (), [3.29, 2.4]),
    ]:
        shape = stand(*params).val()
        for size in sizes:
            print(title, size, round(shape.Volume() / 1000, 3), *response(shape, size), flush=True)
