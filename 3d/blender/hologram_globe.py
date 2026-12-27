"""hologram_globe: the Earth drawn in light above a projector on the table.

Rotate `globe_spin` about its own vertical axis to turn the continents; the
axis leans like the Earth's. Nothing here is solid except `holo_projector`.
land_mask.png is Natural Earth's public-domain 1:110m land, equirectangular.
"""
import math
from pathlib import Path
import bpy
from mathutils import Vector
from common import MeshBuilder, empty, material, ring, tube
from round_table import HEIGHT as TABLE

RADIUS, CENTRE = .42, 1.74
LEAN = math.radians(23.4)               # towards the front
POINTS = 9000                           # spread evenly over the whole sphere
BUSAN = (35.18, 129.08)
FRONT_LONGITUDE = 129.08                # faces the front at rest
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


def dot(mesh, lat, lon, size, mat, inward=False):
    normal = on_sphere(lat, lon)
    east = Vector((0, 0, 1)).cross(normal).normalized()
    north = normal.cross(east)
    centre = normal * RADIUS
    mesh.face([centre + (east * p.x + north * p.y) for p in ring(size, 0, 6)], mat, normal * (-99 if inward else 99))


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
        near_busan = on_sphere(lat, lon).angle(on_sphere(*BUSAN)) < .04
        if lat > -62 and is_land(lat, lon) and not near_busan:
            dot(mesh, lat, lon, .0038, near)
            dot(mesh, lat, lon, .0036, far, inward=True)
    dot(mesh, *BUSAN, .0105, red)
    return mesh


def grid():
    """Hairline meridians and parallels, every 30 degrees."""
    line = material("holo_line", LIGHT, .5, glow=.8, alpha=.28, two_sided=True)
    mesh, half = MeshBuilder(), .0011
    for lon in range(0, 360, 30):
        sideways = on_sphere(0, lon + 90) * half
        path = [on_sphere(lat, lon, RADIUS) for lat in range(-90, 91, 6)]
        for a, b in zip(path, path[1:]):
            mesh.face([a - sideways, a + sideways, b + sideways, b - sideways], line)
    for lat in range(-60, 61, 30):
        for lon in range(0, 360, 6):
            mesh.face([on_sphere(lat + d, lon + e, RADIUS) for d, e in
                       ((-.15, 0), (-.15, 6), (.15, 6), (.15, 0))], line)
    return mesh


def sphere():
    """A breath of light that gives the globe its body."""
    haze = material("holo_haze", LIGHT, .5, glow=.3, alpha=.03)
    mesh, across, down = MeshBuilder(), 48, 24

    def point(i, j):
        return on_sphere(90 - 180 * j / down, 360 * (i % across) / across, RADIUS * .985)
    for j in range(down):
        for i in range(across):
            quad = [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)]
            if j == 0:
                quad.pop(0)
            elif j == down - 1:
                quad.pop()
            centre = sum(quad, Vector()) / len(quad)
            mesh.face(quad, haze, centre * 9)
    return mesh


def projector():
    """A slim bronze puck on the table with a ring of light."""
    metal = material("dark_bronze", "#4a3a2c", .35, .9)
    glow = material("holo_dot", LIGHT, .5, glow=1.6)
    mesh, top = MeshBuilder(), TABLE + .022
    tube(mesh, .17, TABLE, top, metal, 48)
    inner, outer = ring(.118, top + .001, 48), ring(.126, top + .001, 48)
    for i in range(48):
        j = (i + 1) % 48
        mesh.face([inner[i], inner[j], outer[j], outer[i]], glow, Vector((0, 0, 99)))
    return mesh


def beam():
    """The cone of light between projector and globe, fading upwards."""
    light = material("holo_beam", LIGHT, .5, glow=1.0, texture="holo_beam.png", fade=True,
                     two_sided=True)
    mesh, sides = MeshBuilder(), 48
    low, high = ring(.122, TABLE + .024, sides), ring(RADIUS * .72, CENTRE - RADIUS * .7, sides)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([low[i], low[j], high[j], high[i]], light,
                  uvs=[(0, .01), (1, .01), (1, .99), (0, .99)])
    return mesh


def build():
    globe = empty("hologram_globe")
    projector().build("holo_projector", globe)
    beam().build("holo_beam", globe)
    axis = empty("globe_axis", globe)
    axis.location.z = CENTRE
    axis.rotation_euler.x = LEAN
    spin = empty("globe_spin", axis)
    sphere().build("globe_haze", spin, smooth=True)
    grid().build("globe_grid", spin)
    dots().build("globe_dots", spin)
    return globe
