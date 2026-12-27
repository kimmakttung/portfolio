"""holo_photo_01..07: pictures floating as sheets of light around the globe.

The picture is its own object (`photo_01`...) with its own material and 0..1
UVs, on both sides; swap it by replacing that material's emissiveMap. Move a
`holo_photo_*` empty up and down for a gentle hover.
"""
import math
from mathutils import Vector
from common import MeshBuilder, empty, material
from hologram_globe import LIGHT

# angle around the table (-90 = front), distance, height of the centre, w, h, turn
PLACES = [(-150, 3.00, 2.55, .84, 1.12, 8), (-30, 3.05, 2.00, 1.12, .84, -7),
          (-2, 2.90, 3.40, .75, 1.00, 5), (40, 3.00, 2.25, .84, 1.12, -6),
          (74, 2.90, 3.70, 1.12, .84, 6), (134, 3.05, 2.20, 1.12, .84, -5),
          (178, 2.90, 3.45, .75, 1.00, 7)]
MARGIN, LINE, CORNER = .022, .002, .10


def sheet(mesh, width, height, mat, depth):
    """One rectangle on each side, both reading the right way round."""
    w, h = width / 2, height / 2
    for s in (-1, 1):
        quad = [Vector((s * w, s * depth, -h)), Vector((-s * w, s * depth, -h)),
                Vector((-s * w, s * depth, h)), Vector((s * w, s * depth, h))]
        mesh.face(quad, mat, Vector((0, s * 9999, 0)), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])


def outline(width, height):
    """A hairline edge with brighter corners in place of a frame."""
    edge = material("holo_edge", LIGHT, .5, glow=.9, alpha=.35, two_sided=True)
    bright = material("holo_corner", LIGHT, .5, glow=2.2, two_sided=True)
    mesh, w, h = MeshBuilder(), width / 2 + MARGIN, height / 2 + MARGIN

    def bar(x0, z0, x1, z1, mat):
        mesh.face([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], mat)
    for s in (-1, 1):
        bar(-w + CORNER, s * h - LINE / 2, w - CORNER, s * h + LINE / 2, edge)
        bar(s * w - LINE / 2, -h + CORNER, s * w + LINE / 2, h - CORNER, edge)
        for t in (-1, 1):
            x, z = sorted((s * w, s * (w - CORNER))), sorted((t * h, t * (h - CORNER)))
            bar(x[0], t * h - LINE, x[1], t * h + LINE, bright)
            bar(s * w - LINE, z[0], s * w + LINE, z[1], bright)
    for k in range(int(width / .02) + 1):       # a fine scale along the lower edge
        x, long = -width / 2 + k * .02, .012 if k % 5 == 0 else .006
        bar(x - LINE / 3, -h - .008 - long, x + LINE / 3, -h - .008, edge)
    for s in (-1, 1):                           # small crosses at half height
        bar(s * (w + .012) - .006, -LINE / 2, s * (w + .012) + .006, LINE / 2, bright)
        bar(s * (w + .012) - LINE / 2, -.006, s * (w + .012) + LINE / 2, .006, bright)
    return mesh


def build():
    group = empty("hologram_photos")
    scan = material("holo_scan", LIGHT, .5, glow=1.0, texture="holo_scan.png", fade=True)
    for number, (angle, distance, height, wide, tall, turn) in enumerate(PLACES, 1):
        floating = empty(f"holo_photo_{number:02}", group)
        a = math.radians(angle)
        floating.location = (math.cos(a) * distance, math.sin(a) * distance, height)
        floating.rotation_euler.z = a + math.pi / 2 + math.radians(turn)
        picture = material(f"photo_image_{number:02}", "#000000", .95, glow=.95, alpha=.82,
                           texture=f"photo_{number:02}.jpg")
        photo, lines = MeshBuilder(), MeshBuilder()
        sheet(photo, wide, tall, picture, .001)
        sheet(lines, wide, tall, scan, .004)
        photo.build(f"photo_{number:02}", floating)
        lines.build(f"photo_scan_{number:02}", floating)
        outline(wide, tall).build(f"photo_edge_{number:02}", floating)
    return group
