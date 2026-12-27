"""lamp_01..03: opal glass pendants, each paired with a real point light.

They hang in the corners, clear of the holograms and of the camera's orbit.
`lamp_light_*` is exported with the GLB (KHR_lights_punctual) and sits inside
`lamp_glass_*`, so dimming one means dimming both.
"""
import bpy
from common import MeshBuilder, ball, empty, material, srgb, tube
from lab_room import HEIGHT

CEILING = HEIGHT - .12
# x, y, height of the glass, its radius, power in watts
PLACES = [(-5.35, 4.05, 2.35, .21, 90), (-4.70, 4.75, 3.05, .16, 55), (5.30, -4.15, 2.35, .21, 90)]
WARM = "#ffb870"


def build():
    group = empty("lamps")
    metal = material("table_metal", "#a39a8e", .28, .95)
    cord = material("cable_black", "#0a0909", .7)
    opal = material("lamp_opal", WARM, .4, glow=.95)
    for number, (x, y, height, radius, power) in enumerate(PLACES, 1):
        lamp = empty(f"lamp_{number:02}", group)
        lamp.location = (x, y, CEILING)
        drop = height - CEILING
        fitting = MeshBuilder()
        tube(fitting, .05, -.018, 0, metal, 24)
        tube(fitting, .003, drop + radius + .06, -.018, cord, 6)
        tube(fitting, .016, drop + radius + .01, drop + radius + .07, metal, 16)
        tube(fitting, radius * .42, drop + radius * .90, drop + radius + .01, metal, 24)
        fitting.build(f"lamp_fitting_{number:02}", lamp)
        glass = ball(radius, opal, 32, 16).build(f"lamp_glass_{number:02}", lamp, smooth=60)
        glass.location.z = drop
        glass.visible_shadow = False    # lets the light inside reach the room
        data = bpy.data.lights.new(f"lamp_light_{number:02}", "POINT")
        data.energy, data.color, data.shadow_soft_size = power, srgb(WARM)[:3], radius
        light = bpy.data.objects.new(data.name, data)
        bpy.context.collection.objects.link(light)
        light.parent, light.location.z = lamp, drop
        light.visible_glossy = False    # the glass itself is what reflects
    return group
