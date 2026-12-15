import numpy as np
dg=bpy.context.evaluated_depsgraph_get()
col=[]
for i in range(151,len(route)-1):
 v=Vector(route[i][:3]);e=Vector(route[i+1][:3]);direction=e-v
 for offset in [(0,0,0),(.26,0,0),(-.26,0,0),(0,0,.26),(0,0,-.26)]:
  b,loc,n,idx,ob,mat=sc.ray_cast(dg,v+Vector(offset),direction.normalized(),distance=direction.length)
  if b and not ob.hide_render:col.append((i,offset,ob.name))
print('collision',len(col),col[:20],flush=True)
(d/'collisions.json').write_text(json.dumps(col,ensure_ascii=False),encoding='utf8')

