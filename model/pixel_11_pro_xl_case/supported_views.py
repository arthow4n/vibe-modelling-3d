"""V4S illustrations from the reimported plates. Dimensions in mm."""
from pathlib import Path
import cadquery as cq
from model.pixel_11_pro_xl_case import views, grip, check_supported as checks

OUT = Path(__file__).parent/"renders/v4s"
INK, LIGHT, TEAL = views.INK, views.LIGHT, views.COLORS["case"]
ORANGE = views.COLORS["carrier"]


def wp(part):
    return cq.Workplane(obj=part)


def posed(angle, turn, bare=False):
    items = {name: wp(checks.body(name)) for name in ("case","guard","phone")}
    if not bare:
        for name, shape in checks.module().items():
            if name == "hoop":
                shape = grip.folded(shape, angle)
            items[name] = wp(shape.rotate((0,0,0),(0,0,1),turn))
    return items


def cut(fig, rect, objects, plane, origin, xlim, ylim):
    ax = fig.add_axes(rect)
    ax.set(xlim=xlim, ylim=ylim, aspect="equal")
    ax.axis("off")
    for shape, color in objects:
        section = cq.Workplane(plane, origin=origin).add(shape).section()
        for face in section.faces().vals():
            for wire, paint in [(face.outerWire(),color)]+[(w,LIGHT) for w in face.innerWires()]:
                pts, _ = wire.sample(.005)
                ax.fill([p.x if plane=="XZ" else p.y for p in pts],
                        [p.z for p in pts], color=paint, ec=INK, lw=.7)
    return ax


def ports():
    fig = views.page(10.4, "V4S    /    Clear all three lower ports",
                     "Outside view through the rail    •    Build direction up    •    Orange shows sacrificial TPU")
    _, _, clean, inserts = checks.plate()
    bottom = [(-29,29),(-.2,13.6)]
    for y, title, pieces in (
            (.56,"01    Clip the three narrow feet on each insert",[(p,ORANGE) for p in inserts]),
            (.24,"02    Pull each grip outwards and trim the floor flush",[])):
        fig.text(.06,y+.294,title,color=INK,weight="bold",fontsize=14)
        ax = cut(fig,(.05,y,.90,.28),[(clean,TEAL)]+pieces,"XZ",(0,-82.4,0),*bottom)
        for x, name in ((-17.5,"AUDIO"), (0,"USB-C"), (17.5,"AUDIO")):
            ax.text(x,1.85,name,ha="center",va="center",color="white",weight="bold",fontsize=12)
            if pieces:
                for i in (-4,0,4):
                    z = checks.ports.floor(x)+.38
                    ax.plot([x+i-.68,x+i+.68],[z,z],color="#ffca54",lw=3)
    cut(fig,(.045,.016,.23,.205),[(clean,TEAL)],"XZ",(0,82.4,0),(17,33),(-.4,14))
    fig.text(.29,.16,"Top microphone    /    Leave open",color=INK,weight="bold",fontsize=15)
    fig.text(.29,.118,"The two upper faces rise at 45°. No insert belongs here.",color=INK,fontsize=12)
    fig.text(.29,.067,"Use flush cutters with the phone out. Stop if the roof lifts.",color=views.TEAL,fontsize=12)
    fig.savefig(OUT/"ports.png",dpi=150)


def detail():
    fig = views.page(8.6,"V4S    /    Swivel and covered controls",
                     "Sections through the assembled STEP parts    •    Orange PETG    •    Teal TPU    •    Grey phone")
    bodies = [(checks.body(name),views.COLORS[name]) for name in ("phone","case","carrier")]
    ax = cut(fig,(.04,.46,.92,.40),bodies,"XZ",(0,0,0),(10,39.5),(-5.2,3.8))
    ax.annotate("",xy=(17.05,2.05),xytext=(35.35,2.05),arrowprops=dict(arrowstyle="<->",color=INK,lw=2))
    ax.plot([17.05,35.35],[-1.4,-1.4],lw=3,color="#ffdf88")
    for x in (17.05,35.35):
        ax.plot([x,x],[-1.4,2.2],ls="--",color=INK,lw=1)
    for x,z,label,c in ((26.2,2.65,"18.3 flat overlap when centred",INK),
                        (26.2,-.7,"1.4 TPU shelf","white"),(26.2,-2.1,"1.4 hidden flange",INK),
                        (20,-3.1,"0.6 gap",INK),(25,-4.35,"Phone","white")):
        ax.text(x,z,label,ha="center",va="center",color=c,weight="bold",fontsize=12)
    fig.text(.07,.407,"Volume rocker    /    Inside view of the two pads and centre rib",color=INK,weight="bold",fontsize=15)
    case = checks.plate()[2].intersect(checks.box((36,5.4,7),(12,30,18)))
    # Turn the long Y rail horizontal with the inside toward the viewer.
    case = case.rotate((0,0,0),(0,0,1),-90).rotate((0,0,0),(1,0,0),90)
    _,_,win = views.scene(fig,(.035,.04,.46,.33),{"case":wp(case)},(.12,-.3,1),(5.4,-7,-36),16)
    win.Finalize()
    fig.text(.53,.276,"0.76 mm flexible surround",fontsize=14,color=INK,weight="bold")
    fig.text(.53,.209,"0.22 mm rest gap under each pad",fontsize=13,color=INK)
    fig.text(.53,.15,"0.32 mm clearance at the rib",fontsize=13,color=INK)
    fig.text(.53,.075,"Check both ends for release and crosstalk.",fontsize=12,color=views.TEAL)
    fig.savefig(OUT/"section.png",dpi=145)


def trials():
    fig = views.page(9,"V4S    /    What to clip and what to keep",
                     "Trial strip seen from outside    •    All three orange grips are integral TPU")
    _, _, clean, inserts = checks.plate()
    strip = clean.intersect(checks.box((0,-81,7), (58,16,18)))
    def face(shape):
        return wp(shape.translate((0,82.4,-7)).rotate((0,0,0),(1,0,0),-90))
    items = {"case":face(strip)}
    items.update({str(i):face(p) for i,p in enumerate(inserts)})
    views.panel(fig,(.05,.53,.90,.34),items,(.20,.38,1),(0,0,0),17,
                "Hold each projecting grip. Snip the three feet beneath it, then withdraw the insert.")
    for i,rail in enumerate(checks.solids("buttons",0)):
        # Centre by print location for an inside view, with power on the right.
        obj = rail.translate((10.65 if i==0 else -11.35,0,-7))
        obj = obj.rotate((0,0,0),(0,0,1),-90).rotate((0,0,0),(1,0,0),90)
        views.panel(fig,(.015+.488*i,.12,.48,.30),{"case":wp(obj)},(.07,-.52,1),(0,0,0),27,
                    ("A    /    V4 plain rail", "B    /    V4S notch and centre rib")[i])
    fig.savefig(OUT/"trial.png",dpi=150)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    ports()
    trials()
    detail()
    fig = views.page(9.6,"Pixel 11 Pro XL    /    V4S compact swivel",
                     "After clipping the three inserts    •    Teal TPU shell and guard    •    Orange PETG swivel and cream hoop")
    for i,(items,direction,title) in enumerate((
            (posed(0,180),(.28,-.35,1),"Folded    /    Ø35.2 base"),
            (posed(90,32),(.89,-.66,1),"Open    /    24 mm inside"),
            (posed(0,0,True),(-.32,-.32,1),"Removed    /    Ø33.6 opening"))):
        views.panel(fig,(i/3,.113,.333,.75),items,direction,(0,0,-3),181,title)
    fig.savefig(OUT/"assembled.png",dpi=140)


if __name__ == "__main__":
    main()
