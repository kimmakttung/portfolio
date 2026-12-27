"""round_table: a console whose rim is the portfolio's menu.

Five screens (`table_panel_01`..`05`) slope towards whoever walks around it,
one for each section of the site, in the order the camera reaches them. Each has its own
material and 0..1 UVs, so the site can light, swap or click them one by one.
The hologram projector sits in the well at the centre.
"""
import math
from mathutils import Vector
from common import MeshBuilder, TABLE_DIAMETER, empty, material, ring

RUG_TOP = .018
SIDES = 128
FLUTES, PER_FLUTE = 72, 6
UP = Vector((0, 0, 1))
RADIUS = TABLE_DIAMETER / 2
# The screens lie on this slope: (radius, height) at its outer and inner edge.
LOW, HIGH = (RADIUS - .035, .775), (1.42, 1.13)
WELL, WELL_FLOOR = 1.16, .94            # where the projector sits
PANELS, PANEL_SPAN = 5, math.radians(63)
FIRST = -math.pi / 2                    # the first screen faces the front


def lathe(mesh, profile, mat_for, loop=ring, sides=SIDES):
    """Spin (radius, z) pairs, listed bottom to top, into an outward surface."""
    loops = [loop(r, z, sides) for r, z in profile]
    for band, (low, high) in enumerate(zip(loops, loops[1:])):
        (r0, z0), (r1, z1) = profile[band], profile[band + 1]
        for i in range(sides):
            j = (i + 1) % sides
            quad = [low[i], low[j], high[j], high[i]]
            middle = sum(quad, Vector()) / 4
            out = Vector((middle.x, middle.y, 0)).normalized()
            normal = out * (z1 - z0) - UP * (r1 - r0)
            mesh.face(quad, mat_for(band), middle + normal * 99)
    return loops


def fluted(radius, z, sides):
    """A ring with rounded hollows between narrow ridges."""
    points = []
    for i, p in enumerate(ring(radius, z, sides)):
        depth = 1 - .035 * math.sin(math.pi * (i % PER_FLUTE) / PER_FLUTE) ** .8
        points.append(Vector((p.x * depth, p.y * depth, z)))
    return points


def metal():
    return material("table_metal", "#a39a8e", .28, .95)


def table_top():
    """Black marble slope and crown, held between slim metal edges."""
    marble = material("table_marble", "#141314", .1, texture="marble_table.jpg", metres=3.3)
    mesh, r, middle, nose = MeshBuilder(), RADIUS - .024, .752, .024
    profile = [(1.86, .64), (r - .10, .705), (r, middle - nose)]
    profile += [(r + nose * math.sin(math.pi * k / 8), middle - nose * math.cos(math.pi * k / 8))
                for k in range(1, 9)]
    rim = len(profile)
    profile += [LOW, HIGH, (1.40, 1.142), (1.385, 1.146), (1.375, 1.146), (1.25, 1.146),
                (1.235, 1.142), (1.225, 1.13), (WELL, WELL_FLOOR)]
    stone = {rim, rim + 4}              # the slope and the flat crown
    lathe(mesh, profile, lambda band: marble if band in stone else metal())
    return mesh


def on_slope(angle, t, lift):
    """A point on the slope: t runs from the outer edge (0) to the inner (1)."""
    run, rise = LOW[0] - HIGH[0], HIGH[1] - LOW[1]
    length = math.hypot(run, rise)
    radius = LOW[0] - run * t + lift * rise / length
    return Vector((radius * math.cos(angle), radius * math.sin(angle),
                   LOW[1] + rise * t + lift * run / length))


def arc(mesh, centre, half, t0, t1, lift, mat, steps=32):
    """A patch of the slope, with the picture upright for someone outside."""
    for k in range(steps):
        u, v = k / steps, (k + 1) / steps
        a, b = centre + half * (2 * u - 1), centre + half * (2 * v - 1)
        mesh.face([on_slope(a, t0, lift), on_slope(b, t0, lift), on_slope(b, t1, lift),
                   on_slope(a, t1, lift)], mat, UP * 999, uvs=[(u, 0), (v, 0), (v, 1), (u, 1)])


def table_panel(number):
    screen = material(f"panel_image_{number:02}", "#000000", .35, glow=1.0,
                      texture=f"panel_{number:02}.jpg")
    mesh = MeshBuilder()
    arc(mesh, FIRST + math.tau * (number - 1) / PANELS, PANEL_SPAN / 2, .10, .90, .004, screen)
    return mesh


def table_lines():
    """Hairlines of light: a bezel for each screen, and one around the lip."""
    light = material("table_light", "#bfe0ff", .5, glow=1.6)
    mesh, edge = MeshBuilder(), .0035
    for number in range(PANELS):
        centre, half = FIRST + math.tau * number / PANELS, PANEL_SPAN / 2 + .012
        arc(mesh, centre, half, .078, .078 + edge * 1.3, .003, light)
        arc(mesh, centre, half, .922 - edge * 1.3, .922, .003, light)
        for s in (-1, 1):
            arc(mesh, centre + s * half, edge / 3.4, .078, .922, .003, light, 1)
    return mesh


def table_base():
    """A waisted, fluted metal drum with a line of warm light at its foot."""
    glow = material("cove_light_glow", "#ffc48a", .5, glow=2.2)
    mesh, foot = MeshBuilder(), RUG_TOP + .07
    plate = lathe(mesh, [(1.70, RUG_TOP), (1.70, RUG_TOP + .02), (1.66, RUG_TOP + .024),
                         (1.61, RUG_TOP + .024), (1.61, foot)],
                  lambda band: glow if band == 3 else metal())
    steps, top, profile = 16, .645, []
    for k in range(steps + 1):
        t = k / steps
        profile.append((1.52 + .13 * (1 - t) ** 3 + .36 * t ** 2.6, foot + (top - foot) * t))
    lathe(mesh, profile, lambda _: metal(), fluted, FLUTES * PER_FLUTE)
    return mesh


def build():
    table = empty("round_table")
    table_top().build("table_top", table, smooth=35)
    table_base().build("table_base", table, smooth=50)
    table_lines().build("table_lines", table)
    for number in range(1, PANELS + 1):
        table_panel(number).build(f"table_panel_{number:02}", table)
    return table
