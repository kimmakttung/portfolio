"""gallery_hall: a wide, ten-metre-high exhibition hall behind the lab's entrance.

Five large pictures hang in the air at different heights and angles; eight small
ones stand in an arc in front of the glass end wall and the night city. Every
picture is its own quad with its own material (`gallery_image_01`..`05`,
`activity_image_01`..`08`) and UVs of exactly 0..1, so the site can swap it.
lab3d/js/path.js repeats PICTURES to place the camera: change both together.
"""
import math
from mathutils import Matrix, Vector
from common import MeshBuilder, empty, material, ring
from lab_room import DOOR_HEIGHT, DOOR_WIDTH, HALF_DEPTH, bronze, oak

HALF, HIGH = 12.0, 10.0
START, END = -HALF_DEPTH - .25, -56.0
# x, height of the centre, distance from the table, direction faced (x, back to the lab)
PICTURES = [(-5.5, 3.0, 15.0, (.55, .83)), (6.2, 4.6, 21.0, (-.60, .80)), (-5.8, 2.7, 27.5, (.75, .66)),
            (5.6, 5.4, 33.0, (-.45, .89)), (-4.2, 3.4, 39.0, (.35, .94))]
ARC_CENTRE, ARC_RADIUS = Vector((1.0, -43.0, 0)), 7.5
RINGS = [((-1.2, -18.8, 4.2), 2.7, 12, -24), ((-1.0, -30.0, 4.6), 2.7, -10, -22)]    # centre, radius, tilts
WIDE, TALL = 6.4, 3.6
SMALL_WIDE, SMALL_TALL = 2.5, 2.5 * 9 / 16
MODULE = 3.5
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def cove():
    return material("cove_light_glow", "#ffc48a", .5, glow=2.2)


def line_light():
    return material("ring_light_glow", "#ffd2a3", .5, glow=5)


def floor():
    marble = material("marble_floor", "#141314", .16, texture="marble_floor.jpg", metres=4.8)
    red = material("rug_red_line", "#8e1a22", .9)
    mesh, line = MeshBuilder(), MeshBuilder()
    mesh.face([(-HALF, END, 0), (HALF, END, 0), (HALF, START, 0), (-HALF, START, 0)], marble, Z * 99)
    half = DOOR_WIDTH / 2
    mesh.face([(-half, START, 0), (half, START, 0), (half, -HALF_DEPTH, 0), (-half, -HALF_DEPTH, 0)],
              marble, Z * 99)
    # The rug's red line leaves the lab and sweeps through the hall between the pictures.
    points = [Vector((2.4 * math.sin((y + HALF_DEPTH) * -.165), y, .005))
              for y in (-HALF_DEPTH + .1 - k * .75 for k in range(60))]
    for a, b in zip(points, points[1:]):
        line.face([a - X * .04, a + X * .04, b + X * .04, b - X * .04], red, Z * 99)
    return mesh, line


def walls():
    marble = material("marble_wall", "#141314", .22, texture="marble_wall.jpg", metres=4.2)
    mesh = MeshBuilder()
    length = START - END
    count = round(length / MODULE)
    step = length / count
    for sign in (-1, 1):
        inside = Vector((0, (START + END) / 2, 4))
        for k in range(count):
            y = END + k * step
            if k % 2:
                mesh.box((sign * (HALF - .10), y + .01, .10), X * sign * .10, Y * (step - .02),
                         Z * (HIGH - .10), marble, (y, 0))
                continue
            for n in range(4):          # oak fins, every second one standing forward
                deep = .16 if n % 2 else .06
                mesh.box((sign * (HALF - deep), y + n * step / 4 + .012, .10), X * sign * deep,
                         Y * (step / 4 - .024), Z * (HIGH - .10), oak(), ((k + n) * .37, 0))
        mesh.face([(sign * HALF, START, 0), (sign * HALF, END, 0), (sign * HALF, END, HIGH),
                   (sign * HALF, START, HIGH)], material("shadow_gap", "#080707", .9), inside)
    half = DOOR_WIDTH / 2
    for x, wide, low, high in ((-HALF, HALF - half, 0, HIGH), (half, HALF - half, 0, HIGH),
                               (-half, DOOR_WIDTH, DOOR_HEIGHT, HIGH)):
        mesh.face([(x, START, low), (x + wide, START, low), (x + wide, START, high), (x, START, high)],
                  marble, (0, END, 2))
    return mesh


def doorway():
    """Bronze lining of the opening between the lab and the hall."""
    mesh, half = MeshBuilder(), DOOR_WIDTH / 2
    deep = START - .03, -HALF_DEPTH + .07
    run = Y * (deep[1] - deep[0])
    for x in (-half, half - .05):
        mesh.box((x, deep[0], 0), X * .05, run, Z * DOOR_HEIGHT, bronze())
    mesh.box((-half, deep[0], DOOR_HEIGHT - .05), X * DOOR_WIDTH, run, Z * .05, bronze())
    return mesh


def end_window():
    frame, pane = MeshBuilder(), MeshBuilder()
    panes = 8
    for k in range(panes + 1):
        x = -HALF + k * 2 * HALF / panes
        frame.box((x - .04, END, 0), X * .08, Y * .16, Z * HIGH, bronze())
    for z, tall in ((0, .06), (HIGH - .35, .35)):
        frame.box((-HALF, END, z), X * 2 * HALF, Y * .16, Z * tall, bronze())
    pane.face([(-HALF, END, 0), (HALF, END, 0), (HALF, END, HIGH), (-HALF, END, HIGH)],
              material("window_glass", "#0b0d12", .04, alpha=.10), (0, 0, 2))
    return frame, pane


def ceiling():
    plaster = material("ceiling_plaster", "#2b2725", .95)
    slab = material("ceiling_slab", "#151312", .95)
    mesh = MeshBuilder()
    mesh.face([(-HALF, START, HIGH), (HALF, START, HIGH), (HALF, END, HIGH), (-HALF, END, HIGH)], slab, Z * -99)
    for x, wide in ((-HALF + .4, 7.2), (-4.0, 8.0), (HALF - 7.6, 7.2)):     # three long sails
        mesh.box((x, END + .5, HIGH - .28), X * wide, Y * (START - END - 1.0), Z * .08, plaster)
    return mesh


def lights():
    """Coves, tall portals of light every seven metres, and glowing podium rims."""
    mesh = MeshBuilder()
    length = START - END
    for sign in (-1, 1):
        mesh.box((sign * (HALF - .22) - .015, END + .2, HIGH - .20), X * .03, Y * (length - .4), Z * .03, cove())
        mesh.box((sign * (HALF - .19) - .008, END + .1, .04), X * .016, Y * (length - .2), Z * .025, cove())
        mesh.box((sign * 4.2 - .02, END + .6, HIGH - .24), X * .04, Y * (length - 1.2), Z * .03, cove())
    for k in range(6):
        y, t = -13.0 - 7 * k, .035
        for sign in (-1, 1):
            mesh.box((sign * (HALF - .20) - t / 2, y - t / 2, .06), X * t, Y * t, Z * (HIGH - .40), line_light())
        mesh.box((-HALF + .20, y - t / 2, HIGH - .34), X * (HALF - .20) * 2, Y * t, Z * t, line_light())
    for x, _, far, _ in PICTURES:
        low, high = ring(2.32, .02, 48), ring(2.32, .05, 48)
        at = Vector((x, -far, 0))
        for i in range(48):
            j = (i + 1) % 48
            mesh.face([at + low[i], at + low[j], at + high[j], at + high[i]], cove(), at + low[i] * 9)
    return mesh


def light_rings():
    """Two tilted circles of light hanging in the hall; the camera flies through them."""
    mesh = MeshBuilder()
    for centre, radius, tilt, turn in RINGS:
        pose = Matrix.Translation(centre) @ Matrix.Rotation(math.radians(turn), 4, "Z") \
            @ Matrix.Rotation(math.radians(90 + tilt), 4, "X")
        loops = [ring(radius + dr, dz, 72) for dr, dz in ((0, -.03), (.05, -.03), (.05, .03), (0, .03))]
        loops = [[pose @ p for p in loop] for loop in loops]
        middle = pose @ Vector((0, 0, 0))
        for i in range(72):
            j = (i + 1) % 72
            core = middle + (loops[0][i] + loops[2][i] - middle * 2) / 2
            for m in range(4):
                n = (m + 1) % 4
                quad = [loops[m][i], loops[m][j], loops[n][j], loops[n][i]]
                mesh.face(quad, line_light(), core + (sum(quad, Vector()) / 4 - core) * 9)
    return mesh


def furniture():
    leather = material("bench_leather", "#54382a", .6)
    marble = material("marble_wall", "#141314", .22, texture="marble_wall.jpg", metres=4.2)
    mesh = MeshBuilder()
    for x, y, turn in ((8.6, -11.5, 90), (-8.8, -21.5, 70), (8.8, -28.0, 100), (6.8, -42.0, 60), (-7.8, -45.0, 120)):
        across = Vector((math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0))
        side = Vector((-across.y, across.x, 0))
        start = Vector((x, y, 0)) - across * 1.3 - side * .32
        mesh.box(start + Z * .10, across * 2.6, side * .64, Z * .18, oak())
        for k in range(2):
            mesh.box(start + across * (k * 1.305) - side * .03 + Z * .28, across * 1.295, side * .70, Z * .13, leather)
    for x, _, far, _ in PICTURES:       # a low round podium under each picture
        at = Vector((x, -far, 0))
        low, high = ring(2.4, .06, 48), ring(2.4, .13, 48)
        mesh.face([at + p for p in high], marble, Z * 99)
        for i in range(48):
            j = (i + 1) % 48
            mesh.face([at + low[i], at + low[j], at + high[j], at + high[i]], marble, at + low[i] * 9)
    return mesh


def display(centre, right, out, wide, tall, picture):
    """One framed picture: surface, bronze frame and the light behind it."""
    def at(x, y, depth):
        return centre + right * x + Z * y + out * depth
    w, h, edge = wide / 2, tall / 2, .014
    image, frame, halo = MeshBuilder(), MeshBuilder(), MeshBuilder()
    front = centre + out * 9
    image.face([at(x, y, .096) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))], picture, front,
               uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    a, b = w + edge, h + edge
    frame.box(at(-a, -b, .02), right * a * 2, Z * b * 2, out * .072, bronze())
    for x, y, along, up in ((-a, -b, right * a * 2, Z * edge), (-a, h, right * a * 2, Z * edge),
                            (-a, -h, right * edge, Z * tall), (w, -h, right * edge, Z * tall)):
        frame.box(at(x, y, .07), along, up, out * .03, bronze())
    strip = line_light()
    # A hairline of light around the back edge, seen from the front and from behind.
    for x, y, along, up in ((-a - .03, -b - .03, right * (a + .03) * 2, Z * .02), (-a - .03, b + .01, right * (a + .03) * 2, Z * .02),
                            (-a - .03, -b - .03, right * .02, Z * (b + .03) * 2), (a + .01, -b - .03, right * .02, Z * (b + .03) * 2)):
        halo.box(at(x, y, .035), along, up, out * .02, strip)
    cord = material("cable_black", "#0a0909", .7)
    for x in (-w * .8, w * .8):         # hung from the ceiling on two thin cables
        frame.box(at(x, b, .05), right * .008, out * .008, Z * (HIGH - centre.z - b), cord)
    return image, frame, halo


def build():
    hall = empty("gallery_hall")
    ground, line = floor()
    ground.build("hall_floor", hall)
    line.build("hall_red_line", hall)
    window, glass = end_window()
    window.build("hall_window", hall)
    glass.build("hall_window_glass", hall)
    for name, make in (("hall_walls", walls), ("hall_doorway", doorway), ("hall_ceiling", ceiling),
                       ("hall_lights", lights), ("hall_light_rings", light_rings),
                       ("hall_furniture", furniture)):
        make().build(name, hall)
    pieces = []
    for k, (x, height, far, (nx, ny)) in enumerate(PICTURES, 1):
        out = Vector((nx, ny, 0)).normalized()
        pieces.append((f"gallery_{k:02}", Vector((x, -far, height)), out, WIDE, TALL, f"gallery_image_{k:02}"))
    for k in range(8):                  # two rows on the arc, the upper row shifted half a step
        row, column = k // 4, k % 4
        turn = math.radians((1.5 - column) * 25 + (0 if row else 6) - 3)
        spot = ARC_CENTRE + Vector((math.sin(turn), -math.cos(turn), 0)) * (ARC_RADIUS + (.0 if row else .5))
        out = (ARC_CENTRE - spot).normalized()
        pieces.append((f"activity_{k + 1:02}", spot + Z * (1.95 if row else 3.75), out, SMALL_WIDE, SMALL_TALL,
                       f"activity_image_{k + 1:02}"))
    for name, centre, out, wide, tall, picture in pieces:
        right = Vector((-out.y, out.x, 0))      # the viewer's right when facing the picture
        mat = material(picture, "#000000", .95, glow=.9, texture="gallery_empty.jpg")
        image, frame, halo = display(centre, right, out, wide, tall, mat)
        group = empty(name, hall)
        image.build(f"{name}_surface", group)
        frame.build(f"{name}_frame", group)
        halo.build(f"{name}_halo", group)
    return hall
