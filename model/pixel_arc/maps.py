"""First-layer maps and a section through the installed right journal.

./execute.py model/pixel_arc/maps.py .execution/fold
The directory must still contain the four retained Orca reports. Use
the same runs as paths.py. Heights follow commanded 0.20 mm courses.
"""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

from cad_inspection.render import png
from model.pixel_arc import arc as a, prints
from model.pixel_arc.paths import strips, DZ
from model.pixel_grip.paths import collect

PALETTE = dict(plate="#6395a8", shield="#7a9879", rotor="#255962",
               ring="#c47426", sleeve="#364f65")


def first_layer(job, layers, x, y):
    """Same scale, looking down at the three beds. Colours identify parts."""
    paths = defaultdict(list)
    for u, v, r, s, _, width, _ in layers[1]:
        if job == "rim":
            part = "sleeve"
        elif (u+r)/2 < -24:
            part = "plate"
        elif (u+r)/2 < 42:
            part = "shield"
        elif (v+s)/2 > -9:
            part = "rotor"
        else:
            part = "ring"
        paths[part, round(width, 5)].append(f'M{u:.4f} {v:.4f}L{r:.4f} {s:.4f}')
    strokes = [f'<path stroke="{PALETTE[p]}" stroke-width="{w}" d="{"".join(parts)}"/>'
               for (p, w), parts in paths.items()]
    return (f'<g transform="translate({x} {y}) scale(2.8 -2.8)" fill="none"'
            f' stroke-linecap="round">{"".join(strokes)}</g>')


def right_end(layers):
    """X 19.50 from centre. Uncant the bow by 4.5° to register its layers."""
    rx, ry = prints.CENTRES["rotor"]
    hx, hy = prints.CENTRES["ring"]
    ry += a.OFFSET
    hy += (a.LENGTH-a.RADIUS)/2
    cy = (a.ENTRY+a.Y+a.BEAD+a.REGISTER-a.LEAD)/2
    sections = []
    for key, x, y, z, sign in [
            ("rotor", rx+19.5, ry, a.COVER+a.FREE/2, 1),
            ("ring", hx-19.5, hy, a.HEIGHT+a.CAP, -1),
            ("shield", prints.CENTRES["shield"][0]+19.5, a.AXIS-cy, 0, 1)]:
        for n, u, v in strips(layers, x, y, -5., 5.):
            bottom = z+(sign*n-(sign > 0))*DZ
            color = PALETTE[key]
            sections.append(f'<rect x="{u:.4f}" y="{bottom:.3f}" width="{v-u:.4f}" '
                            f'height="{DZ}" fill="{color}"/>')
    return ('<g transform="translate(1010 1045) scale(44 -44)" '
            'stroke="#f3f6f3" stroke-width=".017">' + "".join(sections) + '</g>')


def draw(root):
    pictures = {}
    for job, x, y in (("trial", 352, 310), ("full", 352, 853), ("rim", 1010, 363)):
        meta = json.loads((root/(job+".json")).read_text())["slice"]
        run = Path(meta["kept_run_directory"])
        actual = sha256((run/"plate_1.gcode").read_bytes()).hexdigest()
        assert actual == meta["primary_gcode_sha256"]["plate_1.gcode"]
        layers, _, _ = collect(run)
        pictures[job] = first_layer(job, layers, x, y)
        if job == "full":
            pictures["cut"] = right_end(layers)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="2010" height="1740" viewBox="0 0 1340 1160">
    <rect width="1340" height="1160" rx="20" fill="#f3f6f3"/>
    <g fill="#172e35" font-family="DejaVu Sans, sans-serif" font-size="24">
    <text x="44" y="58" font-weight="bold" font-size="34">Arc · First layer</text>
    <text x="812" y="56" text-anchor="end">QIDI Q2C · 0.4 mm nozzle</text>
    <text x="1198" y="56" text-anchor="end">20 mm</text>
    <path d="M1213 48H1269" stroke="#172e35" stroke-width="5"/>
    <path d="M44 83H1296 M44 524H658 M699 650H1296 M678 110V1116" stroke="#bbc9c6" stroke-width="2"/>
    <g font-weight="bold" font-size="25">
    <text x="44" y="131">01 · PETG trial</text>
    <text x="44" y="571">02 · Full PETG set</text>
    <text x="720" y="118">03 · TPU 95A rim</text>
    <text x="720" y="695">Through the right pivot</text></g>
    {pictures["trial"]}{pictures["full"]}{pictures["rim"]}
    <g text-anchor="middle" font-size="22">
    <text x="148" y="487">Trial frame</text><text x="374" y="470">Cover</text>
    <text x="562" y="470">Bow</text><text x="562" y="146">Swivel</text>
    <text x="164" y="1119">Back</text><text x="374" y="1015">Cover</text>
    <text x="562" y="1030">Bow</text><text x="562" y="679">Swivel</text>
    <text x="1010" y="620">Camera surround on the bed</text></g>
    {pictures["cut"]}
    <g text-anchor="middle" font-size="22">
    <text x="1010" y="1093">One stripe per 0.20 mm layer</text>
    <text x="1010" y="1125">Full set · Aligned to the print faces</text></g>
    </g></svg>"""
    (root/"arc_beds.png").write_bytes(png(svg.encode()))


if __name__ == "__main__":
    draw(Path(sys.argv[1]))
