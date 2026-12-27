"""round_table: the centre of the lab and the axis of the camera orbit."""
import math
from mathutils import Vector
from common import MeshBuilder, TABLE_DIAMETER, empty, material, ring

HEIGHT, RUG_TOP = .74, .018
SIDES = 48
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
    """A ring whose every other point sits deeper, giving faceted flutes."""
    return [p * (1 if i % 2 else .9) + UP * (z - p.z * (1 if i % 2 else .9))
            for i, p in enumerate(ring(radius, z, sides))]


def walnut():
    return material("table_walnut", "#2a1d17", .3, texture="dark_walnut.jpg", metres=.95)


def table_top():
    """A thin-edged walnut disc with one bronze hairline near the rim."""
    bronze = material("bronze_inlay", "#c08a52", .3, .8)
    mesh, r = MeshBuilder(), TABLE_DIAMETER / 2
    profile = [(r - .16, HEIGHT - .055), (r - .01, HEIGHT - .022), (r, HEIGHT - .016),
               (r, HEIGHT - .004), (r - .004, HEIGHT), (r - .07, HEIGHT), (r - .078, HEIGHT)]
    loops = lathe(mesh, profile, lambda band: bronze if band == 5 else walnut())
    mesh.face(loops[-1], walnut(), UP * 99)
    mesh.face(loops[0], walnut(), UP * -99)
    return mesh


def table_base():
    """One waisted, fluted pedestal instead of four legs, on a bronze plate."""
    bronze = material("dark_bronze", "#4a3a2c", .35, .9)
    mesh = MeshBuilder()
    foot = RUG_TOP + .022
    plate = lathe(mesh, [(.40, RUG_TOP), (.40, foot - .004), (.396, foot)], lambda _: bronze)
    mesh.face(plate[-1], bronze, UP * 99)
    steps, top = 8, HEIGHT - .05
    profile = []
    for k in range(steps + 1):
        t = k / steps
        waist = .225 + .13 * abs(2 * t - .9) ** 2.2
        profile.append((waist, foot + (top - foot) * t))
    lathe(mesh, profile, lambda _: walnut(), fluted)
    return mesh


def build():
    table = empty("round_table")
    table_top().build("table_top", table)
    table_base().build("table_base", table)
    return table
