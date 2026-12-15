from pathlib import Path
import bpy,json,math
import numpy as np
from mathutils import Vector
d=Path(__file__).resolve().parent
sc=next(s for s in bpy.data.scenes if s.name.startswith('04'))
bpy.context.window.scene=sc
dg=bpy.context.evaluated_depsgraph_get()
marks=json.loads((d/'coverage.json').read_text(encoding='utf8'))
route=np.array(json.loads((d/'route.json').read_text()))
p=np.load(d/'results.npy')
dist=np.linalg.norm(np.array([a[1:] for a in marks])[None]-route[:,None,:3],axis=2)
v=((abs(p[:,:,0])<.94)&(abs(p[:,:,1])<.93)&(p[:,:,2]>0)&(dist<335))
v[:150]=False
res={}
for i,(name,x,y,z) in enumerate(marks):
 ok=[];hit={}
 for f in np.where(v[:,i])[0]:
  a=Vector(route[f,:3]);b=Vector((x,y,z));direction=b-a
  success,loc,n,idx,ob,mat=sc.ray_cast(dg,a,direction.normalized(),distance=direction.length)
  if not success or (loc-b).length<max(9,min(32,dist[f,i]*.145)) or (name[:2] in ob.name):ok.append(int(f))
  elif ob:hit[ob.name]=hit.get(ob.name,0)+1
 res[name]=ok
 if len(ok)<8:print(name,len(ok),sorted(hit.items(),key=lambda x:-x[1])[:2])
print('estimated',sum(1 for q in res.values() if len(q)>=8),'out of',len(res))
(d/'sight.json').write_text(json.dumps(res,ensure_ascii=False),encoding='utf8')
for f in range(150,752):
 a=Vector(route[f,:3]);b=Vector(route[f+1,:3]);direction=b-a
 if direction.length<1e-5:continue
 for margin in [(0,0,0),(.5,0,0),(-.5,0,0),(0,0,-.5),(0,0,.5)]:
  success,loc,n,idx,ob,mat=sc.ray_cast(dg,a+Vector(margin),direction.normalized(),distance=direction.length)
  if success:print('collision',f,margin,ob.name)
print('done')

