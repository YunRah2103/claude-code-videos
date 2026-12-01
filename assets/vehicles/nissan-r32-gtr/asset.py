"""Build the YUB R32 from the pinned CC BY 4.0 source mesh."""
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(DIRECTORY.parents[2]))
from assets.materials.yub_cinematic import box, ellipsoid, grain, mesh, pipe, surface, text

COLLECTION = "Nissan Skyline R32 GT-R | YUB Master"
WHEELBASE = 2.615
TYRE_RADIUS = .316
FRONT = -WHEELBASE / 2
REAR = WHEELBASE / 2
TRACK_HALF = .740
SOURCE_FRONT = -.9725
SOURCE_REAR = .9485


def glazing():
    material = surface("R32 | thin clear glazing", (.19, .24, .28), .075)
    nodes, links = material.node_tree.nodes, material.node_tree.links
    mix = nodes.new("ShaderNodeMixShader")
    fresnel = nodes.new("ShaderNodeFresnel")
    fresnel.inputs["IOR"].default_value = 1.28
    links.new(fresnel.outputs[0], mix.inputs[0])
    links.new(nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    links.new(nodes["Principled BSDF"].outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes["Material Output"].inputs[0])
    return material


def fluted_headlamp():
    lens = surface("R32 | fluted headlamp", (.25, .32, .38), .18, .43,
                   **{"Coat Weight": .64, "Coat Roughness": .12})
    nodes, links = lens.node_tree.nodes, lens.node_tree.links
    ribs = nodes.new("ShaderNodeTexWave")
    ribs.wave_type = "BANDS"
    ribs.bands_direction = "X"
    ribs.inputs["Scale"].default_value = 34
    links.new(nodes.new("ShaderNodeTexCoord").outputs["Object"], ribs.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .24
    bump.inputs["Distance"].default_value = .0009
    links.new(ribs.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs[0], nodes["Principled BSDF"].inputs["Normal"])
    tint = nodes.new("ShaderNodeValToRGB")
    tint.color_ramp.elements[0].color = (.093, .119, .144, 1)
    tint.color_ramp.elements[1].color = (.30, .35, .40, 1)
    links.new(ribs.outputs["Fac"], tint.inputs[0])
    links.new(tint.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    return lens


def materials():
    return {
        "paint": grain(surface("R32 | gun grey metallic", (.089, .099, .115), .29, .67,
                               **{"Coat Weight": .48, "Coat Roughness": .19}),
                       910, .10, .00010, (.075, .085, .100), (.104, .118, .138)),
        "trim": grain(surface("R32 | satin black polymer", (.023, .027, .032), .51), 810, .19, .00024),
        "under": surface("R32 | textured underside", (.021, .024, .028), .67),
        "glass": glazing(),
        "silver": surface("R32 | polished reflector and badges", (.51, .56, .61), .19, .91),
        "head": fluted_headlamp(),
        "corner": grain(surface("R32 | amber corner lens", (.59, .16, .012), .25, .24,
                                **{"Coat Weight": .41}), 210, .22, .00055),
        "tail": surface("R32 | red rear lens", (.40, .009, .019), .23, .2,
                        **{"Coat Weight": .56, "Emission Color": (.65, .012, .019, 1),
                           "Emission Strength": .17}),
        "tail_ring": surface("R32 | dark red tail bezel", (.172, .006, .014), .25, .26,
                             **{"Coat Weight": .42}),
        "plate": surface("R32 | white enamel plate", (.59, .65, .60), .38),
        "ink": surface("R32 | plate lettering", (.015, .056, .034), .49),
        "rubber": grain(surface("R32 | tyre compound", (.021, .023, .027), .65), 570, .28, .00031,
                        (.014, .016, .018), (.029, .032, .035)),
        "sipes": surface("R32 | moulded tyre sipes", (.012, .014, .017), .71),
        "rim": grain(surface("R32 | cast graphite alloy", (.28, .304, .335), .29, .78),
                     840, .14, .00019),
        "rotor": grain(surface("R32 | turned iron rotor", (.31, .32, .34), .35, .82),
                       990, .19, .00018),
        "caliper": grain(surface("R32 | iron caliper", (.089, .097, .109), .43, .56),
                         770, .22, .00025),
        "cloth": grain(surface("R32 | charcoal cloth", (.064, .075, .087), .82), 520, .38, .00048,
                       (.046, .053, .064), (.083, .095, .109)),
        "leather": grain(surface("R32 | steering wheel leather", (.026, .028, .029), .46),
                         420, .32, .00036),
        "dial": surface("R32 | ivory instrumentation", (.76, .79, .68), .49,
                        **{"Emission Color": (.54, .66, .39, 1), "Emission Strength": .13}),
    }


def move_to(obj, collection):
    collection.objects.link(obj)
    for previous in list(obj.users_collection):
        if previous != collection:
            previous.objects.unlink(obj)


def empty(collection, name, parent=None, location=(0, 0, 0), size=.12):
    obj = bpy.data.objects.new("R32 | " + name, None)
    collection.objects.link(obj)
    obj.empty_display_type = "ARROWS" if parent else "PLAIN_AXES"
    obj.empty_display_size = size
    obj.parent = parent
    obj.location = location
    return obj


def attach(obj, parent):
    bpy.context.view_layer.update()
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_world.inverted()


def trim_mesh(obj, slot, transform):
    """Keep the shell and lamp parts. Remove components replaced by new wheel geometry."""
    geo = bmesh.new()
    geo.from_mesh(obj.data)
    bmesh.ops.remove_doubles(geo, verts=list(geo.verts), dist=.00002)
    unseen = set(geo.verts)
    discard = []
    while unseen:
        group = [unseen.pop()]
        for vertex in group:
            for edge in vertex.link_edges:
                neighbour = edge.other_vert(vertex)
                if neighbour in unseen:
                    unseen.remove(neighbour)
                    group.append(neighbour)
        points = [obj.matrix_world @ vertex.co for vertex in group]
        center = sum(points, Vector()) / len(points)
        # The source's wheel pieces are short islands below the waistline.
        across = max(p.y for p in points) - min(p.y for p in points)
        if (slot in {"Material.001", "Material.002", "Material.007"} and
                abs(center.x) > .45 and .68 < abs(center.y) < 1.25 and
                center.z < -.015 and across < .58):
            discard.extend(group)
    if discard:
        bmesh.ops.delete(geo, geom=discard, context="VERTS")
    bmesh.ops.recalc_face_normals(geo, faces=list(geo.faces))
    if slot == "Material.001":
        bmesh.ops.join_triangles(geo, faces=list(geo.faces), angle_face_threshold=.16,
                                 angle_shape_threshold=.24)
    for face in geo.faces:
        face.smooth = slot in {"Material.001", "Material.004", "Material.005", "Material.006"}
    if slot == "Material.001":
        crease = geo.edges.layers.float.get("crease_edge") or geo.edges.layers.float.new("crease_edge")
        for edge in geo.edges:
            angle = edge.calc_face_angle(0)
            edge.smooth = True
            if edge.is_boundary:
                edge[crease] = 1.0
            elif angle > .51:
                edge[crease] = min(.73, (angle - .45) * .70)
    else:
        for edge in geo.edges:
            if edge.is_manifold:
                edge.smooth = edge.calc_face_angle(0) < .49
    bmesh.ops.transform(geo, matrix=transform @ obj.matrix_world, verts=list(geo.verts))
    geo.to_mesh(obj.data)
    geo.free()
    obj.data.update()
    if obj.data.has_custom_normals:
        obj.data.normals_split_custom_set([(0, 0, 0)] * len(obj.data.loops))
    obj.parent = None
    obj.matrix_world = Matrix.Identity(4)


def radial_mesh(name, origin, section, material, count=96):
    """Lathe an axial cross-section around the local X axis."""
    vertices = []
    faces = []
    for x, radius in section:
        for index in range(count):
            angle = math.tau * index / count
            vertices.append((origin[0] + x, origin[1] + radius * math.cos(angle),
                             origin[2] + radius * math.sin(angle)))
    for row in range(len(section)):
        start = row * count
        next_row = ((row + 1) % len(section)) * count
        for index in range(count):
            after = (index + 1) % count
            faces.append((start + index, next_row + index, next_row + after, start + after))
    obj = mesh(name, vertices, faces, material)
    geo = bmesh.new()
    geo.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(geo, faces=list(geo.faces))
    for face in geo.faces:
        face.smooth = True
    geo.to_mesh(obj.data)
    geo.free()
    return obj


def build_wheel(collection, root, name, side, station, mat):
    hub = (side * TRACK_HALF, station, TYRE_RADIUS)
    suspension = empty(collection, name + " suspension Z", root, hub)
    suspension["neutral_z_m"] = TYRE_RADIUS
    steer = empty(collection, name + " steer Z", suspension)
    roll = empty(collection, name + " roll X", steer)
    section = [
        (-.101, .217), (-.112, .251), (-.111, .279), (-.104, .300),
        (-.088, .310), (-.066, .316), (.066, .316), (.088, .310),
        (.104, .300), (.111, .279), (.112, .251), (.101, .217),
    ]
    tyre = radial_mesh(name + " tyre carcass", hub, section, mat["rubber"])
    rim_section = [(.087, .172), (.101, .178), (.108, .200), (.103, .210),
                   (.075, .217), (-.083, .215), (-.087, .203), (.072, .199)]
    rim = radial_mesh(name + " alloy barrel", hub, [(x * side, r) for x, r in rim_section], mat["rim"])
    seam_section = [(.111, .248), (.113, .249), (.112, .252), (.110, .251)]
    shoulder = radial_mesh(name + " sidewall bead", hub, [(x * side, r) for x, r in seam_section],
                           mat["sipes"])
    rotor_section = [(.035, .075), (.049, .075), (.045, .150), (.036, .156),
                     (.012, .156), (.004, .150), (.004, .075)]
    rotor = radial_mesh(name + " ventilated rotor", hub, [(x * side, r) for x, r in rotor_section],
                        mat["rotor"])
    spinning = [tyre, rim, shoulder, rotor]
    spinning.append(pipe(name + " center hub", (hub[0] + side * .035, station, hub[2]),
                         (hub[0] + side * .086, station, hub[2]), .070, mat["rim"], vertices=64))
    for index in range(5):
        angle = math.tau * (index + .5) / 5
        spoke = box(name + " forged spoke", (hub[0] + side * .079, station + .125 * math.cos(angle),
                                             hub[2] + .125 * math.sin(angle)),
                    (.041, .147, .040), mat["rim"], .012, (angle, 0, 0))
        ly = station + .050 * math.cos(angle)
        lz = hub[2] + .050 * math.sin(angle)
        lug = pipe(name + " lug nut", (hub[0] + side * .078, ly, lz),
                   (hub[0] + side * .094, ly, lz), .010, mat["silver"], vertices=6)
        spinning.extend((spoke, lug))
    for obj in spinning:
        move_to(obj, collection)
        attach(obj, roll)
    caliper = box(name + " fixed caliper", (hub[0] + .046 * side, station + .116, hub[2] + .065),
                  (.072, .074, .102), mat["caliper"], .023, (.46, 0, 0))
    move_to(caliper, collection)
    attach(caliper, steer)


def build_cabin(collection, parent, mat):
    parts = [
        box("Cabin floor", (0, .14, .375), (1.30, 1.78, .06), mat["under"], .02),
        box("Dashboard upper shell", (0, -.63, .823), (1.36, .29, .15), mat["trim"], .052),
        box("Dash fascia", (0, -.536, .761), (1.24, .18, .15), mat["trim"], .035),
        box("Console spine", (0, -.02, .548), (.235, .88, .15), mat["trim"], .047),
        box("Instrument binnacle", (-.35, -.507, .915), (.405, .16, .099), mat["trim"], .038),
        box("Center stack", (0, -.41, .721), (.227, .157, .261), mat["trim"], .027, (.18, 0, 0)),
        box("Rear bench", (0, .72, .58), (1.14, .44, .15), mat["cloth"], .064),
        box("Rear backrest", (0, .89, .74), (1.12, .14, .32), mat["cloth"], .056, (.17, 0, 0)),
    ]
    for side in (-1, 1):
        x = side * .365
        parts += [
            box("Cloth seat cushion", (x, .063, .548), (.38, .48, .10), mat["cloth"], .046),
            box("Cloth backrest", (x, .291, .753), (.351, .11, .46), mat["cloth"], .047, (.16, 0, 0)),
            box("Cloth headrest", (x, .315, .993), (.225, .122, .118), mat["cloth"], .047, (.16, 0, 0)),
            box("Door card", (side * .714, .16, .667), (.077, .98, .35), mat["trim"], .035),
            box("Door armrest", (side * .675, .025, .685), (.098, .49, .058), mat["leather"], .023),
        ]
        for offset in (-.141, .141):
            parts.append(box("Contoured seat bolster", (x + offset, .23, .744),
                             (.082, .155, .34), mat["cloth"], .038, (.16, 0, 0)))
    parts.extend([
        pipe("Manual shift lever", (0, -.223, .627), (0, -.225, .747), .011, mat["silver"], vertices=24),
        ellipsoid("Shift knob", (0, -.226, .749), (.037, .033, .032), mat["leather"]),
        box("Shift boot", (0, -.221, .638), (.139, .138, .044), mat["leather"], .020),
    ])
    for index in range(4):
        parts.append(box("Centre vent slat", (0, -.333, .805 + index * .012),
                         (.170, .012, .004), mat["caliper"], .001))
    for dx, radius in ((-.121, .030), (-.041, .044), (.049, .044), (.126, .025)):
        x = -.35 + dx
        z = .905
        parts.extend([
            pipe("Gauge housing", (x, -.448, z), (x, -.427, z), radius, mat["caliper"], vertices=48),
            pipe("Gauge face", (x, -.424, z), (x, -.420, z), radius * .91, mat["under"], vertices=48),
        ])
        for index in range(13):
            angle = -.79 + (math.tau - 1.57) * index / 12
            parts.append(box("Gauge tick", (x + radius * .73 * math.cos(angle), -.418,
                                           z + radius * .73 * math.sin(angle)),
                             (.007, .002, .002), mat["dial"], rotation=(0, -angle, 0)))
        parts.append(box("Gauge needle", (x - radius * .18, -.416, z), (radius * .95, .002, .0025),
                         mat["tail"], rotation=(0, .4, 0)))
    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=12, major_radius=.161, minor_radius=.017,
                                    location=(-.35, -.292, .848), rotation=(1.22, 0, 0))
    wheel = bpy.context.object
    wheel.name = "Right-hand-drive steering wheel rim"
    wheel.data.materials.append(mat["leather"])
    for face in wheel.data.polygons:
        face.use_smooth = True
    parts.append(wheel)
    for angle in (-.35, math.pi + .35, math.pi * 1.5):
        parts.append(box("Three-spoke steering wheel", (-.35 + .082 * math.cos(angle), -.289,
                                                       .848 + .078 * math.sin(angle)),
                         (.154, .028, .027), mat["leather"], .009, (0, -angle, 0)))
    parts.append(ellipsoid("Steering wheel centre", (-.35, -.279, .848),
                           (.071, .032, .055), mat["leather"]))
    for obj in parts:
        move_to(obj, collection)
        attach(obj, parent)


def build(source, destination):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source), merge_vertices=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    collection = bpy.data.collections.new(COLLECTION)
    scene.collection.children.link(collection)
    collection.asset_mark()
    collection.asset_data.description = "Gun grey BNR32 with separately posed steering, rotors, wheels and hub travel."
    collection.asset_data.author = "YUB, based on W1ZZERZ"
    root = empty(collection, "Placement", size=.34)
    sprung = empty(collection, "Sprung body", root, size=.26)
    mat = materials()
    slots = {
        "Material.001": ("Body and rear wing", "paint"),
        "Material.002": ("Grilles, trim and gaskets", "trim"),
        "Material.003": ("Cabin glass and mirror faces", "glass"),
        "Material.004": ("Amber corner lights", "corner"),
        "Material.005": ("Front headlight lenses", "head"),
        "Material.007": ("Underside and inner arches", "under"),
        "Material.009": ("Plate and trunk badge", "plate"),
    }
    scale = WHEELBASE / (SOURCE_REAR - SOURCE_FRONT)
    matrix = (Matrix.Translation((0, -(SOURCE_FRONT + SOURCE_REAR) * scale / 2,
                                  TYRE_RADIUS + .1165 * 1.416))
              @ Matrix.Diagonal((1.318, scale, 1.416, 1)))
    imports = [obj for obj in scene.objects if obj.type == "MESH" and obj not in collection.objects[:]]
    for obj in imports:
        slot = obj.data.materials[0].name
        if slot not in slots:
            bpy.data.objects.remove(obj, do_unlink=True)
            continue
        name, material = slots[slot]
        trim_mesh(obj, slot, matrix)
        obj.name = name
        obj.data.materials[0] = mat[material]
        if slot == "Material.001":
            obj.data.materials.append(mat["trim"])
            for polygon in obj.data.polygons:
                if polygon.center.y < -1.92 and polygon.center.z < .235:
                    polygon.material_index = 1
            finish = obj.modifiers.new("Rounded factory body contours", "SUBSURF")
            finish.levels = 2
            finish.render_levels = 2
            finish.boundary_smooth = "PRESERVE_CORNERS"
        move_to(obj, collection)
        attach(obj, sprung)
    for obj in list(scene.objects):
        if obj.type == "EMPTY" and obj.name not in collection.objects:
            bpy.data.objects.remove(obj, do_unlink=True)
    for side, labels in ((1, ("FL", "RL")), (-1, ("FR", "RR"))):
        for name, station in zip(labels, (FRONT, REAR)):
            build_wheel(collection, root, name, side, station, mat)
    build_cabin(collection, sprung, mat)

    font = bpy.data.curves.new("Built-in typeface", "FONT").font
    for name, y, z, flip in (("Front", -2.271, .370, 0), ("Rear", 2.273, .366, math.pi)):
        # The plane sits beyond the source plate face and uses a fictional registration.
        plate = text(name + " fictional registration", "32-89", (0, y, z), .055,
                     mat["ink"], font, rotation=(math.pi / 2, 0, flip))
        move_to(plate, collection)
        attach(plate, sprung)
    for label, value, x, z, size, material in (
            ("Trunk pressing", "S K Y L I N E", 0, .689, .041, mat["trim"]),
            ("GT-R badge GT", "GT", -.620, .824, .032, mat["silver"]),
            ("GT-R badge R", "R", -.654, .823, .034, mat["tail"])):
        wordmark = text(label, value, (x, 2.167, z), size, material,
                        font, rotation=(math.pi / 2, 0, math.pi))
        move_to(wordmark, collection)
        attach(wordmark, sprung)
    for side in (-1, 1):
        for x, y in ((.410, 2.180), (.624, 2.157)):
            ring = pipe("Circular tail lamp bezel", (x * side, y - .010, .754), (x * side, y + .009, .754),
                        .073, mat["tail_ring"], vertices=64)
            inset = pipe("Circular tail lamp inner lens", (x * side, y + .006, .754),
                         (x * side, y + .012, .754), .061, mat["tail"], vertices=64)
            for obj in (ring, inset):
                move_to(obj, collection)
                attach(obj, sprung)
    tailpipe = pipe("Rear stainless exhaust", (-.59, 1.88, .268), (-.59, 2.20, .268), .047,
                    mat["silver"], vertices=64)
    outlet = pipe("Recessed exhaust outlet", (-.59, 2.199, .268), (-.59, 2.201, .268), .036,
                  mat["under"], vertices=64)
    for obj in (tailpipe, outlet):
        move_to(obj, collection)
        attach(obj, sprung)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(destination), compress=True)


if __name__ == "__main__":
    arguments = sys.argv[sys.argv.index("--") + 1:]
    src, dst = (Path(argument).resolve() for argument in arguments)
    build(src, dst)
