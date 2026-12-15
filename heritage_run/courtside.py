from monuments import *
def build(sc):
 C=collection(sc,'65  |  灯影 · 球场与校道')
 for o in list(sc.objects):
  x,y,z=o.location
  if -119<x<-67 and -27<y<24 and ('远景' in o.name or '弧臂路灯' in o.name or '夕灯' in o.name):o.hide_render=True;o.hide_set(True)
 P=obj(C,'红绿篮球场 · 场地',None,None,(-94.5,-2.8,.14))
 P.rotation_euler.z=-.73
 brick=mat('球场硅胶','AD584D',.9)
 teal=mat('球场碧绿','389378',.89)
 lime=mat('球场标线','FFFADE',.67,0,.04)
 blue=mat('篮架蓝','528DB8',.42,0,.06,.29)
 g=Geo();g.box(0,0,0,35,31,.13,brick)
 def ring(x,y,r,t=0,end=tau):
  n=56
  V=[(x+w*cos(t+(end-t)*i/n),y+w*sin(t+(end-t)*i/n),.096) for i in range(n+1) for w in (r-.035,r+.035)]
  g.part(V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],lime)
 hoop=next(o for o in sc.objects if '篮球架 · 钢化玻璃' in o.name)
 for x in [-8.2,8.2]:
  g.box(x,0,.069,15,28,.012,teal)
  g.box(x,0,.084,15,.07,.009,lime);ring(x,0,1.8)
  for s in [-1,1]:
   g.box(x+s*7.5,0,.084,.07,28,.01,lime)
   g.box(x,s*14,.084,15,.07,.01,lime)
   g.box(x,s*11.075,.079,4.9,5.8,.006,brick)
   for h in [-1,1]:g.box(x+h*2.45,s*11.075,.086,.07,5.8,.01,lime)
   g.box(x,s*8.2,.086,4.9,.07,.008,lime);ring(x,s*8.2,1.8)
   ring(x,s*12.42,6.75,pi if s==1 else 0,tau if s==1 else pi)
   q=hoop.copy();q.parent=P;q.name='篮架 · 蓝色包垫';C.objects.link(q)
   q.location=(x,0,.002);q.rotation_euler.z=0 if s==1 else pi
   for sl in q.material_slots:
    if sl.material and any(k in sl.material.name for k in ['包垫','蓝','绿','支架']):sl.link='OBJECT';sl.material=blue
 g.emit(C,'红绿篮球场 · 主场与罚球线',P)
 light(C,P,'场边灯',(-5,-17,14),(1,0,0),3200,9,(.78,.91,1))
 pine=next((o for o in sc.objects if '罗汉松' in o.name and o.type=='MESH' and o.dimensions.z>2),None)
 if pine:
  for x,y,w in [(-66.8,-8.86,4.1),(-67.38,-11,3.28)]:
   q=pine.copy();C.objects.link(q);q.name='纪中人 · 常青树';q.location=(x,y,0);q.scale*=w/pine.dimensions.z
 g=Geo();iron=mat('步道护链','162B3A',.38,0,.08,.71)
 for i in range(16):
  x=-69.3-i*2.67;y=-15.12+i*1.05
  g.disk(x,y,0,.079,.079,.81,iron,12);g.disk(x,y,.8,.091,.091,.062,iron,12)
  if i==15:continue
  for h in [.39,.76]:
   g.loft([[(x-2.67*t+.007*cos(a),y+1.05*t+.018*cos(a),h-.57*t*(1-t)+.017*sin(a)) for a in [i*tau/6 for i in range(6)]] for t in [k/14 for k in range(15)]],iron)
 g.emit(C,'校道旁 · 双层黑链')

