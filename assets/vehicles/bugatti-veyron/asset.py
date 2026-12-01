"""Build and append the YUB Bugatti Veyron 16.4 Blender master."""
from argparse import ArgumentParser
from array import array
import hashlib
import re
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(DIRECTORY.parents[2]))
from assets.materials.yub_cinematic import grain, surface
from assets.vehicles.porsche_959.asset import control, keep_transform

COLLECTION = "Bugatti Veyron 16.4 | YUB Master"
MASTER = DIRECTORY / "bugatti-veyron.blend"
SOURCE = "https://sketchfab.com/3d-models/bugatti-veyron-164-f5e9b76a11604276aacd468c8332f4ea"
LICENSE = "https://creativecommons.org/licenses/by/4.0/"
SCALE = 2.710 / (4.829 + 5.005)
# Source nose +X and left +Y. Centre between hubs and place the tyre contact patch on Z=0.
TO_YUB = Matrix.Translation((0, -.088 * SCALE, 1.277 * SCALE)) @ Matrix((
    (0, SCALE, 0, 0), (-SCALE, 0, 0, 0), (0, 0, SCALE, 0), (0, 0, 0, 1),
))
WHEEL_PART = re.compile(r"(Front|Back) ([LR]) Tyre(?: (.+))?$")


def glass(name, tint, roughness, grazing=.85):
    material = surface(name, tint, roughness)
    tree = material.node_tree
    reflection = tree.nodes.new("ShaderNodeBsdfGlossy")
    reflection.inputs["Roughness"].default_value = roughness
    transmission = tree.nodes.new("ShaderNodeBsdfTransparent")
    transmission.inputs["Color"].default_value = (*tint, 1)
    geometry = tree.nodes.new("ShaderNodeNewGeometry")
    facing = tree.nodes.new("ShaderNodeVectorMath")
    facing.operation = "DOT_PRODUCT"
    tree.links.new(geometry.outputs["Incoming"], facing.inputs[0])
    tree.links.new(geometry.outputs["Normal"], facing.inputs[1])

    def math_node(operation, first, second=None, third=None):
        node = tree.nodes.new("ShaderNodeMath")
        node.operation = operation
        for index, value in enumerate((first, second, third)):
            if isinstance(value, bpy.types.NodeSocket):
                tree.links.new(value, node.inputs[index])
            elif value is not None:
                node.inputs[index].default_value = value
        return node.outputs[0]

    cosine = math_node("ABSOLUTE", facing.outputs["Value"])
    edge = math_node("POWER", math_node("SUBTRACT", 1, cosine), 5)
    fresnel = math_node("MULTIPLY_ADD", edge, grazing - .04, .04)
    mix = tree.nodes.new("ShaderNodeMixShader")
    tree.links.new(fresnel, mix.inputs[0])
    tree.links.new(transmission.outputs[0], mix.inputs[1])
    tree.links.new(reflection.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], tree.nodes.get("Material Output").inputs["Surface"])
    tree.nodes.remove(tree.nodes.get("Principled BSDF"))
    return material


def finishes():
    def paint(name, colour, roughness):
        return grain(surface(name, colour, roughness, .45,
                             **{"Coat Weight": .42, "Coat Roughness": .22}),
                     1250, .085, .000015)

    alloy = grain(surface("Veyron | diamond-cut aluminium", (.50, .53, .57), .23, .88),
                  610, .10, .00009)
    graphite = surface("Veyron | satin graphite", (.025, .030, .038), .37, .24)
    leather = grain(surface("Veyron | Havanna leather", (.205, .090, .040), .53,
                            **{"Sheen Weight": .13}), 310, .18, .00032)
    return {
        "Primary_Paint": paint("Veyron | Blue M metallic", (.009, .047, .172), .30),
        "Secondary_Paint": paint("Veyron | Black Blue M metallic", (.003, .008, .022), .31),
        "Glass": glass("Veyron | laminated cabin glazing", (.94, .963, .985), .09, .48),
        "White_Light_Glass": glass("Veyron | clear lamp covers", (.96, .975, .99), .055, .58),
        "Red_Light_Glass": glass("Veyron | red-tail clear lens", (.97, .085, .070), .065, .18),
        "Side_Mirrors_Glass": glass("Veyron | mirror signal cover", (.95, .975, .99), .07),
        "Red_Light": surface("Veyron | tail lamp reflectors", (.45, .014, .009), .24, .18,
                             **{"Emission Color": (.60, .018, .008, 1), "Emission Strength": .12}),
        "Red_Light_Simple": surface("Veyron | third brake light", (.25, .008, .005), .28, .18),
        "White_Light_Designed_Glass": surface("Veyron | reverse lamp diffuser", (.52, .52, .55), .27, .22),
        "Rubber": grain(surface("Veyron | tyre rubber", (.023, .025, .028), .50),
                        280, .18, .00028),
        "Metal_Aluminum": alloy,
        "Black_Fixed_Paint": graphite,
        "material_0": graphite,
        "Cover_Plastic": surface("Veyron | brake caliper enamel", (.058, .063, .072), .31, .50),
        "Door_Inside": leather,
    }


def repair_wheel_normals(mesh):
    """Restore the outward winding on mirrored Sketchfab primitives."""
    if not mesh.has_custom_normals:
        return
    step = max(1, len(mesh.polygons) // 128)
    samples = [mesh.polygons[i] for i in range(0, len(mesh.polygons), step)]
    scores = [face.normal.dot(mesh.corner_normals[face.loop_start].vector) for face in samples]
    if sum(scores) >= 0:
        return
    size = len(mesh.loops)
    normals = array("f", [0]) * (3 * size)
    before = array("i", [0]) * size
    after = array("i", [0]) * size
    mesh.corner_normals.foreach_get("vector", normals)
    mesh.loops.foreach_get("vertex_index", before)
    mesh.flip_normals()
    mesh.loops.foreach_get("vertex_index", after)
    # A flipped polygon keeps its original loop range while reversing the vertex order.
    restored = []
    for face in mesh.polygons:
        old = {before[i]: tuple(normals[3*i:3*i+3]) for i in face.loop_indices}
        restored.extend(old[after[i]] for i in face.loop_indices)
    mesh.normals_split_custom_set(restored)


def wheel_controls(root):
    controls = {}
    for end, y in (("F", -1.355), ("R", 1.355)):
        for side, direction in (("L", 1), ("R", -1)):
            name = end + side
            travel = control(f"Veyron | {name} travel Z", (.780 * direction, y, 1.277 * SCALE), root)
            travel.lock_location = (True, True, False)
            travel.lock_rotation = travel.lock_scale = (True,) * 3
            hub = control(f"Veyron | {name} hub", parent=travel)
            hub.lock_location = hub.lock_scale = (True,) * 3
            hub.lock_rotation = (True, True, end == "R")
            roll = control(f"Veyron | {name} roll X", parent=hub)
            roll.lock_location = roll.lock_scale = (True,) * 3
            roll.lock_rotation = (False, True, True)
            controls[name] = hub, roll
    return controls


def build(source):
    expected = (DIRECTORY / "SOURCE.sha256").read_text().split()[0]
    with source.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != expected:
            raise ValueError("Veyron source export SHA-256 mismatch")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    imported = list(scene.objects)
    empties = [obj for obj in imported if obj.type == "EMPTY"]
    root = control("Veyron | Placement")
    root["source"] = SOURCE
    root["licence"] = LICENSE
    root["source_sha256"] = expected
    body = control("Veyron | Sprung body", parent=root)
    hubs = wheel_controls(root)
    doors = {
        side: control(f"Veyron | {side} door hinge Z",
                      TO_YUB @ Vector((3.179, sign * 3.362, 1.223)), body)
        for side, sign in (("L", 1), ("R", -1))
    }
    materials = finishes()
    bpy.context.view_layer.update()
    for obj in imported:
        if obj.type != "MESH":
            continue
        label, _, _ = obj.parent.name.rpartition("_")
        if label == "Hood Movement Axis":
            bpy.data.objects.remove(obj, do_unlink=True)
            continue
        parent = body
        if match := WHEEL_PART.fullmatch(label):
            end, side, part = match.groups()
            hub, roll = hubs[("F" if end == "Front" else "R") + side]
            parent = hub if part and part.startswith("Break") else roll
            if obj.matrix_world.determinant() < 0:
                repair_wheel_normals(obj.data)
        elif obj.parent.parent and obj.parent.parent.name.startswith("Door "):
            parent = doors[obj.parent.parent.name.split()[1]]

        material = obj.data.materials[0]
        replacement = materials.get(material.name)
        if label == "Car Bottom" or label == "Car Front Bottom":
            replacement = materials["Black_Fixed_Paint"]
        elif " Grill" in label and "Container" not in label:
            replacement = materials["Black_Fixed_Paint"]
        elif "Disc Plate" in label and material.name == "Metal_Steel":
            replacement = bpy.data.materials.get("Veyron | carbon ceramic rotors")
            if replacement is None:
                replacement = grain(surface("Veyron | carbon ceramic rotors", (.17, .16, .145), .43, .26),
                                    420, .17, .0004)
        if replacement is not None:
            obj.data.materials[0] = replacement

        world = TO_YUB @ obj.matrix_world
        obj.parent = parent
        obj.matrix_world = world
        obj.name = f"Veyron | {label}"

    for obj in empties:
        bpy.data.objects.remove(obj, do_unlink=True)
    from cabin import add_cabin

    original = set(scene.objects)
    add_cabin(materials["Door_Inside"], materials["Metal_Aluminum"])
    bpy.context.view_layer.update()
    for obj in set(scene.objects) - original:
        keep_transform(obj, body)

    collection = bpy.data.collections.new(COLLECTION)
    scene.collection.children.link(collection)
    for obj in list(scene.objects):
        for container in list(obj.users_collection):
            container.objects.unlink(obj)
        collection.objects.link(obj)
    collection.asset_mark()
    collection.asset_data.author = "Abdul.Hannan · YUB adaptation"
    collection.asset_data.description = "CC BY 4.0 Veyron 16.4 with Blue M and Black Blue M, trim and wheel controls."
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    bpy.ops.file.pack_all()
    return collection


def append(path=MASTER):
    with bpy.data.libraries.load(str(path), link=False) as (available, requested):
        if COLLECTION not in available.collections:
            raise ValueError(f"{COLLECTION} missing from {path}")
        requested.collections = [COLLECTION]
    collection = requested.collections[0]
    bpy.context.scene.collection.children.link(collection)
    return collection


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    sys.path.insert(0, str(DIRECTORY))
    build(args.source.resolve())
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()), compress=True)
