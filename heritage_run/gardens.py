from monuments import *
def build(sc):
 C=collection(sc,'63  |  文昌阁 · 钟与岭南花木')
 gold=mat('金箔','FEC575',.39,0,.34,.43);red=mat('朱柱','982C24',.47,0,.044)
 teal=mat('绿釉','225D5D',.39,0,.085);dry=mat('额枋','143139',.44)
 stone=mat('麻石','C6BBA8',.8,63);white=mat('象牙','F5E0B6')
 brass=mat('钟 · 古铜','9B6C38',.32,9,.02,.68)
 n=sc.objects.get('山顶 · 亭')
 if n:n.hide_render=True;n.hide_viewport=True
 o=obj(C,'文昌阁 · 寿屏公园',None,None,(3,141,22.32));g=Geo()
 def beam(a,b,z,w,H,m):
  x,y=a;u,v=b;t=math.atan2(v-y,u-x);i,j=sin(t)*w/2,-cos(t)*w/2
  g.loft([[(x+i,y+j,h),(u+i,v+j,h),(u-i,v-j,h),(x-i,y-j,h)] for h in (z,z+H)],m)
 def circle(r,a):return (r*cos(a),r*sin(a))
 for h,w,t,m in [(0,7.1,.24,stone),(.24,6.66,.22,white),(.46,6.22,.22,stone)]:
  g.disk(0,0,h,w,w,t,m,8)
 for j in range(8):
  a=j*pi/4+pi/8;u=circle(5.18,a);v=circle(5.18,a+pi/4)
  g.disk(*u,.68,.25,.25,6.06,red,16);g.disk(*u,.68,.36,.36,.49,stone,16)
  for h,r,H,m in [(1.18,.32,.086,white),(5.46,.34,.12,gold),(5.6,.43,.15,teal),(5.78,.56,.23,red),(6.05,.66,.23,teal)]:g.disk(*u,h,r,r,H,m,8)
  if j%2==0:
   for z in (1.02,1.55):beam(u,v,z,.16,.14,red)
   for k in range(1,9):
    pt=[(x*(9-k)+y*k)/9 for x,y in zip(u,v)];g.disk(*pt,1.15,.054,.054,.41,teal,6)
  for h,w,H,m in [(5.63,.34,.33,teal),(5.96,.46,.066,gold),(6.03,.7,.25,red)]:
   beam(u,v,h,w,H,m)
 for height,wide,rise,inner in [(6.32,7.5,3.24,2.25),(9.34,4.42,3.11,.25)]:
  def band(t,offset,rim):
   a=[]
   for i in range(8):
    for k in range(14):
     v=k/14;w=wide+(inner-wide)*t;theta=i*pi/4+pi/8
     x,y=circle(w,theta);X,Y=circle(w,theta+pi/4)
     a.append((x+v*(X-x),y+v*(Y-y),height+rise*t**1.9+offset+(.81*abs(v-.5)*2)**3*(1-t)**3+(rim if not k else .0)))
   return a
  g.loft([band(0,-.25,0),band(0,0,0)]+[band(k/9,0,0) for k in range(1,10)],teal)
  g.loft([band(0,-.29,0),band(0,-.25,0)],gold)
  for k in range(8):
   for h in range(2 if height<8 else 1):
    seq=[band(t/9,0,.025)[k*14] for t in range(10)]
    g.loft([[(x+.122*cos(i*pi/4),y+.122*sin(i*pi/4),z+.1*h) for i in range(8)] for x,y,z in seq],gold if h else dry)
 g.disk(0,0,8.23,2.75,2.75,1.35,red,8)
 for h,r,t in [(12.4,.38,.29),(12.69,.23,.22),(12.9,.12,.46)]:g.disk(0,0,h,r,r,t,gold,16)
 g.loft([[(r*cos(i*pi/16),r*sin(i*pi/16),h) for i in range(32)] for h,r in [(2.52,1.05),(2.72,.9),(4.02,.79),(4.41,.62),(4.55,.28),(4.61,.108),(6.28,.108)]],brass)
 for h,r in [(2.59,1.048),(2.85,.925),(3.9,.828),(3.96,.826)]:g.disk(0,0,h,r,r,.041,gold,32)
 for s in (-1,1):
  g.box(0,-s*4.99,5.26,3.28,.23,1.16,gold);g.box(0,-s*5.02,5.26,3.17,.24,1.04,dry)
 g.emit(C,'文昌阁 · 钟、重檐与斗拱',o)
 def text(name,txt,where,rot,size,m,parent):
  font=bpy.data.fonts.load('C:/Windows/Fonts/STXINGKA.TTF',check_existing=True)
  c=bpy.data.curves.new(name,'FONT');c.font=font;c.body=txt;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.009;c.materials.append(m)
  p=obj(C,name,c,parent,where);p.rotation_euler=(pi/2,0,rot)
  dg=bpy.context.evaluated_depsgraph_get()
  me=bpy.data.meshes.new_from_object(p.evaluated_get(dg))
  q=obj(C,name+' · 石刻',me,parent,where);q.rotation_euler=p.rotation_euler.copy()
  bpy.data.objects.remove(p,do_unlink=True);bpy.data.curves.remove(c)
  if font.users==0:bpy.data.fonts.remove(font)
 text('文昌阁','文昌閣',(0,-5.151,5.24),0,.82,gold,o)
 light(C,o,'山亭 · 金匾',(0,-7.4,4),(0,-5,5),63,2)
 light(C,o,'山亭 · 瓦面',(-4,-7,12),(0,0,7),344,5,(.8,.85,1))
 # Extend the campus canopy and plant near two important courtyards.
 rng=random.Random(142)
 def tree(i,x,y,dz=0,scale=1,pink=False):
  v=sc.objects.get(['暮 · 凤凰木 · 9634','暮 · 榕树 · 24892','暮 · 凤凰木 · 20787'][i])
  if not v:return
  b=v.copy();b.animation_data_clear();b.parent=None;b.hide_render=False;b.hide_viewport=False;b.location=(x,y,dz)
  b.rotation_euler.z=rng.uniform(0,tau);b.scale=(scale,)*3;C.objects.link(b);b.name='花木 · '+('紫荆花' if pink else '岭南庭荫')
  if pink:
   for slot in b.material_slots:
    if '花' in slot.name:
     slot.link='OBJECT';slot.material=mat('紫荆花','F5A7C1',.56,0,.3)
 for i,(x,y,q) in enumerate([(-17,-37,.67),(-8,-39,1),(-24,-39,.74),(-33,-31,.95),(-36,-17,1),(-24,-10,1.18),(-31,-10,1.16),(-28,-11,1.27),(-38,-14,1.12),(-45,-37,1.12),(-65,-74,.85),(-70,-86,.72),(-104,-75,1.16),(-105,-82,.92),(-105,-62,.87),(-63,-42,.9)]):
  f=i in (10,11,12,13,14,15);tree(i%3 if not f else i%2*2,x,y,.058,q,f)
 for k in range(34):
  tree(1 if k%3 else 2,-382-rng.uniform(0,6),-204+k*3.48,.06,rng.uniform(.54,.92))
 for k in range(15):tree(k%3,-281+k*4.2,-206,.02,rng.uniform(.46,.74))
 # Luminous double-ring lamp posts along the approach, staggered to allow a low fly-through.
 dark=mat('铸铁','254343',.45,0,0,.46);op=mat('庭灯','FFE4BC',.38,0,5.8)
 g=Geo()
 for x in (-4.7,4.7):
  for y in (-76,-57,-34):
   for rr,z,h,m in [(.23,.12,.3,stone),(.14,.42,.42,dark),(.067,.84,2.91,dark),(.164,3.69,.07,gold),(.193,3.78,.46,op),(.228,4.24,.067,dark),(.074,4.34,.16,gold)]:g.disk(x,y,z,rr,rr,h,m,12)
   g.loft([[(x+r*cos(i*tau/8),y+r*sin(i*tau/8),h) for i in range(8)] for r,h in [(.274,4.3),(.109,4.43)]],teal)
   for i in range(4):g.disk(x+.19*cos(i*pi/2),y+.19*sin(i*pi/2),3.78,.019,.019,.46,dark,6)
   light(C,None,'校道 · 洒光',(x,y,3.66),(x*.6,y,.1),32,1.8)
 g.emit(C,'校道 · 六盏庭灯')
 for y in [-224,-88]:
  for i in range(26):tree(1 if i%3 else 2,-482+3.85*i,y+rng.uniform(-1.8,1.8),-.7,rng.uniform(.5,.97))
 for i in range(35):tree(1 if i%4 else 0,-492+rng.uniform(-2,2),-221+i*3.7,-.63,rng.uniform(.66,1.21))



