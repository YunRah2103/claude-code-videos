"""Build or append the YUB Ferrari F40 Blender asset."""
from argparse import ArgumentParser
import hashlib
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(DIRECTORY.parents[2]))

from assets.materials.yub_cinematic import grain, surface
from assets.vehicles.porsche_959.asset import control

COLLECTION = "Ferrari F40 | YUB Master"
SOURCE = "https://sketchfab.com/3d-models/1987-ferrari-f40-rigged-7a2befbe25b7437594b9d7b988f67312"
LICENCE = "https://creativecommons.org/licenses/by/4.0/"
CORNERS = ("FL", "FR", "RL", "RR")
WHEELS = (
    ("FL", "DEF-Wheel.Ft.L_145", 277, 281, 282, 284, 317, 279),
    ("FR", "DEF-Wheel.Ft.R_150", 287, 291, 292, 294, 320, 289),
    ("RL", "DEF-Wheel.Bk.L_155", 297, 301, 302, 304, 323, 299),
    ("RR", "DEF-Wheel.Bk.R_160", 307, 311, 312, 314, 326, 309),
)


def verify_source(directory):
    for line in (DIRECTORY / "source.sha256").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        with (directory / name).open("rb") as handle:
            actual = hashlib.file_digest(handle, "sha256").hexdigest()
        if actual != expected:
            raise ValueError(f"F40 source checksum mismatch for {name}")


def thin_glass(name, tint, roughness, ior):
    material = surface(name, tint, roughness, IOR=ior)
    tree = material.node_tree
    reflect = tree.nodes.new("ShaderNodeBsdfGlossy")
    reflect.inputs["Roughness"].default_value = roughness
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    clear.inputs["Color"].default_value = (*tint, 1)
    fresnel = tree.nodes.new("ShaderNodeFresnel")
    fresnel.inputs["IOR"].default_value = ior
    mix = tree.nodes.new("ShaderNodeMixShader")
    tree.links.new(fresnel.outputs[0], mix.inputs[0])
    tree.links.new(clear.outputs[0], mix.inputs[1])
    tree.links.new(reflect.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], tree.nodes.get("Material Output").inputs["Surface"])
    tree.nodes.remove(tree.nodes.get("Principled BSDF"))
    return material


def apply_materials(objects):
    paint = grain(surface("F40 | Rosso Corsa lacquer", (.39, .0062, .0043), .265,
                          **{"Coat Weight": .27, "Coat Roughness": .16}),
                  1250, .065, .000018)
    glass = thin_glass("F40 | Fresnel automotive glazing", (.92, .955, .963), .075, 1.46)
    lens = thin_glass("F40 | Clear lamp covers", (.97, .98, .99), .05, 1.48)
    rubber = grain(surface("F40 | Soft moulded rubber", (.015, .016, .018), .55),
                   280, .14, .00042)
    trim = surface("F40 | Injection moulded cabin trim", (.014, .015, .017), .47)
    brushed = grain(surface("F40 | Speedline cast aluminium", (.51, .53, .55), .26, .84),
                    560, .07, .00011)
    alcantara = grain(surface("F40 | Charcoal Alcantara dashboard", (.026, .024, .022), .82,
                              **{"Sheen Weight": .13}), 310, .19, .00048,
                      (.016, .015, .014), (.039, .036, .033))
    seat_cloth = grain(surface("F40 | Red bucket-seat cloth", (.255, .018, .015), .77,
                               **{"Sheen Weight": .16}), 270, .21, .00049,
                       (.155, .008, .008), (.32, .029, .023))
    replacements = {
        "Body_Paint": paint, "Window_Glass": glass, "Headlight_Glass": lens,
        "Rubber": rubber, "Plastic_-_Matte_Black": trim, "material": brushed,
        "Fabric_-_Grey": alcantara, "Fabric_-_Red": seat_cloth,
    }
    for obj in objects.values():
        for slot in obj.material_slots:
            replacement = replacements.get(slot.material.name)
            if replacement:
                slot.material = replacement
    for name, roughness, metallic in (
        ("Tyre", .48, 0), ("Structure", .46, .30), ("Chrome", .16, .88),
        ("HeadLights", .24, .33), ("Tail_light", .19, .08), ("Rotor", .35, .78),
    ):
        bsdf = bpy.data.materials[name].node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    objects[34].material_slots[0].material = grain(
        surface("F40 | Textured dashboard", (.022, .020, .018), .58), 245, .16, .0006
    )
    objects[266].material_slots[0].material = glass
    for number in (114, 118):
        objects[number].material_slots[0].material = lens
    for name in ("Carpet", "Roof_Fabric", "Leather.001", "Belt"):
        bpy.data.materials[name].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0


def driven(target, channel, root, property_name, expression, index=None):
    curve = target.driver_add(channel) if index is None else target.driver_add(channel, index)
    driver = curve.driver
    variable = driver.variables.new()
    variable.name = "raised"
    variable.targets[0].id = root
    variable.targets[0].data_path = f'["{property_name}"]'
    driver.expression = expression


def build(source):
    verify_source(source.parent)
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(source))
    bpy.context.view_layer.update()
    imported = set(bpy.context.scene.objects) - before
    nodes = {obj.name: obj for obj in imported}
    objects = {int(obj.name[7:]): obj for obj in imported if obj.type == "MESH"}
    apply_materials(objects)

    root = control("F40 | Placement")
    root["author"] = "Mahan Rasouli"
    root["source"] = SOURCE
    root["license"] = LICENCE
    root["wheelbase_m"] = 2.45
    body = control("F40 | Sprung body", parent=root)
    links = {}
    controls = [root, body]
    axle_y = [nodes[wheel[1]].matrix_world.translation.y for wheel in WHEELS]
    front_y = sum(axle_y[:2]) / 2
    rear_y = sum(axle_y[2:]) / 2
    scale = 2.45 / (rear_y - front_y)
    origin_y = (front_y + rear_y) / 2
    tyre_bottom = min(
        (objects[tyre].matrix_world @ vertex.co).z
        for _, _, tyre, *_ in WHEELS for vertex in objects[tyre].data.vertices
    )
    ground = Vector((.0005, origin_y, tyre_bottom))

    for corner, node, tyre, rim, cap, rotor, caliper, upright in WHEELS:
        centre = (nodes[node].matrix_world.translation - ground) * scale
        suspension = control(f"F40 | {corner} suspension Z", centre, root)
        hub = control(f"F40 | {corner} steer Z", parent=suspension)
        roll = control(f"F40 | {corner} roll X", parent=hub)
        controls.extend((suspension, hub, roll))
        links.update({number: roll for number in (tyre, rim, cap, rotor)})
        links.update({number: hub for number in (caliper, upright)})

    # The source lamp doors are modelled in their stowed pose.
    for side, x, parts in (
        ("L", .6828, (112, 114, 120)), ("R", -.6819, (104, 118, 160)),
    ):
        hinge = control(f"F40 | {side} pop-up hinge X",
                        (Vector((x, -1.573, .594)) - ground) * scale, body)
        controls.append(hinge)
        links.update({number: hinge for number in parts})
        prop = f"headlamp_{side}"
        root[prop] = 0.0
        root.id_properties_ui(prop).update(
            min=0.0, max=1.0, description="0 is stowed and 1 is raised"
        )
        driven(hinge, "rotation_euler", root, prop, f"{radians(-39)} * raised", 0)
        lamp_data = bpy.data.lights.new(f"F40 | {side} halogen beam", "SPOT")
        lamp_data.color = (1, .86, .67)
        lamp_data.shadow_soft_size = .065
        lamp_data.spot_size = radians(53)
        lamp_data.spot_blend = .52
        lamp = bpy.data.objects.new(lamp_data.name, lamp_data)
        bpy.context.scene.collection.objects.link(lamp)
        lamp.parent = hinge
        lamp.location = (0, -.173, -.056)
        lamp.rotation_euler.x = radians(-47)
        controls.append(lamp)
        driven(lamp_data, "energy", root, prop, "48 * max(0, (raised - 0.80) * 5)")

    lid = control("F40 | Rear clamshell X",
                  (Vector((0, .705, .962)) - ground) * scale, body)
    controls.append(lid)
    links.update({number: lid for number in (206, 258, 260, 264)})

    bpy.context.view_layer.update()
    for number, obj in objects.items():
        label = obj.parent.name.rsplit("_", 1)[0]
        matrix = obj.matrix_world.copy()
        matrix.translation = (matrix.translation - ground) * scale
        for row in range(3):
            for column in range(3):
                matrix[row][column] *= scale
        obj.parent = links.get(number, body)
        obj.matrix_parent_inverse = obj.parent.matrix_world.inverted()
        obj.matrix_basis = matrix
        obj.name = f"F40 | {label}"

    for obj in imported - set(objects.values()):
        bpy.data.objects.remove(obj, do_unlink=True)
    collection = bpy.data.collections.new(COLLECTION)
    bpy.context.scene.collection.children.link(collection)
    for obj in (*controls, *objects.values()):
        for previous in list(obj.users_collection):
            previous.objects.unlink(obj)
        collection.objects.link(obj)

    collection.asset_mark()
    collection.asset_data.description = "1987 Ferrari F40 in Rosso Corsa with packed PBR materials and animation controls."
    collection.asset_data.author = "Mahan Rasouli · YUB adaptation"
    collection.asset_data.copyright = "Source licensed under CC BY 4.0"
    bpy.context.view_layer.update()
    return collection


def append(path):
    with bpy.data.libraries.load(str(path), link=False) as (available, selected):
        if COLLECTION not in available.collections:
            raise ValueError(f"{path} lacks {COLLECTION}")
        selected.collections = [COLLECTION]
    collection = selected.collections[0]
    bpy.context.scene.collection.children.link(collection)
    return collection


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build(args.source.resolve())
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    args.destination.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.destination.resolve()), compress=True)


if __name__ == "__main__":
    main()
