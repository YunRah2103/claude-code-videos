"""Build and render the five-second Porsche 959 test in Blender 4.3."""

from argparse import ArgumentParser
import math
from pathlib import Path
import sys
import time

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from assets.materials.yub_cinematic import aim, area, box, ellipsoid, grain, imaged, pipe, quad, surface, text
from assets.characters.inspector import officer, officer_at
from assets.environments.customs_warehouse.stage import warehouse
from assets.props.customs import desk, gate
from assets.vehicles.porsche_959.asset import import_geometry

FPS=30
END=150
HIT=85
FRONT_END=68
STAMP_END=107


def eased(a,b,value):
    t=max(0,min(1,(value-a)/(b-a)))
    return t*t*(3-2*t)


def camera(name,lens,aperture):
    data=bpy.data.cameras.new(name)
    data.sensor_fit="HORIZONTAL"
    data.lens=lens
    data.dof.use_dof=True
    data.dof.aperture_fstop=aperture
    data.dof.aperture_blades=8
    cam=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(cam)
    return cam


def at(scene,frame,cams,silhouette,stamp,barrier):
    scene.frame_set(frame)
    root,paper,normal,rejected=stamp
    q=eased(68,HIT,frame)
    rebound=eased(HIT+3,104,frame)
    root.location=(7.07-.046*q+.105*rebound,.045-.123*q+.151*rebound,
                   .941+.33*(1-q)+.25*rebound)
    root.rotation_euler=(.15*(1-q)-.17*rebound,.08*(1-q),-.08)
    paper.data.materials[0]=rejected if frame>=HIT else normal
    officer_at(silhouette,frame)
    for item in barrier:
        item.hide_render=frame<STAMP_END
    if frame<FRONT_END:
        cam=cams[0]
        u=(frame-1)/(FRONT_END-1)
        cam.location=Vector((2.51,-4.68,1.04)).lerp(Vector((3.31,-4.02,1.00)),u)
        aim(cam,(-.13,-.65,.80+.03*u))
        focus=Vector((.52,-1.37,.66)).lerp(Vector((.41,-.78,.83)),.66*u)
    elif frame<STAMP_END:
        cam=cams[1]
        u=(frame-FRONT_END)/(STAMP_END-FRONT_END)
        cam.location=(7.08+.024*u,-.26+.038*u,1.58-.029*u)
        aim(cam,(7.,-.003,.944))
        focus=Vector((7.018,-.045,.942))
    else:
        cam=cams[2]
        u=(frame-STAMP_END)/(END-STAMP_END)
        cam.location=(.66-.27*u,-6.12+.36*u,1.21+.05*u)
        aim(cam,(0,-1.04,.92))
        focus=Vector((0,-1.85,.57))
    cam.data.dof.focus_distance=(focus-cam.location).length
    scene.camera=cam


def setup(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES" if a.engine=="cycles" else "BLENDER_EEVEE_NEXT"
    if a.engine=="cycles":
        scene.cycles.device="CPU"
        scene.cycles.samples=a.samples
        scene.cycles.use_denoising=not a.no_denoise
        scene.cycles.adaptive_threshold=.10
        scene.cycles.adaptive_min_samples=min(4,a.samples)
        scene.cycles.max_bounces=6
        scene.cycles.diffuse_bounces=2
        scene.cycles.glossy_bounces=3
        scene.cycles.transmission_bounces=5
        scene.cycles.volume_bounces=0
        scene.cycles.sample_clamp_indirect=3
    else:
        scene.eevee.taa_render_samples=a.samples
        scene.eevee.use_raytracing=True
    scene.render.use_persistent_data=True
    scene.render.resolution_x=1080
    scene.render.resolution_y=1920
    scene.render.resolution_percentage=a.scale
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGB"
    scene.render.image_settings.compression=12
    scene.render.fps=FPS
    scene.frame_end=END
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=-.91
    scene.world=bpy.data.worlds.new("Steel-blue night ambient")
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.18,.25,.40,1)
    scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.16
    fonts={"bold":bpy.data.fonts.load("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf")}
    import_geometry(a.assets/"87_porsche_959_WWC.fbx")
    materials=warehouse(a.assets,fonts)
    existing=set(scene.objects)
    gate(materials,fonts)
    barrier=set(scene.objects)-existing
    wool=grain(surface("Matte slate work jacket",(.008,.011,.016),.81,
                       **{"Sheen Weight":.07,"Specular IOR Level":.17}),190,.24,.002)
    shirt=surface("Neutral shirt baffle",(.019,.024,.033),.73)
    skin=surface("Warm matte silhouette",(.031,.020,.013),.74,**{"Specular IOR Level":.19})
    shoe=surface("Dark service boots",(.021,.020,.019),.55)
    silhouette=officer((wool,shirt,skin,shoe))
    stamp=desk(a.assets,fonts)

    if not a.no_haze:
        haze=bpy.data.materials.new("Bay atmospheric depth")
        haze.use_nodes=True
        nodes=haze.node_tree.nodes
        nodes.remove(nodes.get("Principled BSDF"))
        v=nodes.new("ShaderNodeVolumeScatter")
        v.inputs["Color"].default_value=(.57,.68,.83,1)
        v.inputs["Density"].default_value=.005
        v.inputs["Anisotropy"].default_value=.30
        haze.node_tree.links.new(v.outputs["Volume"],nodes.get("Material Output").inputs["Volume"])
        box("Subtle warehouse haze",(0,6.55,2.54),(9.4,6.8,4.95),haze)
    cameras=(camera("Low front-quarter tracking",45,3.3),camera("Import desk insert",66,8.3),
             camera("Behind the closed barrier",55,3.8))
    return scene,cameras,silhouette,stamp,barrier


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--assets",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--engine",choices=("cycles","eevee"),default="cycles")
    p.add_argument("--samples",type=int,default=10)
    p.add_argument("--scale",type=int,default=100)
    p.add_argument("--frames",type=int,nargs="+")
    p.add_argument("--start",type=int,default=1)
    p.add_argument("--end",type=int,default=END)
    p.add_argument("--no-haze",action="store_true")
    p.add_argument("--no-denoise",action="store_true")
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    args.assets=args.assets.resolve()
    args.out=args.out.resolve()
    args.out.mkdir(parents=True,exist_ok=True)
    state=setup(args)
    scene=state[0]
    for frame in args.frames or range(args.start,args.end+1):
        started=time.monotonic()
        at(scene,frame,*state[1:])
        scene.render.filepath=str(args.out/f"{frame:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"YUB FRAME {frame:03d} {time.monotonic()-started:.3f}s",flush=True)


if __name__=="__main__":
    main()
