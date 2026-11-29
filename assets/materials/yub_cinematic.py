"""Shared Blender stage utilities for YUB's cinematic miniature tests."""

import math

import bpy
from mathutils import Vector


def surface(name, color, roughness=.5, metallic=0, **options):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get("Principled BSDF")
    for key,value in {
        "Base Color":(*color,1), "Roughness":roughness, "Metallic":metallic, **options
    }.items():
        bsdf.inputs[key].default_value=value
    return mat


def grain(mat, scale, strength, distance, dark=None, light=None):
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    shader=nodes.get("Principled BSDF")
    texture=nodes.new("ShaderNodeTexNoise")
    texture.inputs["Scale"].default_value=scale
    texture.inputs["Detail"].default_value=3
    links.new(nodes.new("ShaderNodeTexCoord").outputs["Object"],texture.inputs["Vector"])
    bump=nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=strength
    bump.inputs["Distance"].default_value=distance
    links.new(texture.outputs["Fac"],bump.inputs["Height"])
    links.new(bump.outputs["Normal"],shader.inputs["Normal"])
    if dark is not None:
        ramp=nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position=.26
        ramp.color_ramp.elements[0].color=(*dark,1)
        ramp.color_ramp.elements[1].position=.78
        ramp.color_ramp.elements[1].color=(*light,1)
        links.new(texture.outputs["Fac"],ramp.inputs[0])
        links.new(ramp.outputs["Color"],shader.inputs["Base Color"])
    return mat


def mesh(name, vertices, faces, material):
    geo=bpy.data.meshes.new(name)
    geo.from_pydata(vertices,[],faces)
    geo.update()
    obj=bpy.data.objects.new(name,geo)
    bpy.context.collection.objects.link(obj)
    if material:
        geo.materials.append(material)
    return obj


def soften(obj, amount, segments=2):
    if amount:
        bevel=obj.modifiers.new("Machined edges","BEVEL")
        bevel.width=amount
        bevel.segments=segments
        bevel.affect='EDGES'
        obj.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return obj


def box(name, xyz, dims, mat, bevel=0., rotation=None):
    a,b,c=(d/2 for d in dims)
    pts=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),
         (-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
    obj=mesh(name,pts,[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mat)
    obj.location=xyz
    if rotation is not None:
        obj.rotation_euler=rotation
    return soften(obj,bevel)


def pipe(name,a,b,r,mat,r2=None,vertices=16):
    axis=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=r,radius2=r if r2 is None else r2,
                                   depth=axis.length,location=(Vector(a)+Vector(b))/2)
    obj=bpy.context.object
    obj.name=name
    obj.rotation_euler=axis.to_track_quat("Z","Y").to_euler()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth=len(p.vertices)==4
    return obj


def ellipsoid(name, pos, size, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,location=pos)
    obj=bpy.context.object
    obj.name=name
    obj.scale=size
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth=True
    return obj


def aim(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()


def area(name, location, target, power, color, width, height, spread=180):
    data=bpy.data.lights.new(name,"AREA")
    data.shape="RECTANGLE"
    data.energy=power
    data.color=color
    data.size=width
    data.size_y=height
    data.spread=math.radians(spread)
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.location=location
    aim(obj,target)
    return obj


def quad(name, pos, width, height, mat):
    obj=mesh(name,[(-width/2,-height/2,0),(width/2,-height/2,0),
                   (width/2,height/2,0),(-width/2,height/2,0)],[(0,1,2,3)],mat)
    obj.location=pos
    uv=obj.data.uv_layers.new(name="UVMap")
    for index,value in enumerate(((0,0),(1,0),(1,1),(0,1))):
        uv.data[index].uv=value
    return obj


def imaged(name,path,roughness=.74,paper=(.71,.62,.45)):
    mat=surface(name,paper,roughness)
    nodes=mat.node_tree.nodes
    image=nodes.new("ShaderNodeTexImage")
    image.image=bpy.data.images.load(str(path),check_existing=True)
    mat.node_tree.links.new(image.outputs["Color"],nodes.get("Principled BSDF").inputs["Base Color"])
    return mat


def text(name, value, pos, size, mat, font, rotation=(math.pi/2,0,0)):
    data=bpy.data.curves.new(name,"FONT")
    data.body=value
    data.size=size
    data.space_character=1.16
    data.align_x="CENTER"
    data.align_y="CENTER"
    data.font=font
    data.extrude=.0004
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.location=pos
    obj.rotation_euler=rotation
    obj.data.materials.append(mat)
    return obj


def photographic_material(name, assets, slug, repeat, tint=(1,1,1), normal_strength=.35):
    mat=surface(name,(.13,.13,.13),.45)
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    uv=nodes.new("ShaderNodeTexCoord")
    mapping=nodes.new("ShaderNodeVectorMath")
    mapping.operation="MULTIPLY"
    mapping.inputs[1].default_value=(*repeat,1)
    links.new(uv.outputs["UV"],mapping.inputs[0])
    maps={}
    for channel,color_space in (("color","sRGB"),("normal","Non-Color"),("rough","Non-Color")):
        image=nodes.new("ShaderNodeTexImage")
        image.image=bpy.data.images.load(str(assets/f"{slug}_{channel}.jpg"),check_existing=True)
        image.image.colorspace_settings.name=color_space
        links.new(mapping.outputs[0],image.inputs["Vector"])
        maps[channel]=image.outputs["Color"]
    shader=nodes.get("Principled BSDF")
    multiply=nodes.new("ShaderNodeMixRGB")
    multiply.blend_type="MULTIPLY"
    multiply.inputs[0].default_value=1
    multiply.inputs[2].default_value=(*tint,1)
    links.new(maps["color"],multiply.inputs[1])
    links.new(multiply.outputs["Color"],shader.inputs["Base Color"])
    normal=nodes.new("ShaderNodeNormalMap")
    normal.inputs["Strength"].default_value=normal_strength
    links.new(maps["normal"],normal.inputs["Color"])
    links.new(normal.outputs[0],shader.inputs["Normal"])
    links.new(maps["rough"],shader.inputs["Roughness"])
    return mat
