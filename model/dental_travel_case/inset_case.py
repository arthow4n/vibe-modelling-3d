"""Print layout. Clip both small window ties flush before installing the bolt."""
from cad_inspection import Camera, Frame, Inspection, Region, View
from inset_design import FACE, Z, layout, print_body

result = layout()


def window():
    center = (-4.5, FACE, Z)
    return Inspection(print_body(),
                      View(Camera((.22, 1, .18), up=(0, 0, 1)),
                           frame=Frame(Region.around(center, (42, 8, 19)))),
                      title='Before assembly',
                      purpose='Clip the two narrow ties flush at both ends. Leave the side port open.')


inspections = {'window': window}
