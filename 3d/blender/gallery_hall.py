"""gallery_hall: a long exhibition corridor behind the lab's entrance.

Five large displays hang left and right in turn, eight small ones fill the end
wall. Every picture is its own quad with its own material (`gallery_image_01`..`05`,
`activity_image_01`..`08`) and UVs of exactly 0..1, so the site can swap it.
"""
from mathutils import Vector
from common import MeshBuilder, empty, material
from lab_room import DOOR_HEIGHT, DOOR_WIDTH, HALF_DEPTH, bronze, oak

HALF, HIGH = 3.6, 4.4
START, END = -HALF_DEPTH - .25, -29.6
BAY = 3.9
BAYS = [(-1 if k % 2 == 0 else 1, -9.4 - BAY * k) for k in range(5)]    # side, y
WIDE, TALL, MIDDLE = 3.4, 3.4 * 9 / 16, 2.0
SMALL_WIDE, SMALL_TALL = 1.36, 1.36 * 9 / 16
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def glow():
    return material("cove_light_glow", "#ffc48a", .5, glow=2.2)


def floor():
    marble = material("marble_floor", "#141314", .16, texture="marble_floor.jpg", metres=4.8)
    red = material("rug_red_line", "#8e1a22", .9)
    mesh, line = MeshBuilder(), MeshBuilder()
    mesh.face([(-HALF, END, 0), (HALF, END, 0), (HALF, START, 0), (-HALF, START, 0)], marble, Z * 99)
    half = DOOR_WIDTH / 2
    mesh.face([(-half, START, 0), (half, START, 0), (half, -HALF_DEPTH, 0), (-half, -HALF_DEPTH, 0)],
              marble, Z * 99)
    # The rug's red line leaves the lab and runs down both sides of the hall.
    for x in (-1.72, 1.68):
        line.face([(x, END + .5, .004), (x + .04, END + .5, .004), (x + .04, -HALF_DEPTH + .1, .004),
                   (x, -HALF_DEPTH + .1, .004)], red, Z * 99)
    return mesh, line


def walls():
    gap = material("shadow_gap", "#080707", .9)
    marble = material("marble_wall", "#141314", .22, texture="marble_wall.jpg", metres=4.2)
    mesh = MeshBuilder()
    for sign in (-1, 1):
        wall = sign * HALF
        mesh.face([(wall, START, 0), (wall, END, 0), (wall, END, HIGH), (wall, START, HIGH)],
                  gap, (0, (START + END) / 2, 2))
        slabs = [(y - 2.1, y + 2.1) for s, y in BAYS if s == sign]
        y = START
        edges = []                      # oak runs between the marble slabs
        for low, high in slabs:
            edges.append((high, y))
            y = low
        edges.append((END, y))
        for low, high in edges:
            count = max(1, round((high - low) / .8))
            step = (high - low) / count
            for k in range(count):
                mesh.box((wall - sign * .04, low + k * step + .006, .10), X * sign * .035,
                         Y * (step - .012), Z * (HIGH - .10), oak(), (k * .37, 0))
        for low, high in slabs:
            mesh.box((wall - sign * .07, low + .01, .10), X * sign * .065, Y * (high - low - .02),
                     Z * (HIGH - .10), marble, (low, 0))
    # End wall in marble, entrance wall in oak around the opening.
    mesh.face([(-HALF, END, 0), (HALF, END, 0), (HALF, END, HIGH), (-HALF, END, HIGH)], marble, (0, 0, 2))
    half = DOOR_WIDTH / 2
    for x, wide, low, high in ((-HALF, HALF - half, 0, HIGH), (half, HALF - half, 0, HIGH),
                               (-half, DOOR_WIDTH, DOOR_HEIGHT, HIGH)):
        mesh.face([(x, START, low), (x + wide, START, low), (x + wide, START, high), (x, START, high)],
                  oak(), (0, END, 2))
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


def ceiling():
    plaster = material("ceiling_plaster", "#2b2725", .95)
    slab = material("ceiling_slab", "#151312", .95)
    mesh = MeshBuilder()
    mesh.face([(-HALF, START, HIGH), (HALF, START, HIGH), (HALF, END, HIGH), (-HALF, END, HIGH)], slab, Z * -99)
    inset = .22
    mesh.box((-HALF + inset, END + inset, HIGH - .12), X * (HALF - inset) * 2,
             Y * (START - END - inset * 2), Z * .06, plaster)
    return mesh


def lights():
    """Coves along both walls and thin portals of light between the bays."""
    mesh = MeshBuilder()
    for sign in (-1, 1):
        mesh.box((sign * (HALF - .25) - .015, END + .2, HIGH - .05), X * .03, Y * (START - END - .4), Z * .03, glow())
        mesh.box((sign * (HALF - .09) - .006, END + .1, .05), X * .012, Y * (START - END - .2), Z * .02, glow())
    line = material("ring_light_glow", "#ffd2a3", .5, glow=5)
    for k in range(6):
        y = -9.4 + BAY / 2 - BAY * k
        for sign in (-1, 1):
            mesh.box((sign * (HALF - .085) - .006, y - .006, .12), X * .012, Y * .012, Z * (HIGH - .26), line)
        mesh.box((-HALF + .09, y - .006, HIGH - .135), X * (HALF - .09) * 2, Y * .012, Z * .012, line)
    return mesh


def benches():
    leather = material("bench_leather", "#54382a", .6)
    mesh = MeshBuilder()
    for y in (-13.3, -21.1):
        mesh.box((-.30, y - 1.1, .10), X * .60, Y * 2.2, Z * .18, oak())
        for k in range(2):
            mesh.box((-.33, y - 1.13 + k * 1.135, .28), X * .66, Y * 1.125, Z * .13, leather)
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
    frame.box(at(-a, -b, .07), right * a * 2, Z * b * 2, out * .022, bronze())
    for x, y, along, up in ((-a, -b, right * a * 2, Z * edge), (-a, h, right * a * 2, Z * edge),
                            (-a, -h, right * edge, Z * tall), (w, -h, right * edge, Z * tall)):
        frame.box(at(x, y, .07), along, up, out * .03, bronze())
    strip = material("screen_halo_glow", "#ffc48a", .5, glow=30)
    for x, y, along, up in ((-w + .03, -h + .02, right * (wide - .06), Z * .02),
                            (-w + .03, h - .04, right * (wide - .06), Z * .02)):
        halo.box(at(x, y, .045), along, up, out * .01, strip)
    return image, frame, halo


def build():
    hall = empty("gallery_hall")
    ground, line = floor()
    ground.build("hall_floor", hall)
    line.build("hall_red_line", hall)
    for name, make in (("hall_walls", walls), ("hall_doorway", doorway), ("hall_ceiling", ceiling),
                       ("hall_lights", lights), ("hall_benches", benches)):
        make().build(name, hall)
    pieces = []
    for k, (sign, y) in enumerate(BAYS, 1):
        # `right` is the viewer's right when facing the wall.
        pieces.append((f"gallery_{k:02}", Vector((sign * (HALF - .07), y, MIDDLE)), Y * -sign, X * -sign,
                       WIDE, TALL, f"gallery_image_{k:02}"))
    for k in range(8):
        x, z = (k % 4 - 1.5) * 1.62, 2.62 - (k // 4) * 1.02
        pieces.append((f"activity_{k + 1:02}", Vector((-x, END, z)), X * -1, Y, SMALL_WIDE, SMALL_TALL,
                       f"activity_image_{k + 1:02}"))
    for name, centre, right, out, wide, tall, picture in pieces:
        mat = material(picture, "#000000", .95, glow=.9, texture="gallery_empty.jpg")
        image, frame, halo = display(centre, right, out, wide, tall, mat)
        group = empty(name, hall)
        image.build(f"{name}_surface", group)
        frame.build(f"{name}_frame", group)
        halo.build(f"{name}_halo", group)
    return hall
