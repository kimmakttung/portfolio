"""Shared helpers for the conect labo low-poly models (Blender 5.3, bpy).

Units are metres. The origin is the floor point under the centre of the round
table (4.4 m across). In Blender -Y is the front, -X the bookshelf wall and
+X the exhibition-screen wall; the GLB export turns Z-up into Y-up.
"""
import math
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector

TABLE_DIAMETER = 4.4
TEXTURES = Path(__file__).resolve().parents[1] / "textures"


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"


def srgb(hex_color):
    """'#rrggbb' to the linear RGBA that Blender materials expect."""
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
                 for c in channels) + (1.0,)


def material(name, color, roughness=.8, metallic=0.0, glow=0.0,
             texture=None, metres=1.0, alpha=1.0, two_sided=False, fade=False):
    """`texture` is a file in 3d/textures that repeats every `metres`.

    `fade` also takes the transparency from the texture.
    """
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    # Exported as single-sided, so walls vanish when seen from outside.
    mat.use_backface_culling = not two_sided
    mat["metres"] = metres
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = srgb(color)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if glow:
        bsdf.inputs["Emission Color"].default_value = srgb(color)
        bsdf.inputs["Emission Strength"].default_value = glow
    if texture:
        image = mat.node_tree.nodes.new("ShaderNodeTexImage")
        image.image = bpy.data.images.load(str(TEXTURES / texture), check_existing=True)
        target = "Emission Color" if glow else "Base Color"
        mat.node_tree.links.new(image.outputs["Color"], bsdf.inputs[target])
        if fade:
            mat.node_tree.links.new(image.outputs["Color"], bsdf.inputs["Base Color"])
            mat.node_tree.links.new(image.outputs["Alpha"], bsdf.inputs["Alpha"])
            mat.surface_render_method = "BLENDED"
    if alpha < 1:
        bsdf.inputs["Alpha"].default_value = alpha
        mat.surface_render_method = "BLENDED"
    return mat


class MeshBuilder:
    """Collects flat-shaded faces and turns them into one named object."""

    def __init__(self):
        self.verts, self.faces, self.slots, self.mats, self.uvs = [], [], [], [], []

    def face(self, points, mat, toward=None, shift=(0, 0), uvs=None):
        """Add a face; `toward` is a point its front side must look at.

        Without `uvs` the texture is laid on at real size, moved by `shift`.
        """
        points = [Vector(p) for p in points]
        normal = sum((points[i].cross(points[(i + 1) % len(points)])
                      for i in range(len(points))), Vector())
        if uvs is None:
            flat = abs(normal.z) > .7 * normal.length
            right = Vector((1, 0, 0)) if flat else Vector((-normal.y, normal.x, 0)).normalized()
            up = Vector((0, 1, 0)) if flat else Vector((0, 0, 1))
            uvs = [((p.dot(right) + shift[0]) / mat["metres"],
                    (p.dot(up) + shift[1]) / mat["metres"]) for p in points]
        uvs = list(uvs)
        if toward is not None:
            centre = sum(points, Vector()) / len(points)
            if normal.dot(Vector(toward) - centre) < 0:
                points.reverse()
                uvs.reverse()
        self.uvs += uvs
        if mat not in self.mats:
            self.mats.append(mat)
        start = len(self.verts)
        self.verts += points
        self.faces.append(range(start, start + len(points)))
        self.slots.append(self.mats.index(mat))

    def box(self, origin, x_axis, y_axis, z_axis, mat, shift=(0, 0)):
        """A box from a corner and its three edge vectors."""
        o, x, y, z = (Vector(v) for v in (origin, x_axis, y_axis, z_axis))
        centre = o + (x + y + z) / 2
        for a, b, c in ((x, y, z), (y, z, x), (z, x, y)):
            for base in (o, o + c):
                quad = [base, base + a, base + a + b, base + b]
                middle = base + (a + b) / 2
                self.face(quad, mat, toward=middle * 2 - centre, shift=shift)

    def build(self, name, parent=None, smooth=0):
        """`smooth` rounds off edges flatter than that many degrees."""
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], [list(f) for f in self.faces])
        for mat in self.mats:
            mesh.materials.append(mat)
        for polygon, slot in zip(mesh.polygons, self.slots):
            polygon.material_index = slot
        layer = mesh.uv_layers.new(name="UVMap")
        for loop, uv in zip(layer.data, self.uvs):
            loop.uv = uv
        mesh.validate()
        if smooth:
            joined = bmesh.new()
            joined.from_mesh(mesh)
            bmesh.ops.remove_doubles(joined, verts=joined.verts, dist=1e-5)
            joined.to_mesh(mesh)
            joined.free()
            mesh.shade_smooth()
            mesh.set_sharp_from_angle(angle=math.radians(smooth))
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent = parent
        return obj


def tube(mesh, radius, low, high, mat, sides=12):
    """An upright capped cylinder around the origin."""
    bottom, top = ring(radius, low, sides), ring(radius, high, sides)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([bottom[i], bottom[j], top[j], top[i]], mat, (bottom[i] + bottom[j]) * 99)
    mesh.face(bottom, mat, Vector((0, 0, -99)))
    mesh.face(top, mat, Vector((0, 0, 99)))


def ball(radius, mat, across=48, down=24):
    """A sphere around the origin; build it with smooth=60."""
    def point(i, j):
        tilt, turn = math.pi * j / down, math.tau * (i % across) / across
        return Vector((math.sin(tilt) * math.cos(turn), math.sin(tilt) * math.sin(turn),
                       math.cos(tilt))) * radius
    mesh = MeshBuilder()
    for j in range(down):
        for i in range(across):
            quad = [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)]
            if j == 0:
                quad.pop(0)
            elif j == down - 1:
                quad.pop()
            mesh.face(quad, mat, sum(quad, Vector()) * 9)
    return mesh


def empty(name, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    return obj


def ring(radius, z, sides=24):
    return [Vector((radius * math.cos(math.tau * i / sides),
                    radius * math.sin(math.tau * i / sides), z))
            for i in range(sides)]


def triangles():
    return sum(len(p.vertices) - 2 for o in bpy.data.objects
               if o.type == "MESH" for p in o.data.polygons)
