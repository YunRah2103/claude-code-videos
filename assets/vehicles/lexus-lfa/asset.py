"""Build the YUB Lexus LFA collection from the original BlendSwap download."""
from argparse import ArgumentParser
from math import atan2, cos, pi, sin
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from assets.materials.yub_cinematic import box, ellipsoid, grain, pipe, surface
from assets.vehicles.porsche_959.asset import control, keep_transform
from assets.vehicles.road_car import label, line, seat

COLLECTION = "Lexus LFA | YUB Master"
AXLES = {"F": (2.16, -3.6122, .9765), "R": (2.25, 3.6444, .8673)}
FRONT_WHEEL_PARTS = {
    "tire_brake disc", "tire_brake pad", "tire_logo.001", "tire_rim.001", "tire_rubber",
}
RADIUS = .9623
WHEELBASE = 2.605


def image_input(mat, path, name):
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    image = nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(path), check_existing=True)
    image.image.colorspace_settings.name = "Non-Color"
    links.new(nodes.new("ShaderNodeTexCoord").outputs["UV"], image.inputs["Vector"])
    links.new(image.outputs["Color"], nodes.get("Principled BSDF").inputs[name])
    return image


def finishes(textures):
    coat = {"Coat Weight": .42, "Coat Roughness": .115}
    paint = grain(surface("LFA | pearl white lacquer", (.68, .699, .72), .245, .15, **coat),
                  1290, .055, .000013)
    rubber = grain(surface("LFA | road tyre rubber", (.023, .025, .028), .55), 272, .16, .00039)
    trim = grain(surface("LFA | moulded graphite", (.023, .026, .031), .46), 320, .13, .00034)
    vent = surface("LFA | black inlet and diffuser", (.013, .016, .019), .46, .22)
    masked_vent = vent.copy()
    masked_vent.name = "LFA | perforated intake mask"
    image_input(masked_vent, textures / "grill mask2.jpg", "Alpha")
    glass = surface("LFA | laminated glass", (.91, .94, .965), .075,
                    **{"Transmission Weight": 1., "IOR": 1.46})
    optics = surface("LFA | clear optical covers", (.965, .974, .98), .048,
                     **{"Transmission Weight": 1., "IOR": 1.46})
    metal = surface("LFA | satin-machined titanium", (.47, .49, .51), .225, .91)
    chrome = surface("LFA | polished reflectors", (.77, .80, .83), .14, .96)
    rims = surface("LFA | dark forged alloy", (.082, .092, .105), .295, .80, **coat)
    brakes = grain(surface("LFA | ceramic rotors", (.28, .26, .238), .38, .48), 480, .19, .00036)
    pad = surface("LFA | neutral brake calipers", (.135, .161, .185), .30, .58)
    red = surface("LFA | ruby lamp covers", (.54, .016, .022), .135,
                  **{"Transmission Weight": .78, "IOR": 1.46, **coat})
    amber = surface("LFA | amber marker covers", (.69, .17, .011), .17,
                    **{"Transmission Weight": .68, "IOR": 1.46})
    white_led = surface("LFA | projector bulbs", (.74, .85, .94), .25,
                        **{"Emission Color": (.69, .83, 1, 1), "Emission Strength": .82})
    red_led = surface("LFA | red LED assemblies", (.42, .013, .008), .24,
                      **{"Emission Color": (1, .024, .009, 1), "Emission Strength": .95})
    red_back = surface("LFA | unlit ruby reflectors", (.16, .013, .018), .29, .31)
    blocker = surface("LFA | light shielding", (.006, .007, .009), .67)
    return {
        "car_paint": paint, "tire_rubber": rubber, "dark plastic": trim,
        "dark plastic(mask)": trim, "body_bottom": vent, "grill mask": masked_vent,
        "glass": glass, "headlights_cover": optics, "headlights_glass": optics,
        "headlights_light": white_led, "headlights_mirror": chrome,
        "headlights_miror_bmpS": metal, "headlights_miror_bmpL": metal,
        "Material.001": vent, "Chrome": chrome, "rims": rims, "logo_wheels": metal,
        "brake disc": brakes, "brake pad": pad, "taillights_glass_red": red,
        "tailight glass bump s": red, "glass_orange": amber, "glossy orange bump": amber,
        "taillights_light_high": red_led, "taillights_light_low": red_back,
        "license plate": vent, "light blocker": blocker, "light blocker.001": blocker,
        "exhaust tip": metal,
    }


def chassis_transform():
    front, rear = Vector(AXLES["F"]), Vector(AXLES["R"])
    pitch = atan2(front.z - rear.z, rear.y - front.y)
    rotation = Matrix.Rotation(pitch, 4, "X")
    scale = WHEELBASE / (Vector((0, rear.y, rear.z)) - Vector((0, front.y, front.z))).length
    centre = Vector((.0105, (front.y + rear.y) / 2, (front.z + rear.z) / 2))
    return (Matrix.Translation((0, 0, RADIUS * scale)) @ Matrix.Scale(scale, 4)
            @ rotation @ Matrix.Translation(-centre))


def split_wheel(obj):
    """Bake the source mirror, then retain a separate editable mesh on each side."""
    bpy.context.view_layer.objects.active = obj
    mirror = next(modifier for modifier in obj.modifiers if modifier.type == "MIRROR")
    bpy.ops.object.modifier_apply(modifier=mirror.name)
    source = obj.data
    left = obj.copy()
    left.data = source.copy()
    bpy.context.collection.objects.link(left)
    for side, wheel in (("L", left), ("R", obj)):
        mesh = bmesh.new()
        mesh.from_mesh(wheel.data)
        remove = [vertex for vertex in mesh.verts
                  if ((wheel.matrix_world @ vertex.co).x > .0105) != (side == "L")]
        bmesh.ops.delete(mesh, geom=remove, context="VERTS")
        mesh.to_mesh(wheel.data)
        mesh.free()
        wheel.data.update()
        if not wheel.data.polygons:
            raise ValueError(f"Empty {side} wheel split for {obj.name}")
    return left, obj


def add_cockpit():
    """Fit an original simplified LFA-style cabin inside the source glazing."""
    leather = grain(surface("LFA | charcoal Nappa leather", (.047, .038, .035), .43,
                            **{"Sheen Weight": .19}), 390, .24, .00026)
    inserts = grain(surface("LFA | saddle leather inserts", (.25, .018, .014), .49),
                    400, .19, .00024)
    trim = grain(surface("LFA | cabin soft-touch trim", (.025, .029, .033), .44),
                 310, .18, .00029)
    red = surface("LFA | buckle red", (.31, .015, .009), .44)
    silver = surface("LFA | brushed cabin alloy", (.42, .44, .46), .30, .86)
    black = surface("LFA | instrument black", (.016, .022, .027), .24)
    screen = surface("LFA | instrument illumination", (.66, .79, .87), .20,
                     **{"Emission Color": (.65, .85, 1., 1), "Emission Strength": 1.1})
    box("LFA | carpeted cabin floor", (0, -.12, .30), (1.46, 1.47, .093), trim, .045)
    box("LFA | upholstered rear bulkhead", (0, .73, .62), (1.43, .13, .57), leather, .052)
    for side in (1, -1):
        seat(side * .386, .355, .47,
             {"leather": leather, "insert": inserts, "trim": trim, "red": red}, side == 1)
        box("LFA | leather door card", (side * .688, -.026, .62), (.115, 1.23, .37),
            leather, .052)
        box("LFA | door trim insert", (side * .626, -.071, .666), (.025, .80, .11),
            inserts, .010)
        box("LFA | satin door pull", (side * .604, -.22, .714), (.021, .14, .028),
            silver, .008)
    box("LFA | full-width dashboard", (0, -.65, .735), (1.41, .35, .24), leather, .104)
    box("LFA | dashboard alloy fascia", (0, -.48, .708), (1.19, .035, .047), silver, .015)
    box("LFA | high centre tunnel", (0, -.140, .494), (.285, 1.08, .31), trim, .07)
    box("LFA | alloy console surround", (0, -.30, .65), (.235, .53, .022), silver, .022)
    box("LFA | inclined centre-stack bezel", (0, -.458, .766), (.221, .045, .159),
        trim, .017, (-.35, 0, 0))
    box("LFA | inset centre-stack display", (0, -.433, .797), (.171, .009, .079),
        black, .009, (-.35, 0, 0))
    label("LFA | audio display text", "L E X U S", (0, -.423, .791), (pi / 2 - .35, 0, pi), .016, screen)
    for x in (-.068, -.034, 0, .034, .068):
        box("LFA | centre-stack switch", (x, -.414, .715), (.022, .012, .016),
            black, .003, (-.35, 0, 0))
    box("LFA | leather armrest", (0, .19, .645), (.20, .29, .086), leather, .033)
    box("LFA | remote-touch controller recess", (0, -.207, .665), (.104, .145, .023), black, .011)
    box("LFA | remote-touch palm rest", (0, -.171, .688), (.064, .054, .032),
        leather, .013, (-.10, 0, 0))
    box("LFA | remote-touch mouse cap", (0, -.230, .687), (.046, .052, .027), trim, .010)
    for x in (-.078, .078):
        for y in (-.350, -.308, -.266, -.224):
            box("LFA | console function key", (x, y, .667), (.039, .025, .012), black, .005)
    pipe("LFA | volume selector", (0, -.365, .654), (0, -.365, .683), .025, silver, vertices=32)
    label("LFA | console plate", "LFA", (0, -.093, .665), (0, 0, pi), .031, black)
    x, y, z = .385, -.430, .788
    ellipsoid("LFA | instrument binnacle", (x, -.541, .822), (.152, .082, .099), trim)
    pipe("LFA | tachometer rim", (x, -.472, .831), (x, -.459, .831), .067, silver, vertices=48)
    pipe("LFA | tachometer dial", (x, -.460, .831), (x, -.456, .831), .059, black, vertices=48)
    for index in range(13):
        angle = (-43 + index * 21) * pi / 180
        points = [(x + r * cos(angle), -.453, .831 + r * sin(angle)) for r in (.046, .054)]
        line("LFA | tachometer graduation", points, .0011, screen)
    label("LFA | digital gear indicator", "N", (x, -.449, .813), (pi / 2, 0, pi), .021, screen)
    line("LFA | tachometer needle", [(x, -.449, .831), (x - .043, -.449, .842)], .0015, red)
    loop = [(x + .157 * cos(a), y + .034 * sin(a), z + .147 * sin(a))
            for a in (2 * pi * index / 72 for index in range(73))]
    line("LFA | leather steering rim", loop, .0184, leather)
    ellipsoid("LFA | steering wheel hub", (x, y, z), (.076, .030, .055), trim)
    for dx, dz in ((.142, .012), (-.142, .012), (0, -.134)):
        pipe("LFA | brushed steering spoke", (x, y - .011, z),
             (x + dx, y, z + dz), .017, silver)
    for side in (1, -1):
        grip = [(x + .157 * cos(a), y + .034 * sin(a), z + .147 * sin(a))
                for a in ((0 if side == 1 else pi) - pi / 6 + index * pi / 36 for index in range(13))]
        line("LFA | contrast leather wheel grip", grip, .019, inserts)
        box("LFA | paddle shift", (x + side * .098, y - .042, z + .016),
            (.027, .013, .111), silver, .011)


def add_projectors(materials):
    reflector = materials["headlights_mirror"]
    bulb = materials["headlights_light"]
    for side in (-1, 1):
        pipe("LFA | projector barrel", (side * .635, -1.715, .641),
             (side * .629, -1.761, .640), .029, reflector, vertices=40)
        ellipsoid("LFA | projector lens", (side * .629, -1.764, .640),
                  (.023, .011, .023), bulb)
        for index in range(5):
            x = .493 + index * .022
            y = -1.926 + index * .019
            ellipsoid("LFA | individual running light", (side * x, y, .596 + index * .004),
                      (.0065, .0038, .004), bulb)


def build(source):
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.camera = None
    scene.world = bpy.data.worlds.new("LFA | neutral asset world")
    scene.use_nodes = False
    scene.render.engine = "CYCLES"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location = (0, 0, .61)
                view.view_distance = 6.4
                view.view_perspective = "PERSP"
    vehicle = bpy.data.collections.new(COLLECTION)
    scene.collection.children.link(vehicle)
    vehicle.asset_mark()
    vehicle.asset_data.description = "2011 Lexus LFA road car with independent wheel and suspension controls"
    vehicle.asset_data.author = "ctdabomb / YUB adaptation"
    legacy_images = list(bpy.data.images)
    materials = finishes(source.parent / "textures")
    mesh_objects = []
    wheel_objects = []
    for obj in list(scene.objects):
        if obj.type not in {"MESH", "LATTICE"} or obj.name in {"backdrop", "interior_seats"}:
            bpy.data.objects.remove(obj, do_unlink=True)
        elif obj.name.startswith("tire_"):
            axle = "F" if obj.name in FRONT_WHEEL_PARTS else "R"
            for side, wheel in zip(("L", "R"), split_wheel(obj)):
                wheel_objects.append((axle + side, wheel, obj.name.startswith("tire_brake pad")))
        else:
            mesh_objects.append(obj)
    normalized = chassis_transform()
    root = control("LFA | Placement")
    body = control("LFA | Sprung body", parent=root)
    hubs, spinners = {}, {}
    for axle, (x, y, z) in AXLES.items():
        for side, sign in (("L", 1), ("R", -1)):
            key = axle + side
            centre = normalized @ Vector((.0105 + sign * x, y, z))
            travel = control(f"LFA | {key} suspension Z", centre, root)
            hubs[key] = travel if axle == "R" else control(f"LFA | {key} steer Z", parent=travel)
            spinners[key] = control(f"LFA | {key} roll X", parent=hubs[key])
    bpy.context.view_layer.update()
    for obj, parent in [(obj, body) for obj in mesh_objects] + [
        (obj, hubs[key] if static else spinners[key]) for key, obj, static in wheel_objects
    ]:
        for slot in obj.material_slots:
            name = slot.material.name if slot.material else "dark plastic"
            slot.material = materials.get(name, materials["dark plastic"])
        obj.matrix_world = normalized @ obj.matrix_world
        keep_transform(obj, parent)
        if obj.name.startswith("tailpipes2"):
            obj.data.materials[0] = materials["exhaust tip"]
        obj.name = "LFA | " + obj.name
    bpy.context.view_layer.update()
    before = set(scene.objects)
    add_cockpit()
    add_projectors(materials)
    bpy.context.view_layer.update()
    for obj in set(scene.objects) - before:
        keep_transform(obj, body)
    for obj in list(scene.objects):
        for container in list(obj.users_collection):
            container.objects.unlink(obj)
        vehicle.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    bpy.context.view_layer.objects.active = root
    for image in legacy_images:
        bpy.data.images.remove(image, do_unlink=True)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.file.pack_all()
    return vehicle


def append(path):
    with bpy.data.libraries.load(str(path), link=False) as (available, incoming):
        if COLLECTION not in available.collections:
            raise ValueError(f"Missing {COLLECTION!r} in {path}")
        incoming.collections = [COLLECTION]
    vehicle = incoming.collections[0]
    bpy.context.scene.collection.children.link(vehicle)
    return vehicle


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    build(args.source.resolve())
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()), compress=True)


if __name__ == "__main__":
    main()
