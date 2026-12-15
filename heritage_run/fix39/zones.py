from pathlib import Path
import json, numpy as np
from course import project
d=Path(__file__).parent
route=np.asarray(json.loads((d/'route.json').read_text()))
ranges=[(476,562),(654,684),(850,900),(913,958),(995,1082),(1098,1143),(1595,1952)]
target=np.array([[x,y,z] for x in np.arange(-145,-60,3.0) for y in np.arange(-42,33,3.0) for z in [0,9] if ((x+102)/45)**2+((y+4)/44)**2<1.2 and (x<-80 or -24<y<24)])
def zone(i):
 pts=project(route[i],target)
 if len(pts)<2:return None
 xx,yy=pts.T
 scale=np.array([1920,1080])
 lo=np.maximum(0,np.floor(pts.min(0)*scale/16)*16-48).astype(int)
 hi=np.minimum(scale,np.ceil(pts.max(0)*scale/16)*16+48).astype(int)
 if np.min(hi-lo)<16:return None
 return list(np.r_[lo,hi].tolist())
z={str(i):zone(i) for a,b in ranges for i in range(a,b+1) if zone(i)}
(d/'zones.json').write_text(json.dumps(z))
print(len(z),sum((b-a)*(f-c) for a,c,b,f in z.values())/2073600)
print(list(z.items())[::40])

