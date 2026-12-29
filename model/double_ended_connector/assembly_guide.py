"""Bench assembly of D. Inspection only. Both hooks end open, ready for the loops."""
import d_design as d
from assembly_geometry import Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections

open_gates = d.configuration(top_travel=0, bottom_travel=0)
result = open_gates.assembly()
colors = tuple(d.COLORS.items())
bench = View(Camera((.97, -.35, .86)), colors=colors)
back = View(Camera((-.82, .4, -.92), up=(0, 0, -1)), colors=colors)


def gate(end, sign):
    # The wide bore takes the root first. Start turning as the skirt reaches the thread.
    axis = (0, sign, 0)
    front = View(Camera((1, -.55*sign, .45)), colors=colors)
    return AssemblyStep(Join('barrel_'+end, 'stem_'+end, (
        Move((0, 21*sign, 0), 11),
        Move((0, d.SKIRT*sign, 0), 16, turn_deg=360*d.SKIRT/d.PITCH,
             axis=axis, pivot_mm=(d.STEM_X, 0, 0)))), front,
        'Thread the first sleeve' if sign == 1 else 'Make the second pair',
        'Hold the stem by its round end. Slide the wide end of the sleeve over the square end. '
        'Looking from the square end, turn the sleeve clockwise twice.' if sign == 1 else
        'Set the first pair aside. Thread the other sleeve the same way. '
        'Keep the round ends of both stems exposed so the sleeves clear the hooks.',
        cues=('Hold the round end. Slip the wide end of the sleeve over the square end.' if sign == 1 else
              'Set the first pair aside. Slide the second sleeve onto the other stem.',
              'Turn clockwise twice, looking from the square end.' if sign == 1 else
              'Turn twice. Leave the round end exposed so the sleeve clears the hook.'),
        fade='moving')


def seat(end, *, closed=False):
    return AssemblyStep(Join('stem_'+end, 'lower', (Move((0, 0, -12), 12),)), bench,
        'Sleeve extended' if closed else 'Seat the first pair' if end == 'top' else 'Seat the second pair',
        'The sleeve fits around the hook tip at the end but hits it on the way down. '
        'Retract the sleeve before seating the pair.' if closed else
        'Use the half with two smooth holes, sockets up. Keep the sleeve back so it clears the hook. '
        'Lower the square end into the socket. Fit the groove over the rib.' if end == 'top' else
        'Keep the first pair in place. Lower the other square end into its socket. '
        'Both stems must lie flat before you add the cover.',
        cues=('Keep the sleeve back to clear the hook. Lower the groove onto the rib.' if end == 'top'
              else 'Keep the first pair in place. Seat the second stem flat in the other socket.',))


def screw(end, y):
    pitch = 1.6  # mm per turn, assembly_screw() and the matching female bosses
    return AssemblyStep(Join('screw_'+end, 'lower', (
        Move((0, 0, 7), 5),
        Move((0, 0, 4), 20, turn_deg=360*4/pitch, axis=(0, 0, 1), pivot_mm=(d.SCREW_X, y, 0)))), back,
        'Start the first screw' if end == 'top' else 'Fit the second screw',
        'Pinch the halves together and turn them over. Feed a thumb screw through the smooth hole. '
        'Turn clockwise until it just seats.' if end == 'top' else
        'Fit the other thumb screw the same way. Snug both gently by hand. '
        'The hooks are ready for the loops. Turn each sleeve four turns outward to close.',
        cues=('Pinch the halves together. Turn them over and feed a screw through the smooth hole.'
              if end == 'top' else 'Keep the halves together. Insert the second thumb screw.',
              'Turn clockwise until the head just meets the frame.' if end == 'top'
              else 'Turn clockwise. Snug both screws gently by hand.'), fade='fixed')


def guide(*, closed=False):
    steps = dict(first=gate('top', 1), second=gate('bottom', -1), seat=seat('top', closed=closed),
        lower=seat('bottom'),
        cover=AssemblyStep(Join('upper', 'lower', (Move((0, 0, -12), 10),)), bench,
            'Close the frame', 'Lower the threaded half over both square ends. Hold the seam closed.'),
        screw=screw('top', d.SCREW_YS[1]), finish=screw('bottom', d.SCREW_YS[0]))
    config = d.configuration(top_travel=d.STROKE, bottom_travel=0) if closed else open_gates
    return assembly_inspections(config, steps, title='Screw-lock connector · eight parts',
        overview='Two hooks join a cord to a key ring. A threaded sleeve locks each hook.',
        assumptions='Prototype D. No print report. Clean the threads and sockets first. '
        'The colours identify parts. Perfect thread alignment and steady support by hand are assumed. '
        'Stop if a part binds. No load or shaking rating.',
        requirement=PairRequirement('No solid interference beyond CAD roundoff', max_overlap_mm3=.001),
        trial_of='seat' if closed else None,
        finish_camera=Camera((-.72, -.36, -1.02), up=(0, 0, -1)),
        finish_note='Both hooks are open. Add the loops, then turn each sleeve four turns out to close.')


inspections = {**guide(), **guide(closed=True)}
