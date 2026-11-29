"""Build the YUB road-going McLaren F1 in magnesium silver."""
import math
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from assets.vehicles.road_car import (
    alloy_wheel, assemble, bodywork, box, cabin, ellipsoid, interior, keep_transform, label, line,
    materials, panel, pipe, powertrain, profile, skin_height,
)

TITLE = "McLaren F1"
AXLES = (-1.35, 1.368)
STATIONS = (
    (-2.171, .645, .374, .024), (-2.10, .775, .409, .032),
    (-1.99, .853, .446, .045), (-1.73, .895, .530, .074),
    (-1.43, .911, .650, .057), (-1.14, .896, .659, .074),
    (-.81, .867, .685, .110), (-.63, .855, .652, .116),
    (-.32, .863, .628, .112), (0, .889, .634, .110),
    (.37, .913, .688, .109), (.65, .912, .706, .086),
    (.91, .908, .729, .066), (1.25, .909, .774, .045),
    (1.60, .900, .755, .036), (1.88, .885, .718, .046),
    (2.04, .851, .672, .028), (2.115, .794, .629, .014),
)
CANOPY = ((-.821, .719, .683), (-.211, .558, 1.100),
          (.355, .522, 1.111), (.881, .653, .719))


def exterior(mat, lid):
    nose_y = STATIONS[0][0]
    box("Front carbon splitter", (0, -2.092, .203), (1.61, .173, .049), mat["trim"], .023)
    box("Main cooling duct", (0, nose_y - .004, .282), (.73, .028, .115), mat["dark"], .024)
    for x in (-.53, .53):
        box("Side brake duct", (x, -2.158, .282), (.27, .032, .104), mat["dark"], .025)
        side = 1 if x > 0 else -1
        hood = profile(STATIONS, True)
        outline = ((.476, -1.979), (.590, -1.98), (.759, -1.929),
                   (.803, -1.704), (.802, -1.551), (.739, -1.536),
                   (.678, -1.581), (.550, -1.742))
        bed = [(side * a, y, skin_height(a, y, hood) + .021) for a, y in outline]
        panel("Smoked headlamp bed", bed, mat["dark"], .009, .004)
        line("Bonded lens edge", bed + bed[:1], .008, mat["trim"])
        for dx, y in ((.60, -1.877), (.706, -1.753)):
            z = skin_height(dx, y, hood) + .020
            ellipsoid("Projector reflector", (side * dx, y, z), (.049, .070, .017), mat["chrome"])
            ellipsoid("Projector glass", (side * dx, y - .019, z + .011), (.034, .041, .011), mat["lens"])
        lens = [(px, py, pz + .017) for px, py, pz in bed]
        panel("Headlamp cover", lens, mat["glass"], .007, .004)
        inlet = [(side * a, y, z) for a, y, z in ((.893, .175, .477), (.912, .455, .530),
                 (.917, .722, .593), (.922, .696, .474), (.900, .505, .425))]
        panel("Rear-quarter air intake", inlet, mat["dark"], .014, .006)
        line("Side intake edge", inlet + inlet[:1], .006, mat["trim"])
    box("Full-width rear grille", (0, 2.114, .469), (1.54, .042, .240), mat["dark"], .041)
    for index in range(58):
        x = (index - 28.5) * .025
        box("Fine grille slot", (x, 2.146, .496), (.0035, .004, .176), mat["trim"], .0008)
    for side in (-1, 1):
        for offset in (0, .152):
            x = side * (.540 + offset)
            p = (x, 2.146, .503)
            pipe("Circular ruby lamp", p, (x, 2.165, .503), .066, mat["red"], vertices=64)
            pipe("Circular lamp centre", (x, 2.166, .503), (x, 2.169, .503), .029,
                 mat["amber"] if offset else mat["red"], vertices=48)
        for offset in (0, .087):
            x = side * (.357 + offset)
            pipe("Polished exhaust outlet", (x, 2.080, .277), (x, 2.151, .277), .034, mat["chrome"], vertices=48)
            pipe("Exhaust bore", (x, 2.151, .277), (x, 2.153, .277), .026, mat["dark"], vertices=48)
    box("Rear number plate mount", (0, 2.157, .476), (.385, .013, .097), mat["trim"], .008)
    label("Rear vehicle identification", "McLAREN  F1", (0, 2.167, .455), (math.pi / 2, 0, math.pi), .046, mat["white"])
    label("Nose badge", "McLaren", (0, -2.076, .423), (.31, 0, 0), .046, mat["trim"])
    bpy.context.view_layer.update()
    for i in range(9):
        vent = box("Engine cover extraction slot", (0, .96 + i * .057, .757 + i * .004),
                   (.79 - i * .024, .021, .013), mat["trim"], .005)
        keep_transform(vent, lid)


def build(mat, root, body):
    lid = bodywork(STATIONS, AXLES, (.347, .358), True, mat["paint"], body)
    cabin(CANOPY, True, mat, body)
    interior(True, mat)
    powertrain(True, mat)
    exterior(mat, lid)
    for index, y in enumerate(AXLES):
        front = index == 0
        for sign in (-1, 1):
            alloy_wheel((sign * (.785 if front else .747), y, .311 if front else .322), sign,
                        .311 if front else .322, .236 if front else .303, True, mat, root, front)


if __name__ == "__main__":
    destination = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    assemble(TITLE, lambda: materials(True), build)
    bpy.ops.wm.save_as_mainfile(filepath=str(destination), compress=True)
