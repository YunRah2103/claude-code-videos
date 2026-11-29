"""Render the F40 photo set or the five-second 959 pairing in the YUB warehouse."""
from argparse import ArgumentParser
import math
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
from assets.vehicles.porsche_959.asset import car

# Each shot has its own camera, focal plane, focal length and aperture.
SHOTS = (
    ("01-Front-Three-Quarter", (3.85, -5.9, 1.68), (0, -.23, .58), (.60, -1, .60), 49, 7.1),
    ("02-Rear-Three-Quarter", (-3.05, 5.7, 1.64), (0, .28, .66), (-.61, 1.12, .72), 48, 7.1),
    ("03-Side-Profile", (4.30, -.13, 1.11), (0, 0, .61), (.86, .1, .57), 26, 7.1),
    ("04-Pop-Up-Headlights", (-2.55, -3.5, .98), (-.40, -1.42, .47), (-.65, -1.74, .55), 55, 5.6),
    ("05-Cockpit", (1.55, -.21, 1.23), (.20, -.27, .66), (.34, -.42, .70), 47, 7.1),
    ("06-Engine-Bay", (-1.90, 3.04, 1.54), (0, 1.16, .74), (0, 1.12, .74), 49, 8.0),
)


def pose(camera_obj, eye, target, focus):
    camera_obj.location = eye
    aim(camera_obj, target)
    camera_obj.data.dof.focus_distance = (Vector(focus) - camera_obj.location).length


def setup(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.cycles.adaptive_threshold = .09
    scene.cycles.adaptive_min_samples = min(4, args.samples)
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.sample_clamp_indirect = 3
    scene.render.use_persistent_data = True
    scene.render.resolution_x = args.width
    scene.render.resolution_y = round(args.width * 9 / 16)
    scene.render.resolution_percentage = 100
    scene.render.fps = args.fps
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 15
    colour_grade(scene)

    fonts = {"bold": bpy.data.fonts.load(str(args.font))}
    warehouse(args.cache, fonts)
    for obj in scene.objects:
        if obj.name.startswith(("Pallet", "Freight crate")):
            obj.hide_render = True
    scene.view_settings.exposure = -1.15
    # Give the lacquer long neutral highlights under the original blue and amber practicals.
    area("Coachwork | neutral overhead silk", (0, -.05, 3.83), (0, 0, .4),
         180, (1, .93, .86), 4.3, 1.35, 110)
    area("Coachwork | rear neutral strip", (-2.71, 2.6, 2.23), (0, 1.05, .53),
         145, (.82, .9, 1), 3.1, .96, 125)
    area("Coachwork | floor-level silver bounce", (3.40, 1.24, 1.53), (0, .35, .61),
         100, (1, .96, .91), 3.35, 1.62, 110)
    asset = append(args.master)
    return scene, asset.objects["F40 | Placement"], asset.objects["F40 | Rear clamshell X"]


def headlights(root, amount):
    root["headlamp_L"] = amount
    root["headlamp_R"] = amount
    root.update_tag()


def stills(args, scene, root, hood):
    for index, (name, eye, target, focus, lens, aperture) in enumerate(SHOTS, 1):
        if args.shot and index not in args.shot:
            continue
        headlights(root, float(index == 4))
        for obj in scene.objects:
            if obj.name.startswith(("Impact bollard", "Bollard cap", "Bollard base")):
                obj.hide_render = index == 3
        scene.objects["F40 | Window.002"].hide_render = index == 5
        hood.rotation_euler.x = math.radians(57 if index == 6 else 0)
        view = camera(name, lens, aperture)
        pose(view, eye, target, focus)
        scene.camera = view
        scene.render.filepath = str(args.output / f"{name}.png")
        bpy.ops.render.render(write_still=True)


def motion(args, scene, root):
    porsche = car(args.cache / "87_porsche_959_WWC.fbx")[1]
    root.location = (1.21, -.72, 0)
    root.rotation_euler.z = -.19
    porsche.location = (-1.39, .85, 0)
    porsche.rotation_euler.z = -.14
    view = camera("Two icons | low dolly", 39, 7.1)
    scene.camera = view
    scene.frame_end = 5 * args.fps
    for frame in range(args.start, (args.end or scene.frame_end) + 1):
        scene.frame_set(frame)
        t = (frame - 1) / (scene.frame_end - 1)
        eased = t * t * (3 - 2 * t)
        headlights(root, min(1, max(0, (eased - .52) / .40)))
        pose(view, (-3.65 + 3.8 * eased, -7.75 + .45 * eased, 1.40 - .33 * eased),
             (-.08 + .15 * eased, -.20, .58), (0, -.65, .55))
        scene.render.filepath = str(args.output / f"{frame:04}.png")
        bpy.ops.render.render(write_still=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("stills", "motion"))
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--master", type=Path, default=DIRECTORY / "ferrari-f40.blend")
    parser.add_argument("--font", type=Path,
                        default=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"))
    parser.add_argument("--width", type=int, default=1600)
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--shot", type=int, nargs="+", choices=range(1, 7))
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    scene, root, hood = setup(args)
    if args.mode == "stills":
        stills(args, scene, root, hood)
    else:
        motion(args, scene, root)


if __name__ == "__main__":
    main()
