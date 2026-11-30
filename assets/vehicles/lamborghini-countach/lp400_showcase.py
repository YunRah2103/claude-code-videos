"""Render the authored LP400 or the LP400 and the verified McLaren F1 together."""
from argparse import ArgumentParser
from math import pi
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE))

from assets.lighting.yub_cinematic import camera
from assets.materials.yub_cinematic import aim, area
from assets.vehicles.road_car_showcase import pose, setup
from lp400_master import TITLE

SHOTS = {
    "Front": ((3.67,-5.67,1.29),(0,-.17,.54),(.48,-.72,.55),49,10),
    "Rear": ((-3.96,5.46,1.43),(0,.12,.53),(-.48,.88,.57),49,10),
    "Side": ((10.7,-.10,2.13),(0,-.10,.61),(0,-.10,.61),35,11),
    "Interior": ((1.11,.36,1.15),(.23,-.37,.610),(.39,-.36,.672),27,11),
    "Engine": ((-1.10,2.59,2.29),(0,1.04,.67),(.01,1.01,.68),44,11),
    "Doors-Open": ((3.55,-5.85,1.64),(0,-.14,.90),(.42,-.64,.74),47,10),
}
F1_COLLECTION = "McLaren F1 | Wire Wheels Club YUB master"


def append(path, name):
    with bpy.data.libraries.load(str(path.resolve()), link=False) as (source, destination):
        if name not in source.collections:
            raise ValueError(f"{path} has no collection named {name}")
        destination.collections = [name]
    collection = destination.collections[0]
    bpy.context.scene.collection.children.link(collection)
    return collection


def shop_lighting(scene, paired):
    if paired:
        presets = (
            ("Key strip softbox", (.90, .95, 1.), .71),
            ("Left warm edge", (1., .91, .81), .66),
            ("Rear blue veil", (.58, .72, 1.), .60),
            ("Neutral automotive softbox", (1., .97, .94), .72),
        )
    else:
        presets = (
            ("Key strip softbox", (.94, .97, 1.), .62),
            ("Left warm edge", (1., .94, .87), .73),
            ("Rear blue veil", (.68, .79, 1.), .60),
            ("Neutral automotive softbox", (1., .98, .96), .67),
        )
    for name, color, factor in presets:
        lamp = scene.objects[name].data
        lamp.color = color
        lamp.energy *= factor


def stills(args, scene, root):
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -1.65
    for name, value in (
        ("Neutral automotive softbox", .42), ("Key strip softbox", .58),
        ("Front fill strip", .40), ("Front white card", .48),
        ("Left warm edge", .73), ("Overhead rim strip", .42),
    ):
        scene.objects[name].data.specular_factor = value
    softbox = scene.objects["Neutral automotive softbox"]
    softbox.location.x += .62
    softbox.data.size = 3.55
    softbox.data.energy *= .8
    scene.render.image_settings.compression = 65
    scene.cycles.adaptive_threshold = .020
    scene.cycles.adaptive_min_samples = 16
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    for name in args.shot or SHOTS:
        root["door_L"] = float(name in ("Interior", "Doors-Open"))
        root["door_R"] = float(name == "Doors-Open")
        root["engine_cover"] = float(name == "Engine")
        root["lamps"] = float(name == "Doors-Open" or (name == "Front" and args.lamps_up))
        root.rotation_euler.z = pi if name == "Rear" else 0.
        root.update_tag()
        bpy.context.view_layer.update()

        eye, target, focus, lens, f_stop = SHOTS[name]
        if name == "Rear":
            # Face the same warehouse bays with the car turned around.
            eye, target, focus = [(-x, -y, z) for x, y, z in (eye, target, focus)]
        beam = None
        edge = scene.objects["Left warm edge"]
        if name in ("Front", "Doors-Open"):
            edge_transform = edge.matrix_world.copy()
            edge.location.y += 2.2
            aim(edge, (0., .28, .61))
        if name in ("Interior", "Engine"):
            beam = area(f"LP400 {name} bounce", eye, target, 17 if name == "Interior" else 34,
                        (1., .95, .89), 1.05, .72)
        if name == "Rear":
            beam = area("LP400 rear body fill", (1.33, -3.9, 1.87), (0, -1.21, .58),
                        104, (1., .94, .84), 3.6, 1.4)
        view = camera("LP400 " + name, lens, f_stop)
        pose(view, eye, target, focus)
        if name == "Side":
            occluders = [obj for obj in scene.objects
                         if obj.type == "MESH" and obj.location.x > 4.22 and not obj.hide_render]
            for obj in occluders:
                obj.hide_render = True
            view.data.type = "ORTHO"
            view.data.ortho_scale = 5.34
            view.data.dof.use_dof = False
        scene.camera = view
        scene.render.filepath = str(args.output / f"YUB-Countach-LP400-{name}.png")
        bpy.ops.render.render(write_still=True)
        if name in ("Front", "Doors-Open"):
            edge.matrix_world = edge_transform
        if name == "Side":
            for obj in occluders:
                obj.hide_render = False
        if beam:
            bpy.data.objects.remove(beam, do_unlink=True)
        bpy.data.objects.remove(view, do_unlink=True)


def motion(args,scene,root):
    f1=append(args.mclaren,F1_COLLECTION).objects["F1 | Placement"]
    f1.location=(1.35,-.49,0.)
    f1.rotation_euler.z=-.13
    root.location=(-1.35,.29,0.)
    root.rotation_euler.z=-.07
    view=camera("YUB paired warehouse dolly",39,8)
    scene.camera=view
    scene.frame_end=5*args.fps
    for frame in range(args.start,(args.end or scene.frame_end)+1):
        scene.frame_set(frame)
        t=(frame-1)/(scene.frame_end-1)
        a=t*t*(3-2*t)
        lamp=min(1.,max(0.,(a-.31)/.30))
        root["lamps"]=lamp*lamp*(3-2*lamp)
        root.update_tag()
        pose(view,(-2.24+4.11*a,-8.08+.19*a,1.43-.21*a),(-.04,-.16,.54),(-.09,-.61,.62))
        scene.render.filepath=str(args.output/f"{frame:04d}.png")
        bpy.ops.render.render(write_still=True)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("master",type=Path)
    parser.add_argument("cache",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--mclaren",type=Path)
    parser.add_argument("--shot",nargs="+",choices=SHOTS)
    parser.add_argument("--lamps-up",action="store_true")
    parser.add_argument("--width", type=int)
    parser.add_argument("--samples", type=int)
    parser.add_argument("--fps",type=int,default=24)
    parser.add_argument("--start",type=int,default=1)
    parser.add_argument("--end",type=int)
    parser.add_argument("--font",type=Path,default=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"))
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    paired = args.mclaren is not None
    if args.width is None:
        args.width = 1600 if paired else 1920
    if args.samples is None:
        args.samples = 24 if paired else 96
    args.output = args.output.resolve()
    args.output.mkdir(parents=True,exist_ok=True)
    scene=setup(args)
    shop_lighting(scene, paired)
    root=append(args.master,TITLE+" | YUB Master").objects[TITLE+" | Placement"]
    if paired:
        motion(args,scene,root)
    else:
        stills(args,scene,root)


if __name__=="__main__":
    main()
