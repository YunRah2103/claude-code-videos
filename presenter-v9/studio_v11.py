import bpy,sys,math
from mathutils import Vector
from pathlib import Path
src,out=map(Path,sys.argv[sys.argv.index("--")+1:])
bpy.ops.wm.open_mainfile(filepath=str(src))
s=bpy.context.scene
s.render.engine="CYCLES";s.cycles.samples=40;s.cycles.use_denoising=True
s.world.use_nodes=True
s.world.node_tree.nodes["Background"].inputs["Color"].default_value=(.16,.18,.21,1)
s.world.node_tree.nodes["Background"].inputs["Strength"].default_value=.30
def track(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat("-Z","Y").to_euler()
def area(n,loc,power,col,size):
 d=bpy.data.lights.new(n,"AREA");d.energy=power;d.color=col;d.shape="DISK";d.size=size
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=loc;track(o,(0,0,1.43))
area("Warm key",(1.6,2.1,2.8),210,(1,.83,.68),1.4)
area("Soft fill",(-1.8,2.5,2.2),85,(.85,.91,1),1.7)
area("Amber rim",(1.2,-1.6,2.6),300,(1,.65,.35),1.1)
bpy.ops.mesh.primitive_plane_add(size=200)
floor=bpy.context.object
m=bpy.data.materials.new("Studio slate");m.diffuse_color=(.055,.061,.073,1);floor.data.materials.append(m)
cam=bpy.data.objects.new("Camera",bpy.data.cameras.new("Camera"));s.collection.objects.link(cam);s.camera=cam;cam.data.type="ORTHO"
out.mkdir(parents=True,exist_ok=True)
for name,loc,focus,scale,res in [
("V11-portrait",(1.1,3.4,1.83),(0,0,1.46),.73,(800,900)),
("V11-front",(0,3.8,1.55),(0,0,1.53),.60,(800,800)),
("V11-full",(1.1,4.2,1.5),(0,0,.88),1.94,(720,1000)),
("V11-side",(3.6,0,1.64),(0,0,1.51),.68,(700,800))]:
 cam.location=loc;track(cam,focus);cam.data.ortho_scale=scale
 s.render.resolution_x,s.render.resolution_y=res;s.render.resolution_percentage=100
 s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
