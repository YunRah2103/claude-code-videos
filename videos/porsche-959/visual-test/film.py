"""Build and render the five-second Porsche 959 test in Blender 4.3."""

from argparse import ArgumentParser
import math
from pathlib import Path
import sys
import time

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import aim, area, box, ellipsoid, grain, imaged, pipe, quad, surface, text
from warehouse import officer, officer_at, warehouse

FPS=30
END=150
HIT=85
FRONT_END=68
STAMP_END=107


def porsche(path):
    bpy.ops.import_scene.fbx(filepath=str(path))
    car=list(bpy.context.selected_objects)
    paint=grain(surface("959 | fine silver metallic and clear coat",(.37,.43,.50),.237,.78,
                **{"Coat Weight":.46,"Coat Roughness":.13}),1290,.07,.000012)
    rubber=grain(surface("Tyre sidewall and tread",(.025,.026,.027),.47),283,.18,.00052)
    satin=surface("Satin aluminium",(.34,.39,.44),.28,.84)
    polished=surface("Machined polished metal",(.60,.64,.67),.135,.93)
    black=surface("Anodised graphite",(.042,.051,.059),.28,.64)
    trim=grain(surface("Moulded black trim",(.018,.022,.026),.43),270,.14,.00045)
    leather=grain(surface("Pebbled warm grey leather",(.17,.139,.114),.45,
                  **{"Sheen Weight":.12}),315,.22,.00055)
    dark_leather=grain(surface("Charcoal leather",(.028,.026,.025),.51),315,.18,.00055)
    bright_leather=surface("Seat inserts",(.28,.25,.208),.62)
    glass=surface("Laminated cabin glass",(.81,.90,.95),.088,
                  **{"Transmission Weight":1.,"IOR":1.46,"Coat Weight":.09})
    lamp=surface("Headlamp lens and fluting",(.91,.96,.98),.066,
                 **{"Transmission Weight":1.,"IOR":1.46})
    bulb=surface("Dim incandescent filament",(.75,.72,.61),.18,
                 **{"Emission Color":(1,.85,.56,1),"Emission Strength":1.85})
    red=surface("Moulded red lens",(.36,.028,.021),.22,.12,
                **{"Transmission Weight":.37,"Coat Weight":.35})
    orange=surface("Amber indicator lens",(.58,.14,.018),.23,.13,
                   **{"Transmission Weight":.39,"Coat Weight":.31})
    brakes=grain(surface("Brushed brake disc",(.28,.25,.23),.32,.82),540,.16,.0006)
    body={
        "Paint":paint,"Rubber":trim,"Tires":rubber,"Rims":satin,
        "BrakeDisc":brakes,"Calipers":black,"Gunmetal":black,"Metal":satin,
        "MetalChrome":polished,"MetalSatin":satin,"Mirrors":polished,
        "GlassWindows":glass,"GlassHL":lamp,"GlassReflector":red,
        "GlassRed":red,"GlassOrange":orange,"GlassClear":lamp,
        "LeatherBlack":dark_leather,"LeatherColor":leather,"LeatherSilver":bright_leather,
        "LeatherWhite":bright_leather,"Carpet":dark_leather,"Seat":dark_leather,
        "PlasticBlack":trim,"PlasticColor":trim,"PlasticRed":red,
        "PlasticRugged":trim,"License":trim,
    }
    for obj in car:
        if obj.type!="MESH":
            continue
        key=obj.name.split("_",1)[0]
        # Exclude the imported fake shadows and separate badge/logo decals.
        if key in ("ShadowPlanes","DecalGlossy","DecalSatin"):
            bpy.data.objects.remove(obj,do_unlink=True)
            continue
        obj.data.materials.clear()
        mat=body.get(key,trim)
        if obj.name=="GlassClear_F_Bulbs":
            mat=bulb
        obj.data.materials.append(mat)
    return paint


def light_signal(color, name, strength):
    return surface(name,color,.35,**{"Emission Color":(*color,1),"Emission Strength":strength})


def gate(materials,fonts):
    steel,amber,cream,dark=materials
    red=grain(surface("Scuffed red barricade paint",(.26,.025,.025),.44,.16),147,.29,.004)
    silver=surface("Galvanized panel fasteners",(.36,.39,.42),.26,.80)
    white=grain(surface("Aged pale reflective tape",(.42,.38,.30),.43,.09),182,.37,.002)
    lens=light_signal((.85,.023,.009),"Stop lamp",4)
    y=-2.79
    for x in (-1.72,1.72):
        box("Barrier base plate",(x,y,.03),(.36,.45,.063),steel,.015)
        box("Barrier structural pedestal",(x,y,.47),(.25,.29,.95),amber,.033)
        box("Barrier pedestal front cover",(x,y-.151,.49),(.20,.019,.71),steel,.019)
        for dx in (-.067,.067):
            for z in (.19,.80):
                pipe("Recessed cover bolt",(x+dx,y-.166,z),(x+dx,y-.178,z),.014,silver,vertices=6)
    beam_z=.53
    box("Closed entry barrier",(0,y,beam_z),(3.33,.092,.132),white,.016)
    for i in range(9):
        x=(i-4)*.349
        box("Red reflective lane strip",(x,y-.048,beam_z),(.205,.004,.117),red,.003,
            rotation=(0,.14,0))
        box("Reverse strip",(x,y+.048,beam_z),(.205,.004,.117),red,.003,
            rotation=(0,.14,0))
    box("Hanging restriction sign",(.03,y-.057,.32),(.81,.039,.255),steel,.018)
    text("Barrier face lettering","ENTRY REFUSED",(.03,y-.080,.32),.076,cream,fonts["bold"])
    for x in (-.275,.335):
        pipe("Restriction sign screw",(x,y-.076,.406),(x,y-.092,.406),.013,silver,vertices=8)
    box("Stop lamp housing",(-1.72,y,1.05),(.19,.21,.25),steel,.028)
    ellipsoid("Red signal lens",(-1.72,y-.111,1.05),(.058,.029,.061),lens)
    area("Soft red signal reflection",(-1.70,y-.09,1.02),(-.95,y+.74,.55),16,(1,.10,.04),.16,.12,95)


def desk(assets,fonts):
    center=(7.,0.,.89)
    wood=grain(surface("Aged linoleum desk",(.12,.090,.064),.46),77,.40,.013,
               (.052,.035,.028),(.20,.153,.101))
    mat=grain(surface("Black desk pad",(.037,.044,.046),.54),360,.28,.003)
    steel=surface("Brushed clip and pen trim",(.29,.32,.33),.31,.75)
    rubber=grain(surface("Matte black stamp rubber",(.029,.024,.020),.46),310,.18,.0006)
    walnut=grain(surface("Worn walnut stamp handle",(.18,.082,.040),.32),23,.33,.009,
                 (.062,.026,.017),(.22,.106,.058))
    glove=grain(surface("Black officer glove leather",(.012,.014,.017),.62),245,.24,.0004)
    wool=grain(surface("Midnight wool sleeve",(.021,.027,.037),.70,
                       **{"Sheen Weight":.18}),318,.22,.00035)
    x,y,z=center
    box("Desk front apron",(x,y-.47,z-.066),(1.56,.085,.19),wood,.027)
    box("Desk surface",center,(1.62,1.02,.065),wood,.035)
    box("Working pad",(x,y,z+.038),(.70,.64,.014),mat,.029)
    for i in range(4):
        copy=quad("Paper edge",(x-.009*i,y-.006*i,z+.046+i*.0009),.220,.293,
                  surface(f"Paper edge {i}",(.64+i*.02,.58+i*.02,.44+i*.02),.78))
        copy.rotation_euler[2]=-.10+.019*i
    normal=imaged("Import document",assets/"record.png")
    rejected=imaged("Import document after red impression",assets/"record_rejected.png")
    paper=quad("Top import record",(x,y,z+.051),.220,.293,normal)
    paper.rotation_euler[2]=-.10
    box("Document clip",(x-.012,y+.141,z+.055),(.141,.023,.012),steel,.004,rotation=(0,0,-.1))
    for i in range(3):
        pipe("Pen barrel detail",(x+.149,y-.115+i*.026,z+.059),
             (x+.138,y-.091+i*.025,z+.059),.005,steel)
    pipe("Black inspection pen",(x+.134,y-.092,z+.059),(x+.109,y+.052,z+.059),.0055,rubber)
    pipe("Pen nib",(x+.134,y-.103,z+.059),(x+.134,y-.091,z+.059),.0011,steel,.0042)
    root=bpy.data.objects.new("Rejection stamp with gloved hand",None)
    bpy.context.collection.objects.link(root)
    def attach(o):
        o.parent=root
        return o
    attach(box("Vulcanised stamp face",(0,0,.006),(.158,.052,.012),rubber,.006))
    attach(box("Impression block",(0,0,.021),(.163,.058,.021),walnut,.008))
    attach(pipe("Stamp neck",(0,0,.024),(0,0,.075),.019,walnut,.020,24))
    attach(ellipsoid("Dark turned walnut handle",(0,0,.092),(.050,.025,.028),walnut))
    attach(ellipsoid("Leather palm",(.075,.022,.108),(.053,.044,.027),glove))
    for i in range(4):
        pos=(.022+i*.021,-.024-i*.004,.093+i*.004)
        o=attach(ellipsoid("Finger curled around handle",pos,(.011,.029,.010),glove))
        o.rotation_euler[2]=-.59-i*.06
    o=attach(ellipsoid("Gloved thumb",(.007,.038,.094),(.040,.014,.016),glove))
    o.rotation_euler[2]=.28
    attach(pipe("Forearm in uniform wool",(.119,.047,.114),(.333,.147,.146),.053,wool,.072))
    attach(pipe("Tailored cuff",(.104,.042,.111),(.133,.053,.118),.044,wool,.055))
    area("Large warm desk practical",(x-.25,y+.18,z+.67),(x,y,z),15,(1,.76,.51),.32,.24,102)
    area("Cool window bounce",(x+.51,y+.59,z+.65),(x,y,z),8,(.49,.67,1),.60,.46,95)
    return root,paper,normal,rejected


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
    porsche(a.assets/"87_porsche_959_WWC.fbx")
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
