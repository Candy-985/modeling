import numpy as np,json
from pathlib import Path
d=Path(__file__).parent
R=np.array(json.loads((d.parent/'route.json').read_text()))
def project(r,points):
 x,y,z,yaw,pitch,roll,l=r
 a,b,c=np.radians([yaw,pitch,roll]);right=np.array([np.cos(a),-np.sin(a),0])
 fore=np.array([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b)]);up=np.cross(right,fore)
 q=np.array([right*np.cos(c)+up*np.sin(c),up*np.cos(c)-right*np.sin(c),fore]).T
 v=(points-[x,y,z])@q;pts=v[:,:2]/v[:,2:]*l/np.array([36,-20.25])+.5
 return pts[v[:,2]>0.1]
def screen(r):
 points=np.array([[x,y,h] for x in range(-135,-66,3) for y in range(-36,31,3) for h in [0,5] if ((x+104)/40)**2+((y+2)/39)**2<1.1])
 pts=project(r,points)
 if not len(pts):return None
 low=np.maximum(0,pts.min(axis=0)-.023);hi=np.minimum(1,pts.max(axis=0)+.023)
 if not (low<hi).all():return None
 return list((np.r_[low,hi]*[1920,1080,1920,1080]).astype(int).tolist())
if __name__=='__main__':
 def weight(i,j):
  t=np.clip((np.arange(len(R))-i)/(j-i),0,1);return t*t*(3-2*t)
 amp=weight(1146,1168)*(1-weight(1170,1191))
 R[:,2]+=amp*10.8;R[:,4]-=amp*5.6;R[:,3]+=amp*.7;R[:,5]+=amp*5.2
 R[:,6]+=amp*4.2
 (d/'route.json').write_text(json.dumps(R.round(6).tolist()))
 rois=[screen(r) for r in R];(d/'roi.json').write_text(json.dumps(rois))
 for i,x in enumerate(rois):
  if x and (i%35==0 or not rois[i-1] or i==len(R)-1 or not rois[i+1]):print(i,x)

