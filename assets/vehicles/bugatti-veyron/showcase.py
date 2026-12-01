"""Render the Veyron stills and five-second dolly in the YUB warehouse."""
from argparse import ArgumentParser
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(DIRECTORY))
from asset import append
from assets.environments.customs_warehouse.stage import warehouse
from assets.lighting.yub_cinematic import camera, colour_grade
from assets.materials.yub_cinematic import aim, area

FPS = 24
FRAMES = 5 * FPS
SHOTS = (
    ("01-Front-Three-Quarter", (3.75, -5.6, 1.67), (0, -.18, .58), (.67, -1.06, .62), 45, 8),
    ("02-Rear-Three-Quarter", (3.73, 5.25, 1.86), (0, .13, .62), (.40, 1.25, .71), 44, 8),
    ("03-Cockpit-Detail", (1.42, .52, 1.20), (.09, -.53, .727), (.31, -.53, .76), 49, 8),
)


def pose(view, eye, target, focus):
    view.location = eye
    aim(view, target)
    view.data.dof.focus_distance = (Vector(focus) - view.location).dot(
        view.rotation_euler.to_matrix() @ Vector((0, 0, -1)))


def setup(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = args.denoise
    scene.cycles.adaptive_threshold = .075
    scene.cycles.adaptive_min_samples = min(4, args.samples)
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 3
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.sample_clamp_indirect = 4
    scene.render.use_persistent_data = True
    scene.render.resolution_x = args.width
    scene.render.resolution_y = round(args.width * 9 / 32) * 2
    scene.render.fps = FPS
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 15
    colour_grade(scene)
    scene.view_settings.exposure = -1.12
    warehouse(args.cache.resolve(), {"bold": bpy.data.fonts.load(str(args.font))})
    for obj in scene.objects:
        if obj.name.startswith(("Pallet", "Freight crate", "Impact bollard", "Bollard cap", "Bollard base")):
            obj.hide_render = True
        if obj.name in ("Key strip softbox", "Left warm edge", "Rear blue veil"):
            obj.data.energy *= .68
    area("Veyron | overhead silk", (0, -.10, 3.62), (0, 0, .36),
         225, (.90, .95, 1), 4.50, 1.43, 110)
    area("Veyron | neutral shoulder strip", (3.25, .32, 2.52), (0, 0, .64),
         180, (.91, .95, 1), 4.60, .91, 100)
    area("Veyron | cockpit bounce", (-.45, -.11, 2.65), (0, -.26, .55),
         65, (1, .89, .76), .85, .58, 95)
    area("Veyron | rear fascia fill", (1.48, 4.19, 2.02), (0, 1.65, .55),
         155, (1, .88, .76), 2.90, 1.81, 110)
    asset = append()
    return scene, asset.objects["Veyron | L door hinge Z"]


def render(scene, view, path):
    scene.camera = view
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def stills(args, scene, door):
    for index, (name, eye, target, focus, lens, aperture) in enumerate(SHOTS, 1):
        if args.shot and index not in args.shot:
            continue
        door.rotation_euler.z = radians(-62 if index == 3 else 0)
        view = camera(name, lens, aperture)
        pose(view, eye, target, focus)
        render(scene, view, args.output / f"{name}.png")


def motion(args, scene):
    view = camera("Veyron | front arc dolly", 44, 7.1)
    scene.frame_end = FRAMES
    for frame in range(args.start, args.end + 1):
        scene.frame_set(frame)
        t = (frame - 1) / (FRAMES - 1)
        angle = radians(19 + 24 * (.38 * t + .62 * (t * t * (3 - 2 * t))))
        radius = 6.45 - .21 * t
        eye = (radius * sin(angle), -radius * cos(angle), 1.38 + .19 * t)
        pose(view, eye, (0, -.16, .59), (.40, -.85, .62))
        render(scene, view, args.output / f"{frame:04}.png")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("stills", "motion"))
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--font", type=Path,
                        default=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"))
    parser.add_argument("--width", type=int)
    parser.add_argument("--samples", type=int)
    parser.add_argument("--no-denoise", dest="denoise", action="store_false")
    parser.add_argument("--shot", type=int, nargs="+", choices=range(1, 4))
    parser.add_argument("--start", type=int, choices=range(1, FRAMES + 1), default=1)
    parser.add_argument("--end", type=int, choices=range(1, FRAMES + 1), default=FRAMES)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if args.start > args.end:
        parser.error("--start must be no greater than --end")
    args.width = args.width or (1600 if args.mode == "stills" else 960)
    args.samples = args.samples or (32 if args.mode == "stills" else 10)
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    scene, door = setup(args)
    if args.mode == "stills":
        stills(args, scene, door)
    else:
        motion(args, scene)


if __name__ == "__main__":
    main()
