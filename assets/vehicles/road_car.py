"""Shared original road-car geometry and pose controls for the YUB vehicle library."""
import math

import bpy

from assets.materials.yub_cinematic import box, ellipsoid, grain, mesh, pipe, soften, surface
from assets.vehicles.porsche_959.asset import control, keep_transform


def panel(name, points, mat, depth=.012, bevel=.005):
    obj = mesh(name, points, [tuple(range(len(points)))], mat)
    solid = obj.modifiers.new("Panel thickness", "SOLIDIFY")
    solid.thickness = depth
    solid.offset = 0
    return soften(obj, bevel)


def loft(name, rows, mat, smooth=False):
    width = len(rows[0])
    faces = [
        (i * width + j, i * width + j + 1, (i + 1) * width + j + 1, (i + 1) * width + j)
        for i in range(len(rows) - 1)
        for j in range(width - 1)
    ]
    obj = mesh(name, [p for row in rows for p in row], faces, mat)
    solid = obj.modifiers.new("Skin thickness", "SOLIDIFY")
    solid.thickness = .008
    if smooth:
        for face in obj.data.polygons:
            face.use_smooth = True
    return obj


def line(name, points, radius, mat):
    path = bpy.data.curves.new(name, "CURVE")
    path.dimensions = "3D"
    path.bevel_depth = radius
    path.bevel_resolution = 3
    spline = path.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, xyz in zip(spline.points, points):
        point.co = (*xyz, 1)
    obj = bpy.data.objects.new(name, path)
    bpy.context.collection.objects.link(obj)
    path.materials.append(mat)
    return obj


def label(name, value, location, rotation, size, mat):
    data = bpy.data.curves.new(name, "FONT")
    data.body = value
    data.align_x = "CENTER"
    data.size = size
    data.extrude = .0007
    data.materials.append(mat)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def profile(stations, rounded):
    """Sample the body with monotone cubic slopes on rounded coachwork."""
    widths = [b[0] - a[0] for a, b in zip(stations, stations[1:])]
    slopes = [tuple((v - u) / width for u, v in zip(a[1:], b[1:]))
              for a, b, width in zip(stations, stations[1:], widths)]

    def tangent(a, b):
        return tuple(2 * u * v / (u + v) if u * v > 0 else 0 for u, v in zip(a, b))

    tangents = [slopes[0], *(tangent(a, b) for a, b in zip(slopes, slopes[1:])), slopes[-1]]
    result = []
    for i, (a, b) in enumerate(zip(stations, stations[1:])):
        width = widths[i]
        count = max(2, math.ceil(width / .026))
        for index in range(count):
            t = index / count
            if rounded:
                blend = t * t * (3 - 2 * t)
                values = [u * (1 - blend) + v * blend + width * t * (1 - t) * ((1 - t) * d - t * e)
                          for u, v, d, e in zip(a[1:], b[1:], tangents[i], tangents[i + 1])]
            else:
                values = [u + (v - u) * t for u, v in zip(a[1:], b[1:])]
            result.append((a[0] + width * t, *values))
    return result + [stations[-1]]


def materials(silver):
    prefix = "F1" if silver else "LP400"
    colour = (.27, .31, .37) if silver else (.92, .58, .001)
    paint = surface(prefix + " | coachwork lacquer", colour, .23, .73 if silver else .06,
                    **{"Coat Weight": .53, "Coat Roughness": .12})
    return {
        "paint": grain(paint, 1250, .07, .00002),
        "rubber": grain(surface(prefix + " | vulcanised rubber", (.016, .017, .019), .61), 250, .14, .00019),
        "trim": grain(surface(prefix + " | textured black trim", (.025, .028, .032), .43), 270, .14, .00033),
        "dark": surface(prefix + " | deep grilles", (.010, .012, .015), .65),
        "alloy": surface(prefix + " | satin magnesium", (.39, .41, .43), .29, .83),
        "chrome": surface(prefix + " | polished metal", (.64, .67, .70), .16, .95),
        "glass": surface(prefix + " | laminated glass", (.77, .86, .93), .063,
                         **{"Transmission Weight": .99, "IOR": 1.45}),
        "lens": surface(prefix + " | fluted lamp glass", (.91, .94, .98), .17,
                        **{"Transmission Weight": .35, "Coat Weight": .4}),
        "red": surface(prefix + " | ruby rear lens", (.53, .009, .014), .21,
                       **{"Coat Weight": .5, "Emission Color": (.52, .012, .009, 1), "Emission Strength": .18}),
        "amber": surface(prefix + " | amber lens", (.95, .26, .018), .22, **{"Coat Weight": .55}),
        "leather": grain(surface(prefix + " | leather",
                                 (.061, .062, .067) if silver else (.22, .068, .041), .53), 380, .20, .00024),
        "insert": grain(surface(prefix + " | upholstery",
                                 (.18, .20, .23) if silver else (.25, .090, .052), .61), 400, .19, .00045),
        "gold": grain(surface(prefix + " | gold heat shielding", (.79, .48, .09), .33, .88), 170, .27, .0011),
        "white": surface(prefix + " | gauge markings", (.78, .80, .82), .42),
    }


def revolved(name, origin, sign, track, material, count=96):
    ox, oy, oz = origin
    vertices = [(ox + sign * x, oy + radius * math.cos(k * math.tau / count),
                 oz + radius * math.sin(k * math.tau / count))
                for x, radius in track for k in range(count)]
    faces = [(i * count + k, ((i + 1) % len(track)) * count + k,
              ((i + 1) % len(track)) * count + (k + 1) % count, i * count + (k + 1) % count)
             for i in range(len(track)) for k in range(count)]
    if sign > 0:
        faces = [tuple(reversed(face)) for face in faces]
    obj = mesh(name, vertices, faces, material)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def radial_detail(name, x, y, z, radii, count, pitch, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = pitch
    curve.bevel_resolution = 1
    for j in range(count):
        a = math.tau * j / count
        points = curve.splines.new("POLY").points
        points.add(len(radii) - 1)
        for point, (r, angle) in zip(points, radii):
            point.co = (x, y + r * math.cos(a + angle), z + r * math.sin(a + angle), 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(mat)
    return obj


def alloy_wheel(position, sign, radius, width, silver, mat, root, front):
    suffix = ("F" if front else "R") + ("L" if sign > 0 else "R")
    suspension = control(suffix + " | suspension Z", position, root)
    steering = control(suffix + " | steer Z", parent=suspension) if front else suspension
    rotate = control(suffix + " | wheel roll X", parent=steering)
    x, y, z = position
    ring = ((-.50, .62), (-.532, .72), (-.513, .87), (-.450, .954), (-.339, .990), (-.245, 1),
            (.245, 1), (.339, .990), (.450, .954), (.513, .87), (.532, .72), (.50, .62))
    tyre = revolved(suffix + " | moulded radial tyre", position, sign,
                    [(a * width, r * radius) for a, r in ring], mat["rubber"])
    outer = x + sign * width * .489
    rim = radius * (.687 if silver else .625)
    barrel = revolved("Cast outer barrel and machined bead", (outer, y, z), sign,
                      ((-.078, rim * .85), (-.012, rim * .88), (-.007, rim * .945), (.005, rim * .966),
                       (.008, rim * .991), (0, rim), (-.026, rim * .998), (-.078, rim * .969)), mat["alloy"])
    rim_insert = revolved("Bright lip", (outer, y, z), sign,
                          ((.005, rim * .951), (.010, rim * .961), (.009, rim * .979),
                           (.004, rim * .989), (0., rim * .975)), mat["chrome"])
    disc_x = outer - sign * .044
    disc = pipe("Machined ventilated brake disc", (disc_x - sign * .018, y, z), (disc_x, y, z),
                rim * .871, mat["alloy"], vertices=72)
    brake_bolt = radial_detail("Vent and drill lines in brake disc", disc_x + sign * .001, y, z,
                               ((rim * .71, .0), (rim * .78, .035), (rim * .83, .062)), 24, .002, mat["dark"])
    hub_width = rim * (.36 if silver else .55)
    hub = pipe("Raised machined centre", (outer - sign * .047, y, z), (outer + sign * .006, y, z),
               hub_width, mat["alloy"], vertices=52)
    cap = pipe("Machined centre cap", (outer + sign * .005, y, z), (outer + sign * .013, y, z),
               rim * .236, mat["chrome"], vertices=52)
    pieces = [tyre, barrel, rim_insert, disc, brake_bolt, hub, cap]
    spoke_count = 5 if silver else 12
    for k in range(spoke_count):
        a = math.tau * k / spoke_count + .29
        silhouette = ((.30, -.107), (.475, -.070), (.863, -.085), (.96, -.049),
                      (.967, .060), (.781, .154), (.48, .122)) if silver else (
                         (.485, -.059), (.655, -.045), (.94, -.04), (.96, .018), (.702, .104), (.489, .066))
        points = [(outer - sign * (.010 + .015 * (radial - .4) ** 2),
                   y + rim * (radial * math.cos(a) - tangential * math.sin(a)),
                   z + rim * (radial * math.sin(a) + tangential * math.cos(a)))
                  for radial, tangential in silhouette]
        pieces.append(panel("Tapered cast spoke", points, mat["alloy"], .028, .012 if silver else .005))
    for k in range(5):
        a = math.tau * k / 5 + .38
        p = (outer + sign * .009, y + rim * .289 * math.cos(a), z + rim * .289 * math.sin(a))
        pieces.append(pipe("Recessed lug seat", p, (p[0] + sign * .004, *p[1:]), .013, mat["dark"], vertices=20))
        pieces.append(pipe("Steel lug nut", p, (p[0] + sign * .009, *p[1:]), .0075, mat["chrome"], vertices=6))
    for groove in (-.23, 0, .23):
        xx = x + width * groove
        pieces.append(line("Circumferential tread channel",
                           [(xx, y + radius * .999 * math.cos(k * math.tau / 96),
                             z + radius * .999 * math.sin(k * math.tau / 96)) for k in range(97)],
                           .0026, mat["dark"]))
    for ratio in (.784, .907):
        pieces.append(line("Embossed tyre sidewall ring",
                           [(outer + sign * .001, y + radius * ratio * math.cos(k * math.tau / 96),
                             z + radius * ratio * math.sin(k * math.tau / 96)) for k in range(97)],
                           .0016, mat["rubber"]))
    caliper = box("Fixed brake caliper", (disc_x - sign * .019, y + .101, z + .074), (.058, .079, .122),
                  mat["trim"], .018, (.73, 0, 0))
    bpy.context.view_layer.update()
    for piece in pieces:
        keep_transform(piece, rotate)
    keep_transform(caliper, steering)
    return suspension, steering, rotate


def seat(x, y, width, mat, driver):
    name = "Driver seat" if driver else "Passenger seat"
    # Shapes follow the bucket's cross-section and lean.
    def point(u, dy, z):
        return x + width * u, y + dy, z

    cushion = loft(name + " cushion", [
        [point(u, dy + .033 * abs(u) ** 3, z + lift * abs(u * 2) ** 3)
         for u in (-.50, -.47, -.39, -.28, -.12, 0, .12, .28, .39, .47, .50)]
        for dy, z, lift in ((-.335, .350, .022), (-.313, .389, .032), (-.260, .405, .042),
                            (-.184, .407, .053), (-.093, .393, .056), (.040, .375, .047),
                            (.107, .362, .035))
    ], mat["leather"], True)
    cushion.modifiers["Skin thickness"].thickness = .030
    splines = ((.388, .036, .88, .069), (.435, .047, .98, .052), (.506, .068, 1, .048),
               (.623, .096, .94, .042), (.708, .117, .90, .050), (.774, .134, .71, .030),
               (.814, .151, .61, .022), (.849, .165, .47, .016), (.864, .173, .24, .011))
    back = loft(name + " sculpted backrest", [
        [point(u * spread, dy - scoop * abs(u * 2) ** 2, z) for u in (-.5,-.43,-.32,-.16,0,.16,.32,.43,.5)]
        for z, dy, spread, scoop in splines
    ], mat["leather"], True)
    back.modifiers["Skin thickness"].thickness = .047
    for side in (-1, 1):
        seam = [point(side * .371 * spread, dy - scoop * .50 - .003, z)
                for z, dy, spread, scoop in splines]
        line("Seat piping", seam, .0027, mat["insert"])
        line("Cushion topstitch", [point(side * .377, dy, z) for dy, z in
                                 ((-.295, .408), (-.246, .429), (-.132, .434), (-.013, .416), (.09, .392))],
             .0017, mat["insert"])
    for i, (z, dy, spread, _) in enumerate(splines[1:6]):
        box(name + " padded insert rib", (x, y + dy - .019, z), (width * spread * .57, .036, .044),
            mat["insert"], .016, (-.213, 0, 0))
    catch = box("Seat-belt catch", (x - width * .56, y + .07, .407), (.033, .048, .074),
                mat["trim"], .010, (.11, 0, .12))
    box("Buckle release button", (catch.location.x, catch.location.y, .443), (.026, .033, .011),
        mat["red"], .003)


def interior(silver, mat):
    box("Carbon tub" if silver else "Carpeted steel cabin floor", (0, -.13, .249), (1.60, 1.37, .11), mat["trim"], .05)
    driver = 0 if silver else .37
    if silver:
        seat(0, -.02, .41, mat, True)
        seat(-.51, .27, .355, mat, False)
        seat(.51, .27, .355, mat, False)
    else:
        seat(.37, .055, .43, mat, True)
        seat(-.37, .055, .43, mat, False)
    box("Moulded dashboard", (0, -.64, .601), (1.40, .31, .16), mat["trim"], .070)
    box("Instrument binnacle", (driver, -.57, .703), (.40, .21, .15), mat["leather"], .048)
    box("Instrument fascia insert", (driver, -.461, .698), (.345, .025, .098), mat["dark"], .018)
    line("Dashboard stitched seam", [(-.665, -.463, .650), (-.48, -.458, .656), (-.32, -.452, .660),
                                    (.33, -.452, .660), (.48, -.458, .656), (.665, -.463, .650)],
         .0018, mat["insert"])
    for side in (-1, 1):
        vent_x = side * .556
        box("Recessed air outlet", (vent_x, -.461, .615), (.189, .025, .074), mat["dark"], .015)
        for louver in range(5):
            box("Dashboard outlet louvers", (vent_x, -.443, .588 + louver * .013), (.159, .011, .003),
                mat["alloy"], .0014)
    for i, diameter in enumerate((.067, .084, .084, .061)):
        gx = driver + (i - 1.5) * .079
        gz = .699 + (.017 if i in (1, 2) else 0)
        pipe("Gauge bezel", (gx, -.457, gz), (gx, -.432, gz), diameter / 2, mat["alloy"], vertices=32)
        pipe("Instrument dial", (gx, -.431, gz), (gx, -.427, gz), diameter * .45, mat["dark"], vertices=32)
        for tick in range(9):
            angle = tick * math.tau * .75 / 8 - .9
            a = (gx + diameter * .36 * math.cos(angle), -.425, gz + diameter * .36 * math.sin(angle))
            b = (gx + diameter * .41 * math.cos(angle), -.425, gz + diameter * .41 * math.sin(angle))
            line("Gauge tick", (a, b), .0013, mat["white"])
        line("Gauge needle", [(gx, -.422, gz), (gx - .014, -.422, gz + .014)], .0018, mat["red"])
    steer_y, steer_z = -.337, .681
    rim = [(driver + .146 * math.cos(i * math.tau / 64),
            steer_y - .040 * math.sin(i * math.tau / 64), steer_z + .139 * math.sin(i * math.tau / 64))
           for i in range(65)]
    line("Leather steering rim", rim, .017, mat["leather"])
    for index in (2, 29, 48):
        line("Steering spoke", [(driver, steer_y, steer_z), rim[index]], .023, mat["alloy"])
    ellipsoid("Horn pad", (driver, steer_y + .024, steer_z), (.064, .030, .053), mat["trim"])
    tunnel_x = -.259 if silver else 0
    box("Transmission tunnel", (tunnel_x, -.20, .341), (.150, .67, .18), mat["trim"], .038)
    box("Shift gate", (tunnel_x, -.24, .444), (.083, .11, .013), mat["alloy"], .006)
    for offset in (-.022, 0, .022):
        box("Selector slot", (tunnel_x + offset, -.24, .452), (.007, .070, .003), mat["dark"], .001)
    pipe("Shift lever", (tunnel_x, -.24, .448), (tunnel_x + .014, -.221, .541), .008, mat["chrome"])
    ellipsoid("Shift knob", (tunnel_x + .014, -.221, .547), (.023, .024, .022), mat["trim"])
    for i in range(3):
        box("Pedal", (driver + (i - 1) * .081, -.68, .372), (.053, .033, .074), mat["alloy"], .006, (.29, 0, 0))
    for i in range(6):
        box("Console switch", (tunnel_x - .055 + .022 * i, -.406, .435), (.014, .025, .012), mat["alloy"], .004)


def powertrain(silver, mat):
    box("Engine bay insulated floor", (0, 1.095, .320), (1.06, .91, .075),
        mat["gold"] if silver else mat["trim"], .027)
    if silver:
        for side in (-1, 1):
            box("Textured gold foil bulkhead", (side * .525, 1.08, .451), (.028, .92, .255), mat["gold"], .015)
        box("Gold thermal bulkhead", (0, .65, .545), (1.04, .044, .35), mat["gold"], .015)
    box("V12 aluminium crankcase", (0, 1.056, .412), (.41, .66, .23), mat["alloy"], .034)
    box("Dry-sump housing", (0, 1.061, .306), (.32, .61, .093), mat["trim"], .022)
    for side in (-1, 1):
        x = side * .245
        box("Cam cover", (x, 1.074, .552), (.166, .66, .12), mat["trim"] if silver else mat["alloy"],
            .018, (0, side * -.31, 0))
        box("Intake plenum" if silver else "Weber induction airbox", (side * .101, 1.065, .63),
            (.165, .61, .107), mat["alloy"] if silver else mat["trim"], .023)
        for i in range(6):
            y = .81 + i * .103
            tube = [(side * .096, y, .629), (side * .18, y, .626),
                    (side * .226, y, .602), (side * .277, y, .558)]
            line("Individual intake runner", tube, .021, mat["alloy"])
            line("Exhaust primary", [(side * .310, y, .494), (side * .389, y + .035, .435),
                                     (side * .37, y + .075, .382), (side * .375, min(1.61, y + .25), .36)],
                 .014, mat["alloy"])
            pipe("Cam cover fastener", (side * .242, y, .604), (side * .242, y, .615), .008, mat["chrome"], vertices=8)
        line("Fuel delivery rail", [(side * .177, .746, .628), (side * .177, 1.373, .628)], .011, mat["chrome"])
        line("Coolant hose", [(side * .37, .76, .57), (side * .44, .80, .57),
                            (side * .45, 1.38, .55), (side * .36, 1.55, .46)], .023, mat["rubber"])
    name = "B M W   M   P O W E R" if silver else "L A M B O R G H I N I"
    label("Engine identification", name, (0, 1.088, .681), (0, 0, 0), .026, mat["chrome"])
    for side in (-1, 1):
        for index in range(3):
            yy = .865 + index * .198
            if not silver:
                box("Separate Weber carburettor", (side * .224, yy, .624), (.105, .108, .085), mat["alloy"], .012)
                for throat in (-.023, .023):
                    pipe("Carburettor air horn", (side * .257, yy + throat, .660),
                         (side * .296, yy + throat, .685), .026, mat["chrome"], .022, vertices=32)
            box("Accessory rib", (side * .191, yy, .471), (.23, .023, .074), mat["alloy"], .005)
        line("Chassis coolant return", [(side * .443, .72, .469), (side * .498, .82, .482),
                                        (side * .505, 1.10, .496), (side * .472, 1.54, .446)],
             .018, mat["alloy"])
    box("Transaxle casing", (0, 1.56, .37), (.37, .31, .20), mat["alloy"], .047)


def assemble(title, mat, build):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    collection = bpy.data.collections.new(title + " | YUB Master")
    bpy.context.scene.collection.children.link(collection)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[collection.name]
    root = control(title + " | Placement")
    body = control(title + " | Sprung body", parent=root)
    build(mat(), root, body)
    bpy.context.view_layer.update()
    for obj in list(bpy.context.scene.objects):
        if obj.parent is None and obj != root:
            keep_transform(obj, body)
        for previous in list(obj.users_collection):
            if previous != collection:
                previous.objects.unlink(obj)
        if obj.name not in collection.objects:
            collection.objects.link(obj)
    collection.asset_mark()
    collection.asset_data.author = "YUB"
    collection.asset_data.description = "Original reference-based road-car study, in metres with nose along -Y."
    return collection, root
