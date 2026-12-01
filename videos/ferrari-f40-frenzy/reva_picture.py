"""Render Rev A with the existing YUB car, sets, cameras and presenter."""
import argparse
import json
import math
from pathlib import Path
import sys

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import presenter_picture as previous
from picture import ROOT, area, box, bpy, build, camera, pose, pose_assembly, pose_desk, surface
from reva_timeline import FPS, SHOTS
from tools import yub_presenter_speech as speech

WAREHOUSE = {"hero", "cabin", "factory"}
PREVIOUS_POSES = {"walk": "entrance", "lean": "interior", "factory": "factory",
                  "orders": "orders", "phone": "phone", "price": "price",
                  "departure": "departure"}
BLINKS = {"walk": .77, "hook": 1.14, "lean": .83, "factory": .59,
          "orders": 1.06, "phone": .55, "price": 1.13, "departure": .64}


def host_pose(name, scene, root, controls, cam, t, u, paper, activity, *, miniature=False):
    if name == "hook":
        if miniature:
            reveal = previous.ease((u-.13)/.39)
            settle = previous.ease((u-.66)/.32)
            wrist_l = (-.24-.12*reveal, -.06-.15*reveal, .84+.28*reveal-.11*settle)
            wrist_r = (.24-.057*reveal, -.10-.22*reveal, .88+.23*reveal-.13*settle)
            previous.act(controls, t, (1.38+.031*reveal,-.78,0), yaw=.11+.24*reveal,
                         gesture="React in disbelief", intensity=.43, targets=(wrist_l,wrist_r),
                         gaze=-.21+.29*reveal, down=-.035)
            controls["Pelvis"].rotation_euler.y = .027*math.sin(math.pi*u)
        else:
            previous.act(controls, t, (1.39, -.78, 0), yaw=.22,
                         gesture="React in disbelief", intensity=.45 + .22 * math.sin(math.pi*u),
                         gaze=-.24 + .36*previous.ease(u), down=-.05)
        target = (1.04, -.71, 1.35)
        cam.data.lens = (59 if miniature else 53) + 4*u
        pose(cam, (2.31-.04*u, -2.94+.11*u, 1.54), target, target)
        return
    old = PREVIOUS_POSES[name]
    first, end, _ = previous.PICKUPS[old]
    previous.place(old, scene, root, controls, cam, first, end,
                   first + (end-first)*u, paper, activity)
    if name == "walk":
        target = (.57, -.52, .98)
        cam.data.lens = 38
        pose(cam, (3.62-.22*u, -5.41+.30*u, 1.49), target, target)
    if name == "lean":
        # Move the camera across the open window while the host reaches into the cabin.
        root["headlamp_R"] = 0.0
        target = (.53, -.13, .94)
        pose(cam, (2.57-.14*u, -1.87+.28*u, 1.68-.14*u), target, target)
    if name == "factory":
        cam.data.lens = 41
    if name == "departure":
        previous.drive(scene, root, max(0, t-.55)**2 * 1.33, max(0, t-.37))


def car_pose(name, scene, root, cam, t, u, activity):
    if name == "cabin":
        cam.data.lens = 54
        focus = (.08, -.14, .72)
        pose(cam, (1.52-.12*u, -.27-.13*u, 1.22-.10*u), focus, focus)
    elif name == "lineup":
        pose_assembly(activity, 152 + round(u*53))
        cam.data.lens = 40
        focus = (0, 1.3, .64)
        pose(cam, (3.7-.41*u, 6.1-.47*u, 2.12-.13*u), focus, focus)
    elif name == "receipt":
        pose_desk(activity, "receipt", 421+round(u*55))
        cam.data.lens = 48
        focus = (0, -.015, .98)
        pose(cam, (.31-.17*u, -.65+.09*u, 1.62-.10*u), focus, focus)
    else:
        rear = name == "rear"
        progress = t + (2 if rear else 0)
        distance = 10.4 * progress + .37 * progress**2
        root.location = (0, -25, 0)
        previous.drive(scene, root, 25 + distance, progress)
        pivot = root.location.copy()
        for light, offset in (("F40 tracking key",(2,-3,4)), ("F40 tracking rim",(-3,2,3))):
            lamp = scene.objects[light]
            lamp.location = pivot + Vector(offset)
        cam.data.lens = 49 if rear else 45
        focus = pivot + Vector((0, .24 if rear else -.25, .66))
        offset = (-2.32+.35*u, 5.71+.30*u, 1.27-.18*u) if rear else (
            2.35+.47*u, -5.41+.24*u, 1.19-.21*u)
        pose(cam, pivot + Vector(offset), focus, focus)


def render(args):
    args.cache = args.cache.resolve()
    samples = json.loads(args.speech.read_text())["samples"]
    name = args.shot
    start, end, stage, host = SHOTS[name]
    scene, root, activity = build(stage, args)
    scene.cycles.adaptive_threshold = .10 if args.stylised else .065
    scene.cycles.adaptive_min_samples = min(args.samples, 3 if args.stylised else 7)
    scene.cycles.sample_clamp_indirect = 2.5
    scene.cycles.max_bounces = 5
    if args.stylised:
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 3
    scene.render.threads_mode = "FIXED"
    scene.render.threads = args.threads
    scene.render.image_settings.compression = 12
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure -= .58 if stage in WAREHOUSE or stage == "road" else .19
    cam = camera("YUB Rev A | "+name, 40, 10)
    scene.camera = cam
    paper = None
    if host:
        controls = previous.append()
        if args.miniature:
            from tools import yub_presenter_miniature as face_animation
        elif args.stylised:
            from tools import yub_presenter_cartoon as face_animation
        else:
            face_animation = speech
        face = face_animation.install(controls)
        if stage in WAREHOUSE:
            area("Soft presenter bounce", (2.8,-2.7,2.4), (1.4,-.2,1.44),
                 70, (1,.9,.83), 2.0, 1.5, 115)
        else:
            if name == "phone":
                paper = previous.phone_cord(scene)
            else:
                paper = previous.page(scene, "F40 / ALLOCATION" if name == "orders" else "1990 / REPORTED SALE",
                                      "WAITING LIST" if name == "orders" else "£1,000,000",
                                      bpy.data.fonts.load(str(args.font), check_existing=True))
            for obj in scene.objects:
                if obj.name.startswith(("Sales | document", "Sales | figure",
                                        "Sales | reconstruction", "Sales | form rule")):
                    obj.hide_render = True
            walnut = surface("Office | walnut trim", (.058,.027,.014), .56)
            glaze = surface("Office | diffused window", (.14,.21,.27), .40,
                            **{"Emission Color": (.13,.21,.32,1), "Emission Strength": .39})
            box("Office window", (-.66,2.95,1.88), (1.43,.052,1.17), glaze, .018)
            for x in (-1.38,-.66,.06):
                box("Window mullion", (x,2.90,1.88), (.044,.068,1.25), walnut, .006)
            for z in (1.27,1.87,2.48):
                box("Window transom", (-.66,2.90,z), (1.48,.068,.047), walnut, .006)
            area("Soft presenter key", (-.88,-1.28,2.50), (0,.38,1.45),
                 99, (1,.88,.79), 1.7, 1.15, 110)
            area("Office edge", (.84,.76,2.09), (0,.4,1.47),
                 55, (.68,.81,1), 1.2, .58, 110)
    args.out.mkdir(parents=True, exist_ok=True)
    first, last = max(start, args.first or start), min(end, args.last or end)
    frames = range(first, last, args.step)
    if args.preview:
        frames = sorted({first, (first+last)//2, last-1})
    for frame in frames:
        t = (frame-start)/FPS
        u = (frame-start)/(end-start)
        if host:
            host_pose(name, scene, root, controls, cam, t, u, paper, activity,
                      miniature=args.miniature)
            gaze = .48*math.sin(4.2*t+.45) + .28*math.sin(8.0*t)
            face_animation.act(face, controls, samples, frame, t, gaze, BLINKS[name])
        else:
            car_pose(name, scene, root, cam, t, u, activity)
        scene.render.filepath = str(args.out/f"{frame:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"YUB Rev A {name} {frame}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("cache", "out", "speech"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--master", type=Path, default=ROOT/"assets/vehicles/ferrari-f40/ferrari-f40.blend")
    parser.add_argument("--font", type=Path, default=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"))
    parser.add_argument("--scale", type=int, default=62)
    parser.add_argument("--samples", type=int, default=18)
    parser.add_argument("--threads", type=int, default=6)
    parser.add_argument("--step", type=int, choices=(1,2), default=2)
    parser.add_argument("--shot", choices=SHOTS, required=True)
    parser.add_argument("--first", type=int)
    parser.add_argument("--last", type=int)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--stylised", action="store_true")
    parser.add_argument("--miniature", action="store_true")
    render(parser.parse_args(sys.argv[sys.argv.index("--")+1:]))
