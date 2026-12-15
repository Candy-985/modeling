from pathlib import Path
import bpy,json,re
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
d=Path(__file__).resolve().parent
sc=bpy.context.scene
sc.frame_set(270)
dg=bpy.context.evaluated_depsgraph_get()
marks=json.loads((d/'coverage.json').read_text(encoding='utf8'))
route=np.array(json.loads((d/'route.json').read_text()))
vis=json.loads((d/'sight.json').read_text())
points=json.loads(re.search('const data=(.+);', (d/'建筑导览.html').read_text(encoding='utf8')).group(1))
p=np.load(d/'results.npy')
data={}
for i,(name,x,y,z) in enumerate(marks):
 entries={}
 for f in np.where((np.abs(p[:,i,0])<.95)&(np.abs(p[:,i,1])<.92)&(p[:,i,2]>1)&(p[:,i,2]<380)&(np.arange(len(p))>=150))[0]:
  f=int(f)
  a=Vector(route[f,:3]);b=Vector((x,y,z));direction=b-a
  success,loc,n,idx,ob,mat=sc.ray_cast(dg,a,direction.normalized(),distance=direction.length+65)
  if not ob or ob.hide_render:continue
  entries[f]=[round((loc-b).length,2),ob.name if ob else '-']
 data[name]=entries
 chosen=min(points,key=lambda q:np.linalg.norm((p[q[2],i,:2]-[q[3]*.02-1,1-q[4]*.02])))
 f=chosen[2]
 print(i,name,f,entries.get(f),min(entries.values()))
(d/'rays.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')


