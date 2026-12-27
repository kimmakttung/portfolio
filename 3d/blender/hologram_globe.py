"""hologram_globe: the Earth drawn in light above a projector on the table.

Rotate `globe_spin` about its own vertical axis to turn the continents; the
axis leans like the Earth's. Nothing here is solid except `holo_projector`.
land_mask.png is Natural Earth's public-domain 1:50m land, equirectangular.
"""
import math
from pathlib import Path
import bpy
from mathutils import Vector
from common import MeshBuilder, ball, empty, material, ring
from round_table import HEIGHT as TABLE, lathe

RADIUS, CENTRE = 1.0, 2.36
LEAN = math.radians(23.4)               # towards the front
POINTS = 20000                          # spread evenly over the whole sphere
BUSAN = (35.18, 129.08)
FRONT_LONGITUDE = 129.08                # faces the front at rest
GROW = 2.2                              # the projector, against its first drawing
LIGHT = "#bfe0ff"                       # the cool white shared by all holograms


def on_sphere(lat, lon, radius=1.0):
    lat, turn = math.radians(lat), math.radians(lon - FRONT_LONGITUDE - 90)
    return Vector((math.cos(lat) * math.cos(turn), math.cos(lat) * math.sin(turn),
                   math.sin(lat))) * radius


def land():
    image = bpy.data.images.load(str(Path(__file__).with_name("land_mask.png")))
    width, height = image.size
    pixels, channels = list(image.pixels), image.channels
    bpy.data.images.remove(image)

    def is_land(lat, lon):
        column = int((lon + 180) / 360 * width) % width
        row = min(height - 1, int((lat + 90) / 180 * height))   # rows start at the south
        return pixels[(row * width + column) * channels] > .5
    return is_land


def dot(mesh, lat, lon, size, mat, inward=False, corners=6):
    normal = on_sphere(lat, lon)
    east = Vector((0, 0, 1)).cross(normal).normalized()
    north = normal.cross(east)
    centre = normal * RADIUS
    mesh.face([centre + (east * p.x + north * p.y) for p in ring(size, 0, corners)], mat, normal * (-99 if inward else 99))


def dots():
    """Land as points of light; the far side shows through, but fainter."""
    near = material("holo_dot", LIGHT, .5, glow=1.6)
    far = material("holo_dot_far", LIGHT, .5, glow=.5, alpha=.22)
    red = material("holo_dot_red", "#e01622", .5, glow=2.2)
    mesh, is_land = MeshBuilder(), land()
    golden = math.pi * (3 - math.sqrt(5))
    for k in range(POINTS):
        lat = math.degrees(math.asin(1 - 2 * (k + .5) / POINTS))
        lon = math.degrees(k * golden) % 360 - 180
        near_busan = on_sphere(lat, lon).angle(on_sphere(*BUSAN)) < .03
        if lat > -62 and is_land(lat, lon) and not near_busan:
            dot(mesh, lat, lon, .0062, near)
            dot(mesh, lat, lon, .0062, far, inward=True, corners=4)
    dot(mesh, *BUSAN, .021, red)
    return mesh


def grid():
    """Hairline meridians and parallels, every 30 degrees."""
    line = material("holo_line", LIGHT, .5, glow=.8, alpha=.28, two_sided=True)
    mesh, half = MeshBuilder(), .0019
    for lon in range(0, 360, 30):
        sideways = on_sphere(0, lon + 90) * half
        path = [on_sphere(lat, lon, RADIUS) for lat in range(-90, 91, 3)]
        for a, b in zip(path, path[1:]):
            mesh.face([a - sideways, a + sideways, b + sideways, b - sideways], line)
    for lat in range(-60, 61, 30):
        for lon in range(0, 360, 3):
            mesh.face([on_sphere(lat + d, lon + e, RADIUS) for d, e in
                       ((-.15, 0), (-.15, 3), (.15, 3), (.15, 0))], line)
    return mesh


def halo():
    """A level ring around the globe, ticked like an instrument dial."""
    line = material("holo_line", LIGHT, .5, glow=.8, alpha=.28, two_sided=True)
    bright = material("holo_tick", LIGHT, .5, glow=1.4, two_sided=True)
    mesh, sides, up = MeshBuilder(), 144, Vector((0, 0, 99))
    inner, outer = ring(RADIUS * 1.22, 0, sides), ring(RADIUS * 1.225, 0, sides)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([inner[i], inner[j], outer[j], outer[i]], line, up)
        if i % 2 == 0:
            out = inner[i].normalized()
            side = Vector((-out.y, out.x, 0)) * .0011
            reach = out * (.030 if i % 12 == 0 else .013)
            start = outer[i] + out * .006
            mesh.face([start - side, start + side, start + side + reach, start - side + reach],
                      bright if i % 12 == 0 else line, up)
    return mesh


def projector():
    """A machined puck on the table: stepped metal, dark lens, rings of light."""
    metal = material("table_metal", "#a39a8e", .28, .95)
    lens = material("globe_glass", "#0d0c0e", .08, .3)
    glow = material("holo_dot", LIGHT, .5, glow=1.6)
    mesh = MeshBuilder()
    profile = [(.180, 0), (.180, .008), (.177, .011), (.166, .011), (.166, .014), (.164, .024),
               (.160, .027), (.132, .027), (.130, .025)]
    loops = lathe(mesh, [(r * GROW, TABLE + z) for r, z in profile], lambda _: metal, sides=96)
    mesh.face(loops[-1], lens, Vector((0, 0, 99)))
    for low, high in ((.118, .125), (.080, .082), (.040, .042)):
        inner, outer = (ring(r * GROW, TABLE + .026, 96) for r in (low, high))
        for i in range(96):
            j = (i + 1) % 96
            mesh.face([inner[i], inner[j], outer[j], outer[i]], glow, Vector((0, 0, 99)))
    return mesh


def beam():
    """The cone of light between projector and globe, fading upwards."""
    light = material("holo_beam", LIGHT, .5, glow=1.0, texture="holo_beam.png", fade=True,
                     two_sided=True)
    mesh, sides = MeshBuilder(), 96
    low, high = ring(.122 * GROW, TABLE + .024, sides), ring(RADIUS * .72, CENTRE - RADIUS * .7, sides)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([low[i], low[j], high[j], high[i]], light,
                  uvs=[(0, .01), (1, .01), (1, .99), (0, .99)])
    return mesh


def build():
    globe = empty("hologram_globe")
    projector().build("holo_projector", globe, smooth=35)
    beam().build("holo_beam", globe)
    ticks = halo().build("holo_ring", globe)
    ticks.location.z = CENTRE
    axis = empty("globe_axis", globe)
    axis.location.z = CENTRE
    axis.rotation_euler.x = LEAN
    spin = empty("globe_spin", axis)
    # A breath of light that gives the globe its body.
    haze = material("holo_haze", LIGHT, .5, glow=.3, alpha=.03)
    ball(RADIUS * .985, haze).build("globe_haze", spin, smooth=60)
    grid().build("globe_grid", spin)
    dots().build("globe_dots", spin)
    return globe
