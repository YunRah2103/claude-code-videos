"""Built-in cabin geometry for the Veyron exterior export."""
from math import cos, pi, sin, tau


from assets.materials.yub_cinematic import box, ellipsoid, grain, mesh, pipe, surface


def cushion(name, x, sections, material):
    """Loft horizontal elliptical sections with progressively shaped bolsters."""
    steps = 32
    vertices = [(x + width * cos(i * tau / steps), y + depth * sin(i * tau / steps), z)
                for y, z, width, depth in sections for i in range(steps)]
    faces = [tuple(reversed(range(steps)))]
    for section in range(len(sections) - 1):
        start = section * steps
        for i in range(steps):
            a, b = start + i, start + (i + 1) % steps
            faces.append((a, b, b + steps, a + steps))
    faces.append(tuple(range(len(vertices) - steps, len(vertices))))
    obj = mesh(name, vertices, faces, material)
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    obj.modifiers.new("Upholstery contour", "SUBSURF").levels = 2
    return obj


def ring(name, centre, radius, tube, material):
    x, y, z = centre
    steps, sides = 64, 12
    vertices = [(x + (radius + tube * cos(j * tau / sides)) * cos(i * tau / steps),
                 y + tube * sin(j * tau / sides),
                 z + (radius + tube * cos(j * tau / sides)) * sin(i * tau / steps))
                for i in range(steps) for j in range(sides)]
    faces = [(i * sides + j, i * sides + (j + 1) % sides,
              ((i + 1) % steps) * sides + (j + 1) % sides, ((i + 1) % steps) * sides + j)
             for i in range(steps) for j in range(sides)]
    obj = mesh(name, vertices, faces, material)
    for face in obj.data.polygons:
        face.use_smooth = True


def add_cabin(leather, alloy):
    charcoal = grain(surface("Veyron | charcoal dash leather", (.030, .023, .023), .47,
                             **{"Sheen Weight": .14}), 295, .18, .00028)
    carpet = grain(surface("Veyron | dark cabin carpet", (.024, .020, .017), .85),
                   230, .35, .0007)
    face = surface("Veyron | instruments charcoal", (.018, .019, .021), .49)
    marking = surface("Veyron | warm dial markings", (.60, .53, .42), .45)
    red = surface("Veyron | gauge vermilion", (.45, .014, .008), .40)
    box("Veyron | cockpit floor", (0, -.17, .334), (1.25, 1.32, .072), carpet, .025)
    box("Veyron | rear seat bulkhead", (0, .452, .56), (1.20, .095, .50), charcoal, .047)
    box("Veyron | dash fascia", (0, -.838, .638), (1.22, .27, .245), leather, .078)
    box("Veyron | leather dash crown", (0, -.875, .766), (1.18, .29, .081), charcoal, .040)
    box("Veyron | driver knee panel", (.34, -.845, .53), (.50, .23, .13), charcoal, .036)
    for x, width in ((.28, .070), (.405, .047)):
        pipe("Veyron | pedal lever", (x, -.955, .52), (x, -.902, .413), .007, alloy)
        box("Veyron | aluminium pedal", (x, -.902, .412), (width, .014, .073),
            alloy, .006, (-.25, 0, 0))
        for z in (.394, .415, .436):
            box("Veyron | pedal rubber insert", (x, -.889, z), (width * .73, .007, .005), face, .002)
    box("Veyron | centre tunnel", (0, -.19, .49), (.225, 1.12, .225), leather, .055)
    box("Veyron | brushed waterfall console", (0, -.680, .657),
        (.186, .046, .265), alloy, .021, (.47, 0, 0))
    box("Veyron | shifter surround", (0, -.382, .608), (.156, .33, .025), alloy, .015)
    box("Veyron | gated selector slot", (0, -.374, .622), (.044, .138, .006), face, .002)
    pipe("Veyron | selector stem", (0, -.395, .611), (0, -.407, .674), .012, alloy)
    ellipsoid("Veyron | leather selector grip", (0, -.408, .684), (.043, .024, .019), charcoal)
    for i in range(3):
        y, z = -.640 + i * .014, .726 - i * .038
        pipe("Veyron | console control", (0, y - .004, z), (0, y + .007, z),
             .013 - i * .001, charcoal, vertices=32)
        for x in (-.049, .049):
            box("Veyron | console switches", (x, y, z), (.028, .011, .011), charcoal, .004)
    for x in (-.52, -.116, .116, .52):
        pipe("Veyron | vent bezel", (x, -.702, .733), (x, -.691, .733), .030, alloy, vertices=40)
        pipe("Veyron | vent", (x, -.692, .733), (x, -.687, .733), .023, face, vertices=32)
        for z in (.724, .733, .742):
            box("Veyron | vent vane", (x, -.684, z), (.034, .004, .0025), alloy)

    for x in (-.330, .330):
        cushion("Veyron | leather squab", x, (
            (.090, .371, .135, .174), (.075, .393, .190, .224),
            (.062, .440, .201, .240), (.055, .477, .189, .222),
            (.047, .492, .156, .191)), leather)
        cushion("Veyron | leather seatback", x, (
            (.155, .430, .140, .081), (.187, .470, .186, .082),
            (.238, .605, .178, .074), (.281, .718, .166, .065),
            (.308, .780, .130, .056), (.314, .795, .088, .042)), leather)
        cushion("Veyron | integrated headrest", x, (
            (.302, .722, .084, .055), (.311, .755, .097, .061),
            (.329, .832, .101, .065), (.338, .875, .090, .060),
            (.339, .890, .057, .041)), leather)
        for sign in (-1, 1):
            bolster = x + sign * .143
            ellipsoid("Veyron | lumbar bolster", (bolster, .192, .575), (.049, .079, .141), leather)
            ellipsoid("Veyron | seat side bolster", (bolster, .054, .476), (.048, .205, .039), leather)

    box("Veyron | instrument binnacle", (.33, -.725, .754), (.337, .154, .120), charcoal, .055)
    for n, (x, radius, z) in enumerate(((.213, .027, .748), (.260, .035, .756),
                                       (.330, .048, .765), (.400, .035, .756),
                                       (.447, .027, .748))):
        pipe("Veyron | polished dial bezel", (x, -.650, z), (x, -.643, z), radius, alloy, vertices=64)
        pipe("Veyron | analogue dial", (x, -.643, z), (x, -.641, z), radius * .9, face, vertices=48)
        for tick in range(13):
            angle = pi * (.18 + tick * .137)
            a = (x + radius * .66 * cos(angle), -.640, z + radius * .66 * sin(angle))
            b = (x + radius * .80 * cos(angle), -.640, z + radius * .80 * sin(angle))
            pipe("Veyron | instrument graduation", a, b, .00062, marking, vertices=5)
        pipe("Veyron | instrument pointer", (x, -.638, z),
             (x - (.55 + n * .04) * radius, -.638, z + radius * .29),
             .0011, red, r2=.0004, vertices=8)

    centre = (.33, -.487, .734)
    pipe("Veyron | steering column", (.33, -.752, .645), centre, .040, charcoal)
    ring("Veyron | leather steering rim", centre, .147, .015, charcoal)
    for angle in (0, pi, 1.5 * pi):
        end = (.33 + .138 * cos(angle), -.488, .734 + .138 * sin(angle))
        pipe("Veyron | steering spoke insert", centre, end, .020, alloy, r2=.012, vertices=32)
    ellipsoid("Veyron | stitched wheel boss", (.33, -.474, .727), (.064, .028, .043), charcoal)
    ellipsoid("Veyron | wheel boss insert", (.33, -.446, .736), (.013, .0025, .013), alloy)
