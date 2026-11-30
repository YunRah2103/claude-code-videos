"""Build the YUB LP400 from Chrisaelus's verified exterior and original YUB detail."""
import hashlib
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from assets.vehicles.road_car import assemble, box, control, keep_transform, materials, pipe
from assets.materials.yub_cinematic import surface
from lp400_detail import cabin_detail, v12

TITLE = "Lamborghini Countach LP400"
SOURCE_SHA = "4328a80d5a840695a5a92e8acb4227e8a76951be7781801e1cc9ed4e5c901bde"
Y_SCALE = 2.45 / 1.8577
ORIGIN = 1.63745
NORMALIZE = Matrix.Translation((0., -ORIGIN * Y_SCALE, -.0018 * Y_SCALE)) @ Matrix.Diagonal(
    (1.392, Y_SCALE, Y_SCALE, 1.)
)
BODY = "Lamboorghini Countach LP400 Body_"


def source_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def partitions(obj):
    """Find the source component boundaries without welding the rendered mesh."""
    data = obj.data
    world = [obj.matrix_world @ v.co for v in data.vertices]
    parent = list(range(len(world)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def join(a, b):
        parent[find(a)] = find(b)

    merged = {}
    for i, p in enumerate(world):
        key = tuple(round(value, 5) for value in p)
        join(i, merged.setdefault(key, i))
    for e in data.edges:
        join(*e.vertices)
    groups = {}
    for poly in data.polygons:
        groups.setdefault(find(poly.vertices[0]), []).append(poly.index)
    return world, list(groups.values())


def region(name, coordinates):
    lo, hi = (Vector(tuple(f(p[i] for p in coordinates) for i in range(3))) for f in (min, max))
    side = "L" if lo.x + hi.x > 0 else "R"
    single_side = lo.x > .23 or hi.x < -.23
    outer = max(abs(lo.x), abs(hi.x))
    if name.startswith("Headlight."):
        return "lamp_" + side
    if name.startswith(("Wheel", "Rims")):
        return "wheel_" + ("F" if lo.y + hi.y < 2.8 else "R") + side
    role = name.removeprefix(BODY)
    if role.startswith("Crystal like backlight") and lo.y > 3.10:
        center = abs((lo.x + hi.x) / 2)
        return "rear_amber" if center > .51 else "rear_red" if center > .42 else "rear_clear"
    if role.startswith("Dark Tint Glass") and lo.y > 2.0 and outer < .26:
        return "engine_cover"
    if role.startswith(("Leather texture", "Cotton")):
        return "discard"
    if role.startswith("Engine_"):
        if lo.y < 1.27 and outer < .62:
            return "discard"
        if outer > .73 and single_side:
            return "door_" + side
    if role.startswith("Mirror") and single_side:
        return "door_" + side
    if role.startswith(("Car paint", "Dark Tint Glass", "Engine.002")):
        if single_side and .815 < lo.y < 1.732 and hi.y < 1.88 and hi.z > .485 and outer > .49:
            return "door_" + side
        if 1.898 < lo.y < 2.45 and 2.35 < hi.y < 2.72 and outer < .361 and lo.z > .53:
            return "engine_cover"
    return "body"


def mesh_part(obj, name, polygons):
    src = obj.data
    remap = {}
    vertices = []
    faces = []
    corners = []
    smooth = []
    for index in polygons:
        poly = src.polygons[index]
        face = []
        for v in poly.vertices:
            if v not in remap:
                remap[v] = len(vertices)
                vertices.append(src.vertices[v].co.copy())
            face.append(remap[v])
        faces.append(face)
        corners.extend(poly.loop_indices)
        smooth.append(poly.use_smooth)
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    data.polygons.foreach_set("use_smooth", smooth)
    if src.has_custom_normals:
        data.normals_split_custom_set([src.corner_normals[i].vector[:] for i in corners])
    for src_uv in src.uv_layers:
        uv = data.uv_layers.new(name=src_uv.name)
        for dst_index, src_index in enumerate(corners):
            uv.uv[dst_index].vector = src_uv.uv[src_index].vector
    result = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(result)
    return result


def assign(obj, palette):
    name = obj.name.removeprefix(BODY)
    original = obj.data.materials[0] if obj.data.materials else None
    if "Car paint" in name:
        material = palette["paint"]
    elif "Dark Tint Glass" in name:
        material = palette["glass"]
    elif "Lamborghini_Logo" in name:
        material = original
    elif name.startswith("Wheel") and original:
        material = original
        shader = material.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Roughness"].default_value = .68
    elif "Rims" in name:
        material = palette["alloy"]
    elif "Mirror" in name or "reflector" in name or "Metal" in name:
        material = palette["chrome"]
    elif "orange" in name:
        material = palette["amber"]
    elif "frontlight crystal" in name:
        material = palette["lens"]
    elif name.startswith("Crystal like backlight"):
        material = original
        if original and original.use_nodes:
            shader = next((n for n in original.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if shader is not None:
                shader.inputs["Roughness"].default_value = .25
    elif name.startswith("Headlight.") and ("Crystal" in name or "_light" in name):
        material = palette["beam"]
    else:
        material = palette["trim"]
    return material


def control_driver(obj, root, property_name, start, end):
    if property_name not in root:
        root[property_name] = 0.
        root.id_properties_ui(property_name).update(min=0., max=1., soft_min=0., soft_max=1.)
    driver = obj.driver_add("rotation_euler", 0).driver
    v = driver.variables.new()
    v.name = "amount"
    v.targets[0].id = root
    v.targets[0].data_path = f'["{property_name}"]'
    driver.expression = f"({start:.8f}) + ({end - start:.8f}) * amount"


def import_shell(path, palette, root, body):
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    bpy.context.view_layer.update()
    imported = set(bpy.context.scene.objects) - before
    rear_lenses = {"rear_amber": palette["amber"], "rear_red": palette["red"],
                   "rear_clear": palette["reverse_lens"]}
    hinges = {"body": body, **dict.fromkeys(rear_lenses, body)}
    numeric = {}
    for side, sign in (("L", 1.), ("R", -1.)):
        hinges["door_" + side] = control(f"LP400 | {side} scissor hinge",
                                        NORMALIZE @ Vector((sign * .532, .863, .549)), body)
        hinges["lamp_" + side] = control(f"LP400 | {side} pop-up hinge",
                                        NORMALIZE @ Vector((sign * .51, .418, .392)), body)
        for axle, y in (("F", .70855), ("R", 2.56625)):
            corner = axle + side
            p = NORMALIZE @ Vector((sign * .577, y, .221))
            hub = control(f"LP400 | {corner} suspension Z", p, root)
            knuckle = control(f"LP400 | {corner} steer Z", parent=hub) if axle == "F" else hub
            hinges["wheel_" + corner] = control(f"LP400 | {corner} roll X", parent=knuckle)
            numeric[corner] = (p, knuckle, sign)
    hinges["engine_cover"] = control("LP400 | engine lid hinge", NORMALIZE @ Vector((0., 1.927, .749)), body)
    bpy.context.view_layer.update()
    empties = [obj for obj in imported if obj.type != "MESH"]
    for obj in sorted(imported, key=lambda item:item.name):
        if obj.type != "MESH":
            continue
        world, islands = partitions(obj)
        classes = {}
        for polygons in islands:
            indices = {i for f in polygons for i in obj.data.polygons[f].vertices}
            part = region(obj.name, [world[i] for i in indices])
            if part != "discard":
                classes.setdefault(part, []).extend(polygons)
        material = assign(obj, palette)
        transform = NORMALIZE @ obj.matrix_world
        for part, polygons in classes.items():
            panel = mesh_part(obj, f"{obj.name} | {part}", polygons)
            panel.matrix_world = transform
            if material:
                panel.data.materials.append(rear_lenses.get(part, material))
            bpy.context.view_layer.update()
            keep_transform(panel, hinges[part])
        bpy.data.objects.remove(obj, do_unlink=True)
    for obj in empties:
        bpy.data.objects.remove(obj, do_unlink=True)
    for corner, (p, steer, sign) in numeric.items():
        disc = pipe(f"{corner} | ventilated rotor", (p.x - sign * .072,p.y,p.z),
                    (p.x - sign * .048,p.y,p.z), .157, palette["alloy"], vertices=64)
        bpy.context.view_layer.update()
        keep_transform(disc, hinges["wheel_" + corner])
        pad = box(f"{corner} | fixed caliper", (p.x - sign * .052,p.y+.138,p.z+.045),
                  (.058,.064,.102), palette["trim"], .012)
        bpy.context.view_layer.update()
        keep_transform(pad, steer)
    for side in ("L","R"):
        control_driver(hinges["door_" + side], root, "door_" + side, 0., 1.22)
        control_driver(hinges["lamp_" + side], root, "lamps", .80, 0.)
    control_driver(hinges["engine_cover"], root, "engine_cover", 0., 1.07)
    return hinges


def build(path):
    from lp400_finish import finish

    if source_hash(path) != SOURCE_SHA:
        raise ValueError("LP400 source checksum mismatch.")

    def geometry(palette, root, body):
        palette["paint"] = surface("LP400 | Giallo Fly lacquer", (.71,.410,.003), .26, .04,
                                   **{"Coat Weight":.22,"Coat Roughness":.20,"Specular IOR Level":.30})
        palette["reverse_lens"] = surface("LP400 | frosted reversing lens", (.58,.60,.57), .30,
                                          **{"Coat Weight":.35})
        palette["beam"] = surface("LP400 | warm sealed beam", (.80,.73,.59), .16,
                                  **{"Emission Color": (1.,.84,.60,1.),"Emission Strength":.65})
        hinges = import_shell(path, palette, root, body)
        cabin_detail(palette, hinges)
        v12(palette)
        root["source_glb_sha256"] = SOURCE_SHA
        root.update_tag()

    collection, _ = assemble(TITLE, lambda: materials(False), geometry)
    collection.asset_data.author = "Chrisaelus (daelus), exterior; YUB, cabin, powertrain and rig"
    collection.asset_data.description = "LP400 Periscopio, CC BY 4.0 exterior, source scale corrected and rerigged."
    finish(collection)
    bpy.ops.file.pack_all()


if __name__ == "__main__":
    src, output = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1:])
    build(src)
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
