"""Build the original YUB Lamborghini Countach LP400 Periscopio master."""
import math
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from assets.vehicles.coachwork import Coachwork, edge_shape, fascias, greenhouse, grid, vent_mesh
from assets.vehicles.road_car import (
    alloy_wheel, assemble, box, control, interior, keep_transform, label,
    line, materials, panel, pipe, powertrain,
)

TITLE = "Lamborghini Countach LP400"
AXLES = ((-1.225, .321), (1.225, .322))
SECTIONS = (
    (-2.158, .720, .352, .341, .230, .076),
    (-2.114, .791, .380, .369, .227, .068),
    (-1.987, .850, .435, .438, .211, .067),
    (-1.825, .875, .487, .506, .175, .059),
    (-1.656, .903, .538, .573, .155, .052),
    (-1.445, .928, .600, .655, .150, .042),
    (-1.230, .936, .630, .688, .139, .048),
    (-.996, .928, .655, .690, .132, .051),
    (-.797, .913, .683, .694, .128, .072),
    (-.557, .895, .693, .703, .128, .078),
    (-.250, .888, .702, .702, .126, .072),
    (.060, .899, .708, .710, .124, .074),
    (.352, .913, .722, .718, .127, .063),
    (.647, .933, .740, .744, .139, .059),
    (.950, .945, .753, .756, .144, .057),
    (1.230, .945, .770, .775, .144, .051),
    (1.484, .935, .757, .762, .174, .065),
    (1.720, .913, .731, .729, .191, .073),
    (1.929, .869, .704, .709, .245, .086),
    (1.982, .841, .688, .682, .270, .083),
)
CANOPY = ((-.832, .717, .687), (-.260, .551, 1.058),
          (.336, .513, 1.067), (.881, .681, .756))


def lamps(shape, side, mat, body):
    lamp_outline = tuple((side * x, y) for x, y in
                         ((.487, -1.855), (.891, -1.853), (.918, -1.536), (.538, -1.502)))
    pivot = shape.top(side * .691, -1.493, -.009)
    hinge = control(("Left" if side > 0 else "Right") + " | headlamp X", pivot, body)
    lid = shape.hood_part("Body-colour pop-up lid", lamp_outline, mat["paint"], .007)
    strip = [shape.top(x, y, .005) for x, y in lamp_outline]
    border = line("Thin pop-up panel joints", strip + strip[:1], .0023, mat["trim"])
    px, py, pz = shape.top(side * .69, -1.802, -.034)
    housing = box("Rectangular retractable lamp nacelle", (px, py, pz),
                  (.348, .102, .087), mat["trim"], .016, (.26, 0, 0))
    lenses = []
    for dx in (-.069, .069):
        x = px + dx
        lenses.append(pipe("Round reflector bowl", (x, py - .047, pz + .002), (x, py - .064, pz),
                           .050, mat["chrome"], vertices=36))
        lenses.append(pipe("Fluted sealed beam", (x, py - .065, pz), (x, py - .069, pz - .002),
                           .045, mat["lens"], vertices=36))
    bpy.context.view_layer.update()
    for obj in (lid, border, housing, *lenses):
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
    daytime = tuple((side * x, y) for x, y in
                    ((.466, -2.047), (.873, -2.043), (.901, -1.925), (.556, -1.929)))
    shape.hood_part("Front marker recessed gasket", daytime, mat["trim"], .005)
    for name, start, end, m in (("Fluted clear running lamp", .530, .723, "lens"),
                                ("Recessed turn signal", .729, .846, "amber")):
        shape.hood_part(name, [(side * start, -2.025), (side * end, -2.020),
                              (side * (end + .015), -1.942), (side * (start + .041), -1.947)], mat[m], .0085)


def exterior(shape, mat, body, lid, doors):
    fascias(shape, edge_shape(0, .271, .656, .062, power=4.3), mat["dark"], True)
    vent_mesh("Front inset grille screen", shape, (0, .272), 1.20, .084, True, mat["trim"], .016)
    for side, door, _ in doors:
        lamps(shape, side, mat, body)
        fog = [(side * x, z) for x, z in edge_shape(.318, .271, .074, .039)]
        fascias(shape, fog, mat["lens"], True, lift=.012)
        naca = shape.side_part("Flattened triangular NACA mouth", side,
                               ((-.260, .365), (.031, .362), (.413, .237), (.585, .225),
                                (.616, .277), (.597, .478), (.530, .505), (.011, .408)),
                               mat["dark"], .006)
        bpy.context.view_layer.update()
        keep_transform(naca, door)
        raise_duct = [
            [(side * x, y, z) for x, z in ((inside, low), (inside + .018, high),
                                          (outside - .014, high - .007), (outside, low - .010))]
            for y, inside, outside, low, high in ((.455, .651, .683, .748, .766),
                                                 (.587, .657, .740, .756, .825),
                                                 (.728, .647, .810, .758, .878),
                                                 (.858, .643, .866, .756, .914),
                                                 (.991, .642, .885, .758, .924),
                                                 (1.142, .663, .893, .769, .860),
                                                 (1.261, .704, .905, .773, .802))
        ]
        grid("Periscopio cooling box", raise_duct, mat["paint"], .010)
        panel("Inboard cooling box grille", [(side * .641, .603, .768), (side * .633, .976, .771),
                                            (side * .634, .986, .906), (side * .648, .743, .855)],
              mat["dark"], .006, .007)
        for i in range(5):
            line("Fine cooling intake vane", [(side * .630, .757 + .04 * i, .786),
                                              (side * .630, .757 + .04 * i, .867 + .004 * i)],
                 .003, mat["trim"])
        panel("Side marker", [shape.side(side, y, t, .004)
                             for y, t in ((-1.774, .416), (-1.723, .416), (-1.723, .354), (-1.774, .353))],
              mat["amber"], .003, .003)
        ll = edge_shape(.551, .521, .247, .085, power=4.5)
        fascias(shape, ll, mat["dark"], False, side=side)
        for i, (material, width) in enumerate((("lens", .051), ("red", .071), ("amber", .063))):
            x = side * (.383 + .146 * i)
            y = shape.top(x / .841, shape.back)[1] + .028
            box("Original rear lamp insert", (x, y, .525), (width * 2, .026, .111), mat[material], .009)
            for rib in range(12):
                box("Moulded tail lamp facets", (x, y + .014, .472 + rib * .0095),
                    (width * 1.82, .002, .002), mat[material], .0006)
        for offset in (0, .094):
            x = side * (.382 + offset)
            pipe("Rounded stainless exhaust tips", (x, 1.952, .257), (x, 2.019, .241),
                 .037, mat["chrome"], vertices=48)
            pipe("Deep exhaust aperture", (x, 2.018, .241), (x, 2.022, .240),
                 .030, mat["dark"], vertices=48)
        for i in range(3):
            y = 1.148 + i * .094
            vent = shape.hood_part("Stamped engine cover ventilation",
                                   [(side * x, yy) for x, yy in ((.155, y), (.586, y + .005),
                                                                (.582, y + .036), (.151, y + .030))],
                                   mat["trim"], .004)
            bpy.context.view_layer.update()
            keep_transform(vent, lid)
        line("Windscreen wiper", [(side * .544, -.752, .692), (side * .236, -.813, .701),
                                 (-side * .106, -.752, .743)], .0055, mat["trim"])
    fascias(shape, edge_shape(0, .520, .221, .079, power=4), mat["trim"], False)
    label("Tail script", "Lamborghini", (0, 2.016, .508), (math.pi / 2, 0, math.pi), .034, mat["alloy"])
    label("Model designation", "countach", (0, 2.016, .476), (math.pi / 2, 0, math.pi), .026, mat["alloy"])
    shape.hood_part("Small cloak-shaped nose badge", ((-.033, -2.028), (.033, -2.028),
                                  (.034, -1.985), (0, -1.967), (-.034, -1.985)), mat["dark"], .004)
    box("Rear-view periscope channel", (0, .033, 1.064), (.072, .46, .020), mat["paint"], .009)
    box("Periscope rear-view aperture", (0, .221, 1.076), (.048, .036, .007), mat["dark"], .004)


def build(mat, root, body):
    shape = Coachwork(SECTIONS, AXLES, ((.359, .359), (.372, .360)), False)
    doors = greenhouse(CANOPY, False, -.730, .633, body, mat)
    lid = shape.build(body, mat, -.838, .764, 1.675, doors)
    interior(False, mat)
    powertrain(False, mat)
    exterior(shape, mat, body, lid, doors)
    for front, (y, radius) in zip((True, False), AXLES):
        for sign in (-1, 1):
            alloy_wheel((sign * (.772 if front else .789), y, radius), sign,
                        radius, .204 if front else .222, False, mat, root, front)


if __name__ == "__main__":
    destination = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    assemble(TITLE, lambda: materials(False), build)
    bpy.ops.wm.save_as_mainfile(filepath=str(destination), compress=True)
