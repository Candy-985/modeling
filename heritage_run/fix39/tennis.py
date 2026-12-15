import math,bpy,sys,json
from pathlib import Path
import numpy as np
from mathutils import Vector
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d))
from course import project
sc=bpy.context.scene;sc.frame_set(1170);dg=bpy.context.evaluated_depsgraph_get()
R=json.loads((d/'route.json').read_text())
def ray(s,t):
 v=Vector(s);dv=Vector(t)-v
 h,q,_,_,o,_=sc.ray_cast(dg,v,dv.normalized(),distance=dv.length+4)
 return o.name if h else ''
p=sc.objects['网球场组.001']
print('court',p.location,p.dimensions)
results=[]
for x in [-339,-320,-356,-328,-348]:
 for y in [-12.8,-17,-8]:
  target=[x,y,.17]
  for f,r in enumerate(R[150:1553],150):
   loc=project(r,np.array([target]))
   if len(loc) and ((loc>.05)&(loc<.95)).all() and np.linalg.norm(np.array(r[:3])-target)<495 and ray(r[:3],target)==p.name:
    results.append([float(np.linalg.norm(loc-.5)+.002*np.linalg.norm(np.array(r[:3])-target)),f,float(loc[0][0]),float(loc[0][1]),target])
print(sorted(results)[:5])
(d/'tennis.json').write_text(json.dumps(sorted(results)[:15]))

