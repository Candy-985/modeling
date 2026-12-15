# Distant landscape extends behind the educational model. No changes to the .blend.
import random
rng=random.Random(84547)
warm=mode=='gold'
for o in list(sc.objects):
 if '背景 · 全景' in o.name:o.hide_render=True
old=next(s for s in bpy.data.scenes if s.name.startswith('03'))
for ob in old.objects:
 if not ob.name.startswith('远景 · 0'):continue
 for side in range(2):
  q=ob.copy()
  sc.collection.objects.link(q);q.location=(-200,30,-28)
  q.rotation_euler[2]=side*pi+.36
  j=int(q.name.split(' · ')[1][:2])-1
  scale=[6.6,5.2,3.85,2.83][j]
  q.scale=(scale,scale,scale*(.59 if warm else .82))
  if warm:
   slot=q.material_slots[0];mat=slot.material.copy();slot.link='OBJECT';slot.material=mat
   bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
   ec=bs.inputs['Emission Color']
   mat.node_tree.links.remove(ec.links[0])
   ec.default_value=(*(k*[.17,.37,.66,.92][j] for k in (.81,.205,.104)),1)
def mat0(color,glow):
 m=bpy.data.materials.new('林带');m.use_nodes=True
 bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Base Color'].default_value=(*color,1)
 bs.inputs['Emission Color'].default_value=(*glow,1);bs.inputs['Emission Strength'].default_value=1
 bs.inputs['Roughness'].default_value=.95
 return m
def patch(name,v,f,mats,k):
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata(v,[],f)
 for m in mats:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',k)
 mesh.polygons.foreach_set('use_smooth',[True]*len(f))
 mesh.update();ob=bpy.data.objects.new(name,mesh);sc.collection.objects.link(ob)
def soften(p,n=2):
    for t in range(n):p=[((1-u)*x+u*a,(1-u)*y+u*b) for (x,y),(a,b) in zip(p,p[1:]+p[:1]) for u in [.19,.81]]
    return p
outline=soften([(-106,-389),(30,-370),(17,-301),(8,-133),(17,-93),(81,-61),(60,46),(64,151),(118,209),(81,276),(-96,229),(-169,286),(-133,395),(-237,466),(-388,470),(-401,375),(-451,376),(-467,462),(-567,453),(-577,306),(-576,128),(-423,105),(-396,34),(-408,-74),(-421,-150),(-371,-260),(-335,-292),(-160,-336)],3)
pts=outline
print('boundary',len(pts))
mats=[mat0((.042*v,.151*v,.089*v),(.016,.006,.009) if warm else (.002,.005,.01)) for v in [.32,.6,.9,1.08]]
verts=[];faces=[];mid=[]
def crown(x,y,z,w,h):
 n=len(verts)
 for l in range(2):
  for i in range(7):
   a=(i+.35*l)*tau/7;r=w*rng.uniform(.7,1.24)*(1-.32*l)
   verts.append((x+r*cos(a),y+r*sin(a),z+h*(.63*l+rng.uniform(-.23,.22))))
 verts.append((x,y,z+h))
 j=rng.randrange(4)
 for i in range(7):
  a=n+i;b=n+(i+1)%7
  faces.extend([(a,b,b+7,a+7),(a+7,b+7,n+14)]);mid.extend([j,j])
for i,(x,y) in enumerate(pts):
 u,v=pts[(i+1)%len(pts)]
 a=atan2(v-y,u-x)-pi/2
 
 for j in range(round(hypot(u-x,v-y)*1.55)):
  t=rng.random();dd=rng.uniform(7,123)
  xx=mix(x,u,t)+dd*cos(a);yy=mix(y,v,t)+dd*sin(a)
  if -495<xx<-377 and -225<yy<-90: continue
  if -280<xx<-135 and yy>-334 and yy<-261: continue
  size=rng.uniform(2.8,8.4)
  z=rng.uniform(-2,3.3)+min(1,dd/40)*(6+6*cos(xx*.022)*sin(yy*.021))
  crown(xx,yy,z,size,size*rng.uniform(.67,1.6))
for i in range(5300):
 x=rng.uniform(-800,630);y=rng.uniform(-640,690)
 if -580<x<100 and -392<y<470:continue
 a=sin(x/65)*cos(y/85)
 h=rng.uniform(10,30)
 crown(x,y,3+19*a,h,h*.7)
patch('校园远景林带',verts,faces,mats,mid)
patch('林地',[(-2400,-2300,-1),(2200,-2300,-1),(2200,2300,-1),(-2400,2300,-1)],[(0,1,2,3)],mats,[1])
if warm:
 ds=bpy.data.lights.new('斜晖','SUN');ds.energy=1.85;ds.angle=.14;ds.color=(1,.56,.31)
 sun=bpy.data.objects.new('斜晖',ds);sc.collection.objects.link(sun)
 sun.rotation_euler=Vector((.8,.55,-.71)).to_track_quat('-Z','Y').to_euler()
else:
 for o in sc.objects:
  if o.type=='LIGHT' and '跑道' in o.name:o.data.energy*=1.8


