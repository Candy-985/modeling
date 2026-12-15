"""Measure the projected position of each feature with the active camera and test direct sight lines."""
from pathlib import Path
import json,math,bpy
import numpy as np
from mathutils import Vector
d=Path(__file__).resolve().parent
sc=bpy.context.scene;sc.frame_set(410)
dg=bpy.context.evaluated_depsgraph_get()
read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
route=read(d/'route.json')
hits=[]
for i in range(150,len(route)-1):
 v=Vector(route[i][:3]);e=Vector(route[i+1][:3]);direction=e-v
 for offset in [(0,0,0),(.3,0,0),(-.3,0,0),(0,0,.3),(0,0,-.3)]:
  b,loc,n,idx,ob,mat=sc.ray_cast(dg,v+Vector(offset),direction.normalized(),distance=direction.length)
  if b and not ob.hide_render:hits.append((i,offset,ob.name))
print('collision',len(hits),hits[:15],flush=True)
(d/'collisions.json').write_text(json.dumps(hits,ensure_ascii=False),encoding='utf8')
marks=read(d.parent/'campus_run/coverage.json')
north=read(d/'north_points.json')
new=[]
for i,(name,x,y,z) in enumerate(marks):
 if name in north:new.append(north.pop(name));continue
 new.append([{'山顶亭':'文昌阁','心镜湖':'心境湖','体育馆':'小球馆','校史馆与大礼堂':'庆龄堂'}.get(name,name),x,y,z])
new+=list(north.values())
new.extend([['校记碑',0,48.83,6.0],['纪中人',-65.2,-10.8,1.81],['校训碑',-50.15,11.2,1.64],['中山广场',0,-15.72,1.57],['庆龄广场升旗台',-234.4,18,4],['兰溪湖',-230,-176,.2],['寿屏公园石阶',3,125,18],['西门综合教学楼',-435,-170,17],['天井花园',-448,-163,.25]])
for i,(x,y) in enumerate([(-32,-16),(0,-16),(32,-16),(-16,23.5),(-16,43.5)]):
 new.append(['综合教学楼 '+str(i+1),-435+.89*x,-156+.89*y,17])
new[66]=['文昌阁',3,141,29]
marks=new
assert len(set(n[0] for n in marks))==len(marks)
(d/'coverage.json').write_text(json.dumps(marks,ensure_ascii=False),encoding='utf8')
xy=np.array([m[1:] for m in marks])
pts=[]
for x,y,z,heading,pitch,roll,l in route:
 a,b,c=map(math.radians,[heading,pitch,roll])
 right=np.array([math.cos(a),-math.sin(a),0])
 forward=np.array([math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)])
 up=np.cross(right,forward)
 q=np.array([right*math.cos(c)+up*math.sin(c),up*math.cos(c)-right*math.sin(c),forward]).T
 raw=(xy-[x,y,z])@q
 val=raw[:,:2]*l/np.maximum(.01,raw[:,2:])/[18,10.125]
 pts.append(np.c_[val,raw[:,2:]])
p=np.array(pts[:1553]);np.save(d/'results.npy',p)
data={}
for i,(name,x,y,z) in enumerate(marks):
 entries={}
 for f in np.where((np.abs(p[:,i,0])<.953)&(np.abs(p[:,i,1])<.93)&(p[:,i,2]>1)&(p[:,i,2]<490)&(np.arange(len(p))>=150))[0]:
  f=int(f)
  a=Vector(route[f][:3]);b=Vector((x,y,z));direction=b-a
  success,loc,n,idx,ob,mat=sc.ray_cast(dg,a,direction.normalized(),distance=direction.length+54)
  if not ob or ob.hide_render:continue
  entries[f]=[round((loc-b).length,2),ob.name]
 data[name]=entries
 print(i,name,len(entries),min(entries.values(),default=None))
(d/'rays.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
