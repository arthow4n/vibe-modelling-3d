"""When can the rim pass the two elastic stops? See support.md for limits.

Compare the guided opening and first folding directions. Work in a rear
section at one stop, origin on the hinge, Y rearwards, Z up. mm, N, MPa.
"""

from math import atan2, cos, hypot, radians, sin

from scipy.optimize import root

from shell import PIVOT, RADIAL, TIP_HEIGHT, TIP_OFFSET

# Relative displacement per unit force on the printed parts at 1500 MPa.
# YY, YZ (averaged), ZZ. The lid axes turn with it.
BASE = (0.34369, -0.02905, 0.00811)
LID = (0.02416, 0.00368, 0.003)
TIP, RIM = 0.65, 0.56


def response(matrix, y, z):
    a, b, c = matrix
    return a * y + b * z, b * y + c * z


def contact(angle, opening, modulus, mu, play, height, offset, seed):
    """Solve the normal force and direction for tangency of rounded profiles."""
    c, s = cos(radians(angle)), sin(radians(angle))
    corner = PIVOT - 42 + RIM
    slide = mu if opening else -mu

    def residual(state):
        force, a = state
        ny, nz = -cos(a), -sin(a)
        fy, fz = ny - slide * nz, nz + slide * ny
        gain = force * 1500 / modulus
        uy, uz = response(BASE, fy * gain, fz * gain)
        dy = offset - TIP + uy
        # Shortening of the bent cantilever, small slope approximation.
        dz = height - TIP + uz - 0.6 * uy**2 / 24.4
        vy, vz = response(LID, (fy * c - fz * s) * gain, (fy * s + fz * c) * gain)
        take_up = play / hypot(fy, fz)
        y = dy + vy * c + vz * s + take_up * fy
        z = dz - vy * s + vz * c + take_up * fz
        side = corner * s + RIM * c
        if z >= side and c < 0:
            # Early in the fold, lid corner meets the long side of the spring.
            expected = 0
            gap = -corner * c + RIM * s - y - RIM - TIP
        else:
            # Nearest point on the corner or either adjoining tangent.
            u = max(0, y * c - z * s + corner)
            v = max(0, RIM - y * s - z * c)
            expected = atan2(s * u + c * v, s * v - c * u)
            gap = hypot(u, v) - RIM - TIP
        torque = 2 * force * (fy * (min(dz, side) - TIP * nz) - fz * (dy - TIP * ny))
        return gap, a - expected, torque, uy

    result = root(lambda x: residual(x)[:2], seed)
    if max(map(abs, result.fun)) > 1.0e-6 or result.x[0] <= 0:
        return None
    _, _, torque, bend = residual(result.x)
    return result.x, torque, bend


def screen(modulus=1500, mu=0.25, play=RADIAL, height=TIP_HEIGHT, offset=TIP_OFFSET):
    settings = modulus, mu, play, height, offset
    guided = None
    for j in range(80 * 4, 120 * 4):
        angle = j / 4
        current = contact(angle, True, *settings, (6, radians(180 - angle)))
        t = radians(angle)
        if current and current[1] >= 1.43 * (22.5 * sin(t) - 48.4 * cos(t)):
            guided = angle
            break
    fold = []
    seed = (1.0, 0.04)
    for j in range(165 * 5, 73 * 5, -1):
        angle = j / 5
        current = contact(angle, False, *settings, seed)
        if not current:
            current = contact(angle, False, *settings, (10, 1.42))
        if not current:
            if fold:
                if angle > 94:
                    raise RuntimeError("Lost the fold near the corner")
                break
            continue
        seed, torque, bend = current
        fold.append((angle, seed[0], -torque / 88, -bend))
    if not fold or fold[0][0] < 130:
        raise RuntimeError("Check first folding")
    return guided, tuple(round(float(max(row[i] for row in fold)), 2) for i in [1, 2, 3])


if __name__ == "__main__":
    print("Opening balance (°), peak normal per stop (N), both at front (N), bend (mm)")
    for row in [
        (1500, 0.25, 0.25),
        (2100, 0.45, 0.05),
        (900, 0.15, 0.4),
        (1500, 0.05, 0.25),
        (900, 0.05, 0.25),
    ]:
        print(row, screen(*row))
