"""bookshelf: the full left wall, lit from inside, with instanced books.

Every book is an instance of a few one-material meshes (cover, pages, foil),
so the browser draws all of them in a handful of calls.
"""
import random
import bpy
from mathutils import Matrix, Vector
from common import MeshBuilder, empty, material
from lab_room import HALF_WIDTH, bronze, oak
from round_table import lathe

WALL = -HALF_WIDTH + .045       # face of the wall panels
LENGTH, DEPTH = 5.4, .36
BAYS, ROWS = 5, 5
CABINET, TOP = .72, 3.46        # closed doors below, open shelves above
BOARD = .03
BAY, ROW = LENGTH / BAYS, (TOP - CABINET) / ROWS
COVERS = {"ivory": ("#a89c8a", 5), "stone": ("#7d746a", 5), "charcoal": ("#2c2a2b", 6),
          "umber": ("#4b3528", 4), "black": ("#121112", 5), "red": ("#8e1a22", 1)}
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
    def single(name, boxes, mat):
        mesh = MeshBuilder()
        for low, high in boxes:
            size = Vector(high) - Vector(low)
            mesh.box(low, X * size.x, Y * size.y, Z * size.z, mat)
        obj = mesh.build(name)
        data = obj.data
        bpy.data.objects.remove(obj)
        return data
    cover = [((0, 0, 0), (.97, .1, 1)), ((0, .9, 0), (.97, 1, 1)), ((.97, 0, 0), (1, 1, 1))]
    meshes = {name: single(f"book_cover_{name}", cover, material(f"book_{name}", colour, .75))
              for name, (colour, _) in COVERS.items()}
    meshes["pages"] = single("book_pages", [((.03, .1, .015), (.97, .9, .985))],
                             material("book_paper", "#cfc3ae", .95))
    meshes["foil"] = single("book_foil", [((1, .12, .80), (1.004, .88, .815)),
                                          ((1, .12, .16), (1.004, .88, .172))],
                            material("bronze_inlay", "#c08a52", .3, .8))
    return meshes


class Library:
    def __init__(self, parent):
        self.pick, self.meshes, self.count = random.Random(4), book_meshes(), 0
        self.groups = {name: empty(f"books_{name}", parent) for name in self.meshes}

    def place(self, matrix, cover, foil):
        for name in (cover, "pages", *(["foil"] if foil else [])):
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
            cover, foil = self.cover(), pick.random() < .45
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
                       self.cover(), False)
            floor += thick
        return floor


VASES = ([(.05, 0), (.075, .05), (.08, .12), (.05, .19), (.025, .23), (.032, .27)],
         [(.04, 0), (.09, .06), (.10, .11), (.075, .16), (.05, .175)],
         [(.045, 0), (.05, .16), (.045, .24), (.028, .27), (.028, .30)])


def vase(mesh, where, shape, mat):
    """Stand a vase with its foot centred on the point `where`."""
    start = len(mesh.verts)
    loops = lathe(mesh, VASES[shape], lambda _: mat, sides=16)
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
    objects.build("shelf_objects", shelf)
    return library.count


def build():
    shelf = empty("bookshelf")
    frame().build("shelf_frame", shelf)
    light_strips().build("shelf_lights", shelf)
    print("books:", fill(shelf))
    return shelf
