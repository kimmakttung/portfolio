"""Build the lab, save the .blend, export the GLB, then render previews.

    python 3d/blender/build.py lab_room        # previews of the named model
"""
import os
import sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
import common
import lab_room

MODELS = [lab_room]
SHOTS = {  # name: (camera position, look-at point, lens in mm)
    "lab_room": {"front": ((0, -4.2, 1.7), (0, 4, 1.75), 17),
                 "angle": ((10.5, -12.5, 10), (0, 0, 1.2), 34)},
}


def export():
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "blender/lab.blend"), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(ROOT / "models/lab.glb"),
                              export_format="GLB", export_yup=True)


def see_through_backs():
    """Preview only: make back faces invisible, as they are in the browser."""
    for mat in bpy.data.materials:
        tree = mat.node_tree
        output = tree.nodes["Material Output"]
        surface = output.inputs["Surface"]
        mix, clear = (tree.nodes.new(f"ShaderNode{n}") for n in ("MixShader", "BsdfTransparent"))
        geometry = tree.nodes.new("ShaderNodeNewGeometry")
        tree.links.new(geometry.outputs["Backfacing"], mix.inputs[0])
        tree.links.new(surface.links[0].from_socket, mix.inputs[1])
        tree.links.new(clear.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], surface)


def light(position, power, color, radius):
    data = bpy.data.lights.new("preview_light", "POINT")
    data.energy, data.color, data.shadow_soft_size = power, color, radius
    obj = bpy.data.objects.new("preview_light", data)
    obj.location = position
    bpy.context.collection.objects.link(obj)


def preview(name):
    scene = bpy.context.scene
    see_through_backs()
    light((0, 0, 3.3), 230, (1, .84, .68), .5)
    for x in (-3.6, 3.6):
        light((x, 1.5, 2.6), 70, (1, .72, .48), .3)
    light((0, -2.5, 2.2), 150, (.5, .65, 1), 1.2)
    world = bpy.data.worlds.new("preview_world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (.012, .015, .025, 1)
    scene.world = world
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.view_settings.exposure = .6
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    scene.render.resolution_percentage = int(os.environ.get("PREVIEW_PERCENT", 100))
    camera = bpy.data.objects.new("preview_camera", bpy.data.cameras.new("preview_camera"))
    bpy.context.collection.objects.link(camera)
    scene.camera = camera
    for shot, (position, target, lens) in SHOTS[name].items():
        camera.location = position
        camera.rotation_euler = (Vector(target) - Vector(position)).to_track_quat("-Z", "Y").to_euler()
        camera.data.lens = lens
        scene.render.filepath = str(ROOT / f"previews/{name}_{shot}.png")
        bpy.ops.render.render(write_still=True)


common.reset()
for model in MODELS:
    model.build()
print("triangles:", common.triangles())
export()
for name in sys.argv[1:]:
    preview(name)
