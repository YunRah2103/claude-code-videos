"""Render the generated native Blender character, without altering its neutral rig."""
import bpy
from pathlib import Path
from mathutils import Vector
import sys
model, output = map(Path, sys.argv[sys.argv.index("--")+1:])
bpy.ops.wm.open_mainfile(filepath=str(model))
s=bpy.context.scene
s.render.engine="CYCLES"
s.cycles.samples=24
s.cycles.use_denoising=True
s.render.resolution_x=640
s.render.resolution_y=880
s.render.resolution_percentage=100
s.world.use_nodes=True
s.world.node_tree.nodes["Background"].inputs["Color"].default_value=(.14,.17,.21,1)
s.world.node_tree.nodes["Background"].inputs["Strength"].default_value=.35
def track(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat("-Z","Y").to_euler()
def area(name,loc,energy,color,size):
    data=bpy.data.lights.new(name,"AREA");data.energy=energy;data.color=color;data.shape="DISK";data.size=size
    o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=loc;track(o,(0,0,1.15))
area("Warm key",(-2,2.5,3.2),260,(1,.81,.66),2.2)
area("Soft fill",(2.0,2.0,2.3),125,(.77,.86,1),2.1)
area("Rim",(1.4,-1.8,2.8),280,(1,.73,.50),1.6)
bpy.ops.mesh.primitive_plane_add(size=200)
floor=bpy.context.object;floor.name="Preview floor"
mat=bpy.data.materials.new("Studio floor");mat.diffuse_color=(.055,.065,.08,1);floor.data.materials.append(mat)
cam=bpy.data.objects.new("Studio camera",bpy.data.cameras.new("Studio camera"));s.collection.objects.link(cam);s.camera=cam
cam.data.type="ORTHO"
output.mkdir(parents=True,exist_ok=True)
for name,loc,focus,scale in [("Blender-portrait",(-1.0,3.2,1.72),(0,0,1.40),.93),("Blender-full-body",(-.8,4,1.5),(0,0,.88),2.0)]:
    cam.location=loc;track(cam,focus);cam.data.ortho_scale=scale
    s.render.filepath=str(output/(name+".png"));bpy.ops.render.render(write_still=True)
