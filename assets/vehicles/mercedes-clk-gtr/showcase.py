"""Render the YUB CLK GTR in the shared warehouse."""
from argparse import ArgumentParser
from math import radians
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from assets.lighting.yub_cinematic import camera
from assets.materials.yub_cinematic import area
from assets.vehicles.road_car_showcase import pose, setup

SHOTS = {
    "front-3q": ((3.89, -5.78, 1.58), (0, -.24, .49), (.33, -1.25, .58), 47),
    "rear-3q": ((-3.95, 5.82, 1.61), (0, .28, .52), (-.41, 1.37, .61), 48),
    "interior": ((.83, .124, 1.045), (.09, -.39, .534), (.22, -.337, .615), 27),
}


def load_master(path):
    name = "Mercedes-Benz CLK GTR | YUB Master"
    with bpy.data.libraries.load(str(path.resolve()), link=False) as (source, target):
        if name not in source.collections:
            raise ValueError(f"Missing {name} in {path}")
        target.collections = [name]
    car = target.collections[0]
    bpy.context.scene.collection.children.link(car)
    return car


def stills(args, scene, car):
    for shot in args.shot or SHOTS:
        eye, target, focus, lens = SHOTS[shot]
        if shot == "interior":
            car.objects["Left | door hinge"].rotation_euler = (radians(44), radians(-17), radians(-41))
            area("Gentle light through side window", (1.4, -.04, 1.83), (-.1, -.38, .58),
                 36, (1., .94, .84), .76, .66)
        scene.camera = camera(shot, lens, 10 if shot == "interior" else 8)
        pose(scene.camera, eye, target, focus)
        scene.render.filepath = str(args.output / f"clk-gtr-{shot}.png")
        bpy.ops.render.render(write_still=True)


def motion(args, scene, car):
    for side in ("FL", "FR"):
        car.objects[f"{side} | steer Z"].rotation_euler.z = radians(-4)
    scene.camera = camera("Front quarter slider", 45, 8)
    scene.frame_end = 5 * args.fps
    end = args.end or scene.frame_end
    if not 1 <= args.start <= end <= scene.frame_end:
        raise ValueError("Frame range must fit the five-second shot")
    for frame in range(args.start, end + 1):
        scene.frame_set(frame)
        t = (frame - 1) / (scene.frame_end - 1)
        t = t * t * (3 - 2 * t)
        pose(scene.camera, (4.15 - 2.92*t, -5.67 - .85*t, 1.56 - .28*t),
             (0, -.24 + .03*t, .49), (.30, -1.25, .54))
        scene.render.filepath = str(args.output / f"{frame:04}.png")
        bpy.ops.render.render(write_still=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("stills", "motion"))
    parser.add_argument("master", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--font", type=Path,
                        default=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"))
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--samples", type=int, default=16)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int)
    parser.add_argument("--shot", nargs="+", choices=SHOTS)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if min(args.width, args.samples, args.fps) < 1:
        parser.error("Width, samples and frame rate must be positive")
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    scene = setup(args)
    scene.objects["Front white card"].data.energy *= .75
    scene.objects["Neutral automotive softbox"].data.energy *= .83
    area("Rear neutral return", (-2.1, 5.5, 2.45), (0, 1.77, .52), 170, (.84, .93, 1), 3.88, 1.04)
    car = load_master(args.master)
    (stills if args.mode == "stills" else motion)(args, scene, car)


if __name__ == "__main__":
    main()
