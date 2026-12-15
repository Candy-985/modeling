"""Read inscription measurements from public documentary views as closed paths for Blender."""
from pathlib import Path
import cv2 as cv,numpy as np,json
d=Path(__file__).resolve().parent
def contours(a,mn=1.45,eps=.49):
 res=[]
 for c in cv.findContours(np.uint8(a),cv.RETR_TREE,cv.CHAIN_APPROX_SIMPLE)[0]:
  if cv.contourArea(c)<mn: continue
  q=cv.approxPolyDP(c,eps,True)[:,0].astype(float)
  if len(q)<3:continue
  for k in range(2):q=np.stack((q*.79+np.roll(q,1,0)*.21,q*.79+np.roll(q,-1,0)*.21),axis=1).reshape(-1,2)
  res.append(q)
 return res
img=cv.imread(str(d/'research/motto/motto_2011.png')).astype('f')
b,g,r=img.transpose(2,0,1)
Y,X=np.indices(b.shape)
inside=(((X>62)&(X<408)&(Y>305)&(Y<365))|((X>551)&(X<881)&(Y>297)&(Y<367))|((X>45)&(X<80)&(Y>291)&(Y<=306)))
mask=(inside&(r<83)&(b-r>15))
print('motto',np.sum(mask))
left=[]
for q in contours(mask):
 x,y=q.T
 left.append(np.stack(((x-478)*.012125,1.622-(y-333-(x-478)*.011)*.01225),axis=-1).round(5).tolist())
img=cv.imread(str(d/'research/jzr/web0.jpg')).astype('f')
b,g,r=img.transpose(2,0,1)
Y,X=np.indices(b.shape)
roi=(Y>=195)&(Y<=338)&(X>215)&(X<727)
red=roi&(r-g>54)&(r-b>37)&(g<93)
right=[]
for q in contours(red,8,.85):
 x,y=q.T
 right.append(np.stack(((x-472)*.0050,1.68-(y-272-(x-472)*.032)*.0050),axis=-1).round(5).tolist())
print('seal',len(left),len(right))
for name,parts in [('motto',left),('jzr',right)]:
 (d/(name+'.json')).write_text(json.dumps(parts))
 for k in parts:
  a=np.array(k)
  if np.linalg.norm(a.ptp(axis=0) if hasattr(a,'ptp') else np.ptp(a,axis=0))>.26: print(np.round(a.min(0),2),np.round(a.max(0),2))

