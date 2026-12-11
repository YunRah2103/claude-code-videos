"""Rebuild the entire presenter head from independently authored Blender meshes.
Usage: python rebuild_head.py -- input.blend output.blend
The V9 body/armature/actions are retained. No previous head vertices or face texture are reused.
"""
import bpy, bmesh, sys, math
from mathutils import Vector
from pathlib import Path
src, dst = map(Path, sys.argv[sys.argv.index("--")+1:])
bpy.ops.wm.open_mainfile(filepath=str(src))
rig=next(o for o in bpy.data.objects if o.type=="ARMATURE")
head=rig.data.bones["Head"]
origin=head.head_local.copy()
body=next(o for o in bpy.data.objects if o.type=="MESH" and o.parent==rig)
idx=body.vertex_groups["Head"].index
bm=bmesh.new(); bm.from_mesh(body.data)
layer=bm.verts.layers.deform.active
bmesh.ops.delete(bm,geom=[v for v in bm.verts if layer and idx in v[layer] and v[layer][idx]>.5],context="VERTS")
bm.to_mesh(body.data);bm.free();body.data.update()
col=bpy.data.collections.new("V11 | Entirely new head");bpy.context.scene.collection.children.link(col)
def mat(name, rgb, rough=.72, metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Roughness"].default_value=rough;p.inputs["Metallic"].default_value=metal
    return m
skin=mat("Warm terracotta skin",(.49,.229,.121))
skinshade=mat("Soft ear and lid shadow",(.34,.13,.061))
skinlight=mat("Nose warm highlight",(.54,.267,.139))
skinmid=mat("Warm facial planes",(.45,.196,.096))
lip=mat("Natural smile crease",(.092,.026,.014))
white=mat("Warm ivory sclera",(.82,.76,.65),.59)
iris=mat("Deep brown iris",(.087,.036,.015),.48)
pupil=mat("Dark pupil",(.014,.008,.005),.42)
gleam=mat("Eye catchlight",(.94,.92,.84),.35)
brow=mat("Dark natural eyebrows",(.021,.013,.010),.88)
hairm=[mat("Hair | "+n,c,.76) for n,c in [("shadow",(.014,.011,.011)),("base",(.025,.020,.019)),("facet",(.034,.027,.025)),("ridge",(.048,.037,.031))]]
rim=mat("Pale champagne silver",(.61,.54,.46),.24,.65)
temple=mat("Dark glasses temples",(.11,.09,.073),.36,.5)
def world(p):
    return origin+Vector((-p[0],p[1],p[2]))
def mesh(name, verts, faces, materials, inds=None, bevel=0):
    m=bpy.data.meshes.new(name);m.from_pydata([world(p) for p in verts],[],faces);m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
    o=bpy.data.objects.new(name,m);col.objects.link(o)
    for ma in materials: m.materials.append(ma)
    if inds:
        for p,i in zip(m.polygons,inds):p.material_index=i
    o.parent=rig
    vg=o.vertex_groups.new(name="Head");vg.add(list(range(len(m.vertices))),1,"REPLACE")
    arm=o.modifiers.new("Rigid head joint","ARMATURE");arm.object=rig
    if bevel:
        b=o.modifiers.new("Tiny edge highlight","BEVEL");b.width=bevel;b.segments=1;b.limit_method="ANGLE"
    return o
def poly(name, points, y, depth, material, bevel=0):
    n=len(points);v=[(x,yy,z) for yy in (y-depth,y) for x,z in points]
    f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name,v,f,[material],bevel=bevel)
def box(name,x,y,z,w,d,h,m,bevel=0):
    return poly(name,[(x-w/2,z-h/2),(x+w/2,z-h/2),(x+w/2,z+h/2),(x-w/2,z+h/2)],y+d/2,d,m,bevel)
def ring(w,front,back,c,z):
    return [(-w+c,front,z),(w-c,front,z),(w,front-c,z),(w,back+c,z),(w-c,back,z),(-w+c,back,z),(-w,back+c,z),(-w,front-c,z)]
def shell(name,rings,mats,bevel=0):
    n=len(rings[0]);v=sum(rings,[])
    f=[tuple(range(n-1,-1,-1))]
    ids=[0]
    for j in range(len(rings)-1):
        for i in range(n):
            f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i));ids.append(0)
    f.append(tuple(range((len(rings)-1)*n,len(rings)*n)));ids.append(0)
    return mesh(name,v,f,mats,ids,bevel)
# Broad, almost-square, subtly chamfered head with one uninterrupted front plane.
# The short bottom corner chamfers and cheek plane are based on the supplied portrait.
shell("NEW skull and jaw",[
    ring(.122,.127,-.104,.020,.038),
    ring(.139,.146,-.116,.014,.048),
    ring(.147,.146,-.122,.012,.075),
    ring(.148,.146,-.125,.012,.260),
    ring(.142,.146,-.122,.016,.303),
    ring(.119,.122,-.100,.022,.325)
],[skin],.0018)
# Ears: visible blocky stepped silhouette, with a recessed inner patch.
for s in (-1,1):
    def flip(p):return [(s*x,z) for x,z in p]
    poly("Stepped ear",flip([(.134,.099),(.158,.099),(.174,.113),(.178,.152),(.167,.171),(.142,.172)]),.071,.060,skin,.0015)
    poly("Inner ear inset",flip([(.152,.116),(.166,.122),(.169,.151),(.159,.155),(.151,.146)]),.073,.002,skinshade)
    poly("Ear ridge",flip([(.151,.126),(.158,.128),(.160,.144),(.152,.144)]),.074,.002,skinmid)
# Eyes: narrow rectangular aperture, layered in geometric relief. Dark top lid and
# large rectangular brown iris, no circular or floating cartoon pupils.
for s in (-1,1):
    cx=s*.073
    def eyepts(arr):return [(cx+x,z) for x,z in arr]
    poly("Eye socket",eyepts([(-.045,.170),(.045,.170),(.043,.204),(-.041,.208)]),.1478,.002,skinshade,.0008)
    poly("Sclera",eyepts([(-.040,.174),(.040,.174),(.039,.201),(-.039,.204)]),.149,.0016,white)
    # Consistent gaze slightly off-centre; iris spans almost the whole opening vertically.
    ix=cx+.003
    box("Rectangular brown iris",ix,.150,.188,.035,.0018,.027,iris,.0004)
    box("Rectangular pupil",ix+.001,.1512,.188,.019,.0016,.027,pupil)
    box("Main eye glint",ix-.006,.1525,.197,.006,.001,.006,gleam)
    box("Secondary eye glint",ix+.008,.1525,.180,.0025,.001,.003,gleam)
    poly("Upper lash line",eyepts([(-.043,.201),(.043,.198),(.043,.204),(-.038,.209)]),.153,.003,brow,.0006)
    poly("Lower eyelid",eyepts([(-.042,.171),(.041,.171),(.041,.174),(-.039,.175)]),.150,.0018,skinmid)
    # Thick, low, slightly asymmetric brows: a flat wedge with a gently raised outer end.
    pts=[(-.045,.226),(-.039,.238),(-.010,.242),(.027,.237),(.047,.230),(.046,.221),(.018,.224),(-.020,.228)]
    if s>0:pts=[(-x,z-.002) for x,z in pts]
    poly("Sculpted eyebrow",eyepts(pts),.152,.006,brow,.0015)
# Small angular nose, subtle protrusion and shallow underside.
mesh("Small faceted nose",[(-.013,.145,.193),(.013,.145,.193),(-.019,.146,.151),(.019,.146,.151),(-.011,.165,.151),(.011,.165,.151),(-.014,.164,.143),(.014,.164,.143)],[(0,1,5,4),(0,4,6,2),(1,3,7,5),(4,5,7,6),(2,6,7,3),(0,2,3,1)],[skin,skinlight,skinmid],[0,0,0,1,2,0],.0009)
# Smile is a slim, continuous angular curve, not a deep caricature cut.
smile=[(-.043,.106),(-.028,.101),(-.009,.098),(.011,.098),(.032,.101),(.045,.105)]
def stroke(name,pts,width,y,material,depth=.002):
    for k,(a,b) in enumerate(zip(pts,pts[1:])):
        dx=b[0]-a[0];dz=b[1]-a[1];l=math.hypot(dx,dz);nx=-dz/l*width/2;nz=dx/l*width/2
        poly(name+str(k),[(a[0]+nx,a[1]+nz),(b[0]+nx,b[1]+nz),(b[0]-nx,b[1]-nz),(a[0]-nx,a[1]-nz)],y,depth,material,.0004)
stroke("Quiet confident smile",smile,.0028,.1485,lip)
# Glasses are modeled from the thin octagonal perimeter, matching the reference.
for s in (-1,1):
    cx=s*.072;w=.062;h=.039;z=.189
    pts=[(cx-w+.007,z-h),(cx+w-.006,z-h),(cx+w,z-h+.007),(cx+w,z+h-.006),(cx+w-.006,z+h),(cx-w+.007,z+h),(cx-w,z+h-.006),(cx-w,z-h+.007)]
    stroke("Silver frame",pts+[pts[0]],.0040,.176,rim,.0044)
    box("Temple hinge",s*.137,.171,.198,.011,.009,.009,rim,.001)
    box("Temple arm",s*.141,.111,.198,.005,.114,.006,temple,.001)
stroke("Glasses bridge",[(-.011,.195),(0,.197),(.011,.195)],.0041,.177,rim,.004)
# Independent hair shell: compact crown, hairline and nape, no old hair is used.
shell("Hair crown foundation",[
 ring(.151,.086,-.129,.027,.263),ring(.165,.107,-.139,.024,.304),
 ring(.157,.093,-.136,.028,.339),ring(.122,.067,-.100,.028,.367)
],[hairm[0]],.002)
shell("Hair nape foundation",[
 ring(.119,.006,-.121,.015,.074),ring(.15,.041,-.144,.020,.126),
 ring(.160,.072,-.141,.018,.206),ring(.160,.093,-.139,.019,.294)
],[hairm[0]],.001)
# One connected mesh per flowing lock: a continuous eight-sided ribbon with a
# raised central ridge, controlled bends and tapered curled ends (not stacked slabs).
def lock(name, path, widths, thickness, tone=1):
    p=[Vector(v) for v in path];verts=[];n=8
    for j,v in enumerate(p):
        tangent=(p[min(j+1,len(p)-1)]-p[max(j-1,0)]).normalized()
        radial=Vector((v.x,v.y,(v.z-.24)*.8))
        radial-=tangent*radial.dot(tangent)
        if radial.length<.001:radial=Vector((0,1,0))
        out=radial.normalized();across=tangent.cross(out).normalized()
        w=widths[j]/2;t=thickness*(.62 if j==len(p)-1 else 1)
        section=[(-w*.76,-t*.40),(w*.76,-t*.40),(w,-t*.16),(w*.84,t*.18),(w*.39,t*.56),(-w*.39,t*.56),(-w*.84,t*.18),(-w,-t*.16)]
        verts.extend([tuple(v+across*a+out*b) for a,b in section])
    faces=[tuple(range(n-1,-1,-1))];inds=[0]
    for j in range(len(p)-1):
        for i in range(n):
            faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
            inds.append([0,0,tone,min(3,tone+1),min(3,tone+1),tone,1,0][i])
    faces.append(tuple(range((len(p)-1)*n,len(p)*n)));inds.append(tone)
    return mesh(name,verts,faces,hairm,inds,.0014)
# The image-left sweep is visibly heavier, with individual S-curved locks.
# Each list is an independently modeled 3D centreline in reference-screen coordinates.
frontlocks=[
("Crown swept back",[(-.015,.032,.353),(-.058,.054,.380),(-.107,.061,.373),(-.151,.070,.348),(-.176,.068,.316)],[.068,.074,.072,.055,.024],.036,2),
("High parted quiff",[(.048,.085,.350),(.012,.104,.379),(-.039,.116,.383),(-.085,.133,.365),(-.118,.151,.328)],[.065,.071,.073,.059,.027],.038,1),
("Primary flowing fringe",[(.035,.125,.338),(-.012,.152,.352),(-.050,.176,.335),(-.085,.193,.292),(-.133,.196,.260),(-.184,.171,.244),(-.218,.137,.256)],[.064,.074,.071,.063,.063,.048,.019],.040,1),
("Left upper wave",[(-.028,.102,.344),(-.089,.122,.347),(-.132,.153,.315),(-.176,.158,.294),(-.224,.130,.295)],[.065,.070,.066,.057,.024],.039,2),
("Left temple wave",[(-.087,.118,.309),(-.137,.151,.274),(-.178,.156,.246),(-.221,.120,.245),(-.236,.097,.258)],[.060,.065,.060,.044,.019],.037,1),
("Left lower curl",[(-.140,.107,.270),(-.183,.128,.235),(-.206,.107,.205),(-.226,.068,.202),(-.235,.057,.219)],[.056,.059,.055,.044,.018],.038,1),
("Temple sideburn",[(-.139,.108,.241),(-.148,.113,.195),(-.153,.094,.156)],[.047,.039,.019],.032,1),
("Left lower side", [(-.157,.028,.250),(-.185,.069,.210),(-.184,.052,.171),(-.166,.012,.151)],[.060,.061,.048,.020],.036,1),
("Right part high",[(.028,.063,.355),(.075,.076,.378),(.123,.089,.357),(.160,.111,.320),(.174,.117,.286)],[.058,.065,.066,.054,.020],.037,2),
("Right falling fringe",[(.037,.128,.344),(.080,.158,.345),(.103,.183,.309),(.123,.194,.258),(.152,.181,.230),(.185,.148,.226)],[.056,.064,.065,.057,.043,.018],.038,1),
("Right outward wave",[(.085,.102,.349),(.131,.127,.339),(.163,.150,.306),(.182,.154,.264),(.210,.125,.252)],[.060,.068,.060,.050,.019],.037,2),
("Right lower curl",[(.144,.085,.280),(.174,.128,.248),(.184,.126,.212),(.205,.088,.202),(.215,.063,.215)],[.055,.058,.055,.044,.017],.037,1),
("Right sideburn",[(.141,.105,.223),(.151,.103,.188),(.148,.077,.155)],[.039,.034,.016],.030,0)]
for n,p,w,t,c in frontlocks:lock(n,p,w,t,c)
# Crown-to-nape locks are sculpted around sides and back with the same continuous topology.
for k in range(9):
    a=math.radians(78+k*26)
    for row in range(2):
        z=.322-row*.098
        def polar(r,ang,h):return (math.sin(ang)*r,math.cos(ang)*r-.023,h)
        points=[polar(.103,a-.22,z+.043),polar(.158,a-.11,z+.014),polar(.179,a+.06,z-.032),polar(.174,a+.22,z-.065),polar(.148,a+.30,z-.077)]
        lock("Nape sweep %02d-%d"%(k,row),points,[.063,.068,.067,.052,.022],.033,1+(k%3==0))
# Keep the neutral pose and all original body animation data.
scene=bpy.context.scene
scene["Head rebuild"]="V11: original skull, face paint, eyebrows, eyewear and hair deleted; new individually modeled geometry."
scene["Reference fidelity"]="Single-view reference: rear and hidden dimensions inferred."
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
