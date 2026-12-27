"""lab_room: the floor, walls and ceiling that everything else stands in."""
import math
from mathutils import Vector
from common import MeshBuilder, TABLE_DIAMETER, empty, material, ring

HALF_WIDTH, HALF_DEPTH, HEIGHT = 5.0, 4.5, 4.0
CORNER = 1.6                    # how far each corner is cut off
SIDES = 24
OCULUS, OCULUS_DEPTH = 1.9, .4  # round recess in the ceiling, above the table


def outline(z, inset=0.0):
    w, d, c = HALF_WIDTH - inset, HALF_DEPTH - inset, CORNER - inset * .586
    return [Vector((x, y, z)) for x, y in (
        (w, -d + c), (w, d - c), (w - c, d), (-w + c, d),
        (-w, d - c), (-w, -d + c), (-w + c, -d), (w - c, -d))]


def to_outline(point, inset=0.0):
    """Push a point outwards from the centre until it meets the walls."""
    w, d, c = HALF_WIDTH - inset, HALF_DEPTH - inset, CORNER - inset * .586
    x, y = abs(point.x), abs(point.y)
    scale = min(w / max(x, 1e-6), d / max(y, 1e-6), (w + d - c) / (x + y))
    return Vector((point.x * scale, point.y * scale, point.z))


def floor():
    stone = [material("floor_stone_a", "#10182e", .38),
             material("floor_stone_b", "#17223f", .45)]
    brass = material("brass_trim", "#a9793f", .35, .9)
    mesh, up = MeshBuilder(), Vector((0, 0, 99))
    inlay = TABLE_DIAMETER / 2 + .45
    radii = [inlay - .03, inlay, 2.3, 3.4]
    rings = [ring(r, 0, SIDES) for r in radii]
    mesh.face(rings[0], stone[0], up)
    # The wall corners join the last band so the floor meets the walls exactly.
    for band in range(3):
        for i in range(SIDES):
            j = (i + 1) % SIDES
            mat = brass if band == 0 else stone[(i // 2 + band) % 2]
            mesh.face([rings[band][i], rings[band][j],
                       rings[band + 1][j], rings[band + 1][i]], mat, up)
    fill_to_walls(mesh, rings[3], lambda i: stone[(i // 2 + 1) % 2], up)
    return mesh


def fill_to_walls(mesh, inner, mat_for, toward):
    corners = outline(inner[0].z)
    for i, a in enumerate(inner):
        b = inner[(i + 1) % len(inner)]
        between = [c for c in corners
                   if a.xy.angle_signed(c.xy) < -1e-6 and c.xy.angle_signed(b.xy) < -1e-6
                   and a.xy.angle(c.xy) < 1]
        mesh.face([a, to_outline(a), *between, to_outline(b), b], mat_for(i), toward)


def walls():
    wall = material("wall_navy", "#0f1938", .85)
    panel = material("wall_panel", "#15224a", .75)
    base = material("wall_base", "#090d1a", .6)
    mesh = MeshBuilder()
    low, high = outline(0), outline(HEIGHT)
    for i in range(8):
        j = (i + 1) % 8
        a, b, up = low[i], low[j], Vector((0, 0, 1))
        inside = Vector((0, 0, HEIGHT / 2))
        mesh.face([a, b, high[j], high[i]], wall, inside)
        along = (b - a).normalized()
        inward = Vector((-along.y, along.x, 0))
        length = (b - a).length
        mesh.box(a, along * length, inward * .06, up * .22, base)
        mesh.box(a + up * (HEIGHT - .16), along * length, inward * .06, up * .16, base)
        # Shallow bevelled panels, the low-poly stand-in for wall cladding.
        count = max(2, round(length / 1.15))
        step = length / count
        for k in range(count):
            for bottom, top in ((.34, 2.62), (2.74, HEIGHT - .28)):
                left, right = k * step + .06, (k + 1) * step - .06
                outer = [a + along * s + up * h for s, h in
                         ((left, bottom), (right, bottom), (right, top), (left, top))]
                front = [a + along * s + up * h + inward * .05 for s, h in
                         ((left + .07, bottom + .07), (right - .07, bottom + .07),
                          (right - .07, top - .07), (left + .07, top - .07))]
                mesh.face(front, panel, inside)
                for m in range(4):
                    n = (m + 1) % 4
                    mesh.face([outer[m], outer[n], front[n], front[m]], panel, inside)
    return mesh


def ceiling():
    plain = material("ceiling_navy", "#0e1733", .9)
    beam = material("ceiling_beam", "#090d1a", .7)
    mesh, down = MeshBuilder(), Vector((0, 0, -99))
    rim, top = ring(OCULUS, HEIGHT, SIDES), ring(OCULUS, HEIGHT + OCULUS_DEPTH, SIDES)
    fill_to_walls(mesh, rim, lambda i: plain, down)
    mesh.face(top, plain, down)
    for i in range(SIDES):
        j = (i + 1) % SIDES
        mesh.face([rim[i], rim[j], top[j], top[i]], beam, Vector((0, 0, HEIGHT)))
    for i in range(8):
        angle = math.tau * (i + .5) / 8
        out = Vector((math.cos(angle), math.sin(angle), 0))
        side = Vector((-out.y, out.x, 0)) * .09
        start = out * (OCULUS + .12) + Vector((0, 0, HEIGHT - .14))
        reach = to_outline(out).length - .02 - start.xy.length
        mesh.box(start - side, out * reach, side * 2, Vector((0, 0, .14)), beam)
    return mesh


def ring_light():
    """The glowing strip on the rim of the ceiling recess."""
    glow = material("ring_light_glow", "#ffbd7a", .5, glow=6)
    mesh = MeshBuilder()
    loops = [ring(r, z, SIDES) for r, z in (
        (OCULUS + .06, HEIGHT - .05), (OCULUS - .02, HEIGHT - .05),
        (OCULUS - .02, HEIGHT + .01), (OCULUS + .06, HEIGHT + .01))]
    for i in range(SIDES):
        j = (i + 1) % SIDES
        core = (loops[0][i] + loops[0][j] + loops[2][i] + loops[2][j]) / 4
        for m in range(3):
            quad = [loops[m][i], loops[m][j], loops[m + 1][j], loops[m + 1][i]]
            mesh.face(quad, glow, sum(quad, Vector()) / 2 - core)
        m = 3
        quad = [loops[3][i], loops[3][j], loops[0][j], loops[0][i]]
        mesh.face(quad, glow, sum(quad, Vector()) / 2 - core)
    return mesh


def build():
    room = empty("lab_room")
    floor().build("lab_floor", room)
    walls().build("lab_walls", room)
    ceiling().build("lab_ceiling", room)
    ring_light().build("ceiling_ring_light", room)
    return room
