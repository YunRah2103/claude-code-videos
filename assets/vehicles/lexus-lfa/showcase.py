"""Render three Lexus LFA stills or a five-second camera move in the YUB warehouse."""
from argparse import ArgumentParser
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

DIRECTORY = Path(__file__).resolve().parent
sys.path[:0] = [str(DIRECTORY), str(DIRECTORY.parents[2])]
from asset import append
from assets.environments.customs_warehouse.stage import warehouse
from assets.lighting.yub_cinematic import camera, colour_grade
from assets.materials.yub_cinematic import aim, area

SHOTS = {
    "front-three-quarter": ((3.70, -5.43, 1.44), (0, -.13, .52), (.62, -1.05, .60), 43, 9),
    "rear-three-quarter": ((-3.58, 5.64, 1.40), (0, .19, .58), (-.55, 1.23, .58), 45, 9),
    "cockpit": ((-.43, .45, .958), (.19, -.49, .757), (.385, -.43, .788), 28, 10),
}


def setup(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.cycles.adaptive_threshold = .07
    scene.cycles.adaptive_min_samples = min(4, args.samples)
    scene.cycles.max_bounces = 7
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.sample_clamp_indirect = 3
    if args.mode == "motion":
        scene.cycles.max_bounces = 5
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 3
        scene.cycles.transmission_bounces = 4
    scene.render.use_persistent_data = True
    scene.render.resolution_x = args.width
    scene.render.resolution_y = round(args.width * 9 / 16)
    scene.render.resolution_percentage = 100
    scene.render.fps = args.fps
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 15

    colour_grade(scene)
    scene.view_settings.exposure = -1.30
    warehouse(args.cache.resolve(), {"bold": bpy.data.fonts.load(str(args.font))})
    for obj in scene.objects:
        if obj.name.startswith(("Impact bollard", "Bollard ", "Pallet", "Freight crate")):
            obj.hide_render = True
    area("LFA | overhead reflection silk", (.05, -.30, 3.72), (0, .04, .5),
         210, (.96, .97, 1), 4.65, 1.55, 114)
    area("LFA | rear soft fill", (-2.64, 3.81, 2.48), (0, 1.14, .53),
         275, (.89, .94, 1), 2.85, 1.27, 116)
    area("LFA | warm reflective bounce", (2.97, .31, 1.61), (0, -.25, .51),
         112, (1, .88, .75), 3.40, .9, 118)
    vehicle = append(args.master.resolve())
    if "source_licence" in vehicle.objects["LFA | Placement"]:
        scene.view_settings.exposure = -1.47
        scene.objects["Left warm edge"].data.energy *= .75
        scene.objects["LFA | overhead reflection silk"].data.size_y = .92
    return scene, vehicle


def position(view, eye, target, focus):
    view.location = eye
    aim(view, target)
    view.data.dof.focus_distance = (Vector(focus) - view.location).length


def stills(args, scene, _vehicle):
    for name, (eye, target, focus, lens, aperture) in SHOTS.items():
        if args.shot and name not in args.shot:
            continue
        cabin_light = None
        if name == "cockpit":
            cabin_light = area("LFA | soft interior bounce", (-.29, .50, 1.04), (.19, -.49, .69),
                 5, (1, .91, .82), .30, .24, 120)
        view = camera(name, lens, aperture)
        position(view, eye, target, focus)
        scene.camera = view
        scene.render.filepath = str(args.output / f"lexus-lfa-{name}.png")
        bpy.ops.render.render(write_still=True)
        if cabin_light is not None:
            bpy.data.objects.remove(cabin_light, do_unlink=True)


def motion(args, scene, vehicle):
    for side in ("L", "R"):
        vehicle.objects[f"LFA | F{side} steer Z"].rotation_euler.z = radians(-7)
    view = camera("LFA | low front dolly", 42, 8)
    scene.camera = view
    timeline = 5 * args.fps
    scene.frame_end = timeline + 1
    end = args.end or (timeline if args.step == 1 else timeline + 1)
    for frame in range(args.start, end + 1, args.step):
        scene.frame_set(frame)
        t = (frame - 1) / timeline
        travel = .64 * t + .36 * (t * t * (3 - 2 * t))
        eye = (3.78 - 2.23 * travel, -5.45 + .52 * travel, 1.46 - .42 * travel)
        position(view, eye, (.03, -.23, .56), (.41, -.91, .59))
        output_index = (frame - 1) // args.step + 1
        scene.render.filepath = str(args.output / f"{output_index:04}.png")
        bpy.ops.render.render(write_still=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("stills", "motion"))
    parser.add_argument("master", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--width", type=int, default=1600)
    parser.add_argument("--samples", type=int, default=36)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--font", type=Path,
                        default=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"))
    parser.add_argument("--shot", nargs="+", choices=SHOTS)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int)
    parser.add_argument("--step", type=int, default=1,
                        help="Render every Nth animation frame for optional interpolation")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if args.step < 1:
        parser.error("--step must be positive")
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    scene, vehicle = setup(args)
    (stills if args.mode == "stills" else motion)(args, scene, vehicle)


if __name__ == "__main__":
    main()
