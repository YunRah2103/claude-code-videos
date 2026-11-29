"""Build the YUB Lamborghini Countach LP400 Periscopio."""
import math
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from assets.vehicles.road_car import (
    alloy_wheel, assemble, bodywork, box, cabin, control, interior, keep_transform,
    label, line, loft, materials, panel, pipe, powertrain, skin_height,
)

TITLE = "Lamborghini Countach LP400"
AXLES = (-1.225, 1.225)
STATIONS = (
    (-2.158, .718, .367, .015), (-2.121, .794, .400, .021),
    (-1.91, .858, .463, .035), (-1.61, .894, .550, .045),
    (-1.37, .911, .628, .045), (-1.18, .905, .660, .036),
    (-.95, .893, .674, .049), (-.81, .883, .683, .079),
    (-.61, .878, .687, .125), (-.26, .875, .690, .133),
    (.25, .885, .694, .129), (.65, .920, .700, .100),
    (.91, .945, .730, .081), (1.20, .943, .739, .058),
    (1.60, .923, .724, .049), (1.87, .892, .684, .033),
    (1.982, .870, .657, .030),
)
CANOPY = ((-.822, .743, .685), (-.237, .553, 1.062),
          (.355, .548, 1.070), (.925, .688, .731))


def headlight(side, mat, body):
    hinge = control(("Left" if side > 0 else "Right") + " | headlamp X",
                    (side * .582, -1.577, .544), body)
    rows = []
    for i in range(10):
        t = i / 9
        y = -1.894 + .315 * t
        rows.append([(side * x, y, skin_height(x, y, STATIONS) + .008)
                     for x in (.414 + .007 * t, .56 + .01 * t, .739 + .02 * t)])
    seam_points = [row[0] for row in rows] + [row[-1] for row in reversed(rows)]
    seam = line("Stowed pop-up panel seam", seam_points + seam_points[:1], .0035, mat["trim"])
    top = loft("Pop-up headlamp lid", rows, mat["paint"])
    housing = box("Retractable headlamp housing", (side * .578, -1.845, .433),
                  (.31, .094, .097), mat["trim"], .013, (.22, 0, 0))
    lenses = []
    for delta in (-.070, .070):
        x = side * .578 + delta
        lenses.append(pipe("Circular sealed-beam reflector", (x, -1.869, .439), (x, -1.901, .436),
                           .056, mat["chrome"], vertices=40))
        lenses.append(pipe("Sealed-beam lens", (x, -1.900, .436), (x, -1.906, .435),
                           .052, mat["lens"], vertices=40))
    bpy.context.view_layer.update()
    for obj in (seam, top, housing, *lenses):
        keep_transform(obj, hinge)
    for obj in (housing, *lenses):
        for channel in ("hide_render", "hide_viewport"):
            driver = obj.driver_add(channel).driver
            angle = driver.variables.new()
            angle.name = "angle"
            angle.type = "TRANSFORMS"
            angle.targets[0].id = hinge
            angle.targets[0].transform_type = "ROT_X"
            angle.targets[0].transform_space = "LOCAL_SPACE"
            driver.expression = "angle > -0.08"


def exterior(mat, body, lid):
    box("Black front air dam", (0, -2.107, .214), (1.55, .117, .081), mat["trim"], .024)
    box("Recessed rectangular intake", (0, -2.170, .256), (.73, .023, .104), mat["dark"], .013)
    for i in range(3):
        box("Horizontal grille blade", (0, -2.187, .228 + .026 * i), (.702, .014, .007), mat["trim"], .003)
    for side in (-1, 1):
        box("Front combination light gasket", (side * .52, -2.146, .316),
            (.333, .031, .071), mat["trim"], .010)
        box("Inboard clear parking light", (side * .463, -2.166, .316),
            (.166, .019, .051), mat["lens"], .007)
        box("Outboard orange indicator", (side * .620, -2.162, .316),
            (.122, .021, .053), mat["amber"], .006)
        headlight(side, mat, body)
        duct = [(side * a, y, z) for a, y, z in ((.884, -.153, .555), (.898, .329, .648),
                (.921, .648, .654), (.921, .649, .513), (.901, .317, .500))]
        panel("Original NACA side duct", duct, mat["dark"], .018, .009)
        line("NACA intake flange", duct + duct[:1], .007, mat["trim"])
        quarter = [(side * a, y, z) for a, y, z in ((.636, .449, .747), (.717, .808, .728),
                   (.752, 1.041, .758), (.709, .955, .884), (.657, .658, .835))]
        panel("Raised cooling intake body", quarter, mat["paint"], .046, .019)
        panel("Cooling intake mouth",
              [(side * a, y, z) for a, y, z in ((.706, .854, .806), (.754, 1.022, .768),
                                                   (.718, .964, .856))], mat["dark"], .032, .008)
        box("Rear lamp housing", (side * .592, 1.998, .499), (.466, .038, .184), mat["dark"], .015)
        for i, (material, width) in enumerate((("lens", .100), ("red", .135), ("amber", .126))):
            x = side * (.453 + .135 * i)
            box("Tail lamp lens " + material, (x, 2.027, .514), (width, .020, .117), mat[material], .007)
            for rib in range(6):
                box("Moulded lamp fluting", (x, 2.040, .470 + rib * .017),
                    (width - .014, .002, .002), mat[material], .0006)
        for offset in (0, .092):
            x = side * (.405 + offset)
            pipe("Quad exhaust outlet", (x, 1.965, .267), (x, 2.029, .248), .036, mat["chrome"], vertices=40)
            pipe("Exhaust bore", (x, 2.027, .249), (x, 2.032, .247), .028, mat["dark"], vertices=40)
    box("Rear black valance", (0, 1.966, .296), (1.55, .105, .079), mat["trim"], .022)
    box("Rear licence surround", (0, 2.010, .499), (.380, .018, .119), mat["trim"], .009)
    label("Rear identification", "COUNTACH", (0, 2.023, .482), (math.pi / 2, 0, math.pi), .044, mat["chrome"])
    label("Nose identification", "LAMBORGHINI", (0, -2.087, .425), (.27, 0, 0), .032, mat["trim"])
    bpy.context.view_layer.update()
    for i in range(8):
        vent = box("Engine deck louvre", (0, 1.089 + .062 * i, .746 - .001 * i),
                   (.92, .027, .015), mat["trim"], .004)
        keep_transform(vent, lid)


def build(mat, root, body):
    lid = bodywork(STATIONS, AXLES, (.348, .364), False, mat["paint"], body)
    cabin(CANOPY, False, mat, body)
    interior(False, mat)
    powertrain(False, mat)
    exterior(mat, body, lid)
    for index, y in enumerate(AXLES):
        front = index == 0
        for sign in (-1, 1):
            alloy_wheel((sign * (.75 if front else .76), y, .311 if front else .322), sign,
                        .311 if front else .322, .205 if front else .222, False, mat, root, front)


if __name__ == "__main__":
    destination = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    assemble(TITLE, lambda: materials(False), build)
    bpy.ops.wm.save_as_mainfile(filepath=str(destination), compress=True)
