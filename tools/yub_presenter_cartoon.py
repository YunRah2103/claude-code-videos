"""A matte, hairless face for the YUB host, animated from the same speech cues."""
import math

from tools.yub_presenter_speech import baseball_cap

MOUTH_POINTS = 25


def install(chain):
    from assets.materials.yub_cinematic import ellipsoid, mesh, surface

    head = chain["Head"]
    originals = list(head.children)
    baseball_cap(head, originals, hair=False)

    # Keep the recognisable head outline and glasses. Build the features with flat colours.
    skin = surface("Cartoon | warm matte clay", (.33,.153,.083), .89,
                   **{"Specular IOR Level": .12})
    ink = surface("Cartoon | espresso features", (.017,.009,.006), .83,
                  **{"Specular IOR Level": .12})
    glint = surface("Cartoon | eye accent", (.44,.34,.24), .85)
    for obj in originals:
        if obj.name.startswith(("Eye", "Iris", "Upper eyelid", "Nostril", "Ear fold",
                                "Mouth", "Lower lip")):
            obj.hide_render = True
        elif obj.name.startswith(("Face | continuous", "Ear")):
            obj.data.materials[0] = skin
        elif obj.name.startswith("Spectacle"):
            shader = obj.data.materials[0].node_tree.nodes["Principled BSDF"]
            shader.inputs["Roughness"].default_value = .55
            shader.inputs["Metallic"].default_value = .38

    def feature(name, xyz, axes, material):
        obj = ellipsoid("Cartoon | "+name, xyz, axes, material)
        obj.parent = head
        return obj

    eyes = []
    for side in (-1, 1):
        x = .033*side
        eye = feature("oval eye", (x,-.085,.045), (.0079,.0040,.0104), ink)
        accent = feature("eye accent", (x-.002,-.089,.048), (.0016,.0007,.0016), glint)
        eyes.append((eye, accent, x))
    teeth_free_smile = mesh(
        "Cartoon | smile", [(0,0,0)]*(2*MOUTH_POINTS),
        [(i,i+1,MOUTH_POINTS+i+1,MOUTH_POINTS+i) for i in range(MOUTH_POINTS-1)],
        ink,
    )
    teeth_free_smile.parent = head
    return teeth_free_smile, eyes


def act(rig, chain, samples, frame, time, gaze, blink_time):
    smile, eyes = rig
    openness, spread, rounding, stress = samples[frame]
    width = .0245 * (.85 + .17*spread - .12*rounding)
    for i in range(MOUTH_POINTS):
        u = 2*i/(MOUTH_POINTS-1)-1
        x = u*width
        # Match the surface of the original stylised head as the mouth opens.
        y = -.095 + .0085*u*u
        z = -.030 + .0095*u*u*(1-.55*rounding)
        thickness = max(0, 1-u*u)**.63
        smile.data.vertices[i].co = (x,y,z + thickness*(.00095+.0028*openness))
        smile.data.vertices[i+MOUTH_POINTS].co = (x,y,z - thickness*(.00155+.013*openness))
    smile.data.update()

    delta = (time-blink_time)/(.077 if time<blink_time else .094)
    blink = math.cos(delta*math.pi/2)**2 if abs(delta)<1 else 0
    for eye, accent, x in eyes:
        eye.location.x = x + .0042*gaze
        eye.scale.z = .0104*(1-.88*blink)
        accent.location.x = eye.location.x-.002
        accent.hide_render = blink>.37
    head = chain["Head"]
    head.rotation_euler.x += .037*stress + .013*math.sin(time*5.0)
    head.rotation_euler.y += .014*math.sin(time*3.3)
