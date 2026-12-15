import json,math,bpy,numpy as np
from pathlib import Path
from mathutils import Vector
d=Path(__file__).parent
route=json.loads((d/'route.json').read_text())
sc=bpy.context.scene;sc.frame_set(1210)
dg=bpy.context.evaluated_depsgraph_get()
out=[]
for title,prefix,target,cfg in [('银色雕塑','托球雕塑',(-64,21.5,4.2),[1264,1289]),('红绿篮球场','红绿篮球场',(-92,-3,.23),[1150,1285])]:
 entries=[]
 for f in range(*cfg):
  x,y,z,heading,pitch,roll,l=route[f]
  a,b,c=map(math.radians,[heading,pitch,roll])
  right=np.array([math.cos(a),-math.sin(a),0])
  forward=np.array([math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)])
  up=np.cross(right,forward)
  q=np.array([right*math.cos(c)+up*math.sin(c),up*math.cos(c)-right*math.sin(c),forward]).T
  raw=(np.asarray(target)-[x,y,z])@q
  if raw[2]<0:continue
  u,v=raw[:2]*l/raw[2]/[18,10.125]
  if abs(u)>.93 or abs(v)>.9:continue
  start=Vector([x,y,z]);delta=Vector(target)-start
  hit,loc,n,idx,ob,mat=sc.ray_cast(dg,start,delta.normalized(),distance=delta.length+7)
  if hit and ob.name.startswith(prefix):entries.append([round(float(u*u+v*v),4),f,round(float(1+u)*50,3),round(float(1-v)*50,3),ob.name])
 print(title,sorted(entries)[:6])
 out.append([title,entries])
(d/'supplemental.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')

