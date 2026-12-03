"""Build the locally licensed YUB road-car master from Seatla Morake's Blendkit source."""
from argparse import ArgumentParser
from hashlib import file_digest
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asset import COLLECTION, add_cockpit
from assets.materials.yub_cinematic import grain, surface
from assets.vehicles.porsche_959.asset import control, keep_transform

SOURCE = Path(__file__).with_name("BLENDKIT-SOURCE.sha256")
WHEELS = {
    "FL": "Sports wheel",
    "FR": "Sports wheel.002",
    "RL": "Sports wheel.001",
    "RR": "Sports wheel.003",
}
CALIPER_MATERIAL = "suport.001"


def wheel_centre(wheel):
    points = [wheel.matrix_world @ Vector(point) for point in wheel.bound_box]
    return Vector([(min(p[i] for p in points) + max(p[i] for p in points)) * .5
                   for i in range(3)])


def separate_caliper(wheel, collection):
    """Keep the original UVs and isolate the fixed caliper from the moving rim and rotor."""
    caliper_index = [slot.material.name for slot in wheel.material_slots].index(CALIPER_MATERIAL)
    copy = wheel.copy()
    collection.objects.link(copy)
    for part, keep_caliper in ((wheel, False), (copy, True)):
        part.data = part.data.copy()
        mesh = bmesh.new()
        mesh.from_mesh(part.data)
        remove = [face for face in mesh.faces if (face.material_index == caliper_index) != keep_caliper]
        bmesh.ops.delete(mesh, geom=remove, context="FACES")
        if not mesh.faces:
            raise ValueError(f"Unable to separate caliper from {wheel.name}")
        mesh.to_mesh(part.data)
        mesh.free()
        part.data.update()
    return copy


def tune_materials(objects):
    paint = grain(surface("LFA | pearl white", (.65, .68, .70), .226, .19,
                          **{"Coat Weight": .47, "Coat Roughness": .114}), 1150, .085, .000014)
    carbon = bpy.data.materials["Carbon Fibre Body"]
    glass = surface("LFA | neutral automotive glazing", (.93, .96, .98), .073,
                    **{"Transmission Weight": 1., "IOR": 1.45})
    optic = surface("LFA | clear optical polymer", (.97, .98, .99), .051,
                    **{"Transmission Weight": 1., "IOR": 1.46})
    lamp = surface("LFA | projector white", (.68, .79, .88), .23,
                   **{"Emission Color": (.77, .88, 1., 1.), "Emission Strength": 1.2})
    marker = surface("LFA | amber side marker", (.41, .10, .012), .22,
                     **{"Coat Weight": .33})
    tail = surface("LFA | red outer lamp lens", (.49, .013, .020), .12,
                   **{"Transmission Weight": .72, "Coat Weight": .36, "IOR": 1.46})
    for obj in objects:
        for slot in obj.material_slots:
            name = slot.material.name if slot.material else None
            if name == carbon.name and obj.name not in {
                "Plane.015", "Plane.019", "Plane.020", "Plane.021", "Plane.066", "Plane.086", "Plane.087",
            }:
                slot.material = paint
            elif name == "headlights beams":
                slot.material = marker if obj.name == "Plane.078" else lamp
            elif name == "Windows and glass":
                if obj.name == "Plane.023":
                    slot.material = tail
                elif obj.name in {"Plane.031", "Plane.032", "Plane.040", "Plane.041", "Plane.044"}:
                    slot.material = glass
                else:
                    slot.material = optic


def build(source):
    with source.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != SOURCE.read_text().split()[0]:
            raise ValueError("Use the pinned native Blender download, version 0a6ba779, from Blendkit")
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    stage = bpy.data.collections["Lexus LFA"]
    original_root = stage.objects["Lexus LFA"]
    wheels = {corner: stage.objects[name] for corner, name in WHEELS.items()}
    centres = {corner: wheel_centre(wheel) for corner, wheel in wheels.items()}
    front = (centres["FL"] + centres["FR"]) / 2
    rear = (centres["RL"] + centres["RR"]) / 2
    factor = 2.605 / (rear.y - front.y)
    centre = (front + rear) / 2
    floor = min((wheel.matrix_world @ Vector(p)).z
                for wheel in wheels.values() for p in wheel.bound_box)
    normalize = Matrix.Scale(factor, 4) @ Matrix.Translation((-centre.x, -centre.y, -floor))
    stage.name = COLLECTION
    stage.asset_mark()
    stage.asset_data.author = "Seatla Morake / YUB"
    stage.asset_data.description = "Pearl-white Lexus LFA with wheel, steering and hub-travel controls"
    root = control("LFA | Placement")
    body = control("LFA | Sprung body", parent=root)
    root["source"] = "https://www.blendkit.com/asset-gallery-detail/fa80fa1b-d29d-4c21-a617-7648c259ac5c/"
    root["source_licence"] = "Blendkit Royalty Free | incorporated renders; keep the mesh local"
    exterior = [obj for obj in stage.objects if obj not in wheels.values() and obj != original_root]
    tune_materials(exterior)
    bpy.context.view_layer.update()
    for obj in exterior:
        world = obj.matrix_world.copy()
        obj.parent = body
        obj.matrix_world = normalize @ world
    for corner, wheel in wheels.items():
        world = wheel.matrix_world.copy()
        caliper = separate_caliper(wheel, stage)
        travel = control(f"LFA | {corner} suspension Z", normalize @ centres[corner], root)
        steer = control(f"LFA | {corner} steer Z", parent=travel) if corner[0] == "F" else travel
        roll = control(f"LFA | {corner} roll X", parent=steer)
        bpy.context.view_layer.update()
        for part, parent, label in ((wheel, roll, "wheel and rotor"), (caliper, steer, "fixed caliper")):
            part.parent = parent
            part.matrix_world = normalize @ world
            part.name = f"LFA | {corner} {label}"
    bpy.data.objects.remove(original_root, do_unlink=True)
    before = set(scene.objects)
    add_cockpit()
    bpy.context.view_layer.update()
    for obj in set(scene.objects) - before:
        keep_transform(obj, body)
    stage_members = set(stage.objects)
    for obj in list(scene.objects):
        if obj not in stage_members:
            stage.objects.link(obj)
        for collection in list(obj.users_collection):
            if collection != stage:
                collection.objects.unlink(obj)
    scene.world = bpy.data.worlds.new("LFA | asset world")
    scene.camera = None
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.file.pack_all()
    return stage


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    build(args.source.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()), compress=True)


if __name__ == "__main__":
    main()
