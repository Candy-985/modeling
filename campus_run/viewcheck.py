import numpy as np, json,sys
from pathlib import Path
from math import *
d=Path(__file__).parent
marks=json.loads((d/'coverage.json').read_text(encoding='utf8'))
xy=np.array([m[1:] for m in marks])
def coverage(route):
 pts=[]
 for x,y,z,heading,pitch,roll,l in route:
  a,b,c=map(radians,[heading,pitch,roll])
  right=np.array([cos(a),-sin(a),0])
  forward=np.array([sin(a)*cos(b),cos(a)*cos(b),sin(b)])
  up=np.cross(right,forward)
  q=np.array([right*cos(c)+up*sin(c),up*cos(c)-right*sin(c),forward]).T
  raw=(xy-[x,y,z])@q
  val=raw[:,:2]*l/np.maximum(.01,raw[:,2:])/[18,10.125]
  pts.append(np.c_[val,raw[:,2:]])
 p=np.array(pts)
 return p
if __name__=='__main__':
 for k in ('one_take','campus_run'):
  r=np.array(json.loads((d.parent/k/'route.json').read_text()))
  p=coverage(r)
  x,y,z=p.transpose(2,0,1)
  valid=(abs(x)<.92)&(abs(y)<.90)&(z>0)&(z<360)
  print(k,len(marks),'visible for 8f',sum(valid.sum(0)>=8),'Visible for 1f',sum(valid.sum(0)>0))
  for i,num in enumerate(valid.sum(0)):
   if num<10 and k=='campus_run':print(marks[i][0],num)
  if k=='campus_run':
   np.save(d/'results.npy',p)

