"""Build the original YUB McLaren F1 road-car master."""
import math
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from assets.vehicles.coachwork import Coachwork, edge_shape, fascias, greenhouse, grid, vent_mesh
from assets.vehicles.road_car import (
    alloy_wheel, assemble, box, ellipsoid, interior, keep_transform, label, line,
    materials, panel, pipe, powertrain,
)

TITLE = "McLaren F1"
AXLES = ((-1.329, .312), (1.389, .327))
# y, half-width, bonnet centre, shoulder, rocker height, rocker inset; all in metres.
SECTIONS = (
    (-2.295, .676, .322, .315, .181, .078),
    (-2.254, .769, .360, .350, .178, .075),
    (-2.169, .840, .390, .365, .168, .068),
    (-2.018, .884, .454, .447, .153, .067),
    (-1.795, .902, .510, .556, .151, .068),
    (-1.585, .922, .568, .645, .144, .070),
    (-1.334, .924, .612, .678, .143, .061),
    (-1.111, .906, .633, .650, .143, .075),
    (-.915, .887, .660, .629, .139, .084),
    (-.715, .872, .662, .636, .136, .061),
    (-.462, .862, .647, .645, .134, .060),
    (-.076, .864, .654, .657, .134, .069),
    (.270, .884, .687, .684, .137, .057),
    (.570, .911, .709, .711, .138, .052),
    (.907, .916, .736, .738, .143, .046),
    (1.210, .916, .786, .761, .147, .050),
    (1.470, .904, .802, .784, .152, .050),
    (1.760, .895, .792, .771, .158, .045),
    (1.916, .877, .767, .741, .177, .045),
    (1.992, .816, .740, .714, .233, .077),
)
CANOPY = ((-.901, .743, .663), (-.318, .495, 1.097),
          (.185, .472, 1.116), (1.141, .642, .783))


def lamps(shape, side, mat):
    silhouette = ((.600, -2.130), (.840, -2.118), (.932, -2.029), (.925, -1.844),
                  (.867, -1.723), (.764, -1.693), (.644, -1.848), (.562, -2.032))
    outline = tuple((x * side, y) for x, y in silhouette)
    shape.hood_part("Flush headlamp carbon bucket", outline, mat["dark"], .0045)
    for dx, y, length in ((.695, -1.980, .050), (.826, -1.915, .062)):
        x, yy, z = shape.top(side * dx, y, .008)
        ellipsoid("Sealed optical reflector", (x, yy, z), (.038, length, .013), mat["chrome"])
        ellipsoid("Projector lens", (x, yy - .015, z + .008), (.024, .025, .012), mat["lens"])
    shape.hood_part("Bowed flush optical cover", outline, mat["glass"], .023)
    indicator = tuple((side * x, y) for x, y in
                      ((.604, -2.182), (.810, -2.164), (.834, -2.139), (.619, -2.142)))
    shape.hood_part("Slim amber indicator insert", indicator, mat["amber"], .004)


def exterior(shape, mat, lid, doors):
    for side, door, _ in doors:
        lamps(shape, side, mat)
        fascias(shape, edge_shape(.47, .246, .292, .053), mat["dark"], True, side=side)
        shape.side_part("Sculpted triangular cooling intake", side,
                               ((-.096, .62), (.148, .54), (.516, .19), (.784, .172),
                                (.676, .485), (.339, .602)), mat["dark"], .005)
        shape.side_part("Shadow inside side intake", side,
                        ((.205, .56), (.509, .224), (.758, .195), (.633, .431), (.401, .541)),
                        mat["trim"], .008)
        for j in range(4):
            y = .42 + j * .059
            line("Fine intake vane", [shape.side(side, y, .46 - .020 * j, .008),
                                      shape.side(side, y + .058, .32 - .022 * j, .008)], .004, mat["dark"])
        release = shape.side_part("Recessed handle", side,
                                  ((.20, .073), (.290, .080), (.324, .125), (.203, .130)), mat["dark"], .005)
        bpy.context.view_layer.update()
        keep_transform(release, door)
        for offset in (0, .147):
            x = side * (.548 + offset)
            y = shape.top(x / .816, shape.back)[1] + .019
            pipe("Rear lamp bevel", (x, y, .638), (x, y + .019, .638), .067, mat["trim"], vertices=64)
            pipe("Circular tail lens", (x, y + .018, .638), (x, y + .026, .638), .058, mat["red"], vertices=64)
            pipe("Indicator lens centre", (x, y + .025, .638), (x, y + .032, .638),
                 .030, mat["amber"] if offset else mat["red"], vertices=48)
        for level in (.493, .543):
            for x in (.31, .665):
                fascias(shape, edge_shape(x, level, .132, .018), mat["dark"], False, side=side)
        for offset in (-.052, .049):
            x = side * (.252 + offset)
            pipe("Recessed stainless exhaust outlet", (x, 1.976, .328), (x, 2.018, .328), .044, mat["chrome"], vertices=48)
            pipe("Dark exhaust tube", (x, 2.016, .328), (x, 2.020, .328), .036, mat["dark"], vertices=48)
        for i in range(3):
            ys = .998 + i * .145
            vent = shape.hood_part("Engine cover louvre", [(side * x, y) for x, y in
                                    ((.445, ys), (.560, ys + .005), (.573, ys + .038), (.442, ys + .034))],
                                   mat["trim"], .005)
            bpy.context.view_layer.update()
            keep_transform(vent, lid)
    fascias(shape, edge_shape(0, .642, .758, .073, power=5), mat["dark"], False)
    fascias(shape, edge_shape(0, .342, .499, .102, power=4.7), mat["dark"], False)
    vent_mesh("Inset rear grille mesh", shape, (0, .643), 1.01, .115, False, mat["trim"], .022)
    for i in range(7):
        box("Rear diffuser vertical fence", ((i - 3) * .13, 1.977, .245), (.013, .145, .063), mat["trim"], .003)
    label("Rear model script", "McLaren", (0, 2.024, .618), (math.pi / 2, 0, math.pi), .038, mat["alloy"])
    label("Nose badge", "McLaren", (0, -2.175, .399), (.37, 0, 0), .030, mat["trim"])
    scoop_rows = [[(u * w, y, z - .020 * abs(u) ** 2) for u in (-1, -.8, -.45, 0, .45, .8, 1)]
                  for y, w, z in ((-.264, .146, 1.122), (-.203, .165, 1.148),
                                   (-.020, .158, 1.151), (.165, .125, 1.120), (.295, .092, 1.077))]
    grid("Roof ram-air scoop", scoop_rows, mat["paint"])
    panel("Roof scoop mouth", [(-.130, -.256, 1.108), (.130, -.256, 1.108),
                              (.115, -.232, 1.135), (-.115, -.232, 1.135)], mat["dark"], .006, .004)
    for side in (-1, 1):
        w = side * .572
        line("Windscreen wiper", ((w, -.816, .667), (side * .20, -.890, .687),
                                 (-side * .135, -.850, .718)), .006, mat["trim"])


def build(mat, root, body):
    shape = Coachwork(SECTIONS, AXLES, ((.365, .362), (.383, .373)), True)
    doors = greenhouse(CANOPY, True, -.89, .686, body, mat)
    lid = shape.build(body, mat, -.894, .862, 1.758, doors)
    interior(True, mat)
    powertrain(True, mat)
    exterior(shape, mat, lid, doors)
    for front, (y, radius) in zip((True, False), AXLES):
        for sign in (-1, 1):
            alloy_wheel((sign * (.780 if front else .745), y, radius), sign,
                        radius, .234 if front else .312, True, mat, root, front)


if __name__ == "__main__":
    destination = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    assemble(TITLE, lambda: materials(True), build)
    bpy.ops.wm.save_as_mainfile(filepath=str(destination), compress=True)
