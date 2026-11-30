"""Viseme controls for the existing YUB head mesh and eye objects."""
import math


# Openness, lip spread and forward rounding for CMU phones.
CLOSED = (.015, .96, .0)
SHAPES = {
    "AA": (.84, 1.00, .0), "AE": (.68, 1.11, .0), "AH": (.60, .98, .0),
    "AO": (.65, .77, .70), "AW": (.76, .83, .55), "AY": (.69, 1.06, .08),
    "EH": (.49, 1.07, .0), "ER": (.35, .89, .30), "EY": (.43, 1.11, .0),
    "IH": (.35, 1.08, .0), "IY": (.31, 1.17, .0), "OW": (.49, .72, .79),
    "OY": (.52, .78, .62), "UH": (.40, .78, .67), "UW": (.31, .66, .90),
    "F": (.17, .95, .04), "V": (.17, .95, .04), "W": (.28, .64, .93),
    "SH": (.34, .82, .46), "CH": (.34, .84, .40), "JH": (.38, .85, .41),
    "S": (.24, 1.10, .0), "Z": (.24, 1.10, .0), "TH": (.28, 1.02, .0),
    "DH": (.28, 1.02, .0), "L": (.40, 1.00, .0), "R": (.30, .86, .35),
    "B": CLOSED, "M": CLOSED, "P": CLOSED, "SIL": CLOSED,
}


def install(chain):
    from assets.materials.yub_cinematic import ellipsoid, surface

    head = chain["Head"]
    original = list(head.children)
    face = next(obj for obj in original if obj.name.startswith("Face | continuous"))
    lip = next(obj for obj in original if obj.name.startswith("Lower lip"))
    seam = next(obj for obj in original if obj.name.startswith("Mouth"))
    seam.hide_render = True
    lip.hide_render = True
    skin = face.data.materials[0]
    lip_material = lip.data.materials[0]
    dark = surface("Speech | interior shadow", (.021, .005, .006), .82)
    enamel = surface("Speech | enamel", (.51, .42, .34), .48)

    # Taper the ends off the eyes and soften the specular streaks on the swept style.
    locks = [obj for obj in original if obj.name.startswith(("Swept fringe", "Layered side and nape"))]
    for obj in locks:
        if obj.name.startswith("Swept fringe"):
            for vert in obj.data.vertices:
                x, y, z = vert.co
                lift = max(0, min(1, (.116-z)/.08)) * max(0, min(1, (.109-abs(x))/.06))
                vert.co.z += .021 * lift
                vert.co.y += .005 * lift
    hair_materials = {obj.data.materials[0] for obj in locks}
    for material in hair_materials:
        for node in material.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                node.inputs["Roughness"].default_value = .58
                node.inputs["Specular IOR Level"].default_value = .29

    # Deform the continuous face around the chin without changing the nose or cheeks.
    basis = face.shape_key_add(name="Basis")
    jaw = face.shape_key_add(name="Speech jaw")
    for start, end in zip(basis.data, jaw.data):
        x, y, z = start.co
        amount = max(0, min(1, (-z - .023) / .064))
        amount *= max(0, min(1, -y / .065))
        end.co.z -= .023 * amount
        end.co.y += .003 * amount

    def mouth(name, coordinate, dimensions, material):
        obj = ellipsoid("Speech | " + name, coordinate, dimensions, material)
        obj.parent = head
        return obj

    cavity = mouth("mouth opening", (0, -.093, -.034), (.029, .008, .016), dark)
    upper = mouth("upper lip", (0, -.096, -.029), (.029, .0070, .0032), lip_material)
    lower = mouth("lower lip", (0, -.095, -.039), (.027, .0075, .0043), lip_material)
    teeth = mouth("upper teeth", (0, -.099, -.037), (.0195, .0025, .0036), enamel)
    eyes = sorted((obj for obj in original if obj.name.startswith("Eye")),
                  key=lambda obj: obj.location.x)
    irises = sorted((obj for obj in original if obj.name.startswith("Iris")),
                    key=lambda obj: obj.location.x)
    lids = sorted((obj for obj in original if obj.name.startswith("Upper eyelid")),
                  key=lambda obj: min(vertex.co.x for vertex in obj.data.vertices))
    covers = [mouth("eyelid", (eye.location.x, -.079, .044), (.020, .009, .0066), skin)
              for eye in eyes]
    return jaw, cavity, upper, lower, teeth, tuple((eye, iris, lid, cover, eye.scale.z, iris.scale.z, cover.scale.z)
                 for eye, iris, lid, cover in zip(eyes, irises, lids, covers))


def act(rig, chain, samples, frame, time, gaze, blink_time):
    jaw, cavity, upper, lower, teeth, eyes = rig
    openness, spread, rounding, stress = samples[frame]
    jaw.value = openness
    cavity.scale = (.029 * spread, .008, .016 * (.075 + .94 * openness))
    cavity.location.z = -.033 - .010 * openness
    upper.scale.x = .029 * spread
    upper.location.y = -.096 - .007 * rounding
    upper.location.z = -.031 + .004 * openness
    lower.scale.x = .027 * spread
    lower.location.y = -.095 - .008 * rounding
    lower.location.z = -.036 - .022 * openness
    teeth.scale.x = .0195 * spread
    teeth.scale.z = .0036 * max(.0001, min(1, (openness - .23) * 4))
    teeth.hide_render = openness < .24 or rounding > .65

    # Asymmetric gaze, a fast closure and slightly slower reopening.
    delta = (time - blink_time) / (.068 if time < blink_time else .095)
    blink = math.cos(delta * math.pi / 2) ** 2 if abs(delta) < 1 else 0
    for eye, iris, lid, cover, eye_height, iris_height, cover_height in eyes:
        iris.location.x = eye.location.x + .006 * gaze
        iris.location.z = .044 - .0015 * abs(gaze) - .002 * blink
        iris.scale.z = iris_height * max(.12, 1 - blink)
        eye.scale.z = eye_height * max(.14, 1 - .93 * blink)
        lid.location.z = -.004 * blink
        cover.hide_render = blink < .28
        cover.scale.z = cover_height * max(.10, blink)
    head = chain["Head"]
    head.rotation_euler.x += .048 * stress + .018 * math.sin(time * 5.2)
    head.rotation_euler.y += .018 * math.sin(time * 3.3)
    for side in (-1, 1):
        chain[f"Brow {side}"].location.z += .004 * stress * (1 + side * .14)
    chain["Spine"].rotation_euler.y += .022 * math.sin(time * 3.1)
    chain["Pelvis"].rotation_euler.y += .010 * math.sin(time * 3.1 + .4)
