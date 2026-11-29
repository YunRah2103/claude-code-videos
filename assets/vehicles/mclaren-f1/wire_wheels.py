"""Build the private McLaren F1 master from the verified Wire Wheels Club archive."""
import hashlib
import math
from pathlib import Path
import shutil
import sys
from tempfile import NamedTemporaryFile
from zipfile import ZipFile

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from assets.materials.yub_cinematic import grain, surface
from assets.vehicles.porsche_959.asset import control, keep_transform

ARCHIVE_SHA = "f49898d5677fd2efd4f878bfcc287cdf7835a7c260351a447d5018f9c9dd4903"
FBX_SHA = "22c06e2970878905d73f0660ef14f0d47b22b517aba92191d24f3198488328b3"
SOURCE = "WireWheelsClub_94_MCL_F1_FREE/FBX/94_MCL_f1_wwc.fbx"
COLLECTION = "McLaren F1 | Wire Wheels Club YUB master"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verified_source(path, cache):
    if path.suffix.lower() == ".zip":
        if digest(path) != ARCHIVE_SHA:
            raise ValueError("The archive does not match the verified free 1994 McLaren F1 release.")
        cache.mkdir(parents=True, exist_ok=True)
        fbx = cache / Path(SOURCE).name
        if not fbx.is_file() or digest(fbx) != FBX_SHA:
            part = None
            try:
                with ZipFile(path) as bundle, bundle.open(SOURCE) as src:
                    with NamedTemporaryFile(mode="wb", dir=cache, delete=False) as dest:
                        part = Path(dest.name)
                        shutil.copyfileobj(src, dest)
                if digest(part) != FBX_SHA:
                    raise ValueError("The FBX member checksum failed.")
                part.replace(fbx)
            finally:
                if part is not None:
                    part.unlink(missing_ok=True)
        path = fbx
    if not path.is_file() or digest(path) != FBX_SHA:
        raise ValueError("The FBX does not match the verified free McLaren F1 source.")
    return path


def shaders():
    opts = {"Coat Weight": .52, "Coat Roughness": .115}
    pbr = lambda name, rgb, rough, metal=0, **kw: surface("F1 | " + name, rgb, rough, metal, **kw)
    return {
        "paint": pbr("magnesium silver metallic", (.371, .377, .387), .303, .82,
                     **{"Coat Weight": .285, "Coat Roughness": .20}),
        "rubber": grain(pbr("satin tyre rubber", (.023, .024, .026), .49), 262, .16, .00038),
        "trim": grain(pbr("moulded graphite trim", (.032, .037, .043), .39), 270, .14, .00028),
        "black": pbr("grille and anodized backing", (.018, .022, .026), .33, .36),
        "alloy": pbr("cast magnesium", (.44, .47, .51), .29, .83),
        "steel": grain(pbr("brushed stainless steel", (.32, .35, .37), .28, .87), 540, .13, .00012),
        "chrome": pbr("optical reflector and polished fasteners", (.67, .70, .72), .13, .96),
        "glass": pbr("laminated cabin glass", (.86, .92, .96), .070,
                     **{"IOR": 1.46, "Transmission Weight": 1.0}),
        "lens": pbr("clear optical lens", (.94, .97, .99), .085,
                    **{"IOR": 1.46, "Transmission Weight": .82, "Coat Weight": .22}),
        "red": pbr("tail light lens", (.43, .012, .017), .23, .12, **{"Transmission Weight": .37, **opts}),
        "amber": pbr("amber lamp and marker", (.69, .148, .008), .21, .12,
                     **{"Transmission Weight": .26, **opts}),
        "carbon": grain(pbr("carbon composite", (.039, .044, .050), .33, .32,
                            **{"Coat Weight": .22}), 890, .17, .00011),
        "leather": grain(pbr("charcoal leather", (.052, .052, .052), .44,
                             **{"Sheen Weight": .13}), 320, .21, .00030),
        "fabric": grain(pbr("grey woven seat inserts", (.18, .182, .187), .61,
                            **{"Sheen Weight": .20}), 475, .28, .00029),
        "gold": grain(pbr("crinkled gold heat shield", (.79, .491, .099), .32, .84),
                      244, .30, .00069),
        "white": pbr("instrument ticks", (.69, .73, .77), .42),
    }


def polygon_positions(obj):
    coords = np.empty(len(obj.data.polygons) * 3, dtype=np.float32)
    obj.data.polygons.foreach_get("center", coords)
    transform = np.asarray(obj.matrix_world)
    return coords.reshape((-1, 3)) @ transform[:3, :3].T + transform[:3, 3]


def assign(obj, mat, overrides=()):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    if not overrides:
        return
    indices = np.zeros(len(obj.data.polygons), dtype=np.int32)
    for index, (material, rule) in enumerate(overrides, 1):
        obj.data.materials.append(material)
        indices[rule] = index
    obj.data.polygons.foreach_set("material_index", indices)
    obj.data.update()


def finish_mesh(obj, palette):
    name = obj.name
    role = name.split("|")[-1]
    if name.startswith("wheels|"):
        key = {"rim": "alloy", "tire": "rubber", "common": "steel", "caliper": "black"}[role]
    elif name == "engine|A":
        key = "alloy"
    elif name == "engine|B":
        key = "steel"
    elif name == "engine|wires":
        key = "rubber"
    elif name.startswith("glass|"):
        key = "lens" if role == "lights" else "glass"
    else:
        key = {"carpaint": "paint", "fabric": "fabric", "leather": "leather", "carbon": "carbon",
               "bolts": "chrome", "grid": "black", "glass": "glass", "glass-windows": "glass",
               "dash-light": "white", "actuator-A": "steel", "actuator-B": "steel"}.get(role, "trim")
    if name == "glass|lights":
        _, y, z = polygon_positions(obj).T
        assign(obj, palette[key], ((palette["red"], y > 2.085),
                                   (palette["amber"], (y < -1.64) & (z < .402))))
    elif name in {"engine|B", "underbody|carbon"}:
        x, y, z = polygon_positions(obj).T
        # Use the existing inner bay lining geometry as the foil support.
        foil = (np.abs(x) > .36) & (np.abs(x) < .635) & (y > .63) & (y < 1.66) & (z > .57)
        assign(obj, palette[key], ((palette["gold"], foil),))
    elif name == "body|common-exterior":
        x, y, z = polygon_positions(obj).T
        reflectors = (y < -1.46) & (np.abs(x) > .55) & (np.abs(x) < .86) & (z > .45)
        assign(obj, palette[key], ((palette["chrome"], reflectors),))
    else:
        assign(obj, palette[key])


def add_opening(root, body, source_name, control_name, property_name, angles):
    original = bpy.data.objects[source_name]
    bpy.context.view_layer.update()
    posed = control(f"F1 | {control_name}", original.matrix_world.translation, body)
    bpy.context.view_layer.update()
    keep_transform(original, posed)
    root[property_name] = 0.0
    root.id_properties_ui(property_name).update(
        min=0., max=1., soft_min=0., soft_max=1., description=f"{control_name}: 0 closed, 1 open",
    )
    for index, angle in enumerate(angles):
        if not angle:
            continue
        driver = posed.driver_add("rotation_euler", index).driver
        variable = driver.variables.new()
        variable.name = "amount"
        variable.targets[0].id = root
        variable.targets[0].data_path = f'["{property_name}"]'
        driver.expression = f"{math.radians(angle):.12g} * amount"


def fit_door_strut(side, body):
    door = bpy.data.objects[f"door-{side}"]
    original = bpy.data.objects[f"interior|door{side}-actuator"]
    start = original.matrix_world.translation.copy()
    direction = 1. if side == "L" else -1.
    endpoint = Vector((direction * .751, -.373, .637))
    anchor = control(f"F1 | {side} strut door attachment", endpoint)
    bpy.context.view_layer.update()
    keep_transform(anchor, door)
    guide = control(f"F1 | {side} strut body attachment", start, body)
    guide.rotation_mode = "QUATERNION"
    guide.rotation_quaternion = (endpoint - start).to_track_quat("Y", "Z")
    bpy.context.view_layer.update()
    keep_transform(original, guide)
    telescope = guide.constraints.new("STRETCH_TO")
    telescope.name = "Follow the dihedral door"
    telescope.target = anchor
    telescope.volume = "NO_VOLUME"
    telescope.keep_axis = "PLANE_Z"
    telescope.rest_length = (endpoint - start).length


def build(source):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(source))
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    bpy.context.view_layer.update()

    imported = list(scene.objects)
    mesh_root = bpy.data.objects["94_MCL-F1"]
    # The compressed front tyres extend 22 mm below the source ground origin.
    mesh_root.location.z += .022
    bpy.context.view_layer.update()
    new_root = control("F1 | Placement")
    sprung = control("F1 | Sprung body", parent=new_root)
    bpy.context.view_layer.update()
    keep_transform(mesh_root, sprung)
    new_root["source_fbx_sha256"] = FBX_SHA

    palette = shaders()
    for obj in imported:
        if obj.type != "MESH":
            continue
        if obj.name.endswith(("|shadow", "|decals")):
            bpy.data.objects.remove(obj, do_unlink=True)
        else:
            finish_mesh(obj, palette)

    bpy.context.view_layer.update()
    for corner in ("FL", "FR", "RL", "RR"):
        hub = bpy.data.objects[f"wheels|{corner}"]
        p = hub.matrix_world.translation.copy()
        # Centre each rolling axis on its geometry rather than the inboard source pivot.
        p.x = math.copysign(.7917 if corner[0] == "F" else .7375, p.x)
        suspension = control(f"F1 | {corner} suspension Z", p, new_root)
        steer = control(f"F1 | {corner} steer Z", parent=suspension) if corner[0] == "F" else suspension
        roll = control(f"F1 | {corner} roll X", parent=steer)
        bpy.context.view_layer.update()
        for item in list(hub.children):
            keep_transform(item, steer if item.name.endswith("|caliper") else roll)
        bpy.data.objects.remove(hub, do_unlink=True)

    add_opening(new_root, sprung, "door-R", "Right dihedral door", "door_R", (-13, 66, 30))
    add_opening(new_root, sprung, "door-L", "Left dihedral door", "door_L", (-13, -66, -30))
    fit_door_strut("L", sprung)
    fit_door_strut("R", sprung)
    add_opening(new_root, sprung, "hood-C", "Engine cover", "engine_cover", (63, 0, 0))
    add_opening(new_root, sprung, "hood-R", "Rear deck", "rear_deck", (42, 0, 0))

    collection = bpy.data.collections.new(COLLECTION)
    scene.collection.children.link(collection)
    for obj in list(scene.objects):
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        collection.objects.link(obj)
    collection.asset_mark()
    collection.asset_data.author = "Luis Lara / Wire Wheels Club; materials and controls by YUB"
    collection.asset_data.description = "Private local asset from the checksum-verified free source."
    return collection


if __name__ == "__main__":
    src, output = (Path(p).resolve() for p in sys.argv[sys.argv.index("--") + 1:])
    src = verified_source(src, output.parent / "f1-source")
    build(src)
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
