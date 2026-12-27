"""hanging_globe: a dark sphere whose continents are drawn with small lights.

Rotate `globe_spin` about its own vertical axis to turn the continents; the
axis leans like the Earth's. `hanging_globe` pivots where the cable meets the
ceiling, so rotating it makes the whole piece sway.
land_mask.png is Natural Earth's public-domain 1:110m land, equirectangular.
"""
import math
from pathlib import Path
import bpy
from mathutils import Vector
from common import MeshBuilder, empty, material, ring
from lab_room import HEIGHT, OCULUS_DEPTH

RADIUS, CENTRE = .38, 2.05
ANCHOR = HEIGHT - .12 + OCULUS_DEPTH    # ceiling of the round recess
JOINT = CENTRE + RADIUS + .03
LEAN = math.radians(23.4)                # towards the front
POINTS = 9000                           # spread evenly over the whole sphere
BUSAN = (35.18, 129.08)
FRONT_LONGITUDE = 129.08                # faces the front at rest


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


def dot(mesh, lat, lon, size, mat, lift=1.006):
    normal = on_sphere(lat, lon)
    east = Vector((0, 0, 1)).cross(normal).normalized()
    north = normal.cross(east)
    centre = normal * RADIUS * lift
    mesh.face([centre + (east * p.x + north * p.y) for p in ring(size, 0, 6)], mat, normal * 99)


def dots():
    light = material("globe_dot_light", "#ffd9b0", .5, glow=.9)
    red = material("globe_dot_red", "#d3101b", .5, glow=1.3)
    mesh, is_land = MeshBuilder(), land()
    golden = math.pi * (3 - math.sqrt(5))
    for k in range(POINTS):
        lat = math.degrees(math.asin(1 - 2 * (k + .5) / POINTS))
        lon = math.degrees(k * golden) % 360 - 180
        near_busan = on_sphere(lat, lon).angle(on_sphere(*BUSAN)) < .04
        if lat > -62 and is_land(lat, lon) and not near_busan:
            dot(mesh, lat, lon, .0036, light)
    dot(mesh, *BUSAN, .0095, red, 1.009)
    return mesh


def sphere():
    glass = material("globe_glass", "#0d0c0e", .2, .3)
    mesh, across, down = MeshBuilder(), 48, 24
    middle = Vector()

    def point(i, j):
        return on_sphere(90 - 180 * j / down, 360 * (i % across) / across, RADIUS) + middle
    for j in range(down):
        for i in range(across):
            quad = [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)]
            if j == 0:
                quad.pop(0)
            elif j == down - 1:
                quad.pop()
            centre = sum(quad, Vector()) / len(quad)
            mesh.face(quad, glass, centre + (centre - middle) * 9)
    return mesh


def tube(mesh, radius, low, high, mat, sides=12):
    bottom, top = ring(radius, low, sides), ring(radius, high, sides)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([bottom[i], bottom[j], top[j], top[i]], mat, (bottom[i] + bottom[j]) * 99)
    mesh.face(bottom, mat, Vector((0, 0, -99)))
    mesh.face(top, mat, Vector((0, 0, 99)))


def build():
    bronze = material("bronze_inlay", "#c08a52", .3, .8)
    cord = material("cable_black", "#0a0909", .7)
    globe = empty("hanging_globe")
    globe.location.z = ANCHOR
    cable = MeshBuilder()
    tube(cable, .06, -.02, 0, bronze, 24)
    tube(cable, .0035, JOINT - ANCHOR, -.02, cord, 6)
    cable.build("globe_cable", globe)
    cap = MeshBuilder()
    joint = JOINT - ANCHOR
    tube(cap, .012, joint - .012, joint + .03, bronze)
    tube(cap, .042, joint - .034, joint - .012, bronze, 24)
    cap.build("globe_cap", globe)
    ball = sphere().build("globe_sphere", globe, smooth=True)
    ball.location.z = CENTRE - ANCHOR
    axis = empty("globe_axis", globe)
    axis.location.z = CENTRE - ANCHOR
    axis.rotation_euler.x = LEAN
    dots().build("globe_dots", empty("globe_spin", axis))
    return globe
