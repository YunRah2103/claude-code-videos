"""YUB 004 • Original score and effects. All samples synthesized here from oscillators and filtered noise. No recordings, third-party music, samples or model weights. Owner may reuse, adapt and publish outputs on any platform. Dependencies Python, NumPy, SciPy."""
import numpy as np
from scipy import signal as s
from scipy.io.wavfile import write
R=48000
rng=np.random.default_rng(11204)
out=np.zeros((R*18,2))
sin,exp,pi=np.sin,np.exp,np.pi
def time(d):return np.arange(int(R*d))/R
def band(y,l,h):return s.sosfilt(s.butter(2,[l,h],fs=R,btype='band',output='sos'),y)
def noise(t,l,h):
 y=band(rng.standard_normal(len(t)),l,h)
 return y/y.std()
def osc(f):return 2*pi*np.cumsum(f)/R
def add(a,y,v,p=0):
 start=round(R*a)
 if start<0:y,p,start=y[-start:],p[-start:],0
 n=min(len(y),len(out)-start)
 if n<=0:return
 y=y.copy()*v
 y[:48]*=np.linspace(0,1,48)
 y[n-240:n]*=np.linspace(1,0,240)
 for c in [0,1]:
  out[start:start+n,c]+=(y*np.sqrt(1+(2*c-1)*p))[:n]
def motor(t,f):
 q=osc(f*(1+.003*sin(101*t)+.004*noise(t,5,70)))/2
 # cross-plane exhaust harmonics and gear whine
 y=sum(sin(q*k+rng.uniform(-3,3))*amp for k,amp in enumerate([0,0,.32,.34,.23,.29,.31,.21,1,.13,.21,.1,.17,.09,.11,.2,.55,.12,.08,.06,.11,.09,.06,.12,.32]))
 y+=noise(t,220,3300)*(.24+.13*sin(q*8))
 return np.tanh(y)+.07*sin(27*q)+.04*noise(t,1200,6100)
t=time(18)
env=np.interp(t,[0,2.52,2.68,2.96,3.05,5.88,6,7.9,8.05,13.9,14.65,15,16.1,18],[1,1,.06,.06,.9,.87,.015,.015,1,1,.94,.48,.29,.1])
for i in range(3):
 f=np.interp(t,[0,1.45,2.66,3,4.6,4.7,6,8,8.3,9.8,11.4,14.7,15.3,18],[109,124,129,126,94,108,103,103,116,121,124,134,84,35])
 add(0,motor(t,f*(1-i*.082)+i*6*sin(5*t+i))*env,[.43,.22,.19][i],[.17,-.67,.81][i])
for at in [.67,1.86,3.61,5.24,9.1,10.1,11,12.2,14.3]:
 t=time(1.7);x=t-.85; p=np.tanh(x*7)
 y=motor(t,rng.uniform(90,114)*(1-.21*p))+.22*noise(t,110,1300)
 add(at-.85,y/(1+(5*x)**2),.57,-.92*p)
for a,d in [(0,2.61),(8.25,5.55)]:
 t=time(d)
 y=noise(t,970,7600)*.4+noise(t,440,1750)*.43+noise(t,119,300)*.56
 y+=.22*sin(osc(1934+175*sin(14*t)+31*noise(t,5,50)))
 add(a,np.tanh(y)*(.64+.36*sin(33*t+sin(t*8))**2),.32,.69)
 for x in rng.uniform(0,d,int(d*28)):
  u=time(.112)
  add(a+x,(noise(u,3200,12700)+sin(u*rng.uniform(17000,39000)))*exp(-u*65),rng.uniform(.03,.13),rng.uniform(-.2,.98))
def hit(a,v):
 t=time(1.35)
 y=sin(osc(46+157*exp(-22*t)))*exp(-4*t)+noise(t,65,310)*exp(-8*t)+.72*noise(t,340,6900)*exp(-26*t)
 for f in [330,735,1281,2340]:y+=.18*sin(t*2*pi*f)*exp(-7*t)
 add(a,y,v)
for a in [0,3,8.25,14.6,16.1]:hit(a,.78)
t=time(.52)
add(2.5,(sin(osc(415+1390*sin(t*5.8)))+.55*noise(t,540,6000))*sin(pi*t/.52),.25)
# 150 bpm original bass ostinato and break
for i in range(45):
 a=.1+i*.4
 if 6<a<8 or a>16:continue
 t=time(.36)
 add(a,sin(osc(48+152*exp(-t*39)))*exp(-10*t),.74)
 if i%2:
  add(a,(noise(t,860,8100)*.6+sin(osc(181+121*exp(-t*44))))*exp(-14*t),.39)
 for j in range(2):
  add(a+j*.2,noise(t,7100,14800)*exp(-t*39),.088,.4-j*.8)
 for j in range(2):
  f=55*2**(([0,0,3,0,0,7,5,3,0,0,3,0,-2,-2,5,3][(i*2+j)%16])/12)
  q=2*pi*t*f
  add(a+.2*j,np.tanh(2*sin(q)+sin(q*2)+.6*sin(q*4))*np.minimum(t*38,1)*exp(-9*t),.37)
for i,n in enumerate([0,7,12,7,3,10,15,10,5,12,17,12,7,14,19,24]):
 t=time(.111)
 add(6+i*.125,np.sign(sin(t*2*pi*220*2**(n/12)))*exp(-8*t),.135,(-1)**i*.4)
 add(6+i*.125,sin(t*2*pi*110*2**((n-7*(i%2))/12)),.147)
for a in [9.1,10.1,11,12.2,14.3,14.6]:
 t=time(.27)
 add(a,(sin(2*pi*880*t)+sin(2*pi*1320*t))*exp(-14*t),.135)
for p in [-.92,.92]:
 t=time(4.2)
 y=noise(t,350,1250)*.56+noise(t,1200,4900)*.29
 for i in range(38):
  y+=.115*sin(osc(rng.uniform(340,760)+63*sin(t*rng.uniform(4,12))+noise(t,5,23)*19))
 add(13.8,y*np.interp(t,[0,.75,1.55,2.34,4.2],[0,1,.92,.35,.02]),.21,p)
t=time(1.9)
add(16.1,(sin(2*pi*55*t)+.45*sin(2*pi*82.4*t)+.21*sin(2*pi*220*t))*exp(-1.8*t),.46)
for i,v in [(61,.073),(107,.049),(193,.036)]:
 d=int(i*R/1000);out[d:]+=v*out[:-d,::-1]
out=band(out.T,33,16500).T
out=.81*np.tanh(out*1.13)
out[-2400:]*=np.linspace(1,0,2400)[:,None]
write('bed.wav',R,(out*32767).astype('int16'))
