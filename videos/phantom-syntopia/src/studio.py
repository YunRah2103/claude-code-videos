"""Small instanced renderer for the stylised 3D studio and cabin."""

import math
import os

import moderngl
import numpy as np

# Prevent software OpenGL from oversubscribing shared render workers.
os.environ.setdefault("LP_NUM_THREADS", "4")

VERTEX = """
#version 330
uniform mat4 camera;
in vec3 vertex;
in vec3 normal;
in vec4 c0, c1, c2, c3, colour, finish;
out vec3 pos, nrm, local;
flat out vec4 tint, surface;
void main() {
    mat4 model = mat4(c0, c1, c2, c3);
    vec4 p = model * vec4(vertex, 1);
    pos = p.xyz;
    nrm = mat3(c0.xyz / dot(c0.xyz,c0.xyz), c1.xyz / dot(c1.xyz,c1.xyz),
               c2.xyz / dot(c2.xyz,c2.xyz)) * normal;
    local = vertex;
    tint = colour;
    surface = finish;
    gl_Position = camera * p;
}
"""
FRAGMENT = """
#version 330
uniform vec3 eye;
uniform vec3 ambient;
uniform vec3 key;
uniform vec3 fill;
uniform vec3 fog;
uniform float haze;
in vec3 pos, nrm, local;
flat in vec4 tint, surface;
out vec4 out_colour;
float hash(vec3 p) {
    p = fract(p * .1031);
    p += dot(p, p.yzx + 33.33);
    return fract((p.x+p.y)*p.z);
}
void main() {
    vec3 n = normalize(nrm);
    vec3 v = normalize(eye-pos);
    vec3 l = normalize(vec3(-.64,-.50,.74));
    vec3 l2 = normalize(vec3(.58,.6,.55));
    vec3 l3 = normalize(vec3(.75,-.40,.1));
    float metal = surface.x, rough = surface.y;
    float diff = max(dot(n,l),0.);
    float rim = max(dot(n,l2),0.);
    float face = max(dot(n,l3),0.);
    vec3 refl = reflect(-v,n);
    float fs = pow(1.-max(dot(n,v),0.), 3.2);
    float sheen = (1.-rough) * (.16 + metal*.63);
    float strip1 = exp(-pow((refl.z-.53)*6.,2.)) * smoothstep(-.65,.5,-refl.y);
    float strip2 = exp(-pow((refl.x+.51)*7.,2.)) * smoothstep(-.8,.1,refl.z);
    float strip3 = exp(-pow((refl.z+.18)*24.,2.)) * .36;
    float gloss = strip1*.61 + strip2*.52 + strip3;
    float spot = pow(max(dot(normalize(v+l),n),0.),mix(105.,12.,rough));
    vec3 base = pow(tint.rgb, vec3(1.72));
    if (surface.z > .5 && surface.z < 1.5) {
        vec3 grain = pos*170.;
        base *= .85 + .25*hash(floor(grain));
    } else if (surface.z > 1.5 && surface.z < 2.5) {
        float weave = sin((pos.x+pos.y*.45)*315.)*sin((pos.y-pos.z*.12)*480.);
        base *= .96 + .045*weave + .034*hash(floor(pos*240.));
    } else if (surface.z > 2.5 && surface.z < 3.5) {
        base += mix(vec3(.025,.008,.071),vec3(.006,.074,.083),smoothstep(-.1,.8,refl.x)) * (.36 + fs);
    } else if (surface.z > 3.5) {
        float weave = sin((pos.x+pos.y)*350.);
        base *= .92 + .075*weave;
        base += vec3(.055,.045,.088)*fs;
    }
    float bounce = .37+.07*n.z;
    vec3 lit = base * (ambient*bounce + diff*key*.73 + rim*fill*.66 + face*.21);
    lit += (gloss + .43*spot + .12*fs) * sheen * mix(vec3(.67,.75,.86),base+.25,metal*.60);
    lit += base * surface.w;
    lit = mix(lit, fog*fog, 1.-exp(-length(eye-pos)*haze));
    lit = pow(max(lit,vec3(0.)),vec3(1./1.72));
    out_colour = vec4(lit,tint.a);
}
"""
BACKGROUND_VERTEX = """
#version 330
out vec2 uv;
void main() {
    vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
    uv = p;
    gl_Position = vec4(2.*p-1.,0.,1.);
}
"""
BACKGROUND_FRAGMENT = """
#version 330
uniform vec3 fog;
uniform vec3 fill;
in vec2 uv;
out vec4 out_colour;
void main() {
    vec2 p = (uv - vec2(.47,.48))*vec2(1.15,1.);
    float i = exp(-dot(p,p)*5.);
    vec3 c = fog*(.50+.50*i)+fill*.07*i;
    out_colour = vec4(c,1);
}
"""
STARS_VERTEX = """
#version 330
uniform mat4 camera;
uniform float now;
uniform float wavefront;
uniform float height;
in vec3 xyz;
in vec4 data;
out vec3 light;
out float ray;
void main() {
    gl_Position = camera * vec4(xyz,1.);
    float pulse = .84+.16*sin(data.y+now*2.);
    float on = mix(1.,smoothstep(data.x-.10,data.x+.10,wavefront),data.w);
    float depth = max(.75,gl_Position.w);
    float area = clamp(data.z / sqrt(depth),5.5,31.) * height/1080.;
    gl_PointSize = area;
    light = mix(vec3(.77,.83,1.18),vec3(1.17,1.07,.86),fract(data.y*3.58)) * on * pulse;
    ray = step(14.,area*1080./height);
}
"""
STARS_FRAGMENT = """
#version 330
in vec3 light;
in float ray;
out vec4 out_colour;
void main() {
    vec2 p = abs(gl_PointCoord-.5)*2.;
    float d = dot(p,p);
    float glow = exp(-d*5.)*.21 + exp(-d*17.)*1.05;
    float crossLight = exp(-min(p.x,p.y)*33.-max(p.x,p.y)*5.)*.28*ray;
    out_colour = vec4(light*(glow+crossLight),1.);
}
"""


def rgb(hex_colour):
    return tuple(int(hex_colour[i:i+2], 16) / 255 for i in (0, 2, 4))


def unit(vector):
    value = np.asarray(vector, dtype=np.float32)
    return value / np.linalg.norm(value)


def norm(a, b, c):
    return unit(np.cross(np.subtract(b, a), np.subtract(c, a)))


def view(eye, target, fov, aspect, roll):
    z = unit(np.subtract(eye, target))
    x = unit(np.cross((0, 0, 1), z))
    y = np.cross(z, x)
    axes = np.asarray([x * math.cos(roll) + y * math.sin(roll),
                       y * math.cos(roll) - x * math.sin(roll), z])
    camera = np.eye(4, dtype=np.float32)
    camera[:3, :3] = axes
    camera[:3, 3] = -axes @ eye
    f = 1 / math.tan(math.radians(fov / 2))
    depth = np.array([[f/aspect, 0, 0, 0], [0, f, 0, 0],
                      [0, 0, -1.001, -.045], [0, 0, -1, 0]], dtype=np.float32)
    return (depth @ camera).T.copy()


def rotation(x=0, y=0, z=0):
    a, b, c = (math.cos(v) for v in (x, y, z))
    d, e, f = (math.sin(v) for v in (x, y, z))
    return np.array(((c*b, c*e*d-f*a, c*e*a+f*d),
                     (f*b, f*e*d+c*a, f*e*a-c*d),
                     (-e, b*d, b*a)), dtype=np.float32)


def ease(a, b, t):
    x = min(1., max(0., (t - a) / (b - a)))
    return x*x*(3-2*x)


def lerp(a, b, t):
    return np.asarray(a) + (np.asarray(b)-a)*t


def triangle(points, vertices, smooth=None):
    normal = norm(*points) if smooth is None else None
    vertices.extend((*p, *(normal if smooth is None else smooth[i]))
                    for i, p in enumerate(points))


def quad(points, vertices, normals=None):
    for ids in ((0, 1, 2), (0, 2, 3)):
        triangle([points[i] for i in ids], vertices,
                 None if normals is None else [normals[i] for i in ids])


def box_data(bevel, steps):
    vertices = []
    if bevel:
        u = sorted({-.5, -.5+bevel, .5-bevel, .5,
                    *(-.5+bevel*i/steps for i in range(1,steps)),
                    *(.5-bevel*i/steps for i in range(1,steps))})
    else:
        u = [-.5,.5]
    for axis in range(3):
        x, y = (axis + 1) % 3, (axis + 2) % 3
        for side in (-1,1):
            def point(a, b):
                p = np.zeros(3)
                p[axis], p[x], p[y] = side*.5, a, b
                if not bevel:
                    n = np.zeros(3)
                    n[axis] = side
                    return p, n
                centre = p.clip(-.5+bevel, .5-bevel)
                n = unit(p-centre)
                return centre+n*bevel, n
            for a,b in zip(u,u[1:]):
                for c,d in zip(u,u[1:]):
                    pp = [point(a,c),point(b,c),point(b,d),point(a,d)]
                    if side < 0:
                        pp.reverse()
                    quad([p for p,n in pp], vertices,[n for p,n in pp])
    return vertices


def sphere_data(segments, rings, smooth):
    vertices = []
    def p(i,j):
        latitude = math.pi*j/rings
        longitude = math.tau*i/segments
        return np.array((math.cos(longitude)*math.sin(latitude),
                         math.sin(longitude)*math.sin(latitude),math.cos(latitude)))
    for j in range(rings):
        for i in range(segments):
            a,b,c,d = p(i,j),p(i,j+1),p(i+1,j+1),p(i+1,j)
            for points, valid in (((a,b,c), j != rings-1), ((a,c,d), j != 0)):
                if valid:
                    triangle(points, vertices, points if smooth else None)
    return vertices


def cylinder_data(n, taper=1.):
    vertices = []
    for i in range(n):
        a,b = math.tau*i/n,math.tau*(i+1)/n
        x,y = (math.cos(a),math.sin(a)),(math.cos(b),math.sin(b))
        p,q,r,s = ((*x,-.5),(*y,-.5),(y[0]*taper,y[1]*taper,.5),(x[0]*taper,x[1]*taper,.5))
        quad((p,q,r,s),vertices,((*x,0),(*y,0),(*y,0),(*x,0)))
        triangle((p,(0,0,-.5),q),vertices)
        triangle((r,(0,0,.5),s),vertices)
    return vertices


class Studio:
    def __init__(self, width, height):
        self.width, self.height = width, height
        self.ctx = ctx = moderngl.create_standalone_context(backend="egl")
        self.buffer = ctx.simple_framebuffer((width,height), components=4)
        self.buffer.use()
        self.material = ctx.program(vertex_shader=VERTEX, fragment_shader=FRAGMENT)
        self.bg = ctx.program(vertex_shader=BACKGROUND_VERTEX, fragment_shader=BACKGROUND_FRAGMENT)
        self.bg_vao = ctx.vertex_array(self.bg, [])
        self.star = ctx.program(vertex_shader=STARS_VERTEX, fragment_shader=STARS_FRAGMENT)
        self.shapes = {}
        self.batches = {}
        self.star_batches = []
        for name, data in (
            ("cube", box_data(0,1)), ("box", box_data(.085,2)),
            ("soft", box_data(.23,2)), ("orb", sphere_data(16,10,True)),
            ("facet", sphere_data(10,7,False)), ("cyl", cylinder_data(20)),
            ("rod", cylinder_data(8)), ("cone", cylinder_data(12,.12))):
            self.mesh(name, data)

    def mesh(self, name, data):
        vbo = self.ctx.buffer(np.asarray(data, dtype="f4").tobytes())
        instances = self.ctx.buffer(reserve=38400, dynamic=True)
        vao = self.ctx.vertex_array(self.material, [
            (vbo, "3f 3f", "vertex", "normal"),
            (instances, "4f 4f 4f 4f 4f 4f/i", "c0", "c1", "c2", "c3", "colour", "finish")])
        self.shapes[name] = (instances, vao, len(data))

    def obj(self, model, centre, scale, colour, finish=(0.,.61,0.,0.), rot=None):
        if isinstance(colour, str):
            colour = rgb(colour)
        if len(colour) == 3:
            colour = (*colour,1.)
        if rot is None:
            sx,sy,sz = scale
            world = (sx,0,0,0, 0,sy,0,0, 0,0,sz,0,*centre,1)
        else:
            a,b,c = (rot * scale).T
            world = (*a,0,*b,0,*c,0,*centre,1)
        self.batches.setdefault(model,[]).append((*world,*colour,*finish))

    def bar(self, start, end, radius, colour, finish=(0.,.58,0.,0.), model="rod"):
        a,b = np.asarray(start),np.asarray(end)
        z = b-a
        distance = np.linalg.norm(z)
        if distance < .0001:
            return
        z /= distance
        x = unit(np.cross((0,0,1) if abs(z[2]) < .9 else (0,1,0),z))
        y = np.cross(z,x)
        self.obj(model,(a+b)/2,(radius,radius,distance),colour,finish,np.stack((x,y,z),axis=1))

    def line(self, points, radius, colour, finish=(0.,.58,0.,0.)):
        for a,b in zip(points,points[1:]):
            self.bar(a,b,radius,colour,finish)

    def stars(self, vertices, wave=2.):
        self.star_batches.append((vertices, wave))

    def point_cloud(self, data):
        buf = self.ctx.buffer(np.asarray(data,dtype="f4").tobytes())
        return self.ctx.vertex_array(self.star, [(buf, "3f 4f","xyz","data")])

    def draw(self, eye, target, t, palette, fov=44, roll=0):
        ctx = self.ctx
        fog, ambient, key, fill, haze = palette
        self.buffer.use()
        self.buffer.clear()
        ctx.disable(moderngl.DEPTH_TEST | moderngl.BLEND)
        self.bg["fog"].value = rgb(fog)
        self.bg["fill"].value = rgb(fill)
        self.bg_vao.render(vertices=3)
        ctx.enable(moderngl.DEPTH_TEST)
        proj = view(eye, target, fov, self.width/self.height, roll).tobytes()
        p = self.material
        p["camera"].write(proj)
        p["eye"].value = tuple(eye)
        p["fog"].value = rgb(fog)
        p["ambient"].value = rgb(ambient)
        p["key"].value = rgb(key)
        p["fill"].value = rgb(fill)
        p["haze"].value = haze
        for model, batch in self.batches.items():
            instances, vao, count = self.shapes[model]
            data = np.asarray(batch,dtype="f4").tobytes()
            if len(data) > instances.size:
                instances.orphan(len(data))
            instances.write(data)
            vao.render(vertices=count, instances=len(batch))
        self.batches.clear()
        ctx.depth_mask = False
        ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE)
        ctx.blend_func = (moderngl.ONE,moderngl.ONE)
        self.star["camera"].write(proj)
        self.star["height"].value = self.height
        self.star["now"].value = t
        for vao, wave in self.star_batches:
            self.star["wavefront"].value = wave
            vao.render(moderngl.POINTS)
        self.star_batches.clear()
        ctx.depth_mask = True
        return self.buffer.read(components=3, alignment=1)
