"""V7 installed comparison and horizontal sections of the two gated motions."""
from pathlib import Path
import cadquery as cq
from model.pixel_11_pro_xl_case import views, check_key, key_view
from model.pixel_11_pro_xl_case.check_indexed import test
from model.pixel_11_pro_xl_case.supported_views import cut, wp, INK, TEAL, LIGHT

OUT = Path(__file__).parent/"renders/v7"
RED = "#ee3555"


def compare():
    fig = views.page(9.6, "V7    /    Smaller swivel, wider seating",
                     "Same scale    •    Blue base turns to unlock. Orange rotor spins inside it. The hidden paddle stays 60 mm wide.")
    for i,(s,label,detail) in enumerate((
        (check_key.v6, "V6     /     39.8 × 35.3 mm", "3.2 mm deck     •     272 mm² under the shelf"),
        (test, "V7     /     32.8 × 30.2 mm", "2.0 mm deck     •     332 mm² under the shelf"))):
        x = .023+.485*i
        parts = {k:wp(s.body(k)) for k in ("case","phone","guard","frame","carrier","upright")}
        views.panel(fig,(x,.415,.464,.45),parts,(.45,-.65,1),(0,4,12),57,label)
        keys = ("upright","carrier","frame","case","phone")
        cut(fig,(x,.113,.464,.234),[(s.body(k),views.COLORS[k]) for k in keys],
            "XZ",(0,0,0),(-36,36),(-5.5,16))
        fig.text(x+.232,.091,detail,ha="center",color=TEAL,weight="bold",fontsize=13)
    fig.text(.5,.031,"Locked section through the axle   /   Nominal contact at first lift. Physical holding force is unknown.",
             ha="center",fontsize=12,color=INK)
    fig.savefig(OUT/"compare.png",dpi=160)


def contact():
    fig = views.page(9.2,"V7    /    Two separate resistance points",
                     "Rear view through the TPU    •    Red shows nominal overlap before flexing. Each detail shows one of a mirrored pair.")
    case, frame = test.body("trial"), test.body("frame")
    for row,(z,limits,steps) in enumerate((
        (-1.9, ((19,35),(-15,1)), (
            (0,0,"Locked   /   Ear at rest"),
            (-16,0,"16° turn   /   1.05 mm overlap"),
            (-40,0,"40° turn   /   Track aligned"))),
        (-.55, ((8,22),(-13,1)), (
            (-40,0,"Start   /   Neck clear"),
            (-40,6,"6 mm slide   /   0.65 mm overlap"),
            (-40,12,"12 mm slide   /   Continue to 31 mm"))))):
        for i,(angle,travel,label) in enumerate(steps):
            x,y = .034+i*.315, .526-row*.405
            ax = fig.add_axes((x,y,.30,.338))
            ax.set(xlim=limits[0],ylim=limits[1],aspect="equal")
            ax.axis("off")
            item = test.move(frame,angle,travel)
            for shape,color in ((case,TEAL),(item,key_view.BLUE),(case.intersect(item),RED)):
                if not shape.Solids():
                    continue
                section = cq.Workplane("XY",origin=(0,0,z)).add(shape).section()
                for face in section.faces().vals():
                    for wire,paint in [(face.outerWire(),color)]+[(w,LIGHT) for w in face.innerWires()]:
                        pts,_ = wire.sample(.004)
                        ax.fill([p.x for p in pts],[p.y for p in pts],color=paint,ec=INK,lw=.65)
            fig.text(x+.15,y-.03,label,ha="center",color=INK,weight="bold",fontsize=12)
    fig.text(.5,.028,"Teal TPU   /   Blue PETG   •   The round void behind the turning bump gives the wall space to flex.",
             ha="center",color=TEAL,fontsize=12)
    fig.savefig(OUT/"contact.png",dpi=160)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    views.COLORS.update(frame=key_view.BLUE,upright=views.COLORS["hoop"])
    compare()
    contact()
    key_view.sequence(test, "V7", OUT)
