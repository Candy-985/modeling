from pathlib import Path
import json,numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
d=Path(__file__).resolve().parent
orig=d/'route1553.json'
route=d/'route.json'
if not orig.exists():orig.write_bytes(route.read_bytes())
old=np.asarray(json.loads(orig.read_text())[:1553])
k=np.asarray([
 [1540,*old[1540]], [1552,*old[1552]], [1564,0,-31.5,5.7,-360,6,0,24],
 [1584,1,-42,16,-361,-7,1,22],[1608,4,-76,46,-363,-20,2,20], 
 [1630,25,-123,92,-377,-25,-4,18], [1665,84,-211,166,-396,-30,-7,18],
 [1700,188,-293,258,-409,-31,-4,18], [1740,318,-323,352,-417,-32.5,0,18],
 [1780,445,-270,424,-426.2,-32.7,2,20.2], [1825,528,-164,471,-437,-33.1,0,22.6],
 [1880,565,-60,502,-445,-33.2,0,24.8], [1952,572,4,510,-450.3,-32.7,0,26.2]])
t=np.arange(1553,1953)
out=np.empty((1953,7))
out[:1553]=old
out[t]=CubicSpline(k[:,0],k[:,1:],axis=0)(t)
out[t,3:]=PchipInterpolator(k[:,0],k[:,4:],axis=0)(t)
route.write_text(json.dumps(out.round(6).tolist()))
print(len(out),'frames, distance',np.linalg.norm(np.diff(out[:,:3],axis=0),axis=1).sum())
