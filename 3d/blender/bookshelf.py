"""bookshelf: the full left wall, lit from inside, with instanced books.

Every book is an instance of a few one-material meshes (cover, pages, foil),
so the browser draws all of them in a handful of calls.
"""
import math
import random
import bpy
from mathutils import Matrix, Vector
from common import MeshBuilder, empty, material
from lab_room import HALF_WIDTH, bronze, oak
from round_table import lathe

WALL = -HALF_WIDTH + .045       # face of the wall panels
LENGTH, DEPTH = 7.1, .38
BAYS, ROWS = 7, 7
CABINET, TOP = .78, 4.56        # closed doors below, open shelves above
BOARD = .03
BAY, ROW = LENGTH / BAYS, (TOP - CABINET) / ROWS
COVERS = {"ivory": ("#a89c8a", 5), "stone": ("#7d746a", 5), "charcoal": ("#2c2a2b", 6),
          "umber": ("#4b3528", 4), "black": ("#121112", 5), "red": ("#8e1a22", .3)}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def at(depth, along, height):
    """A point by distance from the wall, along the shelf and above the floor."""
    return Vector((WALL + depth, along - LENGTH / 2, height))


def frame():
    mesh = MeshBuilder()
    mesh.box(at(.03, .02, .02), X * (DEPTH - .08), Y * (LENGTH - .04), Z * .08,
             material("shadow_gap", "#080707", .9))
    mesh.box(at(0, 0, .10), X * (DEPTH + .03), Y * LENGTH, Z * (CABINET - .10), oak())
    for bay in range(BAYS):
        for half in range(2):       # flush doors with a shadow line between them
            start = bay * BAY + half * BAY / 2
            mesh.box(at(DEPTH + .03, start + .004, .11), X * .014, Y * (BAY / 2 - .008),
                     Z * (CABINET - .13), oak(), (bay * .53 + half * .29, 0))
    for row in range(1, ROWS + 1):
        mesh.box(at(0, 0, CABINET + row * ROW - BOARD), X * DEPTH, Y * LENGTH, Z * BOARD,
                 oak(), (0, row * .31))
        mesh.box(at(DEPTH, 0, CABINET + row * ROW - BOARD + .009), X * .004, Y * LENGTH, Z * .012,
                 bronze())
    for bay in range(BAYS):         # slim upright pulls where each pair of doors meets
        for side in (-1, 1):
            pull = at(DEPTH + .044, (bay + .5) * BAY + side * .022 - .004, .44)
            mesh.box(pull, X * .012, Y * .008, Z * .18, bronze())
    for bay in range(BAYS + 1):
        edge = min(max(bay * BAY - .009, 0), LENGTH - .018)
        mesh.box(at(0, edge, CABINET), X * (DEPTH + .006), Y * .018, Z * (TOP - CABINET), bronze())
    return mesh


def light_strips():
    glow = material("shelf_light_glow", "#ffc48a", .5, glow=2.0)
    mesh = MeshBuilder()
    for bay in range(BAYS):
        for row in range(ROWS):
            under = CABINET + (row + 1) * ROW - BOARD
            mesh.box(at(.012, bay * BAY + .03, under - .012), X * .014, Y * (BAY - .06),
                     Z * .012, glow)
    return mesh


def book_meshes():
    """Unit books: x = depth with the spine at 1, y = thickness, z = height."""
    joint, arc = .955, 4            # where the boards end and the round spine starts

    def spine(t, lift=0.0):
        return joint + (1 - joint) * math.sin(math.pi * t) + lift

    def strip(mesh, y0, y1, z0, z1, mat, lift=0.0):
        """Part of the round spine between two heights."""
        for k in range(arc):
            a, b = y0 + (y1 - y0) * k / arc, y0 + (y1 - y0) * (k + 1) / arc
            mesh.face([(spine(a, lift), a, z0), (spine(b, lift), b, z0),
                       (spine(b, lift), b, z1), (spine(a, lift), a, z1)], mat, Vector((99, .5, .5)))

    def finish(mesh, name, smooth=0):
        obj = mesh.build(name, smooth=smooth)
        data = obj.data
        bpy.data.objects.remove(obj)
        return data

    meshes = {}
    for name, (colour, _) in COVERS.items():
        cover, mat = MeshBuilder(), material(f"book_{name}", colour, .75)
        for low in (0, .9):
            cover.box((0, low, 0), X * joint, Y * .1, Z, mat)
        strip(cover, 0, 1, 0, 1, mat)
        for z in (0, 1):
            rim = [(spine(k / arc), k / arc, z) for k in range(arc + 1)]
            cover.face(rim, mat, Vector((.97, .5, 99 if z else -99)))
        meshes[name] = finish(cover, f"book_cover_{name}", 40)
    pages = MeshBuilder()
    pages.box((.03, .1, .015), X * .93, Y * .8, Z * .97, material("book_paper", "#cfc3ae", .95))
    meshes["pages"] = finish(pages, "book_pages")
    gold = material("bronze_inlay", "#c08a52", .3, .8)
    lines, title = MeshBuilder(), MeshBuilder()
    for z in (.10, .125, .86, .885):
        strip(lines, .06, .94, z, z + .008, gold, .003)
    for z, width in ((.80, .30), (.765, .36), (.73, .22), (.69, .34), (.16, .16)):
        strip(title, .5 - width, .5 + width, z, z + .016, gold, .003)
    meshes["lines"], meshes["title"] = finish(lines, "book_lines"), finish(title, "book_title")
    return meshes


class Library:
    def __init__(self, parent):
        self.pick, self.meshes, self.count = random.Random(4), book_meshes(), 0
        self.groups = {name: empty(f"books_{name}", parent) for name in self.meshes}

    def place(self, matrix, cover, foil):
        for name in (cover, "pages", *([foil] if foil else [])):
            obj = bpy.data.objects.new(f"book_{name}_{self.count:03}", self.meshes[name])
            bpy.context.collection.objects.link(obj)
            obj.parent = self.groups[name]
            obj.matrix_local = matrix
        self.count += 1

    def cover(self):
        return self.pick.choices(list(COVERS), [weight for _, weight in COVERS.values()])[0]

    def upright(self, start, end, floor):
        """Fill start..end with sets of similar books."""
        pick, along = self.pick, start
        while along < end - .05:
            cover, foil = self.cover(), pick.choice(["lines", "title", "title", None])
            tall, deep = pick.uniform(.21, .36), pick.uniform(.17, .23)
            thick = pick.uniform(.02, .042)
            for _ in range(1 if cover == "red" else pick.randint(2, 6)):
                if along + thick > end:
                    return
                size = Matrix.Diagonal((deep, thick * .96, tall * pick.uniform(.97, 1.03), 1))
                self.place(Matrix.Translation(at(DEPTH - .05 - deep, along, floor)) @ size, cover, foil)
                along += thick

    def stack(self, along, floor):
        """A few books lying flat, spines to the room. Returns the top height."""
        for _ in range(self.pick.randint(2, 4)):
            wide, thick = self.pick.uniform(.24, .32), self.pick.uniform(.025, .04)
            deep = self.pick.uniform(.18, .22)
            lying = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
            where = at(DEPTH - .05 - deep, along + wide + self.pick.uniform(-.01, .01), floor)
            self.place(Matrix.Translation(where) @ lying @ Matrix.Diagonal((deep, thick * .97, wide, 1)),
                       self.cover(), None)
            floor += thick
        return floor


VASES = ([(.05, 0), (.075, .05), (.08, .12), (.05, .19), (.025, .23), (.032, .27)],
         [(.04, 0), (.09, .06), (.10, .11), (.075, .16), (.05, .175)],
         [(.045, 0), (.05, .16), (.045, .24), (.028, .27), (.028, .30)])


def rounded(profile, steps=5):
    """Pass a smooth curve through the profile's points."""
    padded, curve = [profile[0], *profile, profile[-1]], []
    for a, b, c, d in zip(padded, padded[1:], padded[2:], padded[3:]):
        for k in range(steps):
            t = k / steps
            curve.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t +
                                     (3 * q - p - 3 * r + s) * t ** 3)
                               for p, q, r, s in zip(a, b, c, d)))
    return [*curve, profile[-1]]


def vase(mesh, where, shape, mat):
    """Stand a vase with its foot centred on the point `where`."""
    start = len(mesh.verts)
    loops = lathe(mesh, rounded(VASES[shape]), lambda _: mat, sides=32)
    mesh.face(loops[-1], material("shadow_gap", "#080707", .9), Z * 99)
    for k in range(start, len(mesh.verts)):
        mesh.verts[k] = mesh.verts[k] + where


def fill(shelf):
    library, objects = Library(shelf), MeshBuilder()
    clay = [material("ceramic_ivory", "#a89c8b", .6), material("ceramic_black", "#1a1819", .35)]
    pick = library.pick
    for bay in range(BAYS):
        for row in range(ROWS):
            low, high = bay * BAY + .03, (bay + 1) * BAY - .03
            floor = CABINET + row * ROW + .001
            layout = (bay * 2 + row * 3) % 5    # keeps open space evenly spread
            if layout == 0:
                library.upright(low, high, floor)
            elif layout == 1:
                library.upright(low, low + .58, floor)
                vase(objects, at(DEPTH * .5, high - .2, floor), pick.randrange(3), pick.choice(clay))
            elif layout == 2:
                library.upright(low + .44, high, floor)
                library.stack(low + .05, floor)
            elif layout == 3:
                library.upright(low, low + .36, floor)
                library.upright(high - .34, high, floor)
            else:
                top = library.stack(low + .10, floor)
                vase(objects, at(DEPTH * .5, low + .25, top), 1, clay[1])
                library.upright(high - .42, high, floor)
    objects.build("shelf_objects", shelf, smooth=50)
    return library.count


def build():
    shelf = empty("bookshelf")
    frame().build("shelf_frame", shelf)
    light_strips().build("shelf_lights", shelf)
    print("books:", fill(shelf))
    return shelf
