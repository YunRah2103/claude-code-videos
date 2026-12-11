"""V12: refine the actual V11 Blender asset, preserving body, rig and actions."""
import bpy,sys,math
from pathlib import Path
src,dst=map(Path,sys.argv[sys.argv.index("--")+1:])
bpy.ops.wm.open_mainfile(filepath=str(src))
rig=next(o for o in bpy.data.objects if o.type=="ARMATURE")
origin=rig.data.bones["Head"].head_local
def clip(x,a=0,b=1):return max(a,min(b,x))
for o in bpy.data.collections["V11 | Entirely new head"].objects:
    if o.type!="MESH":continue
    name=o.name
    hair=any(k in name.lower() for k in ("hair","sweep","fringe","quiff","wave","curl","sideburn"))
    for v in o.data.vertices:
        x,y,h=v.co-origin
        if hair:
            x*=.88; h=.017+h*1.035; y*=.91
            x*=1-.065*clip((.29-h)/.15)
            h+=.008*clip(x/.15,-1,1)*clip((h-.22)/.1)
        else:
            x*=.91;y*=.92;h=.015+h*1.035
            x*=1-.07*clip((.11-h)/.07)
            if any(k in name for k in ("Silver frame","Glasses bridge","Temple hinge","Temple arm")):
                h+=.004;y-=.008
            if any(k in name for k in ("Sclera","Eye socket","iris","pupil","eye glint","lash line","eyelid")):
                h=.199+(h-.199)*1.12
            if "eyebrow" in name:h+=.005
            if "smile" in name:h+=.003
        v.co=origin+type(origin)((x,y,h))
    o.data.update()
    for mod in o.modifiers:
        if mod.type=="BEVEL":mod.segments=2
colors={"Hair | shadow":(.015,.012,.013),"Hair | base":(.032,.026,.027),"Hair | facet":(.046,.039,.042),"Hair | ridge":(.064,.052,.055),"Warm terracotta skin":(.60,.291,.145),"Warm facial planes":(.54,.245,.111),"Soft ear and lid shadow":(.39,.16,.072),"Nose warm highlight":(.64,.326,.166),"Pale champagne silver":(.78,.75,.71),"Deep brown iris":(.104,.044,.020),"Dark pupil":(.012,.007,.005),"Warm ivory sclera":(.88,.82,.72),"Dark natural eyebrows":(.025,.017,.013)}
for name,rgb in colors.items():
    m=bpy.data.materials.get(name)
    if not m:continue
    m.diffuse_color=(*rgb,1);p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*rgb,1)
    if name.startswith("Hair |"):p.inputs["Roughness"].default_value=.59
    if name=="Pale champagne silver":p.inputs["Metallic"].default_value=.48;p.inputs["Roughness"].default_value=.24
    if "skin" in name.lower() or name in ("Warm facial planes","Nose warm highlight"):p.inputs["Roughness"].default_value=.64
    if name=="Deep brown iris":p.inputs["Roughness"].default_value=.35
# Subtle fabric microtexture, retaining the original atlas and its branding.
for name in ("Woven cotton and cap","Black denim"):
    m=bpy.data.materials.get(name)
    if not m or not m.use_nodes:continue
    nodes=m.node_tree.nodes;links=m.node_tree.links;p=nodes.get("Principled BSDF")
    noise=nodes.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=165;noise.inputs["Detail"].default_value=2
    bump=nodes.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.18;bump.inputs["Distance"].default_value=.0007
    links.new(noise.outputs["Fac"],bump.inputs["Height"]);links.new(bump.outputs["Normal"],p.inputs["Normal"])
bpy.context.scene["Version"]="V12 reference refinement: actual editable head/body geometry"
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
