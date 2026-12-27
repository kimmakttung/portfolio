"""library_ladder: rolls along the bookshelf on a rail; slide it on Blender's Y."""
from mathutils import Vector
from bookshelf import CABINET, DEPTH, LENGTH, TOP, at
from common import MeshBuilder, empty, material
from lab_room import bronze, oak

RAIL = TOP - .42                # height of the rail
SPREAD, WIDTH = .62, .44        # how far the feet stand out, distance between the stiles
POSITION = LENGTH * .70


def build():
    ladder = empty("library_ladder")
    rail = MeshBuilder()
    rail.box(at(DEPTH + .05, .05, RAIL), Vector((.022, 0, 0)), Vector((0, LENGTH - .10, 0)),
             Vector((0, 0, .022)), bronze())
    for k in range(5):
        rail.box(at(DEPTH, .10 + k * (LENGTH - .22) / 4, RAIL + .004), Vector((.055, 0, 0)),
                 Vector((0, .014, 0)), Vector((0, 0, .014)), bronze())
    rail.build("ladder_rail", ladder)
    mesh = MeshBuilder()
    foot, head = at(DEPTH + .07 + SPREAD, POSITION, .05), at(DEPTH + .075, POSITION, RAIL + .10)
    lean, across = head - foot, Vector((0, 1, 0))
    thick = Vector((lean.z, 0, -lean.x)).normalized() * .055
    for side in (0, WIDTH):
        mesh.box(foot + across * side, thick, across * .026, lean, oak())
        mesh.box(foot + across * (side - .004) - Vector((.012, 0, .05)), Vector((.075, 0, 0)),
                 across * .034, Vector((0, 0, .05)), material("cable_black", "#0a0909", .7))
        hook = head + across * (side - .003) - Vector((.012, 0, .085))
        mesh.box(hook, Vector((.05, 0, 0)), across * .032, Vector((0, 0, .03)), bronze())
    steps = round(lean.z / .29)
    for k in range(1, steps):
        tread = foot + lean * (k / steps) + across * .026
        mesh.box(tread - Vector((.012, 0, 0)), Vector((.10, 0, 0)), across * (WIDTH - .026),
                 Vector((0, 0, .022)), oak(), (0, k * .17))
    mesh.build("ladder_body", ladder)
    return ladder
