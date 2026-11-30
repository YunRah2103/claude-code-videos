"""Render both YUB road-car masters with the existing warehouse and camera presets."""
from argparse import ArgumentParser
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(DIRECTORY.parents[1]))
from assets.environments.customs_warehouse.stage import warehouse
from assets.lighting.yub_cinematic import camera, colour_grade
from assets.materials.yub_cinematic import aim, area

CARS = {
    "mclaren-f1": "McLaren F1",
    "lamborghini-countach": "Lamborghini Countach LP400",
}
SHOTS = {
    "Front": ((3.54, -5.50, 1.43), (0, -.21, .50), (.52, -1.09, .52), 48),
    "Rear": ((-3.67, 5.50, 1.46), (0, .20, .54), (-.44, 1.18, .59), 48),
    "Interior": ((-1.39, .69, 1.02), (.23, -.22, .61), (0, -.32, .67), 30),
}


def load(key):
    title = CARS[key]
    collection_name = title + " | YUB Master"
    with bpy.data.libraries.load(str(DIRECTORY / key / (key + ".blend")), link=False) as (source, target):
        if collection_name not in source.collections:
            raise ValueError("Missing master collection: " + collection_name)
        target.collections = [collection_name]
    collection = target.collections[0]
    bpy.context.scene.collection.children.link(collection)
    return collection, collection.objects[title + " | Placement"]


def setup(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.cycles.adaptive_threshold = .11
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.sample_clamp_indirect = 3
    scene.render.use_persistent_data = True
    scene.render.resolution_x = args.width
    scene.render.resolution_y = round(args.width * 9 / 16)
    scene.render.resolution_percentage = 100
    scene.render.fps = args.fps
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 12
    colour_grade(scene)
    scene.view_settings.exposure = -1.05
    warehouse(args.cache, {"bold": bpy.data.fonts.load(str(args.font))})
    for obj in scene.objects:
        if obj.name.startswith(("Pallet", "Freight crate", "Impact bollard", "Bollard cap", "Bollard base")):
            obj.hide_render = True
    for name, factor in (("Key strip softbox", .61), ("Front white card", .50),
                         ("Left warm edge", .64), ("Rear blue veil", .76), ("Cabin bounce", .60)):
        scene.objects[name].data.energy *= factor
    area("Neutral automotive softbox", (0, -.4, 3.85), (0, -.25, .5), 155, (1, .96, .90), 5.1, .77)
    area("Overhead rim strip", (-3.1, 2.7, 2.45), (0, .6, .52), 147, (.85, .91, 1), 4.1, .65)
    area("Front fill strip", (2.8, -3.6, 2.3), (0, -.5, .65), 122, (1, .95, .9), 3.5, 1.35)
    return scene


def pose(view, eye, target, focus):
    view.location = eye
    aim(view, target)
    view.data.dof.focus_distance = (Vector(focus) - view.location).length


def stills(args, scene):
    collection, root = load(args.mode)
    countach = args.mode == "lamborghini-countach"
    has_driver = countach and "door_L" in root
    door = None if has_driver else collection.objects["Left | door hinge" if countach else "Right | door hinge"]
    cabin_fill = None
    for name in args.shot or SHOTS:
        eye, target, focus, lens = SHOTS[name]
        if name == "Interior":
            if countach:
                eye, target, focus = (1.33, .62, 1.03), (-.11, -.27, .596), (.35, -.29, .65)
                if not has_driver:
                    door.rotation_euler = (math.radians(73), 0, .10)
            else:
                door.rotation_euler = (math.radians(74), -.29, -.15)
            cabin_fill = area("Cabin bounced light", eye, target, 19, (1, .91, .82), .82, .54)
        else:
            if door is not None:
                door.rotation_euler = (0, 0, 0)
            if cabin_fill is not None:
                cabin_fill.hide_render = True
        if has_driver:
            root["door_L"] = float(name == "Interior")
            root.update_tag()
        view = camera(name, lens, 9 if name == "Interior" else 7.1)
        pose(view, eye, target, focus)
        scene.camera = view
        scene.render.filepath = str(args.output / (CARS[args.mode].replace(" ", "-") + "-" + name + ".png"))
        bpy.ops.render.render(write_still=True)


def motion(args, scene):
    _, mclaren = load("mclaren-f1")
    countach_set, countach = load("lamborghini-countach")
    mclaren.location = (1.27, -.63, 0)
    mclaren.rotation_euler.z = -.13
    countach.location = (-1.32, .13, 0)
    countach.rotation_euler.z = -.10
    view = camera("Low dolly past paired supercars", 39, 8)
    scene.camera = view
    scene.frame_end = args.fps * 5
    for frame in range(args.start, (args.end or scene.frame_end) + 1):
        scene.frame_set(frame)
        t = (frame - 1) / (scene.frame_end - 1)
        ease = t * t * (3 - 2 * t)
        lamp = max(0, min(1, (ease - .28) / .40))
        if "lamps" in countach:
            countach["lamps"] = lamp
            countach.update_tag()
        else:
            for side in ("Left", "Right"):
                countach_set.objects[side + " | headlamp X"].rotation_euler.x = math.radians(-41 * lamp)
        pose(view, (-2.42 + 4.14 * ease, -7.85 + .30 * ease, 1.39 - .25 * ease),
             (-.17, -.15, .53), (-.14, -.66, .57))
        scene.render.filepath = str(args.output / f"{frame:04}.png")
        bpy.ops.render.render(write_still=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=(*CARS, "motion"))
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--font", type=Path, default=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"))
    parser.add_argument("--width", type=int, default=1504)
    parser.add_argument("--samples", type=int, default=24)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int)
    parser.add_argument("--shot", nargs="+", choices=SHOTS)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    scene = setup(args)
    if args.mode == "motion":
        motion(args, scene)
    else:
        stills(args, scene)


if __name__ == "__main__":
    main()
