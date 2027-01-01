"""Model sealed flat air spaces with square ties, in millimetres."""

from dataclasses import dataclass
from itertools import pairwise
from math import isfinite

import cadquery as cq
from OCP.BRep import BRep_Tool
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.Precision import Precision
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_IN, TopAbs_OUT, TopAbs_VERTEX
from OCP.TopoDS import TopoDS

# Numerical separation for construction only. The model owns all skin,
# tie and clearance requirements.
_RESOLUTION = 10 * Precision.Confusion_s()


@dataclass(frozen=True, kw_only=True)
class TiePanel:
    """A rectangular air cutter with a square hole at each column/row pair.

    Centre is the world centre of the entire box. Columns and rows are
    local offsets from that centre along the two named axes. Thickness is
    perpendicular to those axes. A hole in the cutter leaves a material tie.
    """

    plane: str
    centre: tuple[float, float, float]
    width: float
    height: float
    thickness: float
    tie: float
    columns: tuple[float, ...]
    rows: tuple[float, ...]

    def __post_init__(self):
        if self.plane not in ('XY', 'XZ', 'YZ'):
            raise ValueError('Expected XY, XZ or YZ')
        if len(self.centre) != 3 or not all(map(isfinite, self.centre)):
            raise ValueError('Expected a finite panel centre')
        if not all(isfinite(x) and x > _RESOLUTION for x in
                   (self.width, self.height, self.thickness, self.tie)):
            raise ValueError('Expected positive finite panel and tie dimensions')
        object.__setattr__(self, 'centre', tuple(self.centre))
        for name, length in (('columns', self.width), ('rows', self.height)):
            offsets = tuple(sorted(getattr(self, name)))
            if not offsets or not all(map(isfinite, offsets)):
                raise ValueError(f'Expected finite tie {name}')
            if any(length/2 - abs(x) - self.tie/2 <= _RESOLUTION for x in offsets):
                raise ValueError(f'Tie {name} must stay strictly inside the panel')
            if any(b-a-self.tie <= _RESOLUTION for a, b in pairwise(offsets)):
                raise ValueError(f'Tie {name} must be separated')
            object.__setattr__(self, name, offsets)

    def cutter(self):
        """Extrude one face. Use an ordinary cut for open or clipped channels."""
        plane = cq.Plane.named(self.plane, self.centre)

        def rectangle(x, y, w, h):
            return cq.Wire.makePolygon([
                plane.toWorldCoords((x+i*w/2, y+j*h/2, -self.thickness/2))
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ], close=True)

        holes = [rectangle(x, y, self.tie, self.tie) for x in self.columns for y in self.rows]
        tool = cq.Solid.extrudeLinear(rectangle(0, 0, self.width, self.height),
                                     holes, plane.zDir * self.thickness)
        shell, = tool.Shells()
        if not shell.Closed() or len(shell.Faces()) != 6 + 4*len(holes):
            raise ValueError('Incomplete tie grid')
        return tool


def _separated(first, second, guard):
    d = BRepExtrema_DistShapeShape(first.wrapped, second.wrapped)
    return d.IsDone() and d.NbSolution() > 0 and isfinite(d.Value()) and d.Value() > guard


def enclose_panels(stock, *panels):
    """Subtract disjoint, strictly enclosed TiePanels from one solid.

    Finish all exterior features first. Check each whole panel box, including
    the eventual ties, before constructing the grids. The resulting solid
    still needs ordinary validation, export and product-specific checks.
    """
    if not panels or not all(isinstance(p, TiePanel) for p in panels):
        raise ValueError('Supply one or more TiePanels')
    if not isinstance(stock, cq.Solid) or stock.isNull() or not stock.isValid():
        raise ValueError('Expected a valid solid')
    shells = stock.Shells()
    if len(shells) != 1 or not shells[0].Closed():
        raise ValueError('Expected one closed exterior shell')
    outer = shells[0]
    guard = _RESOLUTION + max(BRep_Tool.MaxTolerance_s(stock.wrapped, kind)
                              for kind in (TopAbs_VERTEX, TopAbs_EDGE, TopAbs_FACE))
    classifier = BRepClass3d_SolidClassifier(stock.wrapped)
    classifier.PerformInfinitePoint(guard)
    if classifier.State() != TopAbs_OUT:
        raise ValueError('Expected a finite solid')

    boxes = []
    for p in panels:
        box = cq.Workplane(p.plane, origin=p.centre).box(p.width, p.height, p.thickness).val()
        # A connected box with an interior point cannot leave the stock
        # without meeting its boundary. Distance alone misses exterior boxes.
        classifier.Perform(cq.Vector(*p.centre).toPnt(), guard)
        if classifier.State() != TopAbs_IN or not _separated(outer, box, guard):
            raise ValueError('Panel box must be strictly inside the stock')
        if any(not _separated(other, box, guard) for other in boxes):
            raise ValueError('Panel boxes must be separated')
        boxes.append(box)

    # MakeSolid checks neither interference nor orientation. Each cutter
    # is one prism with through holes, so reverse its only shell once.
    builder = BRepBuilderAPI_MakeSolid(outer.wrapped)
    for p in panels:
        inner, = p.cutter().Shells()
        builder.Add(TopoDS.Shell_s(inner.wrapped.Reversed()))
    return cq.Solid(builder.Solid())
