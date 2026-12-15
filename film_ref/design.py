"""3D projection graphics, exposure, bloom and final titles."""
from pathlib import Path
from math import *
import numpy as np,cv2 as cv,json,sys
from PIL import Image
from scipy.spatial.transform import Rotation
from flight import camera,marks,cuts
from titles import overlay
d=Path(__file__).resolve().parent
W,H=1920,1080
cv.setNumThreads(3)
x,y=np.meshgrid(np.linspace(-1,1,W,dtype='f'),np.linspace(-1,1,H,dtype='f'))
dist=x*x+y*y
base=(np.array([23,15,4],np.float32)[None,None,:]*(1-.29*dist[:,:,None])).astype('uint8')
noise=np.random.default_rng(323).normal(0,1.4,(H,W)).astype(np.int16)
blue=(np.array([88,55,23],np.float32)[None,None,:]*(1-.33*dist[:,:,None])+noise[:,:,None]).clip(0,255).astype('uint8')
shade=cv.merge([np.maximum(0.74,1.026-.135*dist)]*3)
edge=np.maximum(.1,1.12-.55*dist)
def blend(fg,bg,alpha):
 a=cv.merge([alpha]*3) if alpha.ndim==2 else alpha
 return cv.add(cv.multiply(fg,a,scale=1/255,dtype=cv.CV_8U),cv.multiply(bg,255-a,scale=1/255,dtype=cv.CV_8U))
def overlay_alpha(dst,im):
 box=im.getbbox()
 if not box:return dst
 l,t,r,b=box
 rgba=np.asarray(im.crop(box))
 dst[t:b,l:r]=blend(cv.cvtColor(rgba,cv.COLOR_RGBA2BGR),dst[t:b,l:r],rgba[:,:,3])
 return dst
def points(f):
 p,at,l,r,ortho=camera(f)
 # Basis defined by Blender's -Z forward, Y up.
 v=np.subtract(at,p)
 v=v/np.linalg.norm(v);right=np.cross(v,[0,0,1]);right/=np.linalg.norm(right)
 up=np.cross(right,v)
 cr,sr=cos(radians(r)),sin(radians(r))
 mat=np.array([right*cr+up*sr,up*cr-right*sr,v]).T
 def project(xyz):
  c=(np.asarray(xyz)-p)@mat
  scale=(W/ortho if ortho else W*l/(36*np.maximum(c[...,2:3],1)))
  return np.asarray([W/2,H/2])+c[...,:2]*[1,-1]*scale
 return project
def plane(f):
 project=points(f)
 bg=blue.copy() if f>550 else base.copy()
 grid=np.zeros_like(bg)
 def draw(seq,col,th=1,close=False):
  p=(project(seq)*8).round().astype('int32')
  cv.polylines(grid,[p],close,col,th,cv.LINE_AA,3)
 if f<31:
  height=9.3+min(1,f/21)*19.9
  power=min(1,(24-f)/6)
  if power<=0:return bg
  z=np.arange(8.75,36,4.11)
  for h in z:
   if h<height-3:continue
   draw([(-21,62,h),(21,62,h)],(194,169,140))
   draw([(-21,62,h),(-21,89,h),(21,89,h),(21,62,h)],(124,101,82))
  for xl in np.arange(-18,19,3):
   draw([(xl,62,max(8,height-3)),(xl,62,34)],(137,198,251) if xl%6==0 else (130,160,201))
   draw([(xl,62,29.3),(xl,89,29.3)],(144,122,113))
   for h in z:
    if h<height-3:continue
    u,v=project((xl,62,h)).round().astype('int32')
    cv.circle(grid,(u,v),2,(172,213,255),-1,cv.LINE_AA)
  draw([(-18.1,62,height),(18.1,62,height)],(165,229,255),2)
  return cv.addWeighted(bg,1,grid,power,0)
 if 76<=f<113:return bg
 mapmode=f>550
 ox,oy=-229,37
 def pos(a,r):return (ox+r*cos(a),oy+r*sin(a),-12.5)
 for i in range(-23,24):
  k=i*39
  col=((75,58,29) if i%5 else (109,84,51)) if not mapmode else ((23,18,12) if i%5 else (37,26,16))
  draw([(ox+k,oy-890,-13),(ox+k,oy+890,-13)],col)
  draw([(ox-890,oy+k,-13),(ox+890,oy+k,-13)],col)
 for rr in [555,563,695]:
  draw([pos(a,rr) for a in np.linspace(0,tau,380)],(116,88,52) if not mapmode else (43,33,23),1,True)
 for i in range(360):
  a=radians(i)
  draw([pos(a,566),pos(a,566+(13 if i%5==0 else 4))],(142,115,84) if not mapmode else (64,47,39))
 grid=cv.multiply(grid,cv.merge([edge]*3),dtype=cv.CV_8U)
 return cv.add(bg,grid)
def photographic(a,f):
 # Re-introduce fine roof details after OptiX. Preserve light colour in reflections.
 v=1.16 if f<476 else 1.2
 lum=cv.cvtColor(a,cv.COLOR_BGR2GRAY)
 neutral=cv.cvtColor(lum,cv.COLOR_GRAY2BGR)
 col=cv.addWeighted(a,v,neutral,1-v,0)
 if f<476:
  col=cv.addWeighted(col,1.066,neutral,0,-10)
 else:col=cv.addWeighted(col,1.055,neutral,0,-6)
 sharp=cv.addWeighted(col,1.19,cv.GaussianBlur(col,(5,5),1.02),-.19,0)
 mini=cv.resize(a,(384,216),interpolation=cv.INTER_AREA)
 light=cv.subtract(mini,(175,175,175,0))
 glow=cv.addWeighted(cv.GaussianBlur(light,(0,0),2.6),.42,cv.GaussianBlur(light,(0,0),11),.52,0)
 return cv.add(sharp,cv.resize(glow,(W,H),interpolation=cv.INTER_LINEAR))
def frame(f,source=None,letter=True):
 ismap=551<=f<626
 trans=ismap or f<151
 if source is None:
  p=d/'frames'/('f%04d.'%f+('png' if trans else 'jpg'))
  if not p.exists():p=d/'tests'/p.name
  a=cv.imread(str(p),cv.IMREAD_UNCHANGED)
 else:a=source
 if a is None:raise ValueError('Missing frame %d'%f)
 if a.shape[:2]!=(H,W):a=cv.resize(a,(W,H),interpolation=cv.INTER_CUBIC)
 pts=None
 if trans:
  bg=plane(f)
  alpha=a[:,:,3].copy()
  col=a[:,:,:3].copy()
  if ismap:
   pts={k:tuple(points(f)(v)) for k,v in marks.items()}
   col=photographic(col,f)
   col=cv.addWeighted(col,1.09,col,0,-7)
   dim=cv.GaussianBlur(cv.resize(alpha,(480,270)),(0,0),4)
   dim=cv.warpAffine(dim,np.float32([[1,0,0],[0,1,5]]),(480,270))
   bg=blend(np.zeros_like(bg),bg,cv.convertScaleAbs(cv.resize(dim,(W,H)),alpha=.62))
  else:
   col=cv.addWeighted(col,1.16,col,0,-16)
   if f<31:
    alpha[col[:,:,0]<6]=0
  img=blend(col,bg,alpha)
 else:img=photographic(a,f)
 img=cv.multiply(img,shade,dtype=cv.CV_8U)
 if letter:overlay_alpha(img,overlay(f,W,H,pts))
 return img
if __name__=='__main__':
 (d/'look').mkdir(exist_ok=True)
 for key in sys.argv[1:]:
  f=int(key);im=frame(f)
  cv.imwrite(str(d/'look'/('f%04d.jpg'%f)),cv.resize(im,(960,540),interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,94])

