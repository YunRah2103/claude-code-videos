"""V9 reference-driven changes; run beside the original V8 presenter.hpp."""
from pathlib import Path
p = Path(__file__).with_name('presenter.hpp')
s = p.read_text()
if 'V9 reference geometry' in s:
    raise SystemExit('V9 already applied')
changes = {
    'constexpr float headScale=.755f;':'constexpr float headScale=.835f;',
    'const V faceSkin(.493f,.222f,.105f);':'const V faceSkin(.52f,.280f,.158f);',
    'const V skin(.493f,.222f,.105f),light(.540f,.261f,.128f), shade(.367f,.152f,.067f);':'const V skin(.52f,.280f,.158f),light(.56f,.310f,.181f), shade(.40f,.196f,.100f);',
    '{.53f,.226f,.116f}':'{.58f,.305f,.177f}',
    '{.58f,.253f,.133f}':'{.58f,.318f,.188f}',
    'float u=x-side*.089f;':'float u=x-side*.087f;',
    'float lidSlope=t*.045f;':'float lidSlope=t*.022f;',
    'z-.178f-lidSlope,.053f,.023f':'z-.183f-lidSlope,.057f,.028f',
    'z-.176f-lidSlope-.0014f*(u/.049f)*(u/.049f),.046f,.0157f,.009f':'z-.181f-lidSlope-.0010f*(u/.052f)*(u/.052f),.051f,.0230f,.005f',
    'float irisX=u-.004f,irisZ=z-.179f;':'float irisX=u-.002f,irisZ=z-.183f;',
    '.0200f,.0200f,.09f':'.0215f,.0240f,.09f',
    '.0136f,.0153f,.13f':'.0140f,.0177f,.13f',
    'float top=.1908f-.0020f*xx*xx+lidSlope;':'float top=.203f-.0020f*xx*xx+lidSlope;',
    'float crown=.2228f+.006f*(1-(t/.054f)*(t/.054f))-.045f*t;':'float crown=.235f+.005f*(1-(t/.054f)*(t/.054f))-.028f*t;',
    'float taper=.0085f-.0048f*smooth((t-.013f)/.039f);':'float taper=.010f-.0035f*smooth((t-.013f)/.039f);',
    'float edge=fabsf(x+.002f)/.043f;':'float edge=fabsf(x+.002f)/.058f;',
    'float crease=.090f+.0079f*edge*edge+.035f*x;':'float crease=.092f+.0095f*edge*edge+.025f*x;',
    '{-.103f,.172f,.042f},{.103f,.172f,.042f}':'{-.132f,.172f,.047f},{.132f,.172f,.047f}',
    '{-.060f,.172f,.037f},{.060f,.172f,.037f}':'{-.110f,.172f,.043f},{.110f,.172f,.043f}',
    '{-.107f,.070f,.051f},{.107f,.070f,.051f}':'{-.130f,.070f,.052f},{.130f,.070f,.052f}',
    '{-.152f,.172f,.076f},{.152f,.172f,.076f}':'{-.156f,.172f,.073f},{.156f,.172f,.073f}',
    'float g=side*.101f;':'float g=side*.088f;',
    '.201f,.137f':'.190f,.139f', '.201f,.144f':'.190f,.146f',
    '.201f,.203f':'.190f,.211f', '.201f,.210f':'.190f,.218f',
    'side*.172f-.002f,.109f,.190f':'side*.160f-.002f,.109f,.195f',
    '{.006f,.091f,.007f}':'{.006f,.080f,.007f}',
    '{-.037f,.201f,.185f},{.074f,.005f,.005f}':'{-.024f,.190f,.190f},{.048f,.005f,.005f}',
    '{-.014f,.184f,.143f},{.014f,.184f,.143f}':'{-.014f,.178f,.143f},{.014f,.178f,.143f}',
    '{-.010f,.181f,.132f},{.010f,.181f,.132f}':'{-.010f,.177f,.132f},{.010f,.177f,.132f}',
    '},SKIN,light*.96f);':'},SKIN,skin*1.01f);',
    'const V root(.011f,.009f,.013f), ink(.017f,.014f,.018f), charcoal(.024f,.019f,.023f);':'const V root(.010f,.009f,.011f), ink(.018f,.016f,.018f), charcoal(.032f,.028f,.030f);',
}
for a,b in changes.items():
    if a not in s: raise ValueError(a)
    s=s.replace(a,b)
anchor='    // The higher mass sweeps away from an off-centre part; the far side falls closer to the face.'
extra='''    // V9 reference geometry
    sweptLock({{.078f,.095f,.475f},{.014f,.112f,.507f},{-.067f,.104f,.511f},{-.136f,.126f,.472f},{-.183f,.161f,.436f}},.079f,.047f,charcoal);
    sweptLock({{.045f,.136f,.463f},{-.036f,.168f,.477f},{-.124f,.182f,.445f},{-.191f,.193f,.394f},{-.246f,.165f,.373f}},.070f,.049f,ink*1.18f);
    sweptLock({{-.117f,.100f,.433f},{-.187f,.131f,.410f},{-.242f,.151f,.367f},{-.288f,.128f,.337f}},.067f,.048f,charcoal*.96f);
    sweptLock({{-.174f,.115f,.345f},{-.219f,.167f,.320f},{-.261f,.165f,.281f},{-.282f,.119f,.259f}},.061f,.042f,ink*1.14f);
    sweptLock({{.064f,.108f,.481f},{.132f,.115f,.470f},{.193f,.150f,.421f},{.224f,.171f,.361f}},.071f,.049f,charcoal*.9f);
'''
assert anchor in s
s=s.replace(anchor,extra+anchor)
p.write_text(s)
