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
import bookshelf
import common
import exhibition_screen
import gallery_hall
import hologram_globe
import hologram_photos
import lab_room
import ladder
import lamps
import round_table

MODELS = [lab_room, round_table, bookshelf, ladder, exhibition_screen,
          hologram_globe, hologram_photos, lamps, gallery_hall]
SHOTS = {  # name: (camera position, look-at point, lens in mm)
    "lab_room": {"front": ((0, -5.7, 1.65), (0, 5, 2.0), 17),
                 "angle": ((9.5, -15.5, 15.5), (0, -.5, 1), 31)},
    "round_table": {"front": ((0, -4.9, 2.7), (0, -1.1, 1.05), 28),
                    "angle": ((3.3, -4.6, 3.3), (0, 0, 1.0), 22)},
    "bookshelf": {"front": ((-1.2, 0, 2.1), (-7, 0, 2.3), 21),
                  "angle": ((-1.9, -4.5, 1.65), (-6.9, .9, 2.2), 21)},
    "bookshelf_close": {"front": ((-4.9, -.2, 1.6), (-7, .4, 1.65), 30)},
    "exhibition_screen": {"front": ((1.2, 0, 1.9), (7, 0, 2.1), 22),
                          "angle": ((1.4, -4.6, 1.65), (6.9, .7, 2.05), 21)},
    "holograms": {"front": ((0, -5.85, 2.1), (0, 0, 2.2), 19),
                  "angle": ((-3.6, -4.8, 2.1), (0, 0, 2.2), 18)},
    "lamps": {"front": ((-3.6, -.9, 1.65), (-4.9, 4.4, 2.3), 27),
              "angle": ((3.2, .7, 1.65), (5.5, -4.2, 2.1), 24)},
    "gallery_hall": {"front": ((1.5, -7.6, 6.6), (-.6, -34, 2.6), 17),
                     "angle": ((-9.5, -50, 3.4), (3, -26, 3.6), 17)},
    "lab_full": {"front": ((0, -5.85, 2.3), (0, 5.5, 2.2), 15),
                 "angle": ((4.9, -4.6, 2.6), (-3.1, 3.3, 1.9), 15)},
}


def export():
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "blender/lab.blend"), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(ROOT / "models/lab.glb"),
                              export_format="GLB", export_yup=True,
                              export_image_format="AUTO", export_extras=False,
                              export_gpu_instances=True, export_lights=True,
                              export_import_convert_lighting_mode="COMPAT")


def see_through_backs():
    """Preview only: make back faces invisible, as they are in the browser."""
    for mat in bpy.data.materials:
        if not mat.use_backface_culling:
            continue
        tree = mat.node_tree
        output = tree.nodes["Material Output"]
        surface = output.inputs["Surface"]
        mix, clear = (tree.nodes.new(f"ShaderNode{n}") for n in ("MixShader", "BsdfTransparent"))
        geometry = tree.nodes.new("ShaderNodeNewGeometry")
        tree.links.new(geometry.outputs["Backfacing"], mix.inputs[0])
        tree.links.new(surface.links[0].from_socket, mix.inputs[1])
        tree.links.new(clear.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], surface)


def light(position, power, color, radius, reflected=True):
    data = bpy.data.lights.new("preview_light", "POINT")
    data.energy, data.color, data.shadow_soft_size = power, color, radius
    obj = bpy.data.objects.new("preview_light", data)
    obj.location = position
    obj.visible_glossy = reflected
    bpy.context.collection.objects.link(obj)


def preview(name):
    scene = bpy.context.scene
    see_through_backs()
    light((0, 0, 4.0), 470, (1, .86, .72), .5, reflected=False)
    for x in (-4.8, 4.8):
        light((x, -.8, 3.9), 260, (1, .8, .62), .4, reflected=False)
    if name != "lab_room":      # soft fill so close-ups show the shaded side
        light((-2.2, -4.7, 1.3), 50, (1, .84, .7), .6, reflected=False)
    for x, y in ((-5, -13), (5, -20), (-5, -27), (5, -34), (-5, -41), (4, -49)):
        light((x, y, 8.6), 420, (1, .82, .66), .5, reflected=False)
    world = bpy.data.worlds.new("preview_world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (.02, .017, .016, 1)
    scene.world = world
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.transparent_max_bounces = 32
    scene.cycles.use_denoising = True
    scene.view_settings.exposure = 1.0
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    scene.render.resolution_percentage = int(os.environ.get("PREVIEW_PERCENT", 100))
    camera = bpy.data.objects.new("preview_camera", bpy.data.cameras.new("preview_camera"))
    bpy.context.collection.objects.link(camera)
    scene.camera = camera
    for shot, (position, target, lens) in SHOTS[name].items():
        for outside in ("city_skyline", "night_sky"):   # would hide the room from above
            bpy.data.objects[outside].hide_render = (name, shot) == ("lab_room", "angle")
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
