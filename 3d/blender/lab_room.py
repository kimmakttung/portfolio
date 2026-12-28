"""lab_room: a high-rise penthouse that is both a research room and a home.

Restrained palette: smoked oak, black marble, bronze, glass, and one red line.
The back of the octagon is glass and looks out over the city at night.
"""
import math
import random
from mathutils import Vector
from common import MeshBuilder, TABLE_DIAMETER, empty, material, ring

HALF_WIDTH, HALF_DEPTH, HEIGHT = 7.0, 6.0, 5.0
CORNER = 2.2                    # how far each corner is cut off
SIDES = 96
OCULUS, OCULUS_DEPTH = 3.4, .4  # round recess in the ceiling, above the table
DOOR_WIDTH, DOOR_HEIGHT = 5.76, 4.2     # opening to gallery_hall, six wall panels wide
COVE = .22                      # lit gap between the ceiling panel and the walls
UP = Vector((0, 0, 1))
# Walls run counter-clockwise from the right-hand one.
RIGHT, BACK_RIGHT, BACK, BACK_LEFT, LEFT, FRONT_LEFT, FRONT, FRONT_RIGHT = range(8)
GLASS = (BACK_RIGHT, BACK, BACK_LEFT)


def oak():
    return material("smoked_oak", "#3a2a20", .55, texture="smoked_oak.jpg", metres=2.4)


def bronze():
    return material("dark_bronze", "#4a3a2c", .35, .9)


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


def side(i):
    """Start, direction along, direction inwards and length of wall i."""
    a, b = outline(0)[i], outline(0)[(i + 1) % 8]
    along = (b - a).normalized()
    return a, along, Vector((-along.y, along.x, 0)), (b - a).length


def floor():
    marble = material("marble_floor", "#141314", .16, texture="marble_floor.jpg", metres=4.8)
    mesh = MeshBuilder()
    mesh.face(outline(0), marble, UP * 99)
    return mesh


def rug():
    """Marks the round table's place and carries the single red line."""
    wool = material("rug_wool", "#3b3633", 1)
    red = material("rug_red_line", "#8e1a22", .9)
    mesh, top = MeshBuilder(), .018
    edge = TABLE_DIAMETER / 2 + .85
    loops = [ring(edge, 0, SIDES), ring(edge, top, SIDES), ring(edge - .13, top, SIDES),
             ring(edge - .16, top, SIDES)]
    mesh.face(loops[3], wool, UP * 99)
    for i in range(SIDES):
        j = (i + 1) % SIDES
        for band, mat in enumerate((wool, wool, red)):
            quad = [loops[band][i], loops[band][j], loops[band + 1][j], loops[band + 1][i]]
            mesh.face(quad, mat, quad[0] * 3 if band == 0 else UP * 99)
    return mesh


def walls():
    """Tall flush panels with shadow gaps; the right wall is one marble slab."""
    gap = material("shadow_gap", "#080707", .9)
    marble = material("marble_wall", "#141314", .22, texture="marble_wall.jpg", metres=4.2)
    mesh, inside = MeshBuilder(), UP * HEIGHT / 2
    for i in range(8):
        if i in GLASS:
            continue
        a, along, inward, length = side(i)
        if i == FRONT:                  # leave the doorway open
            side_run = (length - DOOR_WIDTH) / 2
            parts = ((0, side_run, 0), (side_run, side_run + DOOR_WIDTH, DOOR_HEIGHT),
                     (side_run + DOOR_WIDTH, length, 0))
        else:
            parts = ((0, length, 0),)
        for low, high, base in parts:
            mesh.face([a + along * low + UP * base, a + along * high + UP * base,
                       a + along * high + UP * HEIGHT, a + along * low + UP * HEIGHT], gap, inside)
        count = 3 if i == RIGHT else max(2, round(length / .95))
        step = length / count
        for k in range(count):
            base = DOOR_HEIGHT if i == FRONT and 2 <= k <= 7 else .10
            start = a + along * (k * step + .006) + UP * base
            mat, shift = (marble, (0, 0)) if i == RIGHT else (oak(), (k * .37, 0))
            wide, tall = along * (step - .012), UP * (HEIGHT - base)
            back = [start, start + wide, start + wide + tall, start + tall]
            front = [p + inward * .04 for p in back]
            mesh.face(front, mat, inside, shift)
            for m in range(4):      # edges only: no back, so the room stays open from outside
                n = (m + 1) % 4
                middle = start + (wide + tall) / 2
                mesh.face([back[m], back[n], front[n], front[m]], mat,
                          middle + (back[m] + back[n] - middle * 2) * 9, shift)
    return mesh


def windows():
    """Floor-to-ceiling glazing: slim bronze frames, no horizontal bars."""
    mesh = MeshBuilder()
    for i in GLASS:
        a, along, inward, length = side(i)
        panes = 5 if i == BACK else 2
        for k in range(panes + 1):
            thick = .05 if 0 < k < panes else .08
            mesh.box(a + along * (k * length / panes - thick / 2) - inward * .06,
                     along * thick, inward * .12, UP * HEIGHT, bronze())
        mesh.box(a - inward * .06, along * length, inward * .12, UP * .05, bronze())
        mesh.box(a - inward * .06 + UP * (HEIGHT - .30), along * length, inward * .12,
                 UP * .30, bronze())
    return mesh


def window_glass():
    glass = material("window_glass", "#0b0d12", .04, alpha=.10)
    mesh = MeshBuilder()
    for i in GLASS:
        a, along, _, length = side(i)
        b = a + along * length
        mesh.face([a, b, b + UP * HEIGHT, a + UP * HEIGHT], glass, UP * HEIGHT / 2)
    return mesh


def curtains():
    """Gathered linen at both ends of the glazing."""
    linen = material("curtain_linen", "#6a6058", .95, two_sided=True)
    mesh = MeshBuilder()
    for i, from_end in ((BACK_RIGHT, False), (BACK_LEFT, True)):
        a, along, inward, length = side(i)
        folds, width = 22, 1.0
        line = []
        for k in range(folds + 1):
            s = k * width / folds + .05
            line.append(a + along * (length - s if from_end else s) +
                        inward * (.14 + (.09 if k % 2 else 0)))
        for p, q in zip(line, line[1:]):
            mesh.face([p + UP * .02, q + UP * .02, q + UP * (HEIGHT - .12), p + UP * (HEIGHT - .12)],
                      linen, UP * 2)
    return mesh


def window_bench():
    """A low upholstered bench under the skyline, the homely note."""
    leather = material("bench_leather", "#54382a", .6)
    mesh = MeshBuilder()
    a, along, inward, length = side(BACK)
    start, run = a + along * .5 + inward * .24, length - 1.0
    mesh.box(start + UP * .08, along * run, inward * .68, UP * .22, oak())
    pads = 5
    for k in range(pads):
        mesh.box(start + along * (k * run / pads + .008) + UP * .30, along * (run / pads - .016),
                 inward * .70, UP * .14, leather)
    return mesh


def ceiling():
    plaster = material("ceiling_plaster", "#2b2725", .95)
    slab = material("ceiling_slab", "#151312", .95)
    mesh, down = MeshBuilder(), UP * -99
    mesh.face(outline(HEIGHT), slab, down)
    edge = outline(HEIGHT - .12, COVE)
    rim = ring(OCULUS, HEIGHT - .12, SIDES)
    # The panel's corners join the band so its edge follows the walls exactly.
    for i, a in enumerate(rim):
        b = rim[(i + 1) % SIDES]
        between = [c for c in edge
                   if a.xy.angle(c.xy) < .5 and a.xy.angle_signed(c.xy) < -1e-6
                   and c.xy.angle_signed(b.xy) < -1e-6]
        mesh.face([a, to_outline(a, COVE), *between, to_outline(b, COVE), b], plaster, down)
        top = [p + UP * OCULUS_DEPTH for p in (a, b)]
        mesh.face([a, b, top[1], top[0]], plaster, UP * HEIGHT)
    for i in range(8):
        a, b = edge[i], edge[(i + 1) % 8]
        mesh.face([a, b, b + UP * .12, a + UP * .12], plaster, (a + b) * 2)
    mesh.face(ring(OCULUS, HEIGHT - .12 + OCULUS_DEPTH, SIDES), plaster, down)
    return mesh


def cove_light():
    """Hidden warm strips: around the ceiling panel and along the wall base."""
    glow = material("cove_light_glow", "#ffc48a", .5, glow=2.2)
    mesh = MeshBuilder()
    for i in range(8):
        a, along, inward, length = side(i)
        start = a + along * .1 + inward * (COVE + .03) + UP * (HEIGHT - .05)
        mesh.box(start, along * (length - .2), inward * .03, UP * .03, glow)
        if i == FRONT:
            run = (length - DOOR_WIDTH) / 2
            for low in (.05, length - run + .05):
                mesh.box(a + along * low + inward * .012 + UP * .05, along * (run - .1),
                         inward * .012, UP * .02, glow)
        elif i not in GLASS:
            mesh.box(a + along * .05 + inward * .012 + UP * .05, along * (length - .1),
                     inward * .012, UP * .02, glow)
    return mesh


def ring_light():
    """A hairline of light inside the round recess above the table."""
    glow = material("ring_light_glow", "#ffd2a3", .5, glow=5)
    mesh = MeshBuilder()
    low = HEIGHT - .12
    loops = [ring(OCULUS - .002, low + .02, SIDES), ring(OCULUS - .02, low + .02, SIDES),
             ring(OCULUS - .02, low + .045, SIDES), ring(OCULUS - .002, low + .045, SIDES)]
    for i in range(SIDES):
        j = (i + 1) % SIDES
        for m, toward in ((0, UP * -99), (1, UP * low), (2, UP * 99)):
            mesh.face([loops[m][i], loops[m][j], loops[m + 1][j], loops[m + 1][i]], glow, toward)
    return mesh


def city():
    """Low-poly towers far below and around, seen only through the glazing."""
    facade = material("city_facade", "#000000", 1, glow=1.0, texture="night_facade.jpg", metres=38)
    roof = material("city_roof", "#0b0c10", 1)
    beacon = material("city_beacon_red", "#ff2a2a", 1, glow=6)
    pick, mesh = random.Random(11), MeshBuilder()
    for distance, count, low, high in ((80, 17, -44, -22), (130, 37, -42, -12),
                                       (190, 58, -32, 4), (250, 80, -24, 22)):
        for k in range(count):
            angle = math.radians(-15 + 360 * (k + pick.uniform(.2, .8)) / count)
            far = distance * pick.uniform(.9, 1.15)
            if math.sin(angle) < -.26:      # leave room for gallery_hall on the entrance side
                far += 45
            wide, deep = pick.uniform(11, 22), pick.uniform(11, 22)
            turn = pick.uniform(-.3, .3)
            x = Vector((math.cos(turn), math.sin(turn), 0)) * wide
            y = Vector((-math.sin(turn), math.cos(turn), 0)) * deep
            top = pick.uniform(low, high)
            base = Vector((math.cos(angle) * far, math.sin(angle) * far, 0)) - (x + y) / 2
            corners = [base, base + x, base + x + y, base + y]
            shift = (pick.uniform(0, 38), pick.uniform(0, 38))
            middle = base + (x + y) / 2
            for m in range(4):
                a, b = corners[m], corners[(m + 1) % 4]
                out = (a + b) / 2 - middle
                if out.dot((a + b) / 2) < 0:    # only sides that face the room
                    mesh.face([a - UP * 90, b - UP * 90, b + UP * top, a + UP * top], facade,
                              (a + b) / 2 + out * 9, shift)
            mesh.face([c + UP * top for c in corners], roof, UP * 9999)
            if top > 14:
                mesh.box(middle + UP * top, (.5, 0, 0), (0, .5, 0), UP * 1.2, beacon)
    return mesh


def sky():
    night = material("night_sky", "#000000", 1, glow=1.0, texture="night_sky.jpg")
    mesh, steps, radius = MeshBuilder(), 48, 340
    for k in range(steps):
        a, b = (Vector((math.cos(t), math.sin(t), 0)) * radius for t in
                (math.radians(360 * n / steps) for n in (k, k + 1)))
        mesh.face([a - UP * 90, b - UP * 90, b + UP * 160, a + UP * 160], night, Vector((0, 0, 0)),
                  uvs=[(0, .002), (1, .002), (1, .998), (0, .998)])
    return mesh


def build():
    room = empty("lab_room")
    for name, make in (
            ("lab_floor", floor), ("lab_rug", rug), ("lab_walls", walls), ("lab_ceiling", ceiling),
            ("lab_windows", windows), ("window_glass", window_glass), ("curtains", curtains),
            ("window_bench", window_bench), ("cove_light", cove_light),
            ("ceiling_ring_light", ring_light), ("city_skyline", city), ("night_sky", sky)):
        make().build(name, room)
    return room
