import bpy,bmesh,json,sys,numpy as np
from mathutils import Vector,Quaternion
from math import *
from monuments import Geo,collection,light,mat,obj
from pathlib import Path
cx,cy,theta=-105,-3.55,radians(-47)
A,B=cos(theta),sin(theta)
def xy(u,v):return cx+A*u-B*v,cy+B*u+A*v
def uv(x,y):return (x-cx)*A+(y-cy)*B,-(x-cx)*B+(y-cy)*A
def dist(x,y):
 a,b=uv(x,y);return max(abs(a)-22.22,abs(b)-13.83)
def disable(o):
 o.hide_render=True;o.hide_viewport=True
def cull(o,fn):
 o.data=o.data.copy()
 bm=bmesh.new();bm.from_mesh(o.data)
 bm.faces.ensure_lookup_table()
 togo=set()
 for f in bm.faces:
  if f.verts[0] in togo:continue
  if fn(f,o.matrix_world@f.calc_center_median()):
   stack=[f.verts[0]]
   while stack:
    v=stack.pop()
    if v in togo:continue
    togo.add(v);stack.extend(e.other_vert(v) for e in v.link_edges)
 bmesh.ops.delete(bm,geom=list(togo),context='VERTS')
 bm.to_mesh(o.data);bm.free()
 print('trimmed',len(togo),o.name)
def fix(sc,d):
 C=collection(sc,'66  |  皓东堂西南 · 三联篮球场与林荫路')
 for o in list(sc.objects):
  if o.name.startswith(('红绿篮球场 ·','篮架 · 蓝色包垫','校道旁 · 双层黑链','场边灯')): disable(o)
  x,y,z=o.location
  if -141<x<-65 and -40<y<36:
   if ('远景' in o.name and (dist(x,y)<6 or (-115<x<-94 and y<-22))) or '弧臂路灯' in o.name or '夕灯' in o.name: disable(o)
   if '林下榕荫' in o.name and y<1:o.location=(-72.1,4.0,-.03)
 o=sc.objects['校道 · 车道与浅色路肩'];walk,asphalt,path=[sl.material for sl in o.material_slots]
 cull(o,lambda f,c:f.index in [123,139,209,223,627,639])
 o=sc.objects['校园路网 · 路缘石与行人过街线'];edge,white,yellow=[sl.material for sl in o.material_slots]
 cull(o,lambda f,c: -119.9<c.x<-42 and -10<c.y<31)
 m=Geo()
 def stripe(coords,width,z,h,material):
  p=[Vector(t) for t in coords];u=[(b-a).normalized() for a,b in zip(p,p[1:])]
  n=[Vector((-a.y,a.x)) for a in u]
  shifts=[n[0]]+[(a+b)/max(.95,1+a.dot(b)) for a,b in zip(n,n[1:])]+[n[-1]]
  ed=[(point-v*width/2,point+v*width/2) for point,v in zip(p,shifts)]
  for a,b in zip(ed,ed[1:]):
   base=[a[0],b[0],b[1],a[1]]
   m.loft([[(*k,t) for k in base] for t in (z,h)],material)
  return ed
 def border(e):
  for j in (0,1):
   k=[p[j] for p in e]
   stripe(k,.14,.091,.137,edge)
   stripe([p.lerp(s[1-j],.045) for p,s in zip(k,e)],.088,.105,.113,white)
 route=[(-42,-2),(-62,-2.4),(-70,-3.1),(-75,-1.9),(-98.5,21.2),(-105.5,24.5),(-114,29),(-132,84),(-161,116),(-172,178),(-197,205)]
 # Retain the original distant road and markings, and route the local bend outside the playing area.
 def softer(line):
  inside=line[1:7];return [line[0]]+[tuple(a*.75+b*.25) for i in range(1,7) for a,b in [(Vector(line[i]),Vector(line[i-1])),(Vector(line[i]),Vector(line[i+1]))]]+line[7:]
 route=softer(route)
 stripe(route,8.321,-.11,.071,walk);street=stripe(route,7,.05,.104,asphalt)
 border(street[:13])
 for i,(a,b) in enumerate(zip(route[:12],route[1:13])):
  a,b=Vector(a),Vector(b);u=(b-a).normalized();length=(b-a).length
  if length<3.82:continue
  k=max(1,round(length/6.2))
  for j in range(k):
   c=a.lerp(b,(j+.5)/k);stripe([c-1.08*u,c+1.08*u],.124,.105,.115,yellow)
 for i,(pts,w) in enumerate([([(-278,-3),(-249,-9),(-202,-12),(-190,-32),(-145,-14),(-135,-9.7),(-128.4,-9.2),(-110.2,-29.0),(-105.1,-34.4)],4.6),([(-16,-25),(-30,-26),(-68,-20.4),(-79.6,-20.8),(-92.9,-33.2),(-98,-34.4),(-105.1,-34.4),(-110.1,-35.5),(-115,-42),(-127,-59)],4.1)]):
  stripe(pts,w+1.32,-.109,.067+i*.006,walk);stripe(pts,w,.048,.108+i*.016,path)
 stripe([(-67,-15.48),(-73.98,-15.55),(-80.67,-19.57)],2.26,-.075,.060,path)
 stripe([(-86.6,14.69),(-81.5,17.1),(-69.6,17.1)],2.7,-.088,.055,path)
 stripe([xy(0,14.2),xy(0,19.7)],2.94,-.095,.078,walk)
 stripe([xy(0,-14.2),xy(0,-19.4)],2.94,-.095,.062,walk)
 m.emit(C,'改道 · 行车道与绕场步道')
 court=obj(C,'三联场地 · 中心',None,None,(cx,cy,0));court.rotation_euler.z=theta
 court['依据']='按翠亨航拍中三处中圈的连线和场地长边定向，比例按模型邻接地物折算。'
 clay=mat('球场 · 砖红缓冲带','B45B43',.87,25)
 curb=mat('球场 · 磨石边','C8BBA9',.77,56)
 iron=mat('球场 · 链柱','243638',.36,0,.05,.63)
 g=Geo();g.box(0,0,-.024,45.44,28.54,.193,curb)
 g.box(0,0,.070,44.98,28.08,.026,clay)
 g.emit(C,'球场基座 · 下沉至土层',court,.019)
 floor=next(o for o in sc.objects if o.name.startswith('篮球场 · 弧线、罚球区与油漆区'))
 hoop=next(o for o in sc.objects if o.name.startswith('篮球架 · 钢化玻璃'))
 blue=mat('篮架 · 浅蓝防护','3D88A9',.41,0,.037,.25)
 for idx,x in enumerate([-14.8,0,14.8],1):
  for s in [0,-1,1]:
   q=(floor if s==0 else hoop).copy();C.objects.link(q);q.parent=court
   q.location=(x,0,-.039 if s==0 else -.037);q.rotation_euler.z=pi if s==-1 else 0
   q.scale=(.878,.878,1)
   q.name=('红绿篮球场 · 主场 '+str(idx)) if s==0 else ('三联场地 · 篮架 '+str(idx)+'-'+str(s))
   if s:
    for sl in q.material_slots:
     if sl.material and any(k in sl.material.name for k in ['防撞垫','翠绿烤漆','蓝色包垫']):sl.link='OBJECT';sl.material=blue
 g=Geo()
 def chain(u,v,lx,ly,n):
  for i in range(n+1):
   x=u+lx*i;y=v+ly*i
   g.disk(x,y,-.065,.083,.083,.844,iron,12);g.disk(x,y,.771,.095,.095,.042,iron,12)
   if i==n:continue
   for h in [.406,.739]:
    g.loft([[(x+lx*t+.019*cos(a)*(ly!=0),y+ly*t+.019*cos(a)*(lx!=0),h-.60*t*(1-t)+.019*sin(a)) for a in [j*tau/6 for j in range(6)]] for t in [k/14 for k in range(15)]],iron)
 for v in [14.51,-14.51]:
  chain(-22.23,v,2.55,0,8);chain(1.83,v,2.55,0,8)
 chain(22.98,-13.5,0,2.7,10)
 g.emit(C,'球场外 · 护链与出入口',court)
 light(C,court,'红绿场 · 顶光',(4,-7,18),(1,-1,0),2900,15,(.88,.936,1))
 light(C,court,'红绿场 · 侧光',(-17,18,16),(-6,1,0),1550,13,(1,.76,.48))
 tree=next(o for o in sc.objects if o.name.startswith('小叶榕 · 远景'))
 hedge=bpy.data.objects.get('岭南 · 修剪灌丛 1')
 for j,(x,y,size) in enumerate([(-133.9,6,8.2),(-134.3,-2.5,6),(-127.7,13.4,7),(-122.5,17.8,6),(-117,22.2,6.8),(-115.6,-34.1,4.5),(-104.6,-38.9,4),(-78.7,-26,5),(-74,-25.6,4.3),(-76.2,-11.4,4.4),(-80,13.5,5.1),(-86.6,21.7,5.3),(-73.3,23,4.9),(-93.7,22.9,4.5),(-75.3,7.6,6.2)]):
  q=tree.copy();C.objects.link(q);q.hide_render=False;q.hide_viewport=False;q.hide_set(False)
  q.location=(x,y,-.06);q.rotation_euler.z=1.83*j;q.scale*=size/tree.dimensions.z;q.name='球场外 · 榕荫'
 if hedge:
  for j in range(53):
   u=-21.5+j*.824
   if abs(u)<2.1:continue
   x,y=xy(u,-15.46)
   q=hedge.copy();C.objects.link(q);q.location=(x,y,-.05);q.rotation_euler.z=j*1.62;q.scale*=(.56+.04*sin(j))/hedge.dimensions.z;q.name='球场 · 低篱'
  for i in range(28):
   x=-76.6+i*.59;y=-17.44+.12*sin(i*.5)
   if x>-67.8 or -73.5<x<-71.6:continue
   q=hedge.copy();C.objects.link(q);q.location=(x,y,-.025);q.rotation_euler.z=i*2.19;q.scale*=.48/hedge.dimensions.z;q.name='场边花篱'
 route=json.loads((d/'route.json').read_text())
 cam=sc.camera
 for f in range(1146,1192):
  x,y,z,yaw,pitch,roll,lens=route[f]
  cam.location=(x,y,z)
  q=Quaternion((0,0,1),-radians(yaw))@Quaternion((1,0,0),radians(90+pitch))@Quaternion((0,0,1),radians(roll))
  sc.frame_set(f)
  if q.dot(cam.rotation_quaternion)<0:q.negate()
  cam.location=(x,y,z)
  cam.rotation_quaternion=q
  cam.data.lens=lens
  for k in ['location','rotation_quaternion']:cam.keyframe_insert(data_path=k,frame=f)
  cam.data.keyframe_insert(data_path='lens',frame=f)
 sc.frame_set(1170)
def run(sc,job,args,d,top):
 r=sc.render
 if job not in ['verify','hero','rerender']:fix(sc,d)
 if job=='main':
  sc.cycles.samples=5;sc['场地校正']='三块并列红绿篮球场，天象馆与皓东堂之间。校道、路缘线及护链沿场地外缘绕行，角度和距离按航拍估算。'
  sc.timeline_markers.new('红绿篮球场',frame=1170)
  sc.frame_set(1170)
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(d/'中山纪念中学_翠亨记忆.blend'),compress=True,copy=True)
  top('corrected')
 if job in ['main','rerender']:
  r.resolution_x=1920;r.resolution_y=1080;r.use_overwrite=False
  r.filepath=str(d/'frames/f')
  sc.frame_start=int(args[1]);sc.frame_end=int(args[2]);sc.cycles.samples=int(args[3])
  sc.frame_set(sc.frame_start)
  bpy.ops.render.render(animation=True,scene=sc.name)
 if job=='verify':
  for name in ['check_blend.py','final_checks.py']:
   exec((d.parent/name).read_text(encoding='utf-8-sig'),{'__file__':str(d/name)})
  import observe;observe.analyze(sc,d)
 if job=='hero':
  exec((d.parent/'hero.py').read_text(encoding='utf-8-sig'),{'__file__':str(d/'hero.py')})
 if job=='trial':
  top('overhead')
  r.resolution_x=960;r.resolution_y=540
  for i in args[1:]:
   sc.frame_set(int(i));r.filepath=str(d/'pre'/('f%04d.jpg'%int(i)))
   bpy.ops.render.render(write_still=True,scene=sc.name)

