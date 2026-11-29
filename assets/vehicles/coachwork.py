"""Swept coachwork surfaces and glass for the F1 and LP400."""
import math
from bisect import bisect_right

import bpy
from mathutils import Vector

from assets.vehicles.road_car import control, ellipsoid, keep_transform, line, loft, mesh, profile


def between(a, b, t):
    return a + (b - a) * t


def segments(start, end, count):
    return [between(start, end, i / count) for i in range(count + 1)]


def grid(name, rows, material, thickness=.004, smooth=True):
    # Recalculate orientation for each manufactured panel at the point of assembly.
    obj = loft(name, rows, material, smooth)
    obj.modifiers["Skin thickness"].thickness = thickness
    obj.modifiers["Skin thickness"].offset = 0
    return obj


def surface_patch(name, perimeter, evaluate, material, layers=10):
    """Tessellate a trim patch conformally across a curved support."""
    n = len(perimeter)
    center = tuple(sum(p[i] for p in perimeter) / n for i in (0, 1))
    verts = [evaluate(*center)]
    faces = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]
    for ring in range(1, layers + 1):
        t = ring / layers
        verts.extend(evaluate(between(center[0], a, t), between(center[1], b, t)) for a, b in perimeter)
        if ring > 1:
            offset = 1 + (ring - 2) * n
            for i in range(n):
                following = (i + 1) % n
                faces.append((offset + i, offset + n + i, offset + n + following, offset + following))
    obj = mesh(name, verts, faces, material)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


class Coachwork:
    """Continuous crossed sections with independent door and service panels."""

    def __init__(self, stations, axles, radii, rounded):
        self.rows = profile(stations, True)
        self.times = [row[0] for row in self.rows]
        self.axles = axles
        self.radii = radii
        self.rounded = rounded
        self.front, self.back = self.times[0], self.times[-1]

    def section(self, y):
        i = min(max(bisect_right(self.times, y), 1), len(self.times) - 1)
        a, b = self.rows[i - 1:i + 1]
        t = (y - a[0]) / (b[0] - a[0])
        return tuple(between(u, v, t) for u, v in zip(a[1:], b[1:]))

    def top(self, u, y, offset=0):
        width, center, outer, _, _ = self.section(y)
        x = width * u
        edge = abs(u)
        # Hold the centre of the bonnet clean and let the front fenders rise into the shoulder.
        crown = edge ** (3 if self.rounded else 2)
        z = between(center, outer, crown)
        # In plan view the bumper turns back into the wheel houses.
        corner = edge ** 6
        y += corner * (.138 * max(0, 1 - abs(y - self.front) / .54) ** 2
                       - .085 * max(0, 1 - abs(y - self.back) / .38) ** 2)
        return x, y, z + offset

    def arches(self, y, sill, outer):
        for (axle, hub), (radius_y, radius_z) in zip(self.axles, self.radii):
            lateral = abs(y - axle) / radius_y
            if lateral < 1:
                z = hub + radius_z * math.sqrt(1 - lateral ** (2 if self.rounded else 2.45))
                if lateral > .94:
                    # Bring the wheel opening down into the lower sill at the lip.
                    edge_weight = (1 - lateral) / .06
                    z = between(sill, z, math.sin(edge_weight * math.pi / 2))
                sill = max(sill, z)
        return min(sill, outer - .013)

    def side(self, side, y, t, offset=0):
        w, _, shoulder, sill, taper = self.section(y)
        x, sy, _ = self.top(side, y)
        bottom = self.arches(y, sill, shoulder)
        # Rounded outer features for the F1, crisp but radiused crease and tucked rocker on the LP400.
        bulge = math.sin(math.pi * t) * (.026 if self.rounded else .012)
        inset = taper * t ** (2.6 if self.rounded else 3.4)
        arch = max(0., (bottom - sill) / .5) * .038 * t ** 4
        height = between(shoulder, bottom, t)
        return (x + side * (bulge - inset - arch + offset), sy, height)

    def hood_part(self, name, points, mat, height=.003):
        """Place a close-fitting trim panel using (fractional half-width, longitudinal position)."""
        dense = []
        for a, b in zip(points, (*points[1:], points[0])):
            dense += [(between(a[0], b[0], t), between(a[1], b[1], t)) for t in segments(0, 1, 9)[:-1]]
        obj = surface_patch(name, dense, lambda x, y: self.top(x, y, height), mat, layers=8)
        solid = obj.modifiers.new("Bonded thickness", "SOLIDIFY")
        solid.thickness = .002
        solid.offset = 0
        return obj

    def side_part(self, name, side, perimeter, mat, offset=.004):
        center = tuple(sum(p[i] for p in perimeter) / len(perimeter) for i in (0, 1))
        vertices = [self.side(side, *center, offset)]
        vertices += [self.side(side, *p, offset) for p in perimeter]
        n = len(perimeter)
        return mesh(name, vertices, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], mat)

    def skin(self, name, y0, y1, u0, u1, material):
        return grid(name, [[self.top(u, y) for u in segments(u0, u1, 20)]
                          for y in segments(y0, y1, max(2, round((y1 - y0) / .022)))], material)

    def sides(self, body, paint, trim, doors, first, last):
        for side, hinge in doors:
            for i, (start, finish) in enumerate(((self.front, first), (first + .004, last - .004), (last, self.back))):
                obj = grid(("Front fender", "Door outer skin", "Rear quarter")[i],
                           [[self.side(side, y, t) for t in (0, .046, .15, .37, .62, .83, .955, 1)]
                            for y in segments(start, finish, max(2, round((finish - start) / .016)))], paint)
                if i == 1:
                    bpy.context.view_layer.update()
                    keep_transform(obj, hinge)
            # The black return inside the wheel cut keeps the rear face of the shell out of view.
            for axle, _ in self.axles:
                edge = [self.side(side, y, 1) for y in segments(axle - .36, axle + .36, 64)]
                grid("Wheelhouse return", [[p, (p[0] - side * .103, p[1], p[2] - .067)] for p in edge],
                     trim, smooth=True)
            sill = [self.side(side, y, 1) for y in segments(first + .016, last - .015, 62)]
            grid("Inboard sill return", [[p, (p[0] - side * .11, p[1], p[2] - .004)] for p in sill], trim)

    def end_cap(self, y, paint, front):
        rows = []
        for t in (0, .065, .17, .32, .50, .69, .83, .945, 1):
            row = []
            for u in segments(-1, 1, 64):
                x, sy, z = self.top(u, y)
                _, _, shoulder, bottom, taper = self.section(y)
                dst = .19 + .061 * abs(u) ** 3 if front else .235 + .037 * abs(u) ** 4
                lower = between(dst, bottom, abs(u) ** 5)
                # At each corner, use the exact same width profile as the side skin.
                bulge = math.sin(math.pi * t) * (.026 if self.rounded else .012)
                inset = taper * t ** (2.6 if self.rounded else 3.4)
                x += u * (bulge - inset)
                sy += (1 if front else -1) * (.045 * t ** 5 - .021 * math.sin(math.pi * t)) * (1 - abs(u) ** 4)
                row.append((x, sy, between(z, lower, t)))
            rows.append(row)
        return grid("Formed front fascia" if front else "Formed rear fascia", rows, paint)

    def build(self, body, mat, cowl, rear_start, service_end, doors):
        first, last = doors[0][1].location.y, doors[0][2]
        paint = mat["paint"]
        self.skin("Bonnet and front fender crowns", self.front, cowl, -1, 1, paint)
        lid = control("Engine cover | hinge X", (0, rear_start, self.top(0, rear_start)[2]), body)
        bpy.context.view_layer.update()
        for side, hinge, _ in doors:
            sill = self.skin("Colour-matched moving sill top", cowl, rear_start, side * .818, side, paint)
            keep_transform(sill, hinge)
            self.skin("Fixed rear shoulder", rear_start, service_end, side * .65, side, paint)
        deck = self.skin("Service door", rear_start, service_end, -.647, .647, paint)
        keep_transform(deck, lid)
        self.skin("Fixed rear deck", service_end, self.back, -1, 1, paint)
        self.sides(body, paint, mat["dark"], [(side, door) for side, door, _ in doors], first, last)
        self.end_cap(self.front, paint, True)
        self.end_cap(self.back, paint, False)
        return lid


def screen_row(spec, crown, sweep):
    y, width, z = spec
    return [(u * width, y + sweep * abs(u) ** 2, z - crown * abs(u) ** 2)
            for u in segments(-1, 1, 40)]


def greenhouse(canopy, rounded, door_y, door_rear, body, mat):
    low, a, b, rear = canopy
    lower = screen_row(low, .034 if rounded else .014, .115 if rounded else .049)
    upper = screen_row(a, .046 if rounded else .012, .067 if rounded else .015)
    rear_upper = screen_row(b, .046 if rounded else .014, .025)
    rear_lower = screen_row(rear, .037 if rounded else .015, -.019)
    for label, start, end in (("Curved laminate front", lower, upper), ("Curved laminate rear", rear_upper, rear_lower)):
        frames = []
        for t in segments(0, 1, 21):
            frames.append([tuple(Vector(v).lerp(Vector(w), t) +
                                 Vector((0.006 * v[0], -.018 * math.sin(math.pi * t), .018 * math.sin(math.pi * t))))
                           for v, w in zip(start, end)])
        grid(label, frames, mat["glass"], .004)
        trace = start + list(reversed(end)) + start[:1]
        line("Bonded glass seal", trace, .0055, mat["trim"])
    roof_rows = []
    for t in segments(0, 1, 22):
        roof_rows.append([tuple(Vector(v).lerp(Vector(w), t) + Vector((.02 * v[0], 0., .014 * math.sin(math.pi * t))))
                          for v, w in zip(upper, rear_upper)])
    grid("Formed roof", roof_rows, mat["paint"])

    doors = []
    for side in (-1, 1):
        name = "Left" if side == 1 else "Right"
        i = 0 if side == -1 else -1
        front_lower, front_upper = lower[i], upper[i]
        rear_top, rear_base = rear_upper[i], rear_lower[i]
        pillar = line("Painted A pillar", [front_lower, front_upper], .013 if rounded else .014, mat["paint"])
        line("Painted rear window frame", [rear_top, rear_base], .015, mat["paint"])
        hinge = control(name + " | door hinge", (side * .785, door_y, front_lower[2] - .035), body)
        doors.append((side, hinge, door_rear))
        points = [tuple(Vector(front_lower) + Vector((side * .004, .031, .003))),
                  tuple(Vector(front_upper) + Vector((-side * .005, .041, -.014))),
                  tuple(Vector(rear_top) + Vector((-side * .009, -.085, -.023))),
                  tuple(Vector(rear_base) + Vector((side * .008, -.157, .009)))]
        glass = grid("Curved framed side glass", [[tuple(Vector(points[0]).lerp(Vector(points[3]), t)),
                                                   tuple(Vector(points[1]).lerp(Vector(points[2]), t))]
                                                  for t in segments(0, 1, 10)], mat["glass"], .004)
        gasket = line("Slim side glass gasket", points + [points[0]], .008, mat["trim"])
        skirt = grid("Upper door return", [[points[0], points[-1]],
                                          [(side * .777, door_y + .034, front_lower[2] - .113),
                                           (side * .837, door_rear - .060, rear_base[2] - .100)]],
                     mat["paint"], .007)
        divider = line("Glazing division", [tuple(Vector(points[0]).lerp(Vector(points[3]), .69)),
                                             tuple(Vector(points[1]).lerp(Vector(points[2]), .73))], .009, mat["trim"])
        assembly = [glass, gasket, skirt, divider]
        if rounded:
            mx, my, mz = side * .935, door_y + .275, front_lower[2] + .047
            assembly += [ellipsoid("Aerodynamic mirror", (mx, my, mz), (.109, .058, .033), mat["paint"]),
                         ellipsoid("Mirror optical insert", (mx, my + .044, mz), (.090, .013, .026), mat["chrome"]),
                         ellipsoid("Mirror neck", (side * .838, my, mz - .025), (.042, .028, .045), mat["trim"])]
            assembly.append(pillar)
        bpy.context.view_layer.update()
        for obj in assembly:
            keep_transform(obj, hinge)
    return doors


def edge_shape(center_x, center_z, half_w, half_h, count=64, power=3.2):
    return [(center_x + math.copysign(abs(math.cos(t)) ** (2 / power), math.cos(t)) * half_w,
             center_z + math.copysign(abs(math.sin(t)) ** (2 / power), math.sin(t)) * half_h)
            for t in (math.tau * j / count for j in range(count))]


def fascia_point(shape, x, z, front, lift):
    end = shape.front if front else shape.back
    sign = -1 if front else 1
    width, _, _, bottom, taper = shape.section(end)
    u = min(1, abs(x) / width)
    for _ in range(5):
        _, y, top = shape.top(u, end)
        base = .190 + .061 * u ** 3 if front else .235 + .037 * u ** 4
        floor = between(base, bottom, u ** 5)
        fraction = max(0, min(1, (top - z) / max(.001, top - floor)))
        bulge = math.sin(math.pi * fraction) * (.026 if shape.rounded else .012)
        inset = taper * fraction ** (2.6 if shape.rounded else 3.4)
        u = min(1, abs(x) / (width + bulge - inset))
    lip = (.045 * fraction ** 5 - .021 * math.sin(math.pi * fraction)) * (1 - u ** 4)
    return x, y - sign * lip + sign * lift, z


def fascias(shape, recess, mat, front, side=1, lift=.007):
    return surface_patch("Inset fascia aperture", recess,
                         lambda x, z: fascia_point(shape, side * x, z, front, lift), mat)


def vent_mesh(name, shape, center, width, height, front, mat, pitch=.021):
    """Fit a hex mesh to the curved fascia instead of suspending a flat grille in front."""
    x, z = center
    count_x = max(2, int(width / pitch))
    count_z = max(2, int(height / (pitch * .87)))
    path = bpy.data.curves.new(name, "CURVE")
    path.dimensions = "3D"
    path.bevel_depth = .0007
    path.bevel_resolution = 1
    for row in range(count_z):
        for col in range(count_x):
            cx = x + (col - (count_x - 1) / 2 + .5 * (row % 2)) * pitch
            cz = z + (row - (count_z - 1) / 2) * pitch * .87
            if (abs(cx - x) / (width / 2)) ** 4 + (abs(cz - z) / (height / 2)) ** 4 > 1:
                continue
            points = path.splines.new("POLY").points
            points.add(6)
            for k, point in enumerate(points):
                theta = k * math.tau / 6
                pt = fascia_point(shape, cx + pitch * .49 * math.cos(theta),
                                 cz + pitch * .49 * math.sin(theta), front, .009)
                point.co = (*pt, 1)
    obj = bpy.data.objects.new(name, path)
    bpy.context.collection.objects.link(obj)
    path.materials.append(mat)
    return obj
