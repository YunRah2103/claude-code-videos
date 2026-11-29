"""Approved AgX grade, camera defaults and the warehouse atmospheric layer."""

import bpy

from assets.materials.yub_cinematic import box


def colour_grade(scene):
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=-.91
    scene.world=bpy.data.worlds.new("Steel-blue night ambient")
    scene.world.use_nodes=True
    background=scene.world.node_tree.nodes.get("Background")
    background.inputs[0].default_value=(.18,.25,.40,1)
    background.inputs[1].default_value=.16


def camera(name,lens,aperture):
    data=bpy.data.cameras.new(name)
    data.sensor_fit="HORIZONTAL"
    data.lens=lens
    data.dof.use_dof=True
    data.dof.aperture_fstop=aperture
    data.dof.aperture_blades=8
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    return obj


def warehouse_haze():
    mat=bpy.data.materials.new("Bay atmospheric depth")
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    nodes.remove(nodes.get("Principled BSDF"))
    volume=nodes.new("ShaderNodeVolumeScatter")
    volume.inputs["Color"].default_value=(.57,.68,.83,1)
    volume.inputs["Density"].default_value=.005
    volume.inputs["Anisotropy"].default_value=.30
    mat.node_tree.links.new(volume.outputs["Volume"],nodes.get("Material Output").inputs["Volume"])
    return box("Subtle warehouse haze",(0,6.55,2.54),(9.4,6.8,4.95),mat)


def dusk_world():
    """Muted twilight gradient for the driving set, separate from the bay's ambient."""
    world=bpy.data.worlds.new("Late dusk | blue zenith and warm horizon")
    world.use_nodes=True
    nodes=world.node_tree.nodes
    links=world.node_tree.links
    coords=nodes.new("ShaderNodeTexCoord")
    axes=nodes.new("ShaderNodeSeparateXYZ")
    links.new(coords.outputs["Normal"],axes.inputs[0])
    height=nodes.new("ShaderNodeMath")
    height.operation="ABSOLUTE"
    links.new(axes.outputs["Z"],height.inputs[0])
    ramp=nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position=.006
    ramp.color_ramp.elements[0].color=(.30,.24,.19,1)
    ramp.color_ramp.elements[1].position=.69
    ramp.color_ramp.elements[1].color=(.024,.064,.145,1)
    mid=ramp.color_ramp.elements.new(.18)
    mid.color=(.106,.154,.230,1)
    links.new(height.outputs[0],ramp.inputs["Fac"])
    bg=nodes.get("Background")
    bg.inputs["Strength"].default_value=.65
    links.new(ramp.outputs["Color"],bg.inputs[0])
    return world
