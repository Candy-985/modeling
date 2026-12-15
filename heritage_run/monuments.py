"""Two outdoor inscriptions at Cuiheng. Local coordinates are in metres."""
import bpy,math,json,random
from math import sin,cos,pi,tau,radians
from mathutils import Vector
from pathlib import Path
import badge
d=Path(__file__).parent
def col(s):
 return tuple(((int(s[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
def mat(name,hex,rough=.62,grain=0,glow=0,metal=0):
 m=bpy.data.materials.new('翠亨 · '+name);m.use_nodes=True;m.diffuse_color=col(hex)
 nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 b.inputs['Base Color'].default_value=col(hex);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 b.inputs['Emission Color'].default_value=col(hex);b.inputs['Emission Strength'].default_value=glow
 if grain:
  tex=nt.nodes.new('ShaderNodeTexCoord')
  noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=grain;noise.inputs['Detail'].default_value=3.
  nt.links.new(tex.outputs['Object'],noise.inputs['Vector'])
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.015
  nt.links.new(noise.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],b.inputs['Normal'])
  ramp=nt.nodes.new('ShaderNodeValToRGB')
  for i,t in enumerate((.45,1.25)):
   ramp.color_ramp.elements[i].color=tuple(t*x for x in col(hex)[:3])+(1.,)
   ramp.color_ramp.elements[i].position=[.278,.747][i]
  nt.links.new(noise.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],b.inputs['Base Color'])
 return m
def obj(C,label,me,P=None,loc=(0,0,0)):
 o=bpy.data.objects.new(label,me);C.objects.link(o);o.parent=P;o.location=loc
 if me is None:o.empty_display_size=.38
 return o
class Geo:
 def __init__(self):self.v=[];self.f=[];self.m=[];self.ind=[]
 def part(self,v,f,m):
  if m not in self.m:self.m.append(m)
  k=len(self.v);self.v.extend(v);self.f.extend(tuple(k+j for j in face) for face in f);self.ind.extend([self.m.index(m)]*len(f))
 def loft(self,loops,m):
  n=len(loops[0]);end=n*(len(loops)-1)
  self.part([v for ring in loops for v in ring],[tuple(reversed(range(n))),tuple(range(end,end+n))]+[(j*n+i,j*n+(i+1)%n,j*n+(i+1)%n+n,j*n+i+n) for j in range(len(loops)-1) for i in range(n)],m)
 def box(self,x,y,z,w,t,h,m):
  self.loft([[(x+a*w/2,y+b*t/2,z+c*h/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]] for c in (-1,1)],m)
 def disk(self,x,y,z,w,t,h,m,n=64):
  self.loft([[(x+w*cos(i*tau/n),y+t*sin(i*tau/n),a) for i in range(n)] for a in (z,z+h)],m)
 def emit(self,C,name,P=None,bev=0):
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f)
  for m in self.m:mesh.materials.append(m)
  mesh.polygons.foreach_set('material_index',self.ind);mesh.update()
  o=obj(C,name,mesh,P)
  if bev:
   md=o.modifiers.new('石材收边','BEVEL');md.width=bev;md.segments=3;md.limit_method='ANGLE';md.harden_normals=True
   md=o.modifiers.new('明暗面','WEIGHTED_NORMAL')
  return o
def light(C,P,title,xyz,aim,power,sz,color=(1,.84,.66)):
 l=bpy.data.lights.new(title,'AREA');l.energy=power;l.size=sz;l.color=color;l.shape='DISK'
 o=obj(C,title,l,P,xyz);o.rotation_euler=(Vector(aim)-Vector(xyz)).to_track_quat('-Z','Y').to_euler();return o
def letters(C,P,tag,y,material,name):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='2D';c.resolution_u=2;c.fill_mode='BOTH';c.extrude=.005;c.bevel_depth=.0028 if tag=='motto' else .004;c.bevel_resolution=2
 for path in json.loads((d/(tag+'.json')).read_text()):
  s=c.splines.new('POLY');s.points.add(len(path)-1)
  s.points.foreach_set('co',[v for x,z in path for v in (x,z,0.,1.)]);s.use_cyclic_u=True
 c.materials.append(material)
 o=obj(C,name,c,P,(0,y,0));o.rotation_euler.x=pi/2;return o
def collection(sc,name):
 c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
def motto(sc):
 C=collection(sc,'61  |  校训碑 · 皓东堂侧')
 P=obj(C,'校训碑 · 祖国高于一切，才华贡献人类',None)
 g=Geo()
 slab=mat('米白花岗岩','DDD9CE',.65,116)
 granite=mat('青灰墩','878F8F',.63,92)
 pale=mat('浅灰石','B9B9B5',.67,106)
 cool=mat('碑脚收边','697877',.62,89)
 blue=mat('校训 · 青黛','0A3060',.54,0,.026)
 g.box(0,0,1.57,10.32,.28,1.13,slab)
 for sign in [-1,1]:
  g.box(sign*5.217,0,1.57,.117,.33,1.18,cool)
  for h in (.99,2.15):g.box(sign*5.217,0,h,.153,.36,.056,granite)
 for x in [-4.22,-1.42,1.42,4.22]:
  g.box(x,.02,.284,.872,.88,.568,granite)
  for z,w,h,m in [(.572,.882,.037,pale),(.636,.846,.09,granite),(.701,.876,.044,pale),(.747,.899,.05,granite)]:
   g.box(x,.02,z,w,w,h,m)
  for k in range(9):
   u=x+(k-4)*.087;g.box(u,-.408,.637,.043,.02,.033,pale)
  for sign in (-1,1):
   g.box(x+sign*.226,0,.937,.275,.475,.388,granite)
   g.box(x+sign*.226,0,1.14,.316,.5,.055,cool)
 g.box(0,.75,.204,13.74,.35,.408,pale)
 g.box(0,.75,.441,13.9,.414,.068,slab)
 g.emit(C,'校训碑 · 石版与四对托墩',P,.01)
 emblem=obj(C,'校训碑 · 校徽座',None,P,(0,-.172,1.57))
 badge.build(C,emblem)
 letters(C,P,'motto',-.143,blue,'校训 · 祖國高於一切　才華貢獻人類')
 for s in (-1,1):
  light(C,P,'校训碑 · 洗石灯',(s*2.52,-2.48,3.55),(s*2.1,0,1.45),104,4.6,(1,.91,.79))
  light(C,P,'古榕 · 树冠映光',(s*3.01,1.14,.61),(s*3.0,2.45,5.4),72,1.65,(1,.61,.23))
 # Fan-shaped paving follows the warm brick forecourt.
 brick=[mat('红陶步道 '+str(i),q,.8) for i,q in enumerate(['966858','AA7D68','937464','A77963','B6866F','A38371'])]
 g=Geo();r=random.Random(1934)
 for j in range(19):
  for i in range(36):
   x=(i-17.5+.5*(j%2))*.389;y=-4.19+j*.248
   g.box(x,y,.009,.381,.24,.033,r.choice(brick))
 g.emit(C,'校训碑 · 红陶砖铺地',P)
 return P
def poinsettia(g,rng,x,y,z,R,palette):
 a=rng.random()*tau
 for row,N in [(0,8),(1,7),(2,5)]:
  for i in range(N):
   th=a+i*tau/N+row*1.4;v=Vector((cos(th),sin(th),0));n=Vector((-sin(th),cos(th),0));u=Vector((0,0,1))
   center=Vector((x,y,z))+u*R*(row*.23-.24)
   L=R*rng.uniform(.78,1.35)*[1.18,1,.58][row];w=L*.34
   tip=center+v*L+u*L*rng.uniform(-.42,.5)
   a1=center.lerp(tip,.48)+u*.19*L
   pts=[center,a1+n*w,a1+u*.105*L,tip,a1-n*w]
   g.part(pts,[(0,2,1),(1,2,3),(0,4,2),(2,4,3)],rng.choice(palette[:3] if row==0 else palette[3:6]))
 g.disk(x,y,z+.36*R,R*.075,R*.075,R*.056,palette[-1],5)
def jzr(sc):
 C=collection(sc,'62  |  纪中人 · 纪念石与花池')
 P=obj(C,'纪中人 · 题刻与一品红',None)
 r=random.Random(1102)
 rock=mat('粉红麻石','D4B5A7',.8,70)
 rough=mat('粗凿石面','B2978F',.78,53)
 rim=mat('麻石折面','DAC9BE',.73,82)
 silt=mat('花基石条','B09E8B',.64,105)
 cream=mat('花池压顶','DDD2BD',.64,80)
 soil=mat('土','443327')
 ink=mat('刻字 · 朱砂','AF0C19',.49,0,.032)
 g=Geo()
 g.disk(0,0,-.04,3.27,1.99,.489,silt,88);g.disk(0,0,.454,3.32,2.04,.107,cream,88);g.disk(0,0,.554,3.04,1.81,.073,soil)
 for i in range(44):
  a=i*tau/44
  g.loft([[(x*cos(t),y*sin(t),z) for x,y,t in [(3.04,1.79,a+.0014),(3.33,2.05,a+.0014),(3.33,2.05,a+tau/44-.0014),(3.04,1.79,a+tau/44-.0014)]] for z in (.505,.585)],cream)
 g.emit(C,'纪中人 · 分缝花台',P,.009)
 # Roughly quarried perimeter surrounding a flat lettered front.
 path=[(-1.69,1.24),(-1.61,1.08),(-1.39,.88),(-1.32,.66),(-.88,.60),(.3,.57),(1.23,.638),(1.41,.96),(1.73,1.23),(1.84,1.49),(1.79,2.04),(1.7,2.17),(1.41,2.28),(1.24,2.34),(.53,2.36),(.24,2.39),(-.2,2.42),(-.92,2.51),(-1.4,2.47),(-1.58,2.41),(-1.77,2.15),(-1.78,1.89)]
 g=Geo();rings=[]
 for k,(q,dep,amp) in enumerate([(.63,.554,.04),(.92,.417,.085),(1.01,.06,.04),(1.0,-.26,.03),(.959,-.423,.045),(.892,-.496,0)]):
  rings.append([(x*q+r.uniform(-amp,amp),dep+r.uniform(-amp,amp),1.64+(z-1.64)*q+r.uniform(-amp,amp)) for x,z in path])
 for k in range(5):
  for j in range(len(path)):
   a,b,c,h=rings[k][j-1],rings[k][j],rings[k+1][j],rings[k+1][j-1]
   center=sum(map(Vector,(a,b,c,h)),Vector())/4+Vector((r.uniform(-.024,.024),r.uniform(-.028,.007),r.uniform(-.033,.033)))
   for start,end in [(a,b),(b,c),(c,h),(h,a)]:
    g.part([start,end,center],[(1,0,2)],r.choice([rock,rock,rock,rim,rough]))
 g.part(rings[-1],[tuple(range(len(path)))],rock);g.part(rings[0],[tuple(reversed(range(len(path))))],rough)
 g.emit(C,'纪中人 · 天然石与凿边',P)
 letters(C,P,'jzr',-.501,ink,'纪中人 · 朱红题字')
 palette=[mat('一品红 '+str(i),x,.5,0,.046) for i,x in enumerate(['255037','387336','5B8947','BC0620','DA1538','EE3855','FFCC57'])]
 g=Geo()
 for i in range(36):
  for j in range(20):
   x=(i-17.5+r.uniform(-.34,.34))*.175;y=(j-9.5+r.uniform(-.34,.34))*.172
   t=(x/3.)**2+(y/1.74)**2
   if t>1 or abs(x)<1.53 and abs(y)<.67:continue
   poinsettia(g,r,x,y,.79+.20*(1-t)+r.uniform(-.067,.053),r.uniform(.134,.213),palette)
 g.emit(C,'纪中人 · 一品红花境',P)
 light(C,P,'纪中人 · 洗石',(1.65,-3.2,3.66),(0,0,1.4),118,3.4,(1,.91,.81))
 light(C,P,'纪中人 · 月光',(-2.3,-.72,3.82),(0,.32,1.5),72,2.4,(.53,.7,1))
 return P
def build(sc):
 a=motto(sc);a.location=(-50.15,11.2,.074);a.rotation_euler.z=-pi/2
 b=jzr(sc);b.location=(-65.2,-10.8,.129);b.rotation_euler.z=radians(57)
 for o in (a,b):
  o['位置说明']='按公开照片背景、广场和球场相对位置估算，位置及朝向待实地校核。'
 return a,b

