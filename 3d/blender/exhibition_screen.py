"""exhibition_screen: a 16:9 display floating on the marble wall.

`screen_surface` is one quad with its own material (`screen_image`) and UVs of
exactly 0..1. To show a case, swap that material's emissiveMap; in Three.js
the replacement texture needs flipY = false and the sRGB colour space.
"""
from mathutils import Vector
from bookshelf import vase
from common import MeshBuilder, empty, material
from lab_room import HALF_WIDTH, bronze, oak

WALL = HALF_WIDTH - .04         # face of the marble slab
WIDTH = 3.6
HEIGHT = WIDTH * 9 / 16
MIDDLE, STAND_OFF, THICK, EDGE = 1.98, .09, .03, .014
CONSOLE_LENGTH, CONSOLE_DEPTH = 4.4, .42
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
ROOM = Vector((0, 0, MIDDLE))


def at(depth, right, height):
    """A point by distance from the wall and as seen when facing the screen."""
    return Vector((WALL - depth, -right, height))


def rect(depth, grow=0.0):
    w, h = WIDTH / 2 + grow, HEIGHT / 2 + grow
    return [at(depth, x, MIDDLE + y) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))]


def surface():
    image = material("screen_image", "#000000", .95, glow=1.0, texture="screen_idle.jpg")
    mesh = MeshBuilder()
    mesh.face(rect(STAND_OFF + THICK - .004), image, ROOM, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    return mesh


def frame():
    metal, back = bronze(), material("shadow_gap", "#080707", .9)
    mesh, front = MeshBuilder(), STAND_OFF + THICK
    inner, outer = rect(front), rect(front, EDGE)
    behind, recess = rect(STAND_OFF, EDGE), rect(front - .004)
    centre = at(front, 0, MIDDLE)
    for m in range(4):
        n = (m + 1) % 4
        away = (outer[m] + outer[n]) / 2 - centre
        mesh.face([inner[m], inner[n], outer[n], outer[m]], metal, ROOM)
        mesh.face([outer[m], outer[n], behind[n], behind[m]], metal, centre + away * 9)
        mesh.face([inner[m], inner[n], recess[n], recess[m]], metal, centre)
    mesh.face(behind, back, X * 99)
    return mesh


def halo():
    """Hidden strips that wash the marble with light around the screen."""
    glow = material("screen_halo_glow", "#ffc48a", .5, glow=30)
    mesh, w, h, t = MeshBuilder(), WIDTH - .03, HEIGHT - .03, .02
    corner = at(.06, w / 2, MIDDLE - h / 2)
    for low, along, up in ((corner, Y * w, Z * t), (corner + Z * (h - t), Y * w, Z * t),
                           (corner, Y * t, Z * h), (corner + Y * (w - t), Y * t, Z * h)):
        mesh.box(low, X * .01, along, up, glow)
    return mesh


def console():
    """A low floating cabinet, so the wall reads as a living room too."""
    mesh = MeshBuilder()
    left = at(CONSOLE_DEPTH, CONSOLE_LENGTH / 2, .24)
    mesh.box(left, X * CONSOLE_DEPTH, Y * CONSOLE_LENGTH, Z * .30, oak())
    mesh.box(left + Vector((-.012, -.012, .30)), X * (CONSOLE_DEPTH + .012),
             Y * (CONSOLE_LENGTH + .024), Z * .022, bronze())
    drawer = CONSOLE_LENGTH / 4
    for k in range(4):
        mesh.box(left + Vector((-.012, k * drawer + .004, .008)), X * .012,
                 Y * (drawer - .008), Z * .284, oak(), (k * .47, 0))
    pot = MeshBuilder()
    vase(pot, at(.21, -1.86, .562), 0, material("ceramic_black", "#1a1819", .35))
    return mesh, pot


def build():
    screen = empty("exhibition_screen")
    surface().build("screen_surface", screen)
    frame().build("screen_frame", screen)
    halo().build("screen_halo", screen)
    cabinet, pot = console()
    cabinet.build("screen_console", screen)
    pot.build("console_vase", screen, smooth=50)
    return screen
