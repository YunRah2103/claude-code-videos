"""Render the local McLaren master in the established YUB warehouse."""
from argparse import ArgumentParser
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE))
from wire_wheels import COLLECTION
from assets.vehicles.road_car_showcase import pose, setup
from assets.lighting.yub_cinematic import camera
from assets.materials.yub_cinematic import area

ANGLES = {
    "Front": ((3.56, -5.42, 1.48), (.02, -.19, .55), (.59, -1.16, .54), 48, 7.1),
    "Rear": ((-3.53, 5.39, 1.59), (0, .23, .56), (-.50, 1.30, .62), 49, 7.1),
    "Interior": ((-1.21, .38, 1.21), (.26, -.45, .69), (0, -.51, .71), 26, 9),
    "Engine": ((-1.63, 3.25, 2.37), (.05, 1.01, .77), (.02, 1.07, .84), 51, 9),
}


def load(path):
    with bpy.data.libraries.load(str(path), link=False) as (source, destination):
        if COLLECTION not in source.collections:
            raise ValueError("The selected blend file does not contain the Wire Wheels Club F1 master.")
        destination.collections = [COLLECTION]
    collection = destination.collections[0]
    bpy.context.scene.collection.children.link(collection)
    return collection


def animate(scene, args):
    view = camera("F1 | warehouse dolly", 43, 7.1)
    scene.camera = view
    scene.frame_end = 5 * args.fps
    start = Vector((4.10, -5.88, 1.54))
    finish = Vector((1.83, -5.95, 1.31))
    for frame in range(args.start, (args.end or scene.frame_end) + 1):
        scene.frame_set(frame)
        t = (frame - 1) / (scene.frame_end - 1)
        eased = t * t * (3. - 2. * t)
        pose(view, start.lerp(finish, eased), (0., -.18, .54), (.5, -1.00, .60))
        scene.render.filepath = str(args.output / f"{frame:04}.png")
        bpy.ops.render.render(write_still=True)


def render(args):
    scene = setup(args)
    # Keep the warehouse colour in the background and use more neutral car reflections.
    for name, color, power_multiplier in (
        ("Key strip softbox", (.88, .93, 1.), .86),
        ("Front white card", (.90, .95, 1.), .94),
        ("Left warm edge", (1., .87, .73), .73),
        ("Rear blue veil", (.60, .75, 1.), .62),
        ("Neutral automotive softbox", (1., .97, .93), .91),
    ):
        lamp = scene.objects[name].data
        lamp.color = color
        lamp.energy *= power_multiplier
    collection = load(args.master.resolve())
    if args.motion:
        animate(scene, args)
        return
    root = collection.objects["F1 | Placement"]
    extra = area("F1 cabin or engine bounce", (-1.20, -.08, 1.84), (0, -.30, .70),
                 25, (1, .93, .82), 1.20, .55)
    for shot in args.shots:
        root["door_R"] = float(shot == "Interior")
        root["engine_cover"] = float(shot == "Engine")
        root["rear_deck"] = float(shot == "Engine")
        root.update_tag()
        bpy.context.view_layer.update()
        extra.hide_render = shot not in {"Interior", "Engine"}
        eye, target, focus, lens, aperture = ANGLES[shot]
        view = camera("F1 " + shot, lens, aperture)
        pose(view, eye, target, focus)
        scene.camera = view
        scene.render.filepath = str(args.output / f"YUB-McLaren-F1-{shot}.png")
        bpy.ops.render.render(write_still=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("master", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--shots", nargs="+", choices=ANGLES, default=list(ANGLES))
    parser.add_argument("--font", type=Path,
                        default=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"))
    parser.add_argument("--motion", action="store_true")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int)
    parser.add_argument("--width", type=int, default=1600)
    parser.add_argument("--samples", type=int, default=36)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    render(args)


if __name__ == "__main__":
    main()
