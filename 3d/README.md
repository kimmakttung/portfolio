# conect labo 3D lab

Models for the 3D portfolio, built by script in Blender 5.3 (`pip install bpy pillow`).

```sh
python 3d/blender/textures.py            # redraw 3d/textures
python 3d/blender/panels.py              # redraw the table's menu screens (see its header for the font)
python 3d/blender/build.py lab_full      # lab.blend, models/lab.glb, previews of the named shots
npx @gltf-transform/cli webp 3d/models/lab.glb /tmp/lab.glb --quality 86
npx @gltf-transform/cli meshopt /tmp/lab.glb 3d/models/lab.web.glb --level medium
```

The site loads `lab.web.glb`; it needs `GLTFLoader.setMeshoptDecoder()`.
Units are metres and the origin is the floor under the round table's centre.

| Object | What the site can do with it |
| --- | --- |
| `globe_spin` | turn the hologram globe (rotate on its local Y) |
| `table_panel_01`..`05` | the site menu: click, light or swap one section at a time |
| `holo_photo_01`..`07` | hover; swap the picture through `photo_01`'s material |
| `screen_surface` | swap the case image through its material's `emissiveMap` |
| `lamp_light_01`..`03`, `lamp_glass_01`..`03` | dim together |
| `gallery_01_surface`..`05`, `activity_01_surface`..`08` | picture slots in `gallery_hall`; swap each material's `emissiveMap` |
| `library_ladder`, `bookshelf`, `round_table`, `lab_room` | hide or move as a whole |

`blender/land_mask.png` comes from Natural Earth (public domain).

`bake.py`는 방의 빛을 구워 사이트용 모델을 만든다. 사이트는 `lab3d/`에 있다.
