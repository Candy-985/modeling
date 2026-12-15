"""《翠亨晨钟》 原创电子管弦乐，144 BPM，39 小节及余音，一镜到底配乐。
仅使用数学振子、程序噪声、卷积混响和本文件编写的音符。无外部音频素材。
python -X utf8 compose_alt.py 依赖 numpy, scipy, FFmpeg
"""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
 os.environ[k]='1'
if os.name=='nt':
 import ctypes
 k=ctypes.windll.kernel32
 k.SetPriorityClass(k.GetCurrentProcess(),0x4000)
from pathlib import Path
import re,subprocess
import numpy as np
from scipy import signal,ndimage
from scipy.io import wavfile
rng=np.random.default_rng(112481)
S=48000
N=3124800
B=60/144
TAU=np.float32(np.pi*2)
R=rng.uniform
sn=np.sin
ex=np.exp
A=np.array
def ramp(x):
 x=np.clip(x,0,1)
 return (3-2*x)*x*x
def tt(d):
 return np.arange(round(d*S),dtype='f')/S
def env(t,a=.005,r=.05):
 return ramp(t/a)*ramp((t[-1]-t)/r)
def bp(x,lo,hi,order=2):
 return signal.sosfilt(signal.butter(order,(lo,hi),btype='band',fs=S,output='sos').astype('f'),x,axis=0)
def air(t,lo,hi):
 x=bp(rng.standard_normal(len(t),dtype='f'),lo,hi)
 return x/x.std()
def hz(n):
 return 440*2**((n-69)/12)
def cents(t,f):
 return np.cumsum(TAU/S*f,dtype='d').astype('f')
# onset in beats. Put v at equal power and send an independent stereo room mix.
kit,body,pad,lead,room=[np.zeros((N,2),'f') for _ in range(5)]
duck=np.ones(N,'f')
def send(to,b,x,v,p=0,rv=0):
 j=round(b*B*S);i=min(N,j+len(x))
 if i<=j:return
 if j<0:x=x[-j:];j=0
 z=x[:i-j]*v
 for k,s in enumerate([-1,1]):
  y=z*np.float32((1+s*p)**.5)
  to[j:i,k]+=y
  if rv:room[j:i,k]+=rv*y

# Kick, two-skin drum, stick release, rim, hats and reverse air.
def kick(b,v=1,hold=1):
 t=tt(.49)
 ph=TAU*(50*t+3.55*(1-ex(-t*29))+1.12*(1-ex(-t*188)))
 x=sn(ph)*ex(-10.7*t)+.23*sn(2*ph+.25)*ex(-23*t)
 x=np.tanh(x*1.78)*.92+.22*air(t,3000,9000)*ex(-420*t)
 send(kit,b,x*env(t,.0006),v)
 j=round(b*B*S);d=min(len(t),N-j)
 if d>0:
  h=1-.86*hold*ex(-np.maximum(0,t[:d]-.034)*15)
  duck[j:j+d]=np.minimum(duck[j:j+d],h)
def drum(b,n,v,p=0):
 t=tt(.93)
 h=hz(n)*R(.99,1.01)
 a=TAU*h*(t+.011*(1-ex(-t*25)))
 w=sn(a)*ex(-6.2*t)+.38*sn(1.481*a+.1)*ex(-9.2*t)+.41*sn(1.95*a)*ex(-14*t)+.22*sn(2.44*a)*ex(-15*t)+.1*sn(3.66*a)*ex(-25*t)
 x=w+.26*air(t,320,1850)*ex(-31*t)+.13*air(t,1900,4500)*ex(-130*t)
 send(kit,b,np.tanh(x*1.24)*env(t,.001),v,p,.34)
def rim(b,v,p=0):
 t=tt(.38)
 m=sn(TAU*(900*t+.2*(1-ex(-140*t))))*ex(-65*t)+sn(TAU*1402*t)*ex(-81*t)
 x=m+.52*air(t,1670,4900)*ex(-108*t)
 send(kit,b,x*env(t,.0008),v,p,.63)
def clap(b,v,p=0):
 t=tt(.43)
 x=sn(TAU*(192*t+.74*(1-ex(-85*t))))*ex(-24*t)
 x+=sn(TAU*327*t)*ex(-25*t)*.38
 send(kit,b,x*env(t,.00068),v*.71,p,.19)
 for k,off in enumerate([0,.009,.023]):
  z=.76*air(t,850,4200)+.43*air(t,3450,9800)
  z*=env(t,.00075)*(ex(-t*(92 if k<2 else 23))+.13*ex(-13*t))
  send(kit,b+off/B,z,.37*v,p+[.16,-.26,.05][k],.52)
def hat(b,v,p=.3,length=.041):
 t=tt(length*3.9)
 x=air(t,6500,15000)+.36*air(t,4300,9500)
 x+=sn(TAU*t*9421)*.22+sn(TAU*t*5858)*.15
 send(kit,b,x*ex(-t*3.5/length)*env(t,.0012,.009),v,p,.13)
def crash(b,v):
 for p in [-.78,.78]:
  t=tt(2.63)
  x=.23*air(t,1360,12500)+.31*air(t,6170,17200)
  send(kit,b,x*ex(-t*1.96)*env(t,.006,.32),v,p,.49)
def wind(peak,rise,release,v,direction=1):
 t=tt(rise+release)
 y=np.minimum((t/rise)**2,ex((rise-t)*4/release))
 y*=env(t,.21,.1)
 for p in [-1,1]:
  x=.51*air(t,260,1300)+.34*air(t,1200,4700)+.25*air(t,4650,12400)
  x*=1+p*direction*.63*np.tanh((t-rise)*6)
  send(kit,peak-rise/B,x*y,v,p*.91,.43)
def impact(b,n,v):
 t=tt(2.4)
 a=TAU*hz(n)*(t+.064*(1-ex(-t*12)))
 x=(sn(a)+.39*sn(2*a)+.23*sn(3.06*a))*ex(-2.8*t)
 x+=.34*air(t,50,700)*ex(-6*t)
 send(kit,b,x*env(t,.002),v,0,.69)

# Guzheng-style bridge bends and a small bronze clock.
def string(b,n,v,p=0,d=1,bend=0,soft=False):
 t=tt(d+.17);f=hz(n)*R(.998,1.002)
 u=t+(.00131 if not soft else .00033)*(1-ex(-17*t))
 if bend:
  u+=bend*.057*np.clip(t-.12,0,.11)**2/.22+bend*.057*np.maximum(0,t-.23)
 a=TAU*f*u
 if not soft:a+=sn(TAU*t*5.41)*.187*ramp((t-.09)/.24)+.275*sn(TAU*t*f*2.36)*ex(-42*t)
 w=np.zeros_like(t)
 for j,amp in enumerate([1,.54,.34,.17,.25,.12,.12,.08,.057,.053,.028,.017],1):
  if f*j>13600:break
  vol=amp*R(.86,1.14)*(.75**(j-1) if soft else 1)
  w+=vol*sn(a*j*(1+j*j*.000133)+R(-.31,.31))*ex(-t*(2.1+j*(.32 if soft else .82))/d)
 w+=(.08 if soft else .225)*air(t,870,7000)*ex(-98*t)
 if not soft:
  w+=.1*sn(a*.4997)*ex(-5*t/d)+.217*sn(a*2.0032+.092)*ex(-1.9*t/d)
  w+=.124*sn(3.0103*a-.02)*ex(-1.95*t/d)
 send(lead,b,w*env(t,.002 if not soft else .004,.2),v,p,.42 if not soft else .5)
def bell(b,n,v,p=0):
 t=tt(3.87)
 a=TAU*hz(n)*t
 z=sn(a*.5)*.25*ex(-2*t)
 for i,h in enumerate([1,1.996,2.755,3.977,5.14,6.72,8.8]):
  z+=sn(h*a+R(-.15,.15))*ex(-t*(.85+i*.43))*[.83,.43,.19,.22,.12,.054,.03][i]
 z+=(.225*sn(a*2.0026)+.22*sn(a*3.004))*ex(-1.32*t)+.213*sn(a*6.036)*ex(-4.9*t)
 z*=env(t,.0025,.55)*1.19
 send(lead,b,z,v,p,.68)
def dizi(b,n,d,v,p=0,from_note=None):
 # Breath, scoop, lip vibrato developing after the attack
 t=tt(d*B+.07)
 u=sn(2*TAU*t)*.0018+sn(TAU*5.45*t)*.0067*ramp(t/.21)
 u+=((hz(from_note)/hz(n)-1) if from_note is not None else -.031)*ex(-76*t)
 a=cents(t,hz(n)*(1+u))
 x=sn(a)+.37*sn(2*a+.12)+.291*sn(3*a-.32)+.134*sn(4*a)+.087*sn(5*a+.6)+.032*sn(6*a)+.023*sn(7*a)
 hiss=.146*air(t,2200,8000)*(.49+ex(-12*t))
 x=(x+hiss)*(.8+.2*ex(-23*t))*(.91+.09*sn(TAU*t*5.38))
 send(lead,b,x*env(t,.042,.115),v,p,.65)
def bow(b,n,d,v,p=0,short=False):
 # Rich low cello and stereo string section. A different vibrato, detune and spread per desk.
 t=tt(d*B+(.075 if short else .38))
 f=hz(n)
 e=env(t,.035 if short else .205,.1 if short else .42)
 if short:e*=ex(-t*3.61)
 else:e*=(.79+.12*sn(t*3.1)+.14*ramp(t/t[-1]))
 for side in [-1,1]:
  x=np.zeros_like(t)
  for z in [-1,1]:
   q=sn(t*R(26,35)+R(0,6))*.0027+side*.0026+z*.0042
   a=cents(t,f*(1+q))+R(0,6)
   for k in range(1,(11 if short else 9)):
    x+=(1/k**1.05)*sn(k*a+R(-.16,.16))
  send(pad,b,x*e,v*.6,p*.45+side*.47,.48)
def bass(b,n,d,v):
 t=tt(d*B+.03)
 if n<28:n+=12
 a=TAU*hz(n)*(t+.0017*(1-ex(-72*t)))
 x=sn(a)+.43*sn(2*a)+.112*sn(3*a)+.12*sn(4*a)
 x+=.31*ex(-8*t)*(sn(5*a)/2+.38*sn(6*a)+.41*sn(7*a)+.21*sn(8*a))
 x=np.tanh(x*1.32)*env(t,.008,.054)*(.81+.19*ex(-13*t))
 send(body,b,x,v)
# Voicings in E minor with a G major recapitulation
chords={
 'e':(28,[47,52,55,59,66]),'c':(36,[43,52,55,59,62]),
 'g':(31,[43,50,55,59,69]),'d':(38,[45,50,57,62,66]),
 'a':(33,[45,52,55,60,64]),'b':(35,[47,54,57,62,66]),
 'u':(35,[43,50,55,59,64]),'s':(38,[45,50,55,57,62]),
 'f':(30,[45,50,57,62,66]),'j':(31,[43,50,55,59,64])}
harmony='ecs'+'ecgdesc b'.replace(' ','')+'cdej'+'cfbecaus'+'cbecdg'+'cs'+'gfecabdj'
assert len(harmony)==39
for m,ch in enumerate(harmony):
 root,parts=chords[ch];b=4*m
 sparse=23<=m<=28;pre=m in [2,10,14,22,30,37]
 full=31<=m<=37
 v=.107 if full else .055 if sparse else .082 if m>2 else .068
 if m==38:v=.112
 for i,n in enumerate(parts):
  bow(b-.1+i*.025,n,4 if m!=38 else 2.6,v*[.92,.83,.9,.77,.54][i],[-.31,.2,-.5,.41,.48][i])
 if sparse or m in (0,1,2,29,30):
  bass(b,root,3.57,.19 if sparse else .29)
 elif m==38:bass(b,root,2.4,.46)
 else:
  for time,n,d,w in [(0,root,.83,1),(.875,root+12,.39,.72),(1.38,root,.59,.96),(2,root,.82,1),(2.94,root+12,.41,.77),(3.43,root,.47,.84)]:
   bass(b+time,n,d,w*(.42 if not full else .48))
  for i in [0,1,2,3]:
   bow(b+i+.45,parts[0],.44,.126,-.13,True)
   bow(b+i+.51,parts[2],.36,.104,.42,True)
 if m<3 or m>37 or 23<=m<=30:continue
 # Dance groove shifted from straight to broken
 times=([0,1,2,3] if m in [3,4,5,7,8,9,15,16,17,18,19,20,31,32,33,34,35,36] else [0,.75,1.5,2.5,3.25])
 if m in (6,10,22,37):times=[0,1.5,2,2.75] if m!=37 else [0,1,2]
 for i in times:kick(b+i,1 if i==0 else (.89 if i%1==0 else .77))
 for t in ([2] if m in [11,12,13,14,21,22,37] else [1,3]):
  clap(b+t,(.735 if t==3 else .68)*(1+.05*sn(m*.97+t)))
 if m%2==0:clap(b+2.77,.21,.28)
 for i in range(4):
  hat(b+i,.047,-.48)
  hat(b+i+.5,.115 if not pre else .099,.44,.21 if i%2==0 else .092)
  if i>0 or m%2:
   hat(b+i+.266,.051,.31,.058)
   hat(b+i+.76,.057,-.33,.054)
 if m in [3,7,11,15,19,31,35]:crash(b,.19)
 if m%2:rim(b+1.75,.084,-.54)
 if m%2==0:rim(b+.75,.087,.51)
 if pre:
  for j in range(5 if m==22 else 7):
   drum(b+2.5+j*.21,56-j*2,.109+.055*j,.54-j*.17)
  if m!=22:clap(b+3.75,.35)
  if m!=22:wind(b+3.95,1.3,.75,.098,(-1)**m)
 if full or m in [7,11,12,13,15,17]:
  drum(b,43,.47,-.28);drum(b+1.53,47,.26,.4);drum(b+2.76,45,.32,-.38)
 # Broken string sixteenths reflect the camera acceleration.
 for j,i in enumerate(([0,2,1,3,2,4,3,2] if m%2 else [1,3,2,4,3,2,1,2])):
  string(b+j*.5+.018,parts[i]+12,(.084 if j%2 else .103)*(.8 if m>22 else 1),(-1)**j*.5,.51,0,True)
 if 7<=m<=9 or 15<=m<=21 or full:
  for j,i in enumerate([2,3,1,2,4,3,2,1]):
   string(b+j*.5+.253,parts[i]+12,.049,(-1)**(j+1)*.63,.34,0,True)

# Sculpt six growth impacts, every 25 frames.
for i,n in enumerate([52,59,64,67,69,74]):
 b=2*i
 drum(b,39+i%3*3,.68,(-1)**i*.24)
 rim(b+.007,.18,(-1)**(i+1)*.39)
 string(b,n,.26,-.18,1.35,0,True)
 string(b+.05,n+12,.11,.48,1,0,True)
 if not i%2:
  impact(b,[28,36,38][i//2],.59)
  bell(b,n,.21,-.11)
 if i in [1,3,5]:wind(b,.51,.63,.057,(-1)**(i//2))
 if i in [1,3,4]:
  drum(b+1.5,47,.24,.37)
  rim(b+1.76,.067,-.42)
for i in range(11):
 b=9.5+i*.25
 drum(b,42+3*(i%2),.129+.026*i,(-1)**i*.36)
 hat(b,.044+i*.005)
wind(11.94,2.26,.94,.146)
impact(12,28,.47)
# A 4-bar cell in five notes. Opening leap, answer in the upper register,
# ornamented return. Durations in beats and MIDI pitches are written here.
cell=[
 [(0,71,.66),(.75,74,.22),(1,76,.94),(2.25,71,.23),(2.5,67,.68),(3.5,69,.44)],
 [(0,67,1.36),(1.5,64,.48),(2,67,.5),(2.5,71,.86),(3.5,74,.42)],
 [(0,79,1.36),(1.5,76,.48),(2,74,.7),(2.75,71,.75),(3.5,69,.48)],
 [(0,69,1.34),(1.5,67,.45),(2,69,.6),(2.75,71,.53),(3.5,74,.46)]]
rise=[
 [(0,76,.9),(1,79,.4),(1.5,81,1.12),(2.75,79,.25),(3,76,.68)],
 [(0,74,1.33),(1.5,69,.38),(2,71,.75),(2.75,74,.58),(3.5,76,.42)],
 [(0,71,1.36),(1.5,69,.35),(2,67,.44),(2.5,69,.95),(3.5,71,.42)],
 [(0,74,.66),(.75,71,.2),(1,67,.9),(2,64,1.39)]]
flight=[
 [(0,67,.42),(.5,71,.4),(1.25,74,.25),(1.5,76,.94),(2.5,74,.38),(3,71,.72)],
 [(0,69,.45),(.5,74,.34),(1.25,76,.22),(1.5,81,.88),(2.5,79,.37),(3,76,.69)],
 [(0,74,.66),(.75,71,.21),(1,74,.89),(2,71,.47),(2.5,69,.75),(3.5,67,.4)],
 [(0,64,.95),(1,67,.44),(1.5,69,.77),(2.5,71,.61),(3.5,74,.48)]]
returning=[
 [(0,67,.45),(.5,71,.38),(1,74,1.45),(2.5,71,.46),(3,74,.5),(3.5,76,.42)],
 [(0,81,1.39),(1.5,79,.4),(2,76,.68),(2.75,74,.61),(3.5,71,.4)],
 [(0,76,1.34),(1.5,71,.46),(2,67,.7),(2.75,69,.48),(3.5,71,.42)],
 [(0,74,.68),(.75,71,.2),(1,67,1.36),(2.5,64,.66),(3.5,67,.36)],
 [(0,69,.94),(1,71,.41),(1.5,74,.66),(2.25,71,.22),(2.5,69,1.18)],
 [(0,71,1.36),(1.5,74,.41),(2,76,.71),(2.75,79,.68),(3.5,81,.36)],
 [(0,81,.73),(.75,79,.24),(1,76,.87),(2,74,1.62)],
 [(0,79,2.19)]]
def tune(first,seq,pluck,flute,span=0):
 for i,row in enumerate(seq):
  for j,(u,n,d) in enumerate(row):
   t=(first+i)*4+u
   if pluck:
    string(t,n,pluck*(.82 if d<.65 else 1),-.12,.4+.56*d)
    string(t+.012,n-12,pluck*.53,.21,.67+.58*d)
    if j==0:string(t-.062,n-5,pluck*.32,.44,.25)
   if flute:
    fromnote=row[j-1][1] if j and n!=row[j-1][1] else n-2
    dizi(t+.024,n+span,d,flute*(.88 if d<.5 else 1),.13,fromnote)
   if first==31:
    bow(t,n-12,d,.089,.21,True)
tune(3,cell,.237,0)
tune(7,cell,.122,.279)
tune(11,rise,.194,.208)
tune(15,flight,.228,0)
# Brief dizi answers to the string lead above the lake.
for b,n,d in [(61.5,64,.73),(62.5,62,.35),(63,59,.91),(65.5,69,.83),(66.5,67,.39),(67,64,.97),(71.5,55,.33),(72,52,1.44)]:
 dizi(b+.034,n,d,.132,.34)
tune(19,rise,.117,.27)
tune(31,returning,.179,.298)
# Transition effects at the pavilion, the flip, the bridge and the return.
for b in [20,25,42.92,49.33,54.06,59.93,65.4,74.61,82.94,89.95,92,100.93,113,123.98,133.1,140.1,151.97]:
 wind(b,1.03 if b!=123.98 else 2.96,1.17,.082 if b!=123.98 else .155,(-1)**int(b))
for i,b in enumerate([20,44,60,76,92,124,140,152]):
 impact(b,[28,36,36,36,36,31,33,31][i],.484 if i!=4 else .354)
bell(20,64,.254,.35)
# The two stones. Let the delays and the clock carry the answer across the gap.
for i,m in enumerate([23,24,25,26,27,28,29,30]):
 b=4*m;root,parts=chords[harmony[m]]
 for j,n in enumerate(parts):
  string(b+j*.14,n,.146,-.42+.16*j,1.84,0,True)
 if i in (1,3,5,6):
  bell(b,parts[2]+12,.235,.31 if i%4==1 else -.26)
 drum(b,40,.201 if i<6 else .5,-.21)
 if i>=6:
  drum(b+1.5,43,.32,.2);drum(b+2,40,.41,-.34)
  for j in range(4):
   string(b+j+.43,parts[(j+1)%5]+12,.14,.4,.95)
for b,n,d,p in [(94,64,1.24,0),(95.5,67,.33,0),(96,71,1.6,0),(97.83,74,.77,0),(99,76,.87,0),(100,71,2.26,0),(102.5,67,.45,2),(103.5,64,.3,0),(104,67,1.88,0),(106,71,1,0),(107,74,.8,0),(108,69,1.68,2),(110.5,67,.46,0),(111,69,.76,0),(112,67,2.16,0),(115,71,.83,0),(116,76,1.76,0),(118,79,1.54,0),(120,81,1.77,0),(122,74,1.41,0)]:
 string(b,n,.255,.07,d*.67+.48,p)
 if b>=103.5:dizi(b+.016,n-12,d,.191,.26)
 if b in [96,104,116,120]:
  string(b-.154,n-5,.14,-.42,.26)
  string(b-.077,n-2,.112,.32,.17)
for i in range(14):
 drum(120+i*.25,[43,47,50,50][i%4],.122+.023*i,(-1)**i*.38)
 if i>4:clap(120+i*.25,.082+.019*i)
for i,n in enumerate([62,64,67,69,71,74,76,79,81]):
 string(122+i*.14,n,.086+i*.008,-.55+.12*i,.58)
bell(124,67,.19,.31)
kick(152,.85)
drum(152,43,.61,-.15)
bell(152,67,.268,-.35)
crash(152,.2)
for j,n in enumerate([55,59,62,67,71,74,79]):
 string(152+j*.054,n,.134,-.42+.14*j,1.27,0,True)
print('Composition ready',flush=True)
# Filtering / send returns. Preserve the transient image.
body=bp(body,29,1460)
pad=bp(pad,104,4700)
lead=bp(lead,128,10500)
room=bp(room,170,9900)
kit=bp(kit,27,18500)
mix=kit+body*duck[:,None]+pad*(.41+.59*duck[:,None])+lead*(.85+.15*duck[:,None])
del kit,body,pad
for i in (1,2,3):
 shift=round(B*S*.75*i)
 mix[shift:]+=bp(lead[:-shift,::-1 if i%2 else 1],450,5700)*.196*.44**(i-1)
del lead
# Decorrelated, exponentially damped room response. High frequencies die earlier.
t=tt(2.63)
for ch in range(2):
 ir=np.zeros_like(t)
 for lo,hi,k in [(150,980,2.94),(980,4500,3.64),(4500,10000,5.1)]:
  w=bp(rng.standard_normal(len(t),dtype='f'),lo,hi)
  ir+=w*ex(-t*k)
 ir*=ramp((t-.029)/.045)
 ir/=np.sqrt((ir**2).sum())
 for sec,amp in [(.033,.24),(.043,.2),(.065,.19),(.104,.13),(.162,.09)]:
  ir[round((sec+R(-.006,.006))*S)]+=amp
 wet=signal.oaconvolve(room[:,ch]+room[:,1-ch]*.28,ir)[:N]
 mix[:,ch]+=wet*.545
del room
t=tt(65.1)
# Bass stays in the centre. Widen the later reflections and the answering instruments.
mix=mix*1.232-mix.mean(axis=1,keepdims=True)*.232
# Short gaps before peak phrases, and a dynamic arc to the final statement.
for b,a,w in [(12,.24,.51),(44,.145,.27),(60,.21,.36),(76,.16,.4),(92,.38,.4),(124,.35,.5),(152,.28,.54)]:
 j=round((b-w)*S*B);k=round(b*S*B)
 mix[j:k]*=(1-a*sn(np.linspace(0,np.pi,k-j,dtype='f'))**2)[:,None]
mix*=(env(t,.003,1.01)*(.96+.076*ramp((t-49.5)/2.16)+.045*ramp((t-58)/3.2)-.083*ramp((t-38.2)/1.24)*ramp((49-t)/1.15)))[:,None]
mix=bp(mix,29,17400)
# Soft bus compression and a stereo-linked lookahead peak limiter.
p=ndimage.uniform_filter1d((mix**2).mean(1),4300)
g=np.maximum(1,p/.162)**-.19
mix*=ndimage.uniform_filter1d(g,2500)[:,None]
def levels(x):
 r=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-threads','1','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],input=x.astype('<f4').tobytes(),capture_output=True,check=True)
 txt=r.stderr.decode(errors='ignore').split('Summary:')[-1]
 print(txt,flush=True)
 return tuple(float(re.search(k+r'\s+([-\d.]+)',txt)[1]) for k in ('I:','Peak:'))
loud,peak=levels(mix)
mix*=10**((-15-loud)/20)
hi=np.maximum(1,np.abs(mix).max(axis=1)/.788)
gl=1/ndimage.maximum_filter1d(hi,1501,origin=385)
gl=ndimage.uniform_filter1d(gl,534)
print('Limiter maximum gain reduction',float(-20*np.log10(gl.min())),flush=True)
mix*=gl[:,None]
mix+=rng.triangular(-1,0,1,mix.shape).astype('f')/65536
assert np.isfinite(mix).all() and mix.shape==(N,2)
loud,peak=levels(mix)
if peak>-1.4:mix*=10**((-1.45-peak)/20)
assert np.abs(mix).max()<.885
wavfile.write(Path(__file__).with_name('alt.wav'),S,np.rint(mix*32767).astype('<i2'))
print('alt.wav ready',flush=True)

