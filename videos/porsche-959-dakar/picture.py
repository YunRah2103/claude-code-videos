"""Render the Paris–Dakar reconstruction with the approved 959 rig and AgX grade."""

from argparse import ArgumentParser
from math import atan2, cos, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from assets.environments.dakar.stage import daylight, dust_clouds, elevation, ground, lane, service_area
from assets.lighting.yub_cinematic import camera, colour_grade
from assets.materials.yub_cinematic import aim
from assets.vehicles.porsche_959.asset import car
from assets.vehicles.porsche_959.variants.dakar import RADIUS, outfit

FPS = 30
FRAMES = 690
# Opening, setback, wheel prep, ignition, flat-out, wide chase, crest.
SHOTS = (
    (0.0, 3.0, 1, 0.0, 19.0, (4.45,-5.65,.66),(3.9,-4.5,.50),(0,-.13,.54),42,5.7),
    (3.0, 7.0, -1, -8.0, 0.0, (5.4,-5.1,1.44),(5.0,-4.5,1.20),(0,.18,.45),43,5.5),
    (7.0, 9.33, 0, 6.0, 0.0, (1.85,-1.91,.65),(1.62,-1.74,.44),(.73,-1.18,.41),58,6.3),
    (9.33, 12.0, 0, 6.0, .90, (-3.3,-5.1,.71),(-2.8,-4.55,.54),(0,-.65,.57),50,5.6),
    (12.0, 15.0, 1, -60., 22., (-6.1,-5.0,.93),(-5.2,-6.48,.74),(0,.04,.60),42,5.8),
    (15.0, 18.0, 1, -17., 21., (12.1,8.1,6.4),(13.8,8.8,8.4),(-.65,1.2,.55),45,8.0),
    (18.0, 23.0, 1, -82., 15., (4.25,-6.1,.89),(4.4,-4.9,.67),(0,-.27,.58),46,5.8),
)


def animated_pose(vehicle, puffs, cam, sky, t):
    start, end, mode, line, speed, near, far, target, lens, fstop = next(
        shot for shot in reversed(SHOTS) if t >= shot[0])
    u = t - start
    duration = end - start
    y = line - speed*u
    x = lane(y)
    z = elevation(x,y)
    _, root, body, hubs, wheels, _ = vehicle
    heading = atan2(lane(y-.2)-lane(y+.2),.4)
    root.location = (x,y,z)
    root.rotation_euler.z = heading + (-.24 if mode == -1 else .00)
    front = elevation(x,y-1.195)
    rear = elevation(x,y+1.081)
    roll = elevation(x-.75,y)-elevation(x+.75,y)
    body.rotation_euler.x = atan2(rear-front,2.276) + (.018*sin(15*u) if mode == 1 else .0)
    body.rotation_euler.y = atan2(roll,1.5) + (.135 if mode == -1 else .0)
    body.location.z = .119 + (.024*sin(11*u) if mode == 1 else .0)
    if mode == -1:
        body.location.z -= .091
    for name, hub in hubs.items():
        wx, wy = hub.location.x, hub.location.y
        world_x = x + wx*cos(root.rotation_euler.z) - wy*sin(root.rotation_euler.z)
        world_y = y + wx*sin(root.rotation_euler.z) + wy*cos(root.rotation_euler.z)
        sink = .08 if mode == -1 and name.endswith("L") else 0
        hub.location.z = elevation(world_x,world_y)-z+RADIUS-.008-sink
        hub.rotation_euler.z = .11*sin(.21*y) if name.startswith("F") else 0
        wheels[name].rotation_euler.x = (speed*u + line)/RADIUS
    bpy.data.materials["Auxiliary rally lamp | fluted amber glass"].node_tree.nodes.get(
        "Principled BSDF").inputs["Emission Strength"].default_value = (
            3.2 if 9.58 <= t < 12 else .19 if mode == 1 else 0)
    sky.sun_elevation = .19 if start >= 18 else (.16 if mode == -1 else .27)
    sky.sun_rotation = 2.70 if start >= 18 else -1.14
    for j, puff in enumerate(puffs):
        puff.hide_render = mode != 1
        age = (j+.45)/len(puffs)
        behind = 1.3 + age*14.5
        py = y + behind
        drift = sin(39.2*age)*(.19+.9*age)
        px = lane(py) + age*2.1 + drift + .37*(-1)**j
        pz = elevation(px,py) + .19 + age*1.39
        puff.location = (px,py,pz)
        spread = .44+age*2.30
        flicker = 1+.075*sin(11*u+7*j)
        puff.scale = (spread*flicker,.74+age*2.11,.32+age*1.12)
    pivot = Vector((x,y,z))
    cam.location = pivot + Vector(near).lerp(Vector(far),u/duration)
    target = pivot + Vector(target)
    cam.location.z = max(cam.location.z,elevation(cam.location.x,cam.location.y)+.47)
    for fraction in (.22,.38,.54,.70,.86):
        ray = target.lerp(cam.location,fraction)
        cam.location.z += max(0,elevation(ray.x,ray.y)+.13-ray.z)/fraction
    aim(cam,target)
    cam.data.lens = lens
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = (cam.location-target).length


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scale", type=int, default=100)
    parser.add_argument("--samples", type=int, default=8)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, default=FRAMES)
    parser.add_argument("--stills", type=int, nargs="+")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    args.out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.cycles.adaptive_threshold = .10
    scene.cycles.adaptive_min_samples = min(args.samples, 4)
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 5
    scene.cycles.volume_bounces = 0
    scene.cycles.volume_step_rate = 1.5
    scene.render.use_persistent_data = True
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = args.scale
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 7
    scene.render.fps = FPS
    colour_grade(scene)
    sky = daylight(scene)
    ground()
    vehicle = car(args.model.resolve())
    outfit(vehicle)
    service_area(lane(6.0),6.0)
    puffs = dust_clouds()
    scene.camera = camera("Dakar | tracking camera", 42, 5.6)
    for frame in args.stills or range(args.start,args.end+1):
        scene.frame_set(frame)
        animated_pose(vehicle,puffs,scene.camera,sky,(frame-1)/FPS)
        scene.render.filepath = str((args.out/f"{frame:04d}.png").resolve())
        bpy.ops.render.render(write_still=True)
        print(f"YUB FRAME {frame}/{FRAMES}",flush=True)


if __name__ == "__main__":
    main()
