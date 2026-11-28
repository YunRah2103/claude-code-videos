"""Vehicle finishes and contact lighting for the shared Yub renderer."""
import studio

PAINT = (.65,.15,5.,0.)
TINTED_GLASS = (.56,.12,7.,0.)
CARBON = (.30,.24,8.,0.)
TIRE = (0.,.75,0.,0.)
FLOOR = (.20,.34,6.,0.)
METAL = (.87,.24,0.,0.)
SOFT_LIGHT = (0.,.32,0.,.95)

FRAGMENT = studio.FRAGMENT.replace(
    "uniform float haze;",
    "uniform float haze;\nuniform vec4 contact_a;\nuniform vec4 contact_b;\nuniform vec4 contact_c;",
).replace(
    "if (surface.z > .5 && surface.z < 1.5)",
    """if (surface.z > 4.5) {
        float east = exp(-pow((refl.x+.43)*6.,2.)) * smoothstep(-.64,.15,refl.z);
        float strip = exp(-pow((refl.z-.54)*7.,2.)) * (.25+.75*smoothstep(-.70,.2,-refl.y));
        float broad = exp(-pow((refl.z-.82)*2.6,2.)) * .24;
        float ribbon = exp(-pow((refl.z-.03)*21.,2.)) * .18;
        float softbox = strip*.63 + east*.44 + broad + ribbon;
        if (surface.z < 5.5) {
            float up = smoothstep(-.35,.85,n.z);
            float keyGloss = pow(max(dot(normalize(v+l),n),0.),68.);
            vec3 body = base * (.36 + up*.46 + diff*.43 + face*.26 + rim*.20);
            vec3 blueFlop = vec3(.007,.025,.083) * (.22 + up*.29 + fs*.46);
            vec3 reflection = vec3(.52,.68,.94)*(softbox + .25*keyGloss);
            vec3 result = body + blueFlop + reflection*(.46+.51*fs);
            result += vec3(.015,.065,.115)*fs;
            out_colour = vec4(pow(result,vec3(1./1.94)),1.);
            return;
        }
        if (surface.z < 6.5) {
            vec2 p = pos.xy;
            vec2 qa=(p-contact_a.xy)/max(contact_a.zw,vec2(.015));
            vec2 qb=(p-contact_b.xy)/max(contact_b.zw,vec2(.015));
            vec2 qc=(p-contact_c.xy)/max(contact_c.zw,vec2(.015));
            float a=exp(-dot(qa*qa,qa*qa)*1.28);
            float b=exp(-dot(qb,qb)*1.7);
            float c=exp(-dot(qc,qc)*1.7);
            float shadow = clamp(a*.66+b*.57+c*.57,0.,.83);
            float pool=exp(-dot(p-vec2(-1.3,-1.6),p-vec2(-1.3,-1.6))*.038);
            vec3 concrete=base*(.65+pool*.63);
            concrete += vec3(.029,.037,.047)*pool;
            concrete *= (1.-shadow);
            out_colour=vec4(pow(concrete,vec3(1./1.85)),1.);
            return;
        }
        if (surface.z < 7.5) {
            vec3 glass=base*(.55+diff*.31)+vec3(.030,.057,.088)*(n.z+.26);
            glass += vec3(.44,.61,.74)*(softbox*.27+fs*.14);
            out_colour=vec4(pow(max(glass,vec3(.001)),vec3(1./1.85)),1.);
            return;
        }
        float warp=cos((pos.x+pos.y*.8)*223.)*cos((pos.z-pos.y*.82)*255.);
        base *= .89+.065*warp;
    } else if (surface.z > .5 && surface.z < 1.5)""",
).replace(
    ".37+.07*n.z", ".52+.11*n.z",
).replace(
    "diff*key*.73 + rim*fill*.66 + face*.21", "diff*key*.79 + rim*fill*.71 + face*.27",
)


class Stage(studio.Studio):
    def __init__(self, width, height):
        original = studio.FRAGMENT
        try:
            studio.FRAGMENT = FRAGMENT
            super().__init__(width, height)
        finally:
            studio.FRAGMENT = original

    def contacts(self, *positions):
        for name, values in zip(("contact_a", "contact_b", "contact_c"),
                                (*positions, *((30,30,.01,.01),)*(3-len(positions)))):
            self.material[name].value = values
