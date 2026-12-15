import numpy as np,cv2 as c,subprocess as sp,wave
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
root=Path(__file__).resolve().parent
shots=[
('1-060',2),('1-030',1),('1-180',1),('1-030',4,'中山纪念中学','广东  /  中山  ·  翠亨'),
('1-120',2),('1-060',2),('1-180',4,'1931  翠亨奠基','孙科为纪念父亲孙中山而创办'),
('1-120',4,'1934  首期校舍建成','教学楼与生活设施落成'),('1-150',3,'1936  逸仙堂落成','纪中民国建筑群'),('1-090',1),
('2-390',1),('2-420',3,'走进今天的纪中','从红砖长廊到教学楼'),('2-180',1),('2-360',2),('2-240',1),
('2-090',1),('2-270',1),('2-300',2,'球场见','课后，换个节奏'),('2-450',1),('2-120',2),('4-210',1),
('4-300',1),('4-270',1),('4-150',2),('4-180',1),('4-060',1),('4-030',2),
('3-120',2),('3-090',2),('3-150',4,'天下为公','纪中精神   /   01'),
('3-180',3,'敢为人先','纪中精神   /   02'),('3-210',1),('3-030',4,'中山纪念中学','翠亨校本部   /   三维校园漫游')]
R=48000;B=19200;N=sum(x[1] for x in shots)*B
rng=np.random.default_rng(17);a=np.zeros((N,2))
def put(b,s,p=0):
 i=round(b*B);s=s[:N-i];a[i:i+len(s)]+=s[:,None]*[1-p,1+p]
def t(d):return np.arange(round(R*d))/R
def noise(x):
 n=rng.normal(size=len(x));return np.diff(n,prepend=0)
def tone(f,x):return np.sin(2*np.pi*f*x)
for j in range(N//B):
 f=[73.416,58.27,87.307,65.406][j//4%4]
 if j<61 and (j%4!=3 or j>=24):
  x=t(.34);put(j,.84*np.sin(2*np.pi*(49*x+2.3*(1-np.exp(-55*x))))*np.exp(-13*x))
  x=t(.36);put(j,.42*np.tanh(2*tone(f/2,x)+.65*tone(f,x))*np.sin(np.pi*x/.36)**.7)
 if j%2 and j<60:
  x=t(.21);put(j,(.21*noise(x)+.35*tone(186,x))*np.exp(-19*x))
 for k in range(4 if 24<=j<48 else 2):
  x=t(.09);put(j+k/(4 if 24<=j<48 else 2),noise(x)*(.064 if k%2 else .029)*np.exp(-46*x),.32*(-1)**k)
 if j%4==0:
  x=t(1.6)
  for h,r in enumerate([1,1.5,2,2.38 if j//4%4 in [0,2] else 2.52]):
   put(j,.067*tone(f*r*2,x)*np.sin(np.pi*x/1.6)**.6,(h-1.5)*.32)
 for k in ([0,.75] if 24<=j<48 else [0]):
  m=[587,880,1046.5,1174.66,880,698.46,587,523.25][(j+int(k*4))%8]
  x=t(.76);s=(tone(m,x)+.4*tone(m*2.005,x)+.15*tone(m*3,x))*(1-np.exp(-500*x))*np.exp(-8*x)
  put(j+k,.133*s,.21*(-1)**j)
  if j+k+ .75<N/B:put(j+k+.75,.047*s,-.32*(-1)**j)
for b in [4,8,12,16,20,24,28,32,36,40,44,48,52,56,60]:
 x=t(.6);n=np.convolve(rng.normal(size=len(x)),np.ones(18)/18,'same')
 put(b-1,(.45*n+.08*tone(95+350*x,x))*np.exp(-abs(x-.4)*10),.22)
 x=t(.6);put(b,.09*noise(x)*np.exp(-8*x))
a[-R//2:]*=np.linspace(1,0,R//2)[:,None]
with wave.open(str(root/'beat.wav'),'wb') as w:
 w.setparams((2,2,R,0,'NONE',''));w.writeframes((29900*np.tanh(a*1.37)).astype('<i2').tobytes())
W,H=1920,1080;c.setNumThreads(6)
proc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-i',str(root/'beat.wav'),'-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',str(root/'纪中飞驰.mp4')],stdin=sp.PIPE)
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',n)
for i,(key,b,*words) in enumerate(shots):
 im=c.imdecode(np.fromfile(root.parent/'漫游版预览'/(key+'.png'),np.uint8),1);h,w=im.shape[:2]
 if words:
  label=Image.new('RGBA',(1600,235));d=ImageDraw.Draw(label)
  d.rectangle((6,14,77,22),fill='#ffcf50')
  d.text((0,32),words[0],font=font(101 if len(words[0])<9 else 83),fill='white',stroke_width=1)
  d.text((5,166),words[1],font=font(41),fill='#ffdd85')
  rgba=np.array(label);mask=rgba[:,:,3:]/255.;color=rgba[:,:,2::-1]*mask
  grad=np.linspace(1,.19,490,dtype='f')[:,None,None]
 for k in range(b*12):
  u=k/(b*12-1);v=.48*u+.26*(1-(1-u)**6+u**6);q=v if i%3 else 1-v
  z=1.075+(.29 if b<=2 else .20)*q
  sign=(-1)**i;ang=sign*((v-.5)*6+(v**8-(1-v)**8)*(5 if b<3 else 1))
  M=c.getRotationMatrix2D((w/2,h/2),ang,max(W/w,H/h)*z)
  M[:,2]+=[(W-w)/2+sign*(v-.5)*126,(H-h)/2+36*(v-.5)]
  out=c.warpAffine(im,M,(W,H),borderMode=c.BORDER_REFLECT)
  if k==0 and i in [3,7,10,16,22,29]:out=c.convertScaleAbs(out,alpha=.83,beta=65)
  if words:
   out[-490:]=(out[-490:]*grad).astype('uint8')
   x0=118-int(78*max(0,1-k/7)**3);roi=out[773:1008,x0:x0+1600];alpha=min(1,(k+1)/4)
   roi[:]=roi*(1-mask*alpha)+color*alpha
  if i==len(shots)-1 and k>=37:out=c.convertScaleAbs(out,alpha=(47-k)/10)
  proc.stdin.write(out.data)
 print(i,key,flush=True)
proc.stdin.close();assert proc.wait()==0

