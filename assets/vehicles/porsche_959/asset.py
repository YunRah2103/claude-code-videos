"""Licence-aware loader for Luis Lara’s Wire Wheels Club Porsche 959."""

import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import bpy

from assets.materials.yub_cinematic import grain, surface

def import_geometry(path):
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
    return [obj for obj in bpy.context.selected_objects if obj.type=="MESH"], paint



def control(name, location=(0,0,0), parent=None):
    obj=bpy.data.objects.new(name,None)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent=parent
    obj.location=location
    obj.empty_display_size=.20
    return obj


def keep_transform(obj, parent):
    world=obj.matrix_world.copy()
    obj.parent=parent
    obj.matrix_world=world


def car(path):
    import re

    before=set(bpy.context.scene.objects)
    geometry,paint=import_geometry(path)
    root=control("959 | metre-scale placement, nose along -Y")
    body=control("959 | sprung body",parent=root)
    coordinates={"FL":(.754,-1.195,.311),"FR":(-.754,-1.195,.311),
                 "RL":(.767,1.081,.311),"RR":(-.767,1.081,.311)}
    hubs={}
    roll={}
    for name,centre in coordinates.items():
        hubs[name]=control(f"959 | {name} steer and suspension",centre,root)
        roll[name]=control(f"959 | {name} rotation X",parent=hubs[name])
    bpy.context.view_layer.update()
    for obj in geometry:
        m=re.search(r"_(FL|FR|RL|RR)(?:_|$)",obj.name)
        parent=body
        if m:
            side=m[1]
            parent=(hubs if "Caliper" in obj.name else roll)[side]
        keep_transform(obj,parent)

    collection=bpy.data.collections.new("Porsche 959 | Luis Lara · Wire Wheels Club")
    bpy.context.scene.collection.children.link(collection)
    for obj in set(bpy.context.scene.objects)-before:
        if obj.type=="EMPTY" and obj not in (root,body,*hubs.values(),*roll.values()) and not obj.children:
            bpy.data.objects.remove(obj,do_unlink=True)
            continue
        for container in list(obj.users_collection):
            container.objects.unlink(obj)
        collection.objects.link(obj)
    collection.asset_mark()
    collection.asset_data.description="Licensed local asset, authentic 959 bodywork and animation controls."
    collection.asset_data.author="Luis Lara · Wire Wheels Club; materials and controls by YUB"
    root["source_sha256"]="f5341140a690e6cfe64c9b5e06b9ea17172ac5f454c6566136f39caa9b5e608a"
    return collection,root,body,hubs,roll,paint


def export_local():
    """Build an appendable Blender asset on the operator's machine."""

    args=sys.argv[sys.argv.index("--")+1:]
    if len(args)!=2:
        raise SystemExit("Pass <verified FBX path> <local output .blend>")
    source,dest=map(Path,args)
    if dest.suffix!=".blend":
        raise SystemExit("Output must be a local .blend")
    import hashlib
    with source.open("rb") as file:
        digest=hashlib.file_digest(file,"sha256").hexdigest()
    if digest!="f5341140a690e6cfe64c9b5e06b9ea17172ac5f454c6566136f39caa9b5e608a":
        raise SystemExit("The downloaded FBX is a different version.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    car(source.resolve())
    bpy.ops.file.pack_all()
    dest.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()))


if __name__=="__main__":
    export_local()
