"""Revision B proving ground: varied instanced woodland and a period engineering bay.
All additional geometry is authored here. Asphalt uses the existing pinned CC0 maps.
"""
import math
import random
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from assets.materials.yub_cinematic import box, grain, surface, pipe, area, mesh, quad, photographic_material, ellipsoid
from importlib.util import spec_from_file_location, module_from_spec
spec=spec_from_file_location('original_track',Path(__file__).with_name('stage.py'))
original=module_from_spec(spec);spec.loader.exec_module(original)


def tree_prototype(seed,bark,foliage,conifer):
    rng=random.Random(seed)
    verts=[];faces=[];indices=[]
    def branch(a,b,r,tip):
        a,b=Vector(a),Vector(b);direction=(b-a).normalized()
        u=direction.cross(Vector((0,1,0))).normalized();v=direction.cross(u)
        n=len(verts)
        for p,radius in ((a,r),(b,tip)):
            for i in range(7):
                point=p+radius*(u*math.cos(i*math.tau/7)+v*math.sin(i*math.tau/7))
                verts.append(tuple(point))
        for i in range(7):faces.append((n+i,n+(i+1)%7,n+(i+1)%7+7,n+i+7));indices.append(0)
    def leaf_cloud(c,r,count):
        for _ in range(count):
            p=Vector(c)+Vector((rng.gauss(0,r*.5),rng.gauss(0,r*.5),rng.gauss(0,r*.3)))
            theta=rng.random()*math.tau;tilt=rng.uniform(-.6,.6)
            size=rng.uniform(.09,.22) if conifer else rng.uniform(.06,.14)
            u=Vector((math.cos(theta),math.sin(theta),tilt))*size
            v=Vector((-math.sin(theta),math.cos(theta),.4))*size*.55
            n=len(verts);verts.extend([tuple(p-u),tuple(p+v),tuple(p+u),tuple(p-v)])
            faces.append((n,n+1,n+2,n+3));indices.append(rng.randint(1,len(foliage)))
    height=rng.uniform(12,17);branch((0,0,0),(.2,-.12,height),.23,.025)
    if conifer:
        for tier in range(14):
            z=height*(.18+tier*.055);radius=height*(.26-tier*.017)
            for k in range(7):
                angle=k*math.tau/7+tier*1.72+rng.uniform(-.2,.2)
                end=(math.cos(angle)*radius,math.sin(angle)*radius,z-.45)
                branch((0,0,z),end,.05*(1-tier/17),.007)
                for j in range(5):
                    frac=.22+j*.19;c=Vector(end)*frac+Vector((0,0,z))*(1-frac)
                    leaf_cloud(c,max(.2,radius*.21),55)
    else:
        for i in range(27):
            angle=i*2.399+rng.uniform(-.3,.3);z=rng.uniform(height*.32,height*.88)
            reach=rng.uniform(1.7,3.8)*math.sin(z/height*math.pi)
            end=(math.cos(angle)*reach,math.sin(angle)*reach,z+rng.uniform(.4,2.4))
            branch((.1,0,z-1.6),end,.065,.008)
            for j in range(5):
                twig=Vector(end)+Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.4,.8)))
                branch(end,twig,.014,.002)
                # Early spring: irregular, open crowns rather than solid green blobs.
                leaf_cloud(twig,.7,95)
    obj=mesh('Woodland prototype '+str(seed),verts,faces,None)
    obj.data.materials.append(bark)
    for mat in foliage:obj.data.materials.append(mat)
    for poly,idx in zip(obj.data.polygons,indices):poly.material_index=idx;poly.use_smooth=idx==0
    obj.hide_render=True;obj.hide_viewport=True
    return obj


def build(length=650):
    rng=random.Random(31031998)
    cache=Path('out/asset-cache')
    if (cache/'asphalt_track_color.jpg').exists():
        asphalt=photographic_material('RevB | photographed road aggregate',cache,'asphalt_track',(3,length/4),(.48,.50,.50),.35)
    else:
        asphalt=grain(surface('RevB | varied fine asphalt',(.075,.078,.073),.87),160,.25,.0015,(.025,.028,.027),(.11,.12,.115))
    quad('Continuous photographed road',(0,-length/2,-.005),13,length,asphalt)
    shoulder=grain(surface('RevB | compacted verge',(.13,.12,.08),.94),11,.45,.014,(.075,.069,.049),(.20,.19,.13))
    grass=grain(surface('RevB | patchy early spring ground',(.11,.13,.06),.96),.55,.55,.09,(.035,.051,.022),(.19,.21,.10))
    box('Woodland floor',(0,-length/2,-.23),(220,length,.4),grass)
    quad('Shoulder aggregate',(0,-length/2,-.012),17,length,shoulder)
    white=grain(surface('RevB | worn road paint',(.56,.56,.47),.87),160,.35,.0008)
    rail=grain(surface('RevB | galvanized rail',(.32,.35,.36),.35,.8),120,.12,.001)
    for side in (-1,1):
        box('Weathered edge stripe',(side*5.7,-length/2,.001),(.13,length,.003),white)
        for z,w in ((.52,.07),(.61,.12),(.70,.07)):
            box('W-beam rail',(side*7.3,-length/2,z),(w,length,.065),rail)
        for y in range(22,-length,-4):
            box('Steel rail post',(side*7.3,y,.36),(.11,.12,.72),rail)
    for y in range(23,-length,-12):
        for x in (-2,2):box('Worn lane dash',(x,y,.001),(.12,4,.003),white)
    bark=grain(surface('RevB | textured bark',(.11,.085,.055),.95),12,.35,.025,(.027,.023,.016),(.14,.11,.075))
    foliage=[]
    for i in range(6):
        f=surface('RevB | woodland leaf '+str(i),(.026+i*.008,.055+i*.012,.019+i*.004),.82)
        shader=f.node_tree.nodes.get('Principled BSDF');shader.inputs['Subsurface Weight'].default_value=.035
        foliage.append(f)
    prototypes=[tree_prototype(1998+i,bark,foliage,i<5) for i in range(9)]
    # Poisson-like random spacing, mixed species and deliberately broken edges.
    for side in (-1,1):
        for i in range(290):
            x=side*(rng.uniform(12,32) if i<180 else rng.uniform(32,88));y=rng.uniform(-length+10,30)
            if abs(x)<20 and math.sin(y*.043+side*2)>.65:continue
            proto=rng.choice(prototypes)
            obj=bpy.data.objects.new('Mixed woodland',proto.data);bpy.context.collection.objects.link(obj)
            obj.location=(x,y,-.02);s=rng.uniform(.65,1.3);obj.scale=(s*rng.uniform(.8,1.15),s,s*rng.uniform(.85,1.14))
            obj.rotation_euler.z=rng.random()*math.tau
    blade_mats=[surface('RevB | verge grass '+str(i),(.08+i*.018,.10+i*.019,.035+i*.006),.96) for i in range(4)]
    verts=[];faces=[]
    for i in range(14000):
        side=rng.choice((-1,1));x=side*rng.uniform(8.7,19);y=rng.uniform(-length,30)
        h=rng.uniform(.055,.4);w=rng.uniform(.01,.026);n=len(verts)
        verts.extend([(x-w,y,0),(x+w,y,0),(x+rng.uniform(-.12,.12),y+.08,h)])
        faces.append((n,n+1,n+2))
    obj=mesh('Irregular verge grasses',verts,faces,None)
    for mat in blade_mats:obj.data.materials.append(mat)
    for poly in obj.data.polygons:poly.material_index=rng.randrange(4)
    patch=surface('RevB | repaired tarmac',(.038,.041,.039),.93)
    # Local repairs stay away from the hero car; no repeating noise decals.
    for i in range(30):
        x=rng.choice((-1,1))*rng.uniform(3.2,5.4);y=rng.uniform(-length,25)
        quad('Road surface repair',(x,y,-.003),rng.uniform(.1,.45),rng.uniform(.3,1.5),patch)


def label(words,loc,size,mat,rot=(math.pi/2,0,0)):
    data=bpy.data.curves.new('Period engineering label','FONT');data.body=words;data.size=size;data.align_x='CENTER'
    obj=bpy.data.objects.new(words,data);bpy.context.collection.objects.link(obj);obj.location=loc;obj.rotation_euler=rot;data.materials.append(mat)
    return obj


def workshop(path,crew_factory):
    rigs=original.workshop(path,crew_factory)
    navy=surface('RevB | slate cotton workwear',(.065,.085,.10),.87)
    ink=surface('RevB | printed engineering notes',(.045,.065,.055),.89)
    paper=surface('RevB | drawing paper',(.72,.72,.62),.93)
    red=surface('RevB | tool chest enamel',(.24,.027,.02),.39,.25)
    steel=surface('RevB | brushed tool steel',(.32,.35,.35),.29,.88)
    cream=surface('RevB | period equipment casing',(.36,.36,.28),.62)
    rubber=surface('RevB | rubber hose',(.014,.017,.016),.71)
    skin=grain(surface('RevB | engineer skin',(.38,.23,.15),.62),155,.10,.0002)
    hair=grain(surface('RevB | short engineer hair',(.027,.019,.013),.83),90,.40,.003)
    trousers=surface('RevB | charcoal work trousers',(.024,.031,.034),.91)
    boots=surface('RevB | leather work shoes',(.013,.015,.016),.63)
    def attach(obj,rig,bone='head'):
        bpy.context.view_layer.update();world=obj.matrix_world.copy()
        obj.parent=rig;obj.parent_type='BONE';obj.parent_bone=bone
        obj.matrix_world=world
    for number,rig in enumerate(rigs):
        rig.animation_data_clear()
        for child in list(rig.children_recursive):
            if child.type!='MESH':continue
            bodymat=grain(surface('RevB | cotton engineer shirt '+str(number),(.10,.125,.14) if number else (.20,.19,.16),.86),190,.15,.0005)
            child.data.materials.clear()
            for mat in (bodymat,trousers,boots,skin):child.data.materials.append(mat)
            groups={g.index:g.name for g in child.vertex_groups}
            head_groups={g.index for g in child.vertex_groups if g.name in ('head','eye_L','eye_R','jaw')}
            dead={v.index for v in child.data.vertices if sum(g.weight for g in v.groups if g.group in head_groups)>.45}
            bm=bmesh.new();bm.from_mesh(child.data);bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm,geom=[bm.verts[i] for i in dead],context='VERTS')
            bm.to_mesh(child.data);bm.free()
            for poly in child.data.polygons:
                v=[child.data.vertices[i] for i in poly.vertices]
                dominant=[groups[max(p.groups,key=lambda g:g.weight).group] if p.groups else '' for p in v]
                z=sum(p.co.z for p in v)/len(v)
                if any(name.startswith(('foot','toe')) for name in dominant):poly.material_index=2
                elif any(name.startswith(('hand','index','middle','ring','pinky','thumb')) for name in dominant):poly.material_index=3
                elif z<.97:poly.material_index=1
        center=rig.matrix_world@rig.pose.bones['head'].head+Vector((0,0,.065))
        head=ellipsoid('Engineer head; framed from rear',center,(.091,.102,.127),skin);attach(head,rig)
        top=ellipsoid('Short cropped hair',center+Vector((0,0,.060)),(.094,.105,.083),hair);attach(top,rig)
        side=rig.matrix_world.to_quaternion()@Vector((1,0,0))
        for sign in (-1,1):
            ear=ellipsoid('Engineer ear',center+side*(sign*.09)-Vector((0,0,.012)),(.018,.021,.033),skin);attach(ear,rig)
        pocket_pos=rig.parent.matrix_world@Vector((.11,-.115,1.27))
        pocket=box('Stitched cotton chest pocket',pocket_pos,(.105,.012,.12),bodymat,.006)
        pocket.rotation_euler.z=rig.parent.rotation_euler.z;attach(pocket,rig,'chest')
    cache=Path('out/asset-cache')
    if (cache/'floor_color.jpg').exists():
        concrete=photographic_material('RevB | worn concrete bay',cache,'floor',(3,5),(.7,.74,.72),.24)
        quad('Worn engineering floor',(0,0,-.018),17,23,concrete)
    for x in (-4.2,-2.8,1.5):
        box('Rolling tool chest',(x,-3.8,.55),(1,.6,1),red,.025)
        for z in (.27,.44,.61,.78):
            box('Drawer separation',(x,-3.488,z),(.91,.009,.012),rubber)
            box('Drawer handle',(x,-3.47,z+.06),(.42,.035,.025),steel,.008)
        for dx in (-.38,.38):
            for dy in (-.22,.22):pipe('Trolley caster',(x+dx,-3.8+dy,.06),(x+dx,-3.8+dy,.15),.065,rubber)
    for x in (-5.8,5.9):
        for z in (.6,1.4,2.2):box('Equipment shelving',(x,-3.9,z),(1.6,.8,.055),steel)
        for dx in (-.75,.75):box('Shelf upright',(x+dx,-3.9,1.2),(.045,.7,2.4),steel)
        for i in range(5):box('Labelled parts box',(x-.6+i*.29,-3.9,1.61),(.25,.5,.34),cream,.009)
    for y in (-3.9,-1.7,3.8):
        box('Ceiling fluorescent housing',(-1,y,4.7),(4.5,.18,.12),cream)
        area('Practical warm fluorescent',(-1,y,4.61),(0,y,0),450,(1,.94,.8),4.3,.12)
    # A beige CRT diagnostic terminal and analog meter, appropriate to 1998.
    box('CRT diagnostic cabinet',(3.7,1.06,1.22),(.40,.35,.36),cream,.025)
    screen=surface('RevB | CRT phosphor',(.021,.055,.033),.34,**{'Emission Color':(.02,.16,.065,1),'Emission Strength':.7})
    box('CRT dark screen',(3.7,.876,1.22),(.32,.009,.24),screen,.012)
    label('ENGINE DATA',(3.7,.867,1.28),.028,paper)
    label('RPM  8300',(3.7,.866,1.20),.034,paper)
    for i in range(5):box('CRT ventilation slot',(3.904,1+i*.025,1.25),(.002,.012,.16),rubber)
    for y in (.70,.88):
        box('Test worksheet',(2.72,y,.961),(.30,.19,.002),paper)
        for j in range(5):box('Worksheet rows',(2.72,y-.07+j*.03,.963),(.23,.002,.001),ink)
    # Open tool roll, spanners and an attached diagnostics lead.
    box('Engine service trolley top',(-1.6,1.22,.94),(.65,.75,.045),steel,.015)
    for dx in (-.27,.27):
        for dy in (-.31,.31):box('Engine trolley leg',(-1.6+dx,1.22+dy,.47),(.03,.03,.90),steel)
    box('Engine trolley lower tray',(-1.6,1.22,.20),(.64,.74,.03),steel)
    box('Fabric tool mat',(-1.6,1.22,.97),(.42,.6,.015),navy)
    for i in range(5):pipe('Bench spanner',(2.6+i*.07,1.18,.972),(2.6+i*.07,1.38,.972),.008,steel)
    for i in range(7):pipe('Diagnostic cable',(2.7-i*.42,1.4,.96-i*.05),(2.28-i*.42,1.4,.91-i*.05),.012,rubber)
    label('XP5  /  ENGINEERING',(0,-5.875,3.75),.26,ink)
    label('POWERTRAIN DEVELOPMENT',(0,-5.874,3.32),.14,ink)
    for x in (-5.3,5.7):
        pipe('Air line',(x,-5.7,.3),(x,-5.7,3.3),.028,steel)
        pipe('Air line header',(x,-5.7,3.3),(0,-5.7,3.3),.025,steel)
    # Wall chart: run columns and measured curves, no modern flat panels.
    box('Test chart board',(-3.2,-5.72,2.6),(1.5,.03,1.1),paper)
    label('XP5  TEST PROGRAMME',(-3.2,-5.695,2.97),.075,ink)
    for i in range(8):box('Test chart rule',(-3.2,-5.69,2.22+i*.08),(1.25,.003,.004),ink)
    area('Workshop window key',(-4.3,2.7,3.4),(0,.7,.7),1000,(.86,.94,1),4.5,2.8)
    return rigs


def animate_engineers(rigs,local,frame):
    # Hand positions remain IK constrained at the engine and terminal, with small
    # purposeful taps and inspections instead of a sliding idle/walk loop.
    for i,rig in enumerate(rigs):
        name=rig.name
        for side in ('L','R'):
            target=bpy.data.objects.get(name+' '+side+' control')
            if target:
                if 'rest' not in target:target['rest']=tuple(target.location)
                target.location=Vector(target['rest'])
                target.location.z+=.012*math.sin(local*(7 if i else 3)+(0 if side=='L' else 1.1))
                target.keyframe_insert('location',frame=frame)


def restyle_driver(rig):
    """The period run used a helmet with casual clothes; keep the existing pose rig."""
    shirt=grain(surface('RevB | Wallace blue shirt',(.055,.105,.17),.84),180,.13,.0003)
    jeans=grain(surface('RevB | Wallace blue denim',(.035,.060,.095),.91),240,.15,.0005)
    leather=surface('RevB | Wallace brown shoes',(.095,.052,.025),.59)
    for child in rig.children_recursive:
        if child.type!='MESH':continue
        base=len(child.data.materials)
        for mat in (shirt,jeans,leather):child.data.materials.append(mat)
        names={g.index:g.name for g in child.vertex_groups}
        for poly in child.data.polygons:
            verts=[child.data.vertices[i] for i in poly.vertices]
            groups=[names[max(v.groups,key=lambda g:g.weight).group] if v.groups else '' for v in verts]
            if any(name.startswith(('foot','toe')) for name in groups):poly.material_index=base+2
            elif all(name.startswith(('hips','thigh','calf')) for name in groups):poly.material_index=base+1
            elif all(name.startswith(('spine','chest','shoulder','upperarm','forearm')) for name in groups):poly.material_index=base
