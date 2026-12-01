"""Render the R32 in the shared YUB concrete warehouse."""
from argparse import ArgumentParser
from pathlib import Path
import sys

import bpy

DIRECTORY = Path(__file__).resolve().parent
sys.path[:0] = [str(DIRECTORY), str(DIRECTORY.parent)]
from asset import COLLECTION
from road_car_showcase import pose, setup
from assets.lighting.yub_cinematic import camera
from assets.materials.yub_cinematic import area

SHOTS = {
    "Front": ((-3.58, -5.35, 1.46), (0, -.19, .58), (-.52, -1.18, .59), 48),
    "Rear": ((3.54, 5.42, 1.49), (0, .15, .61), (.51, 1.16, .61), 48),
    "Detail": ((.29, .365, 1.115), (-.23, -.49, .827), (-.35, -.37, .878), 21),
}


def load():
    with bpy.data.libraries.load(str(DIRECTORY / "nissan-r32-gtr.blend"), link=False) as (source, target):
        if COLLECTION not in source.collections:
            raise ValueError(f"Missing master collection {COLLECTION}")
        target.collections = [COLLECTION]
    bpy.context.scene.collection.children.link(target.collections[0])
    return target.collections[0]


def render_stills(args, scene):
    for name in args.shot or SHOTS:
        eye, target, focus, lens = SHOTS[name]
        view = camera(f"R32 {name}", lens, 8)
        pose(view, eye, target, focus)
        scene.camera = view
        if name == "Detail":
            area("Soft cockpit fill", (-.18, .38, 1.23), target, 12, (1, .94, .89), .37, .18)
        scene.render.filepath = str(args.output / f"YUB-Nissan-R32-GT-R-{name}.png")
        bpy.ops.render.render(write_still=True)


def render_motion(args, scene):
    view = camera("R32 front three-quarter dolly", 47, 7.1)
    scene.camera = view
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 95
    scene.frame_end = args.fps * 5
    scene.cycles.adaptive_threshold = .20
    scene.cycles.seed = 43
    for frame in range(args.start, (args.end or scene.frame_end) + 1):
        scene.frame_set(frame)
        t = (frame - 1) / (scene.frame_end - 1)
        t = t * t * (3 - 2 * t)
        pose(view, (-3.92 + 2.11 * t, -5.24 - .87 * t, 1.33 - .10 * t),
             (0, -.24, .56), (-.38, -1.23, .55))
        scene.render.filepath = str(args.output / f"{frame:04}.jpg")
        bpy.ops.render.render(write_still=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("stills", "motion"))
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--font", type=Path,
                        default=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"))
    parser.add_argument("--width", type=int, default=1600)
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--no-denoise", action="store_true")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int)
    parser.add_argument("--shot", choices=SHOTS, nargs="+")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    scene = setup(args)
    scene.cycles.use_denoising = not args.no_denoise
    for name in ("Bay lettering", "Bay sign backing", "Officer rim"):
        scene.objects[name].hide_render = True
    area("Neutral rear fascia bounce", (1.37, 4.75, 2.18), (0, 1.63, .62),
         112, (.88, .94, 1), 3.2, 1.28)
    load()
    if args.mode == "stills":
        render_stills(args, scene)
    else:
        render_motion(args, scene)


if __name__ == "__main__":
    main()
