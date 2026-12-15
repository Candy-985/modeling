"""Dimensional draughting guides and luminous construction lines."""
def lightmat(label,colour,power,lit=False):
 m=bpy.data.materials.new(label);m.use_nodes=True
 m.diffuse_color=(*colour,1)
 nt=m.node_tree
 bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Base Color'].default_value=(*colour,1) if lit else (.0,0,0,1)
 bs.inputs['Specular IOR Level'].default_value=.48 if lit else 0
 bs.inputs['Emission Color'].default_value=(*colour,1)
 bs.inputs['Emission Strength'].default_value=power
 bs.inputs['Roughness'].default_value=.31
 bs.inputs['Metallic'].default_value=.36 if lit else 0
 if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
 return m
def meshobj(label,vs,fs,ma):
 me=bpy.data.meshes.new(label);me.from_pydata(vs,[],fs);me.update()
 me.materials.append(ma);o=bpy.data.objects.new(label,me);rig.objects.link(o);o.visible_shadow=False
 return o
gold=lightmat('放样 · 金箔',(1.,.482,.102),4.9)
iv=lightmat('放样 · 月白',(.51,.887,1.),2.9)
blue=lightmat('放样 · 碧青',(.086,.486,.81),1.8)
dim=lightmat('放样 · 方格',(.036,.152,.286),.86)
obsidian=lightmat('放样 · 深蓝镜面',(.008,.026,.061),.53,True)
bg=lightmat('放样 · 星幕',(.004,.014,.038),.62)
nt=bg.node_tree
bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
geom=nt.nodes.new('ShaderNodeNewGeometry');xyz=nt.nodes.new('ShaderNodeSeparateXYZ')
remap=nt.nodes.new('ShaderNodeMapRange');remap.inputs[2].default_value=20
grad=nt.nodes.new('ShaderNodeValToRGB')
grad.color_ramp.elements[0].color=(.019,.068,.157,1);grad.color_ramp.elements[1].color=(.001,.003,.018,1)
nt.links.new(geom.outputs['Position'],xyz.inputs[0]);nt.links.new(xyz.outputs[2],remap.inputs[0]);nt.links.new(remap.outputs[0],grad.inputs[0]);nt.links.new(grad.outputs[0],bs.inputs['Emission Color'])
def ring(r,z,n=180):
 return [(r*cos(tau*i/n),r*sin(tau*i/n),z) for i in range(n)]
def squ(x,y,z,w,h):
 return [(x+dx*w,y+dy*h,z) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]]
# A curved backdrop and a grid recede into the real courtyard, with no camera switch.
n=180
wall=meshobj('蓝幕退场',ring(25,-3)+ring(25,39),[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],bg)
motion(wall,'location',[(0,(0,-9,0)),(63,(0,-9,-14)),(83,(0,-9,-29)),(103,(0,-9,-40))])
gone(wall,105)
floor=meshobj('墨蓝镜面',ring(26,.139),[tuple(range(n))],obsidian)
motion(floor,'scale',[(0,(1,1,1)),(84,(1,1,1)),(112,(.001,.001,1))])
gone(floor,113)
def stroke(label,paths,ma,r,a,b,c,d1,draw=0):
 data=bpy.data.curves.new(label,'CURVE')
 data.dimensions='3D';data.bevel_depth=r;data.bevel_resolution=0;data.resolution_u=1
 for pts in paths:
  spline=data.splines.new('POLY');spline.points.add(len(pts)-1)
  spline.points.foreach_set('co',[z for pp in pts for z in (*pp,1.)])
 o=bpy.data.objects.new(label,data);rig.objects.link(o);data.materials.append(ma)
 o.visible_shadow=False;o.visible_diffuse=False
 if a>0:show(o,a)
 if draw:
  data.bevel_factor_mapping_end='SPLINE'
  motion(data,'bevel_factor_end',[(a,.001),(b,1.)])
 else:
  motion(data,'bevel_depth',[(a,.0001 if a else r),(b,r)])
 motion(data,'bevel_depth',[(c,r),(d1,.0001)])
 gone(o,d1+1)
 return o
grid=[]
for i in range(-24,25):
 t=sqrt(625-i*i)
 grid.extend([[(i,-t,.15),(i,t,.15)],[(-t,i,.15),(t,i,.15)]])
stroke('测绘底网',grid,dim,.009,0,1,80,103)
for j,h in enumerate([14.4,14.55,19.7]):
 stroke('圆规刻度 '+str(j),[ring(h,.16,256)],iv if j==0 else blue,.011,0,1,78,99)
stroke('弧尺', [[(r*cos(i*pi/120),r*sin(i*pi/120),.16) for r in (14.65,14.77+(.22 if i%5==0 else 0))] for i in range(240)],iv,.012,0,1,80,104)
stroke('平面 · 轴线',[[(-22,y,.17),(22,y,.17)] for y in (-2.28,2.28)]+[[(x,-17,.17),(x,18,.17)] for x in (-12.22,-4.14,4.14,12.22)],blue,.015,0,1,72,93)
for j,cx in enumerate((0,-8.36,8.36)):
 offset=(0,12,17)[j];pillar=2.945 if j==0 else 2.435;sy=2.29 if j==0 else 2.08;lintel=5.62 if j==0 else 4.32;cap=7.55 if j==0 else 5.88
 hw=4.74 if j==0 else 4.02
 for q,xo in enumerate((-pillar,pillar)):
  cx1=cx+xo
  start=offset+q*3
  stroke('立柱基线',[squ(cx1,0,.179,1.02,sy+.1),squ(cx1,0,.179,.94,sy)],gold,.023,0,1,start+22,start+48)
  barlines=[[(cx1+u*.77,v*(sy-.25),.18),(cx1+u*.77,v*(sy-.25),lintel+.38)] for u in (-1,1) for v in (-1,1)]
  stroke('柱线',barlines,iv,.014,max(0,start-8),start+12,start+24,start+40,1)
  band=stroke('砌筑 · 扫线',[squ(cx1,0,0,.816,sy-.195)],gold,.029,start+6,start+10,start+36,start+42)
  motion(band,'location',[(start+9,(0,0,.94)),(start+37,(0,0,lintel+.05))])
 stroke('梁与枋',[squ(cx,0,lintel,hw-.66,sy-.26),squ(cx,0,cap,hw-.62,sy-.06)]+[[(cx+hw*s*.85,-sy+.26,lintel),(cx+hw*s*.85,-sy+.26,cap)] for s in [-1,1]],blue,.017,offset+12,offset+29,offset+44,offset+57,1)
 eps=2.51 if j==0 else 2.16
 def arc(dist):
  return [(cx+hw*(u/32),dist*eps,cap+.045+.72*(u/32)**6) for u in range(-32,33)]
 top=cap+(2.54 if j==0 else 2.19)
 def roof(a,q):
  return (cx+a*(hw*(1-.495*q)), -eps*(1-q), cap+.06+(top-cap)*(.20*q+.8*q**1.94)+a**6*(.72-.26*q))
 stroke('飞檐放样',[arc(-1),arc(1)]+[[roof(u/6,q/12) for q in range(13)] for u in range(-6,7)],blue,.013,offset+17,offset+38,offset+57,offset+73,1)
 stroke('正脊与檐线',[arc(-1),[roof(u/16,1) for u in range(-16,17)]],gold,.024,offset+27,offset+47,offset+59,offset+70,1)
for j in range(5):
 vs=[];faces=[]
 for k in range(95):
  a=rng.uniform(0,tau);rr=rng.uniform(4,21);xx=rr*cos(a);yy=rr*sin(a)*.61+4;zz=rng.uniform(-3,16)
  v=rng.uniform(.009,.037)
  i=len(vs);vs+= [(xx+v,yy,zz),(xx,yy+v,zz),(xx-v,yy,zz),(xx,yy-v,zz),(xx,yy,zz+1.4*v),(xx,yy,zz-1.3*v)]
  for u in range(4):faces.extend([(i+u,i+(u+1)%4,i+4),(i+u,i+5,i+(u+1)%4)])
 o=meshobj('金尘',vs,faces,gold if j%2 else iv)
 motion(o,'location',[(0,(0,0,0)),(89,(.4*j,.1*j,6+j)),(126,(1.1*j,0,26+j))])
 gone(o,127)

