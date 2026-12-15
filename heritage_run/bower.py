import bpy,math,random
from monuments import Geo,mat,collection,light
def build(sc):
 C=collection(sc,'63  |  皓东堂 · 榕荫小广场')
 for o in list(sc.objects):
  if o.type!='MESH' or '远景' not in o.name:continue
  x,y,z=o.location
  if -8<x<-3 and -44<y<-37:o.location.y-=6.4
  if -68<x<-52 and -12<y<21:o.hide_render=True;o.hide_set(True)
 trees=[o for o in sc.objects if '暮 · 榕树' in o.name and o.type=='MESH' and o.dimensions.z>9]
 for i,(x,y) in enumerate([(-48,7.5),(-48,12.03),(-47.6,15.23),(-47.75,18.59),(-48.9,1.4),(-48.32,4.85),(-54.2,22.9),(-57,26),(-71.5,19),(-70,-4)]):
  t=trees[i%len(trees)];q=t.copy();q.name='皓东堂 · 林下榕荫';C.objects.link(q);q.location=(x,y,-.01);q.scale*=.9+(i%4)*.09;q.rotation_euler.z+=i*1.68
 floor=mat('广场烧结砖','97634E',.76,28)
 edge=mat('庭园石边','BBB2A1',.63,37)
 g=Geo()
 g.box(-55,5,.018,24,46,.091,floor);g.box(-68,20.4,.013,6,15,.09,floor)
 g.box(-52,-17.98,.023,30,10,.09,floor)
 g.box(-48.3,11.2,.22,1.38,15.34,.41,edge)
 g.emit(C,'校训碑侧 · 林下砖地')
 light(C,None,'林荫广场 · 地坪灯',(-60,10,8.4),(-54,11,0),730,9,(1,.73,.45))
 light(C,None,'林荫广场 · 树梢',(-53,21,6.4),(-48.2,14,5),450,7,(1,.78,.42))
 light(C,None,'皓东堂 · 山墙',(-46.4,10.1,4.7),(-40.2,9.3,6),300,7,(1,.72,.46))
