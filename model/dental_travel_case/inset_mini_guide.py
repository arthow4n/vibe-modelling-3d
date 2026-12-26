"""Explanatory overlay on actual mini assembly sections. Run through execute.py."""
from pathlib import Path

import cadquery as cq
import cairosvg

from inset_mini_design import pose
from inset_design import Z, TRAVEL

INK, BODY, LID, PIN = '#12353b', '#9fd1c5', '#649cea', '#ff903c'
WHITE = '#ffffff'


def draw():
    svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="1490" viewBox="0 0 1500 1490">
    <rect width="1500" height="1490" fill="#f3f6f5"/>
    <g font-family="DejaVu Sans" fill="{INK}">''']
    add = svg.append

    def label(x, y, text, size=26, bold=False, color=INK):
        add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{text}</text>')

    def arrow(x, y, dx, dy, color=INK):
        length = (dx**2+dy**2)**.5
        u, v = dx/length, dy/length
        a, b = x+dx-20*u, y+dy-20*v
        add(f'<path d="M{x},{y} L{a},{b}" stroke="{color}" stroke-width="8" stroke-linecap="round"/>')
        add(f'<path d="M{x+dx},{y+dy} L{a+13*v},{b-13*u} L{a-13*v},{b+13*u}Z" fill="{color}"/>')

    def panel(y, name, lines):
        add(f'<rect x="30" y="{y}" width="1440" height="302" rx="20" fill="white"/>')
        label(62, y+62, name, 36, True)
        for i, line in enumerate(lines):
            label(62, y+115+i*37, line, 25)
        add(f'<clipPath id="c{y}"><rect x="472" y="{y+16}" width="970" height="270" rx="10"/></clipPath>')
        add(f'<g clip-path="url(#c{y})">')

    def section(scene, name, color, x, y, scale, *, front=False, ghost=False):
        # The viewer faces the thumb window. +X points left in both projections.
        origin = (0, 35.9 if ghost else 33.2, 0) if front else (0, 0, Z)
        part = scene.objects[name].obj
        cut = cq.Workplane('XZ' if front else 'XY', origin=origin).newObject([part.val()]).section()
        paths = []
        for wire in cut.val().Wires():
            points = wire.sample(.015)[0]
            paths.append('M'+' L'.join(f'{x-scale*p.x:.2f},{y-scale*(p.z-Z if front else p.y-31):.2f}'
                                       for p in points)+'Z')
        assert paths, name
        opacity = .38 if ghost else 1
        add(f'<path d="{" ".join(paths)}" fill-rule="evenodd" fill="{color}" fill-opacity="{opacity}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>')

    label(48, 66, 'One bolt slides through a loop in the lid', 48, True)
    label(50, 114, 'Hold the window toward you. The side opening is on your right.', 27)
    for x, name, color in ((950, 'Body', BODY), (1120, 'Lid', LID), (1260, 'Bolt', PIN)):
        add(f'<rect x="{x}" y="90" width="29" height="29" rx="5" fill="{color}"/>')
        label(x+40, 114, name, 26, True)

    panel(150, '1   INSERT', ['Clip both ties first.', 'Feed the solid end in', 'from the right. Keep', 'the grooves facing you.', 'Push to the first click.'])
    start = pose(travel=42, lift=None)
    for name, color in (('body', BODY), ('slide', PIN)):
        section(start, name, color, 565, 298, 14)
    arrow(1300, 207, -208, 0)
    label(1140, 185, 'Slide in', 22, True)
    label(622, 263, 'Channel', 24, True)
    label(1130, 425, 'Spring tip', 24, True)
    arrow(1280, 416, 54, -47)
    add('</g>')

    for y, unlocked in ((474, True), (798, False)):
        if unlocked:
            panel(y, '2   OPEN', ['Slide right to the stop.', 'The bolt clears the loop,', 'so the lid lifts away.', 'Leave it here to put', 'the lid back on.'])
        else:
            panel(y, '3   LOCK', ['Seat the lid fully.', 'Slide left to the click.', 'The bolt passes through', 'the loop and rests on', 'both sides of it.'])
        scene = pose(travel=TRAVEL if unlocked else 0, lift=7 if unlocked else 0)
        for name, color in (('body', BODY), ('lid', LID), ('slide', PIN)):
            section(scene, name, color, 955, y+160, 12, front=True)
        section(scene, 'lid', LID, 955, y+160, 12, front=True, ghost=True)
        if unlocked:
            arrow(785, y+111, 0, -85, '#164a90')
            arrow(979, y+160, 197, 0)
            label(795, y+61, 'Lift', 18, True, '#164a90')
        else:
            arrow(1115, y+160, -197, 0)
            label(748, y+60, 'Lid loop', 18, True, '#164a90')
            label(528, y+260, 'Guide', 24, True)
            label(877, y+260, 'Guide', 24, True)
        add('</g>')

    panel(1122, 'WHY IT STAYS IN', ['With the lid off, the', 'spring tip sits behind', 'a square stop. It cannot', 'slide out through the', 'side opening.'])
    end = pose(travel=TRAVEL, lift=None)
    for name, color in (('body', BODY), ('slide', PIN)):
        section(end, name, color, 520, 1257, 22)
    label(771, 1217, 'Grooves', 18, True)
    label(780, 1392, 'Spring tip', 24, True)
    arrow(944, 1382, 217, -39)
    label(1272, 1392, 'Stop', 20, True)
    arrow(1306, 1370, -72, -26)
    add('</g>')
    label(50, 1466, 'CAD sections  /  Front wall hidden. First and last views look across the track. The blue loop is translucent.', 23)
    add('</g></svg>')
    return ''.join(svg)


if __name__ == '__main__':
    target = Path(__file__).parent/'renders/assembled/mini_lock'
    target.mkdir(exist_ok=True, parents=True)
    drawing = draw()
    (target/'operation.svg').write_text(drawing)
    cairosvg.svg2png(bytestring=drawing.encode(), write_to=str(target/'operation.png'))
