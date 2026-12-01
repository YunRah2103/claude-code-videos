"""Native-frame opening camera studies using the private production McLaren."""
import argparse
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'assets/vehicles/mclaren-f1'))
from xp5 import configure
from assets.materials.yub_cinematic import aim, area
from assets.lighting.yub_cinematic import camera, colour_grade
import importlib.util
spec=importlib.util.spec_from_file_location('track',Path(__file__).resolve().parents[2]/'assets/environments/automotive-test-track/stage.py')
track=importlib.util.module_from_spec(spec)
spec.loader.exec_module(track)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--master',default='out/mclaren-f1-private.blend')
    p.add_argument('--out',default='out/opening')
    p.add_argument('--variant',type=int,default=1)
    p.add_argument('--first',type=int,default=1)
    p.add_argument('--last',type=int,default=60)
    p.add_argument('--width',type=int,default=360)
    p.add_argument('--samples',type=int,default=12)
    p.add_argument('--no-denoise',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.open_mainfile(filepath=str(Path(a.master).resolve()))
    configure()
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=a.samples
    scene.cycles.use_denoising=not a.no_denoise
    scene.cycles.max_bounces=5
    scene.render.use_persistent_data=True
    scene.render.resolution_x=a.width
    scene.render.resolution_y=round(a.width*16/9)
    scene.render.resolution_percentage=100
    scene.render.fps=30
    scene.render.use_motion_blur=True
    scene.render.motion_blur_shutter=.5
    colour_grade(scene)
    scene.view_settings.exposure=0
    nodes=scene.world.node_tree.nodes
    sky=nodes.new('ShaderNodeTexSky')
    sky.sky_type='NISHITA'
    sky.sun_elevation=math.radians(14)
    sky.sun_rotation=math.radians(130)
    scene.world.node_tree.links.new(sky.outputs[0],nodes.get('Background').inputs[0])
    sky.air_density=1.2
    sky.dust_density=1.8
    nodes.get('Background').inputs[1].default_value=.27
    track.build(500)
    root=bpy.data.objects['F1 | Placement']
    # Real trajectory at 70 m/s. Native shutter samples evaluate the same animation.
    for f in range(-2,65):
        t=(f-1)/30
        root.location=(0,-70*t,0)
        root.keyframe_insert('location',frame=f)
        body=bpy.data.objects['F1 | Sprung body']
        body.location.z=.002*math.sin(t*13)
        body.rotation_euler.x=.0007*math.sin(t*9)
        body.keyframe_insert('location',frame=f)
        body.keyframe_insert('rotation_euler',frame=f)
        for corner,radius in [('FL',.32594),('FR',.32594),('RL',.3769),('RR',.3769)]:
            wheel=bpy.data.objects[f'F1 | {corner} roll X']
            wheel.rotation_euler.x=70*t/radius
            wheel.keyframe_insert('rotation_euler',frame=f)
    view=camera('XP5 opening',40,8)
    view.data.dof.use_dof=False
    scene.camera=view
    for f in range(-2,65):
        t=(f-1)/30
        y=-70*t
        if a.variant==1:
            eye=(2.8,-9,.55)
            target=(0,y,.63)
            view.data.lens=35
        elif a.variant==2:
            eye=(2.8,y-4.1,.62)
            target=(0,y,.65)
            view.data.lens=34
        else:
            eye=(-3.2,y+5.8,1.2)
            target=(0,y,.65)
            view.data.lens=42
        view.location=eye
        aim(view,target)
        view.keyframe_insert('location',frame=f)
        view.keyframe_insert('rotation_euler',frame=f)
    for obj in scene.objects:
        if obj.animation_data and obj.animation_data.action:
            for curve in obj.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation='LINEAR'
    out=Path(a.out).resolve()
    out.mkdir(parents=True,exist_ok=True)
    for f in range(a.first,a.last+1):
        scene.frame_set(f)
        scene.render.filepath=str(out/f'{f:04d}.png')
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    main()
