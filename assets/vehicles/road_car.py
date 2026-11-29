"""Shared original road-car geometry and pose controls for the YUB vehicle library."""
import math

import bpy
from mathutils import Vector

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


def skin_height(x, y, stations):
    """Return a surface level for trim whose outline follows the bonnet."""
    for a, b in zip(stations, stations[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            w, z, crown = (u + (v - u) * t for u, v in zip(a[1:], b[1:]))
            return z - crown * (abs(x) / w) ** 3
    raise ValueError("Trim lies outside the coachwork stations")


def materials(silver):
    prefix = "F1" if silver else "LP400"
    colour = (.36, .41, .48) if silver else (.78, .335, .002)
    paint = surface(prefix + " | coachwork lacquer", colour, .23, .67 if silver else .11,
                    **{"Coat Weight": .53, "Coat Roughness": .12})
    return {
        "paint": grain(paint, 1250, .07, .00002),
        "rubber": grain(surface(prefix + " | vulcanised rubber", (.016, .017, .019), .61), 250, .14, .00019),
        "trim": grain(surface(prefix + " | textured black trim", (.025, .028, .032), .43), 270, .14, .00033),
        "dark": surface(prefix + " | deep grilles", (.010, .012, .015), .65),
        "alloy": surface(prefix + " | satin magnesium", (.39, .41, .43), .29, .83),
        "chrome": surface(prefix + " | polished metal", (.64, .67, .70), .16, .95),
        "glass": surface(prefix + " | laminated glass", (.79, .88, .92), .105,
                         **{"Transmission Weight": .99, "IOR": 1.45}),
        "lens": surface(prefix + " | fluted lamp glass", (.91, .94, .98), .17,
                        **{"Transmission Weight": .35, "Coat Weight": .4}),
        "red": surface(prefix + " | ruby rear lens", (.53, .009, .014), .21,
                       **{"Coat Weight": .5, "Emission Color": (.52, .012, .009, 1), "Emission Strength": .18}),
        "amber": surface(prefix + " | amber lens", (.95, .26, .018), .22, **{"Coat Weight": .55}),
        "leather": grain(surface(prefix + " | leather",
                                 (.061, .062, .067) if silver else (.22, .068, .041), .53), 380, .20, .00024),
        "insert": grain(surface(prefix + " | upholstery",
                                 (.21, .22, .23) if silver else (.38, .16, .083), .61), 400, .19, .00045),
        "gold": grain(surface(prefix + " | gold heat shielding", (.79, .48, .09), .33, .88), 170, .27, .0011),
        "white": surface(prefix + " | gauge markings", (.78, .80, .82), .42),
    }


def bodywork(stations, axles, arch, rounded, mat, body):
    rows = profile(stations, rounded)
    # Keep the central cabin volume open and give the rear deck its own service hinge.
    nose = [row for row in rows if row[0] <= -.80]
    deck = [row for row in rows if row[0] >= .65]
    sill = [nose[-1], *[row for row in rows if -.80 < row[0] < .65], deck[0]]
    hatch_rows = [row for row in deck if row[0] <= 1.64]
    hatch = control("Engine cover | hinge X", (0, hatch_rows[0][0], hatch_rows[0][2]), body)

    def skin(name, points, fraction):
        return loft(name, [
            [(w * f, y, z - crown * abs(f) ** 3) for f in fraction]
            for y, w, z, crown in points
        ], mat, rounded)

    sections = (-1, -.96, -.84, -.65, -.35, 0, .35, .65, .84, .96, 1)
    skin("Formed bonnet skin", nose, sections)
    skin("Cabin left sill", sill, (.92, .97, 1))
    skin("Cabin right sill", sill, (-1, -.97, -.92))
    skin("Rear left shoulder", hatch_rows, (.63, .76, .89, 1))
    skin("Rear right shoulder", hatch_rows, (-1, -.89, -.76, -.63))
    lid = skin("Hinged engine cover", hatch_rows, (-.622, -.43, -.23, 0, .23, .43, .622))
    skin("Fixed tail deck", deck[len(hatch_rows) - 1:], sections)
    bpy.context.view_layer.update()
    keep_transform(lid, hatch)
    for sign in (-1, 1):
        side = []
        for y, w, z, crown in rows:
            bottom = .165 + .055 * (abs(y) / 2.15) ** 5
            for axle, radius, centre in zip(axles, arch, (.311, .322)):
                # Intersect the tyre arch at the rocker and keep the upper lip on the fender.
                d = abs(y - axle)
                if d < radius:
                    bottom = max(bottom, centre + math.sqrt(radius * radius - d * d))
            top = z - crown
            bottom = min(bottom, top - .020)
            side.append([(sign * (w - inset), y, height) for inset, height in
                         ((0, top), (.005, top * .55 + bottom * .45),
                          (.022, top * .18 + bottom * .82), (.045, bottom))])
        loft("Left quarter panels" if sign == 1 else "Right quarter panels", side, mat, rounded)
        line("Rolled wheel arch and sill lip", [row[-1] for row in side], .008, mat)
    for y, w, z, crown in (rows[0], rows[-1]):
        for direction in (-1, 1):
            loft("Bumper end cap", [
                [(direction * w * f, y, top - crown * (f ** 3) * fade) for f in (0, .4, .7, .9, 1)]
                for top, fade in ((z, 1), (z * .67 + .072, .55), (.218, 0))
            ], mat, rounded)
    return hatch


def alloy_wheel(position, sign, radius, width, silver, mat, root, front):
    suffix = ("F" if front else "R") + ("L" if sign > 0 else "R")
    suspension = control(suffix + " | suspension Z", position, root)
    steering = control(suffix + " | steer Z", parent=suspension) if front else suspension
    rotate = control(suffix + " | wheel roll X", parent=steering)
    x, y, z = position
    ring = ((-.50, .62), (-.53, .72), (-.49, .89), (-.42, .971), (-.32, 1),
            (.32, 1), (.42, .971), (.49, .89), (.53, .72), (.50, .62))
    segments = 96
    vertices = [(x + a * width, y + radius * r * math.cos(k * math.tau / segments),
                 z + radius * r * math.sin(k * math.tau / segments))
                for a, r in ring for k in range(segments)]
    faces = [(i * segments + k, ((i + 1) % len(ring)) * segments + k,
              ((i + 1) % len(ring)) * segments + (k + 1) % segments,
              i * segments + (k + 1) % segments)
             for i in range(len(ring)) for k in range(segments)]
    tyre = mesh(suffix + " | moulded radial tyre", vertices, faces, mat["rubber"])
    for face in tyre.data.polygons:
        face.use_smooth = True
    bpy.context.view_layer.update()
    keep_transform(tyre, rotate)
    outer = x + sign * width * .49
    rim_radius = radius * (.70 if silver else .62)
    pieces = [
        pipe("Rim inner barrel", (x - sign * .07, y, z), (outer - sign * .020, y, z), rim_radius, mat["trim"], vertices=64),
        pipe("Machined lip", (outer - sign * .030, y, z), (outer, y, z), rim_radius, mat["alloy"], vertices=64),
        pipe("Recessed inner face", (outer, y, z), (outer + sign * .001, y, z), rim_radius * .923,
             mat["dark"], vertices=64),
        pipe("Cast centre hub", (outer, y, z), (outer + sign * .026, y, z), rim_radius * .37,
             mat["alloy"], vertices=40),
    ]
    for k in range(5 if silver else 8):
        a = math.tau * k / (5 if silver else 8) + .30
        c, s = math.cos(a), math.sin(a)
        loc = (outer + sign * .007, y + rim_radius * .62 * c, z + rim_radius * .62 * s)
        pieces.append(box("Cast alloy spoke", loc, (.046, rim_radius * .67, .055 if silver else .032),
                          mat["alloy"], .012, (a, 0, 0)))
    for k in range(5):
        a = math.tau * k / 5
        p = (outer + sign * .026, y + .045 * math.cos(a), z + .045 * math.sin(a))
        pieces.append(pipe("Recessed steel lug", p, (p[0] + sign * .008, *p[1:]), .008,
                           mat["chrome"], vertices=8))
    for groove in (-.24, 0, .24):
        xx = x + width * groove
        pieces.append(line("Tyre circumferential channel",
                           [(xx, y + radius * math.cos(k * math.tau / segments),
                             z + radius * math.sin(k * math.tau / segments)) for k in range(segments + 1)],
                           .0023, mat["dark"]))
    bpy.context.view_layer.update()
    for piece in pieces:
        keep_transform(piece, rotate)
    return suspension, steering, rotate


def cabin(canopy, silver, mat, body):
    # y, half width, height. These are perimeter lines, from screen base to rear glass base.
    front, leading, trailing, rear = canopy
    def glass_row(station, curve=.014):
        y, w, z = station
        return [(w * f, y + curve * abs(f) ** 2, z - (.055 if silver else .025) * abs(f) ** 2)
                for f in (-1, -.75, -.5, -.25, 0, .25, .5, .75, 1)]

    loft("Laminated panoramic windscreen", [glass_row(front), glass_row(leading, .052 if silver else .004)], mat["glass"], silver)
    roof_front = glass_row(leading, .052 if silver else .004)
    roof_rear = glass_row(trailing, .033 if silver else .004)
    roof_middle = [tuple(Vector(a).lerp(Vector(b), .5) + Vector((.025 * a[0], 0, .015)))
                   for a, b in zip(roof_front, roof_rear)]
    loft("Body-colour roof", [roof_front, roof_middle, roof_rear], mat["paint"], silver)
    loft("Rear screen", [glass_row(trailing, .033 if silver else .004), glass_row(rear, -.008)], mat["glass"], silver)
    for title, first, second in (("Windscreen gasket", front, leading), ("Rear glass gasket", trailing, rear)):
        a = glass_row(first, (.033 if silver else .004) if first == trailing else .014)
        b = glass_row(second, -.008 if second == rear else (.052 if silver else .004))
        line(title, a + list(reversed(b)) + [a[0]], .014, mat["trim"])
    if silver:
        box("Roof induction scoop", (0, trailing[0] - .12, trailing[2] + .014), (.28, .35, .055), mat["paint"], .025)
        box("Roof scoop intake", (0, trailing[0] - .298, trailing[2] + .019), (.22, .018, .022), mat["dark"], .006)
    else:
        box("Periscopio roof channel", (0, trailing[0] - .20, trailing[2] + .002), (.108, .39, .018), mat["trim"], .008)

    doors = []
    for side in (-1, 1):
        def point(y, width, z):
            return (width * side, y, z)
        corners = [point(front[0] + .018, front[1] - .014, front[2] - .012),
                   point(leading[0] + (.063 if silver else .044), leading[1] - .012, leading[2] - (.053 if silver else .028)),
                   point(trailing[0] - .036, trailing[1] - .016, trailing[2] - (.052 if silver else .027)),
                   point(rear[0] - .14, rear[1] - .030, rear[2] - .025)]
        lower = [point(corners[0][1] + .028, .826, .49),
                 point(corners[3][1] - .065, .872 if silver else .855, .58)]
        pivot = control(("Left" if side > 0 else "Right") + " | door hinge", corners[0], body)
        bpy.context.view_layer.update()
        skin = loft("Door skin", [[corners[0], corners[3]], [lower[0], lower[1]]], mat["paint"], silver)
        glass = panel("Door glass", corners, mat["glass"], .009, .002)
        belt = line("Framed door glazing", corners + corners[:1], .018, mat["trim"])
        divider_points = [tuple(Vector(corners[0]).lerp(Vector(corners[3]), t)) for t in (0, 1)]
        divider_points = [(x + side * .004, y, z + .055) for x, y, z in divider_points]
        divider = line("Sliding window division", divider_points, .007, mat["trim"])
        handle = box("Flush release", (corners[3][0] + side * .013, corners[3][1] - .13, corners[3][2] - .050),
                     (.022, .103, .028), mat["trim"], .009)
        mirror_mid = (side * .945, front[0] + .29, front[2] + .075)
        mirror = ellipsoid("Aerodynamic mirror housing", mirror_mid, (.126, .079, .052), mat["paint"])
        mirror_glass = ellipsoid("Mirror glass", (mirror_mid[0], mirror_mid[1] + .057, mirror_mid[2]),
                                 (.093, .021, .036), mat["chrome"])
        support = pipe("Mirror stalk", (side * .71, mirror_mid[1], front[2]), mirror_mid, .018, mat["trim"])
        interior = loft("Leather door card", [[(x - side * .026, y, z - .046) for x, y, z in (corners[0], corners[3])],
                                             [(x - side * .027, y, z + .015) for x, y, z in lower]], mat["leather"])
        for obj in (skin, glass, belt, divider, handle, mirror, mirror_glass, support, interior):
            keep_transform(obj, pivot)
        doors.append(pivot)
    return doors


def seat(x, y, width, mat, driver):
    name = "Driver seat" if driver else "Passenger seat"
    box(name + " cushion", (x, y - .11, .342), (width, .43, .128), mat["leather"], .057)
    box(name + " tilt back", (x, y + .115, .554), (width, .145, .49), mat["leather"], .064, (-.24, 0, 0))
    box(name + " head restraint", (x, y + .18, .802), (width * .61, .12, .152), mat["leather"], .052)
    for side in (-1, 1):
        xx = x + side * width * .405
        box(name + " side bolster", (xx, y - .13, .407), (.073, .38, .092), mat["leather"], .036)
        line("Seat topstitch", [(xx, y + offset, .428) for offset in (-.29, -.24, -.13, 0, .04)],
             .0022, mat["insert"])
    for i in range(5):
        box(name + " upholstery rib", (x, y + .025 + i * .012, .47 + i * .051),
            (width * .69, .065, .051), mat["insert"], .020, (-.24, 0, 0))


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
    box("Instrument binnacle", (driver, -.57, .703), (.36, .21, .15), mat["leather"], .048)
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
        box("Vent slat", (.39 - .013 * i, -.473, .606), (.005, .014, .055), mat["dark"], .002)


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
