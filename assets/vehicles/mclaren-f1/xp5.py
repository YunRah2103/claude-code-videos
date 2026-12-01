"""Apply the reusable XP5 paint configuration to a private production master."""
import bpy


def configure():
    paint = bpy.data.materials.get('F1 | magnesium silver metallic')
    if paint is None:
        raise ValueError('Load the Wire Wheels Club production master before XP5 configuration.')
    green = paint.copy()
    green.name = 'F1 | XP5 dark metallic green'
    shader = green.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (.012, .058, .037, 1)
    shader.inputs['Metallic'].default_value = .78
    shader.inputs['Roughness'].default_value = .25
    shader.inputs['Coat Weight'].default_value = .36
    shader.inputs['Coat Roughness'].default_value = .14
    for obj in bpy.context.scene.objects:
        if obj.type == 'MESH':
            for slot in obj.material_slots:
                if slot.material == paint:
                    slot.material = green
    return green
