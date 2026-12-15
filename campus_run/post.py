"""Single take. No reordering, time remapping, transitions or frame interpolation."""
import cv2 as cv, numpy as np, os, time, sys
from pathlib import Path
import subprocess as sp
from titles import overlay
d=Path(__file__).resolve().parent;w,h=1920,1080
src=Path(r'E:\B.视频与照片集\AI视频\纪中建模\深职大.mp4')
cv.setNumThreads(4)
x,y=np.meshgrid(np.arange(w,dtype='f'),np.arange(h,dtype='f'))
rad=((x/w-.5)**2+(y/h-.5)**2)
vig=cv.merge([1.034-.55*rad]*3)
opt=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST)
opt.setFinestScale(1)
def raw(f):
 a=cv.imread(str(d/'frames'/f'f{f:04d}.jpg'))
 if a is None or a.shape!=(1080,1920,3):raise IOError(f'Missing full frame {f}')
 return a
def mini(a):
 return cv.cvtColor(cv.resize(a,(480,270),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
def blur(im,gray,nextg,f):
 if f<145 or f>697:return im
 v=opt.calc(gray,nextg,None)
 v=cv.GaussianBlur(v,(7,7),1.5)
 speed=np.linalg.norm(v,axis=2)
 # A small shutter keeps the lettering on passing buildings legible.
 factor=.106 if f<652 else .112
 v*=np.minimum(factor,3.2/np.maximum(speed,.01))[:,:,None]*4
 vx,vy=cv.split(cv.resize(v,(w,h),interpolation=cv.INTER_LINEAR))
 a=im.astype(np.uint16)*4
 for k in [-1,-.67,-.34,.34,.67,1]:
  a+=cv.remap(im,x+k*vx,y+k*vy,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
 return cv.convertScaleAbs(a,alpha=.1)
def grade(im,f):
 # Preserve the light on the gate, the sky and the reflections.
 gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
 # Lift distant campus details smoothly as the drone gains altitude.
 t=min(1,max(0,(f-207)/36),max(0,(423-f)/40))
 t=t*t*(3-2*t)
 if t>0:
  ramp=np.arange(256,dtype='f')/255
  im=cv.LUT(im,(255*ramp**(1-.189*t)+.5).astype('uint8'))
  gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
 a=cv.addWeighted(im,1.148+.078*t,cv.cvtColor(gray,cv.COLOR_GRAY2BGR),-.092-.078*t,1.0)
 small=cv.resize(im,(480,270),interpolation=cv.INTER_AREA)
 bright=cv.subtract(small,(148,144,141,0))
 halo=cv.addWeighted(cv.GaussianBlur(bright,(0,0),2.1),.25,cv.GaussianBlur(bright,(0,0),9),.42,0)
 a=cv.add(a,cv.resize(halo,(w,h)))
 a=cv.multiply(a,vig,dtype=cv.CV_8U)
 return a
def title(img,f,s):
 im=overlay(f,w*s,h*s)
 box=im.getbbox()
 if box:
  a,b,c,e=box;top=np.array(im.crop(box))
  region=img[b:e,a:c];alpha=top[:,:,3:].astype('f')/255
  region[:]=region*(1-alpha)+top[:,:,2::-1]*alpha
 return img
def part(s,k):return d/'stage'/f'v{s}-{k}.mp4'
def export(s):return d/('纪中·全校飞越_'+('1080p' if s==1 else '4K')+'.mp4')
def write(f0,stop):
 (d/'stage').mkdir(exist_ok=True)
 writers={}
 for s in (1,2):
  name=part(s,f0)
  cmd=['ffmpeg','-nostdin','-v','error','-y','-filter_threads','2','-f','rawvideo','-r','30','-pixel_format','bgr24','-video_size',f'{w*s}x{h*s}','-i','-','-vf','scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','fast' if s==1 else 'veryfast','-threads','5' if s==2 else '4','-crf','16' if s==1 else '17','-video_track_timescale','90000','-an',str(name)]
  writers[s]=sp.Popen(cmd,stdin=sp.PIPE)
 a=raw(f0)
 gray=mini(a)
 for f in range(f0,stop):
  b=raw(f+1) if f<752 else a
  g=mini(b)
  im=grade(blur(a,gray,g,f),f)
  a,gray=b,g
  for s in (2,1):
   hi=cv.resize(im,(w*2,h*2),interpolation=cv.INTER_LANCZOS4) if s==2 else im
   writers[s].stdin.write(title(hi,f,s).data)
  if f%25==0:print(f,flush=True)
 for s,p in writers.items():
  p.stdin.close();assert p.wait()==0
 print(f0,stop,'complete',flush=True)
def mux(s):
 ff=d/'stage'/f'list{s}.txt'
 ff.write_text(''.join(f"file '{part(s,a).name}'\nduration {(b-a)/30:.8f}\n" for a,b in [(0,151),(151,255),(255,385),(385,497),(497,642),(642,753)]))
 sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(ff),'-i',str(src),'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-metadata','title=中山纪念中学 · 全校飞越','-metadata','comment=翠亨校本部 | 三维生长与飞越','-c','copy','-bsf:v','setts=pts=round(PTS/3000)*3000:dts=round(DTS/3000)*3000:duration=3000','-movflags','+faststart','-video_track_timescale','90000',str(export(s))],check=True)
if __name__=='__main__':
 for start,end in [(0,151),(642,753),(151,255),(255,385),(385,497),(497,642)]:
  if all(part(s,start).exists() and part(s,start).stat().st_size>100000 for s in (1,2)):continue
  while not all((d/'frames'/f'f{n:04d}.jpg').exists() for n in range(start,min(753,end+1))):time.sleep(3)
  time.sleep(1)
  write(start,end)
 for s in [1,2]:mux(s)
