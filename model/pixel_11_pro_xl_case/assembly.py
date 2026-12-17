"""Installed in the STEP rear view, with outside back at Z0. Do not print."""
from functools import cache
import cadquery as cq
from cad_inspection import Camera, Frame, Inspection, Region, Section, View
from model.pixel_11_pro_xl_case import grip, shell

COLORS = dict(case="#12665c", guard="#108f89", phone="#565967",
              carrier="#b74f22", hoop="#6032a5")


@cache
def parts():
    return dict(case=shell.build().rotate((0, 0, 0), (0, 1, 0), 180),
                guard=shell.guard().translate((0, 0, -shell.GUARD_SEAT-shell.FOOT)),
                phone=cq.importers.importStep(str(shell.PHONE)).translate((0, 0, -shell.GLASS)),
                carrier=grip.carrier(bore=shell.fit.BORE, inner=grip.INNER),
                hoop=grip.hoop(inner=grip.INNER))


def installed(fold, spin, *, bare=False):
    scene = cq.Assembly(name="installed")
    for name, body in parts().items():
        if name in ("carrier", "hoop"):
            if bare:
                continue
            if name == "hoop":
                body = grip.folded(body, fold)
            body = body.rotate((0, 0, 0), (0, 0, 1), spin)
        scene.add(body, name=name)
    return scene


def view(title, direction, fold=0, spin=0, *, bare=False, section=None,
         region=None, up=(0, 1, 0), components=()):
    subject = installed(fold, spin, bare=bare)
    colors = tuple((n, c) for n, c in COLORS.items()
                   if n in subject.objects and (not components or n in components))
    return Inspection(subject, View(Camera(direction, up=up), frame=Frame(region, margin_mm=3),
                      colors=colors, section=section, components=components),
                      purpose="V4  /  nominal STEP fit", title=title)


result = installed(90, 30)
inspections = {
    "open": lambda: view("Open  /  swivel at 30 degrees", (.75, -.65, 1), 90, 30),
    "folded": lambda: view("Folded  /  smooth carrier", (0, 0, 1)),
    "bare": lambda: view("Removed  /  clear diameter 36.4", (-.5, -.45, 1), bare=True),
    "front": lambda: view("Screen lip and closed controls", (-.65, -.55, -1), bare=True),
    "ports": lambda: view("Bottom  /  plug and audio", (0, -1, 0), bare=True, up=(0, 0, 1)),
    "top": lambda: view("Top  /  microphone and guard", (0, 1, 0), bare=True, up=(0, 0, 1)),
    "bearing": lambda: view("Bearing  /  through both pins", (0, -1, 0), 90,
        section=Section((0, grip.Y, 0), (0, 1, 0), mode="planar", keep="positive"),
        region=Region.around((0, grip.Y, 0), (84, 1, 32)), up=(0, 0, 1)),
    "key": lambda: view("Power  /  covered pad and flex zone", (0, -1, 0), bare=True,
        section=Section((0, shell.KEYS[0][0], 0), (0, 1, 0), mode="planar", keep="positive"),
        region=Region.around((-38, shell.KEYS[0][0], -7), (12, 1, 15)), up=(0, 0, 1)),
    "camera": lambda: view("Camera  /  crown and seat", (1, 0, 0), bare=True,
        section=Section((0, 0, 0), (1, 0, 0), mode="planar", keep="positive"),
        region=Region.around((0, shell.BAR_Y, -4), (1, 46, 18)), up=(0, 0, 1)),
}
