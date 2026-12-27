"""photo_frame_01..07: pictures hung on thin wires around the globe.

Each frame pivots where its wires meet the ceiling. The picture is a separate
object (`photo_01`...) with its own material and 0..1 UVs, on both sides, so
it can be swapped by replacing that material's emissiveMap.
"""
import math
from mathutils import Vector
from common import MeshBuilder, empty, material
from hanging_globe import ANCHOR, tube
from lab_room import bronze

BAR, THICK = .013, .022
# angle around the table (-90 = front), distance, height of the centre, w, h, turn
PLACES = [(-142, 1.42, 2.42, .42, .56, 8), (-40, 1.50, 2.02, .56, .42, -7),
          (-4, 1.36, 2.62, .36, .48, 5), (38, 1.52, 2.20, .42, .56, -6),
          (78, 1.40, 2.72, .56, .42, 6), (134, 1.50, 2.12, .56, .42, -5),
          (176, 1.40, 2.70, .36, .48, 7)]
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def frame(width, height, centre):
    """Four slim bars and two wires; the front looks along -Y."""
    metal, cord = bronze(), material("cable_black", "#0a0909", .7)
    mesh, w, h = MeshBuilder(), width / 2, height / 2
    low = Vector((-w - BAR, -THICK / 2, centre - h - BAR))
    mesh.box(low, X * (width + 2 * BAR), Y * THICK, Z * BAR, metal)
    mesh.box(low + Z * (height + BAR), X * (width + 2 * BAR), Y * THICK, Z * BAR, metal)
    mesh.box(low + Z * BAR, X * BAR, Y * THICK, Z * height, metal)
    mesh.box(low + Z * BAR + X * (width + BAR), X * BAR, Y * THICK, Z * height, metal)
    for side in (-1, 1):
        wire = MeshBuilder()
        tube(wire, .0018, centre + h + BAR, 0, cord, 4)
        for points in [[wire.verts[i] + X * side * (w - .03) for i in face] for face in wire.faces]:
            mesh.face(points, cord)
    return mesh


def photo(number, width, height, centre):
    picture = material(f"photo_image_{number:02}", "#000000", .9, glow=.6,
                       texture=f"photo_{number:02}.jpg")
    mesh, w, h = MeshBuilder(), width / 2, height / 2
    for y in (-.004, .004):         # both sides read the right way round
        s = -1 if y < 0 else 1
        quad = [Vector((s * w, y, centre - h)), Vector((-s * w, y, centre - h)),
                Vector((-s * w, y, centre + h)), Vector((s * w, y, centre + h))]
        mesh.face(quad, picture, Vector((0, y * 9999, centre)), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    return mesh


def build():
    group = empty("photo_frames")
    for number, (angle, distance, height, wide, tall, turn) in enumerate(PLACES, 1):
        hung = empty(f"photo_frame_{number:02}", group)
        a = math.radians(angle)
        hung.location = (math.cos(a) * distance, math.sin(a) * distance, ANCHOR)
        hung.rotation_euler.z = a + math.pi / 2 + math.radians(turn)
        frame(wide, tall, height - ANCHOR).build(f"frame_{number:02}", hung)
        photo(number, wide, tall, height - ANCHOR).build(f"photo_{number:02}", hung)
    return group
