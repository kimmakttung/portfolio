"""round_table: the centre of the lab and the axis of the camera orbit."""
import math
from mathutils import Vector
from common import MeshBuilder, TABLE_DIAMETER, empty, material, ring

HEIGHT, RUG_TOP = .78, .018
GIRTH = TABLE_DIAMETER / 1.6      # the pedestal grows with the top
SIDES = 128
FLUTES, PER_FLUTE = 40, 6
UP = Vector((0, 0, 1))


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
        depth = 1 - .11 * math.sin(math.pi * (i % PER_FLUTE) / PER_FLUTE) ** .8
        points.append(Vector((p.x * depth, p.y * depth, z)))
    return points


def table_top():
    """A polished black marble disc held in a slim metal rim."""
    marble = material("table_marble", "#141314", .1, texture="marble_table.jpg", metres=2.3)
    mesh, r = MeshBuilder(), TABLE_DIAMETER / 2
    nose, middle = .013, HEIGHT - .013      # a half-round metal nosing
    profile = [(r - .20, HEIGHT - .06), (r - .05, HEIGHT - .034), (r - nose, middle - nose)]
    profile += [(r - nose + nose * math.sin(math.pi * k / 8), middle - nose * math.cos(math.pi * k / 8))
                for k in range(1, 9)]
    profile += [(r - .017, HEIGHT), (r - .018, HEIGHT - .0015), (r - .020, HEIGHT - .0015),
                (r - .021, HEIGHT)]
    loops = lathe(mesh, profile, lambda _: metal())
    mesh.face(loops[-1], marble, UP * 99, shift=(.85, .85))
    mesh.face(loops[0], metal(), UP * -99)
    return mesh


def metal():
    return material("table_metal", "#a39a8e", .28, .95)


def table_base():
    """One waisted, fluted metal pedestal instead of four legs."""
    mesh, foot = MeshBuilder(), RUG_TOP + .022
    plate = lathe(mesh, [(r * GIRTH, z) for r, z in (
        (.41, RUG_TOP), (.41, foot - .010), (.407, foot - .003), (.40, foot))], lambda _: metal())
    mesh.face(plate[-1], metal(), UP * 99)
    steps, top = 28, HEIGHT - .05
    profile = []
    for k in range(steps + 1):
        t = k / steps
        waist = .225 + .13 * abs(2 * t - .9) ** 2.2
        profile.append((waist * GIRTH, foot + (top - foot) * t))
    lathe(mesh, profile, lambda _: metal(), fluted, FLUTES * PER_FLUTE)
    return mesh


def build():
    table = empty("round_table")
    table_top().build("table_top", table, smooth=35)
    table_base().build("table_base", table, smooth=50)
    return table
