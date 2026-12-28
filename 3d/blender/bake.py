"""Bake the room's light and export the model the website uses.

    python 3d/blender/bake.py OUTPUT_FOLDER [samples]

Reads lab.blend (made by build.py) and writes:
  lab.baked.glb     same objects, plus a second UV set and vertex light
  light_room.png    light on everything that stands still
  light_hall.png    the same for gallery_hall
  light_table.png   light on the round table, which turns in the site
  books.json        light on each book: [x, y, z, r, g, b] in three.js axes
Light is stored as value / LIGHT_RANGE; the site multiplies it back.
"""
import ctypes
import json
import sys
import sysconfig
from pathlib import Path
import bpy
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1])
SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 64
LIGHT_RANGE = 4.0
ROOM = ["lab_floor", "lab_walls", "lab_ceiling", "lab_rug", "lab_windows", "window_bench",
        "curtains", "shelf_frame", "screen_frame", "screen_console"]
HALL = ["hall_floor", "hall_red_line", "hall_walls", "hall_doorway", "hall_ceiling", "hall_furniture", "hall_window"]
TABLE = ["table_top", "table_base"]
VERTEX = ["shelf_objects", "console_vase", "ladder_body", "ladder_rail"]


def light(position, power, color, radius):
    data = bpy.data.lights.new("bake_light", "POINT")
    data.energy, data.color, data.shadow_soft_size = power, color, radius
    obj = bpy.data.objects.new("bake_light", data)
    obj.location = position
    bpy.context.collection.objects.link(obj)


def select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def bake(target):
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target=target,
                        margin=6, use_clear=False)


def bake_atlas(names, size, path):
    objects = [bpy.data.objects[n] for n in names]
    for obj in objects:
        layer = obj.data.uv_layers.new(name="LightMap")
        obj.data.uv_layers.active = layer
    select(objects)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0025, area_weight=0,
                             scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    image = bpy.data.images.new(path, size, size, float_buffer=True)
    nodes = []
    for mat in {m for obj in objects for m in obj.data.materials}:
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = image
        mat.node_tree.nodes.active = node
        nodes.append((mat, node))
    bake("IMAGE_TEXTURES")
    for mat, node in nodes:
        mat.node_tree.nodes.remove(node)
    for obj in objects:
        obj.data.uv_layers.active = obj.data.uv_layers[0]
    save(image, size, OUT / path)


def denoise(linear):
    """Clean the bake with the Open Image Denoise library that ships with bpy."""
    folder = Path(sysconfig.get_paths()["platlib"]) / "bpy/lib"
    oidn = ctypes.CDLL(str(next(folder.glob("libOpenImageDenoise.so*"))))
    pointer, size_t, name = ctypes.c_void_p, ctypes.c_size_t, ctypes.c_char_p
    oidn.oidnNewDevice.restype = oidn.oidnNewFilter.restype = pointer
    oidn.oidnNewDevice.argtypes = [ctypes.c_int]
    oidn.oidnNewFilter.argtypes = [pointer, name]
    oidn.oidnSetSharedFilterImage.argtypes = [pointer, name, pointer, ctypes.c_int] + [size_t] * 5
    oidn.oidnSetFilterBool.argtypes = [pointer, name, ctypes.c_bool]
    for call in ("oidnCommitDevice", "oidnCommitFilter", "oidnExecuteFilter"):
        getattr(oidn, call).argtypes = [pointer]
    oidn.oidnGetDeviceError.argtypes = [pointer, ctypes.POINTER(name)]
    source = np.ascontiguousarray(linear, dtype=np.float32)
    result = np.zeros_like(source)
    device = oidn.oidnNewDevice(0)
    oidn.oidnCommitDevice(device)
    task = oidn.oidnNewFilter(device, b"RT")
    height, width = source.shape[:2]
    for key, data in ((b"color", source), (b"output", result)):
        oidn.oidnSetSharedFilterImage(task, key, data.ctypes.data, 3, width, height, 0, 0, 0)
    oidn.oidnSetFilterBool(task, b"hdr", True)
    oidn.oidnCommitFilter(task)
    oidn.oidnExecuteFilter(task)
    message = name()
    if oidn.oidnGetDeviceError(device, ctypes.byref(message)):
        raise RuntimeError(message.value)
    return result


def save(image, size, path):
    pixels = np.empty(size * size * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    linear = denoise(pixels.reshape(size, size, 4)[::-1, :, :3])
    print(path.name, "mean", linear.mean(), "99.9%", np.percentile(linear, 99.9))
    value = np.clip(linear / LIGHT_RANGE, 0, 1)
    srgb = np.where(value <= .0031308, value * 12.92, 1.055 * value ** (1 / 2.4) - .055)
    noise = np.random.default_rng(1).random(srgb.shape[:2] + (1,)) - .5
    Image.fromarray(np.clip(srgb * 255 + noise + .5, 0, 255).astype(np.uint8)).save(path)


def bake_vertices(objects):
    for obj in objects:
        color = obj.data.color_attributes.new("Light", "FLOAT_COLOR", "POINT")
        obj.data.color_attributes.active_color = color
        select([obj])
        bake("VERTEX_COLORS")


def vertex_light(obj):
    values = np.empty(len(obj.data.vertices) * 4, dtype=np.float32)
    obj.data.color_attributes["Light"].data.foreach_get("color", values)
    return values.reshape(-1, 4)


def bake_books():
    """Bake a merged copy of the book bodies and average the side facing the room."""
    books = [o for o in bpy.data.objects
             if o.type == "MESH" and o.parent and o.parent.name.startswith("books_")
             and o.parent.name.split("_")[1] not in ("lines", "title", "pages")]
    copies, places = [], []
    for obj in books:
        copy = obj.copy()
        copy.data = obj.data.copy()
        bpy.context.collection.objects.link(copy)
        copies.append(copy)
        places.append(obj.matrix_world.translation.copy())
    counts = [len(o.data.vertices) for o in copies]
    for obj in books:
        obj.hide_render = True
    select(copies)
    bpy.ops.object.join()
    merged = bpy.context.view_layer.objects.active
    bake_vertices([merged])
    values = vertex_light(merged)[:, :3]
    front = np.array([(merged.matrix_world @ v.co).x for v in merged.data.vertices])
    out, start = [], 0
    for place, count in zip(places, counts):
        part = slice(start, start + count)
        start += count
        facing = front[part] > np.median(front[part])
        part_light = values[part][facing] if facing.any() else values[part]
        out.append([round(float(v), 3) for v in (place.x, place.z, -place.y, *part_light.mean(0))])
    bpy.data.objects.remove(merged)
    for obj in books:
        obj.hide_render = False
    (OUT / "books.json").write_text("[\n" + ",\n".join(json.dumps(b) for b in out) + "\n]\n")
    print("books", len(out), "mean light", np.mean([b[3:] for b in out], axis=0))


bpy.ops.wm.open_mainfile(filepath=str(ROOT / "blender/lab.blend"))
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
light((0, 0, 4.0), 470, (1, .86, .72), .5)
for x in (-4.8, 4.8):
    light((x, -.8, 3.9), 260, (1, .8, .62), .4)
for x, y in ((-5, -13), (5, -20), (-5, -27), (5, -34), (-5, -41), (4, -49)):
    light((x, y, 8.6), 420, (1, .82, .66), .5)
world = bpy.data.worlds.new("bake_world")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (.02, .017, .016, 1)
scene.world = world
scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
scene.cycles.transparent_max_bounces = 16
bake_atlas(ROOM, 1024, "light_room.png")
bake_atlas(HALL, 1024, "light_hall.png")
bake_atlas(TABLE, 512, "light_table.png")
bake_vertices([bpy.data.objects[n] for n in VERTEX])
bake_books()
for name in VERTEX:
    data = bpy.data.objects[name].data
    values = vertex_light(bpy.data.objects[name])
    values[:, :3] = np.clip(values[:, :3] / LIGHT_RANGE, 0, 1)
    values[:, 3] = 1
    data.color_attributes["Light"].data.foreach_set("color", values.ravel())
for obj in [o for o in bpy.data.objects if o.name.startswith("bake_light")]:
    bpy.data.objects.remove(obj)
bpy.ops.export_scene.gltf(filepath=str(OUT / "lab.baked.glb"), export_format="GLB",
                          export_yup=True, export_gpu_instances=True, export_lights=True,
                          export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                          export_import_convert_lighting_mode="COMPAT")
