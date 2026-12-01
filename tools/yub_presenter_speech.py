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


def baseball_cap(head, original, *, hair=True):
    import bpy
    from mathutils import Vector

    from assets.materials.yub_cinematic import grain, mesh, surface
    from build import ring_mesh, sweep, tube

    cloth = grain(surface("LTN | black cotton twill", (.008, .010, .013), .84,
                          **{"Specular IOR Level": .23}), 260, .16, .0003)
    thread = surface("LTN | charcoal topstitch", (.026, .030, .034), .86)
    white = surface("LTN | ivory embroidery", (.76, .71, .60), .79)

    def attach(obj):
        obj.parent = head
        return obj

    attach(ring_mesh("LTN | six-panel crown", [
        (.091,.098,.090,.004), (.103,.111,.104,.007), (.121,.111,.105,.007),
        (.149,.106,.099,.009), (.174,.093,.088,.012), (.193,.067,.067,.016),
        (.209,.039,.037,.019), (.217,.007,.008,.020), (.218,.003,.004,.020),
    ], cloth))
    for obj in original:
        if not obj.name.startswith(("Swept fringe", "Layered side and nape", "Dark layered crown")):
            continue
        if not hair:
            obj.hide_render = True
            continue
        shader = obj.data.materials[0].node_tree.nodes.get("Principled BSDF")
        shader.inputs["Specular IOR Level"].default_value = .075
        shader.inputs["Roughness"].default_value = .60
        obj.hide_render = obj.name.startswith("Dark layered crown")
        if obj.hide_render:
            continue
        for vert in obj.data.vertices:
            x, y, z = vert.co
            # Keep the sideburns and nape outside the cap. The rest sits inside the
            # crown along the curve above the cap's lower edge.
            tuck = max(0, min(1, (z-.081)/.039))
            inward = .12 + .31*tuck
            vert.co.x = x*(1-inward)
            vert.co.y = .008+(y-.008)*(1-.35*tuck)
            if obj.name.startswith("Swept fringe"):
                front = max(0, min(1, (.087-abs(x))/.047)) * max(0, min(1, (.133-z)/.053))
                vert.co.z = min(.194, z+.030*front)
                vert.co.y += .021*front

    def cord(name, points, width, material):
        points, widths = sweep(points, [width]*len(points))
        return attach(tube(name, points, widths, material, sides=8))

    # The bill has a curved crown edge, a rounded front and a slight transverse bend.
    def bill(u, v):
        span = abs(u)
        x = u * (.091-.004*v)
        y = (-.075+.041*span**2)*(1-v) + (-.183+.099*span**2)*v
        z = (.103-.014*span**1.7)*(1-v) + (.083-.021*span**1.65)*v
        return x, y, z

    across, forwards = 33, 7
    vertices = [bill(2*i/(across-1)-1, j/(forwards-1))
                for j in range(forwards) for i in range(across)]
    faces = [(j*across+i, (j+1)*across+i, (j+1)*across+i+1, j*across+i+1)
             for j in range(forwards-1) for i in range(across-1)]
    visor = attach(mesh("LTN | curved bill", vertices, faces, cloth))
    for face in visor.data.polygons:
        face.use_smooth = True
    solidify = visor.modifiers.new("Fabric-covered bill", "SOLIDIFY")
    solidify.thickness = .0042
    bevel = visor.modifiers.new("Soft binding", "BEVEL")
    bevel.width, bevel.segments = .00135, 3
    for level in (.80,.89,.97):
        seam = [Vector(bill(i/10,level)) + Vector((0,0,.0013)) for i in range(-10,11)]
        cord("LTN | bill topstitch", seam, .00059, thread)

    for sign in (-1,1):
        cord("LTN | side panel seam", [(sign*.083,-.065,.104),(sign*.085,-.067,.151),
              (sign*.064,-.048,.183),(sign*.038,-.015,.207),(0,.020,.219)], .00070, thread)
    button = ring_mesh("LTN | covered crown button", [
        (.215,.005,.005,.020), (.220,.007,.007,.020), (.222,.003,.003,.020),
    ], cloth)
    attach(button)

    letters = bpy.data.curves.new("LTN embroidered wordmark", "FONT")
    letters.body = "LTN"
    letters.font = bpy.data.fonts.load("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf",
                                      check_existing=True)
    letters.align_x = "CENTER"
    letters.align_y = "CENTER"
    letters.size = .052
    letters.space_character = 1.04
    letters.extrude = .00055
    letters.bevel_depth = .00037
    letters.materials.append(white)
    logo = bpy.data.objects.new("LTN | front embroidery", letters)
    bpy.context.collection.objects.link(logo)
    attach(logo)
    logo.location = (0,-.099,.151)
    logo.rotation_euler = (math.radians(84),0,0)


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

    baseball_cap(head, original)
    glasses = next(obj for obj in original if obj.name.startswith("Spectacle bridge"))
    frames = glasses.data.materials[0].node_tree.nodes.get("Principled BSDF")
    frames.inputs["Base Color"].default_value = (.31, .26, .21, 1)
    frames.inputs["Roughness"].default_value = .44
    frames.inputs["Metallic"].default_value = .58

    # Deform the continuous face around the chin without changing the nose or cheeks.
    basis = face.shape_key_add(name="Basis")
    jaw = face.shape_key_add(name="Speech jaw")
    for start, end in zip(basis.data, jaw.data):
        x, y, z = start.co
        amount = max(0, min(1, (-z - .023) / .064))
        amount *= max(0, min(1, -y / .065))
        end.co.z -= .023 * amount
        end.co.y += .003 * amount

    cheeks = face.shape_key_add(name="Smile cheeks")
    for start, end in zip(basis.data, cheeks.data):
        x, y, z = start.co
        rise = math.exp(-((abs(x)-.051)/.029)**2-((z+.016)/.025)**2)
        rise *= max(0, min(1, -y/.065))
        end.co.z += .0072 * rise
        end.co.y -= .004 * rise

    def mouth(name, coordinate, dimensions, material):
        obj = ellipsoid("Speech | " + name, coordinate, dimensions, material)
        obj.parent = head
        return obj

    def smile_shape(obj, strength):
        obj.shape_key_add(name="Basis")
        corners = obj.shape_key_add(name="Friendly expression")
        for vertex in corners.data:
            x, _, z = vertex.co
            vertex.co.z += strength * x*x * (1-.32*abs(z))
        corners.value = .78
        return obj

    cavity = smile_shape(mouth("mouth opening", (0, -.093, -.034), (.029, .008, .016), dark), 1.24)
    upper = smile_shape(mouth("upper lip", (0, -.096, -.029), (.029, .0070, .0032), lip_material), 2.45)
    lower = smile_shape(mouth("lower lip", (0, -.095, -.039), (.027, .0075, .0043), lip_material), 3.00)
    teeth = smile_shape(mouth("upper teeth", (0, -.099, -.038), (.016, .0025, .0027), enamel), .91)
    eyes = sorted((obj for obj in original if obj.name.startswith("Eye")),
                  key=lambda obj: obj.location.x)
    irises = sorted((obj for obj in original if obj.name.startswith("Iris")),
                    key=lambda obj: obj.location.x)
    lids = sorted((obj for obj in original if obj.name.startswith("Upper eyelid")),
                  key=lambda obj: min(vertex.co.x for vertex in obj.data.vertices))
    covers = [mouth("eyelid", (eye.location.x, -.079, .044), (.020, .009, .0066), skin)
              for eye in eyes]
    eye_material = surface("Speech | warm dark iris", (.014, .006, .004), .52)
    eye_material.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .16
    glint_material = surface("Speech | eye catchlight", (.41,.35,.27), .38)
    glints = []
    for iris in irises:
        iris.data.materials[0] = eye_material
        iris.scale.x *= 1.12
        glint = mouth("eye catchlight", (iris.location.x-.0015, -.087, .046), (.00125,.00075,.0010),
                      glint_material)
        glints.append(glint)
    return jaw, cheeks, cavity, upper, lower, teeth, tuple((eye, iris, lid, cover, glint, eye.scale.z, iris.scale.z, cover.scale.z)
                 for eye, iris, lid, cover, glint in zip(eyes, irises, lids, covers, glints))


def act(rig, chain, samples, frame, time, gaze, blink_time):
    jaw, cheeks, cavity, upper, lower, teeth, eyes = rig
    openness, spread, rounding, stress = samples[frame]
    warmth = .75 + .16 * math.sin(time*1.9+.3)
    spread *= 1.01 + .075 * warmth
    jaw.value = openness
    cheeks.value = warmth
    for component in (cavity, upper, lower, teeth):
        component.data.shape_keys.key_blocks[1].value = warmth - .20*rounding
    cavity.scale = (.029 * spread, .008, .016 * (.075 + .94 * openness))
    cavity.location.z = -.033 - .010 * openness
    upper.scale.x = .029 * spread
    upper.location.y = -.096 - .007 * rounding
    upper.location.z = -.031 + .004 * openness
    lower.scale.x = .027 * spread
    lower.location.y = -.095 - .008 * rounding
    lower.location.z = -.037 - .020 * openness
    teeth.scale.x = .016 * spread
    teeth.scale.z = .0027 * max(.0001, min(1, (openness - .18) * 4))
    teeth.hide_render = openness < .24 or rounding > .65

    # Asymmetric gaze, a fast closure and slightly slower reopening.
    delta = (time - blink_time) / (.068 if time < blink_time else .095)
    blink = math.cos(delta * math.pi / 2) ** 2 if abs(delta) < 1 else 0
    for eye, iris, lid, cover, glint, eye_height, iris_height, cover_height in eyes:
        iris.location.x = eye.location.x + .006 * gaze
        iris.location.z = .044 - .0015 * abs(gaze) - .002 * blink
        iris.scale.z = iris_height * max(.12, 1 - blink)
        glint.location.x = iris.location.x - .0015
        glint.location.z = iris.location.z + .0021
        glint.hide_render = blink > .46
        eye.scale.z = eye_height * max(.14, 1 - .93 * blink)
        lid.location.z = -.004 * blink
        cover.hide_render = blink < .28
        cover.scale.z = cover_height * max(.10, blink)
    head = chain["Head"]
    head.rotation_euler.x += .048 * stress + .018 * math.sin(time * 5.2)
    head.rotation_euler.y += .018 * math.sin(time * 3.3)
    for side in (-1, 1):
        brow = chain[f"Brow {side}"]
        brow.location.z += .0028 * warmth + .0036 * stress * (1 + side * .14)
        brow.rotation_euler.y = side * -.065 * warmth
    chain["Spine"].rotation_euler.y += .022 * math.sin(time * 3.1)
    chain["Pelvis"].rotation_euler.y += .010 * math.sin(time * 3.1 + .4)
