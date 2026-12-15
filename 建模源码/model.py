"""中山纪念中学 | 翠亨校本部建筑沙盘。用 Blender 5.3 --background --factory-startup --python model.py 重建。"""
import bpy, math, sys, random, os
from pathlib import Path
from math import sin, cos, pi, sqrt, atan2, radians, ceil, exp
from mathutils import Vector, Matrix
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
W=ROOT/'.work'
W.mkdir(exist_ok=True)
LIVE=globals().get("LIVE",False)
if LIVE:
    scene=bpy.data.scenes.new('翠亨')
    bpy.context.window.scene=scene
else:
    if not bpy.app.background:raise RuntimeError("请用后台模式重建，避免覆盖打开的场景")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
scene.name="01  |  纪中 · 旧址中轴"
scene.unit_settings.system='METRIC'
rng=random.Random(1934)
def group(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c

def rgb(s):
    def lin(x):
        c=x/255
        return (c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4)
    return tuple(lin(int(s[i:i+2],16)) for i in (0,2,4))+(1,)
def mat(name,col,rough=.65,metal=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    m.diffuse_color=b.inputs['Base Color'].default_value=rgb(col)
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    return m
def clay():
    m=mat("烧结红砖 · 错缝","BD6144")
    nt=m.node_tree
    def node(typ,x,y=0):
        n=nt.nodes.new('ShaderNode'+typ)
        n.location=(x,y)
        return n
    def wire(a,k,b,j):nt.links.new(a.outputs[k],b.inputs[j])
    tc=node("TexCoord",-1250); sep=node("SeparateXYZ",-1050)
    add=node("Math",-870);cmb=node("CombineXYZ",-660)
    wire(tc,"Object",sep,0);wire(sep,0,add,0);wire(sep,1,add,1)
    wire(add,0,cmb,0);wire(sep,2,cmb,1)
    brick=node("TexBrick",-480)
    for k,v in {"Color1":rgb('D2724C'),"Color2":rgb('AC4938'),"Mortar":rgb('E7B28C'),"Scale":1.0,"Mortar Size":.005,"Mortar Smooth":.02,"Brick Width":.30,"Row Height":.135}.items():brick.inputs[k].default_value=v
    wire(cmb,0,brick,0)
    b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED")
    wire(brick,0,b,"Base Color")
    bump=node('Bump',-210,-150)
    bump.inputs['Strength'].default_value=.35
    bump.inputs['Distance'].default_value=.008
    bump.invert=True
    wire(brick,1,bump,"Height");wire(bump,0,b,"Normal")
    return m
brick=clay()
limestone=mat('花岗岩 · 浅米','E4D6BB')
white=mat('汉白玉 · 栏板','F6EEDB')
cream=mat('暖黄灰批荡','E6B575')
stone=mat('花岗岩 · 踏步','C8BDAC')
gray=mat('青石 · 收边','9B9B90')
shade=mat('石雕 · 凹面','B9AE98')
roof=mat('孔雀绿 · 板瓦','007971',.32,.05)
tile=mat('孔雀绿 · 筒瓦','119589',.26,.06)
glaze=mat('孔雀绿 · 正脊','075E5D',.28,.07)
blue=mat('霁青 · 板瓦','1D4279',.32,.04)
lblue=mat('霁青 · 筒瓦','335EA5',.26,.06)
dblue=mat('霁青 · 正脊','1A355B',.28,.06)
umber=mat('柚木 · 暗红','782F26')
coral=mat('朱漆 · 立柱','B33222',.4)
ochre=mat('明黄 · 椽子','E5A640')
gold=mat('描金 · 阳文','FFC45C',.3,.52)
letter=mat('匾书 · 贴金','D68D20',.43,.32)
deep=mat('墨绿 · 彩画','124139')
night=mat('窗扇 · 玄青','23323A',.32,.25)
glass=mat('玻璃 · 映天','507080',.2,.38)
red=mat('宫灯 · 朱砂','E22E22',.42)
brass=mat('风铃 · 黄铜','98612E',.31,.65)
grass=mat('草地 · 新绿','85AA52')
grass2=mat('草地 · 阴坡','749947')
hedge=mat('绿篱 · 冬青','498143')
hedge2=mat('叶尖 · 黄绿','7EA337')
fol=mat('花丛 · 叶片','365A29')
flw=[mat("杜鹃 · "+str(i),c) for i,c in enumerate(('F33847','EA285C','FF93A0','FAAD28','FFD058'))]
def seq(a,b,n):return [a+i*(b-a)/n for i in range(n+1)]
def polar(x,y,r,a):return (x+r*cos(a),y+r*sin(a))
def oval(x,y,a,b,n=48):return [(x+a*cos(i*2*pi/n),y+b*sin(i*2*pi/n)) for i in range(n)]
def rr(x,y,w,d,r,n=5):
    a=w/2-r;b=d/2-r
    return [polar(x+sx*a,y+sy*b,r,u) for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for u in seq(i*pi/2,(i+1)*pi/2,n)]
def strip2d(points,w):
    left=[];right=[]
    for i,(x,y) in enumerate(points):
        a=points[max(0,i-1)];b=points[min(i+1,len(points)-1)]
        ang=atan2(b[1]-a[1],b[0]-a[0])+pi/2
        left.append(polar(x,y,w/2,ang));right.append(polar(x,y,-w/2,ang))
    return right+left[::-1]
# Batch small details by architectural component. Every vertex is in the element's local frame.
class Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.ix=[];self.mats={}
    def part(self,vs,fs,m):
        base=len(self.v)
        self.v.extend(vs)
        self.f.extend(tuple(base+i for i in f) for f in fs)
        self.ix.extend([self.mats.setdefault(m,len(self.mats))]*len(fs))
    def face(self,v,m):self.part(v,[tuple(range(len(v)))],m)
    def loft(self,layers,m,cap=True):
        n=len(layers[0])
        fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(layers)-1) for j in range(n)]
        if cap:fs+=[tuple(reversed(range(n))),tuple(range(n*(len(layers)-1),n*len(layers)))]
        self.part([tuple(v) for ring in layers for v in ring],fs,m)
    def slab(self,pts,z,h,m):
        area=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(pts,pts[1:]+pts[:1]))
        if area<0:pts=pts[::-1]
        self.loft([[(x,y,t) for x,y in pts] for t in (z,z+h)],m)
    def box(self,x,y,z,w,d,h,m):
        a=w*.5;b=d*.5
        self.part([(x+i*a,y+j*b,z+k*h) for k in (0,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
           [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def lathe(self,x,y,rings,m,n=16):
        self.loft([[(X,Y,z) for X,Y in oval(x,y,r,r,n)] for z,r in rings],m)
    def col(self,x,y,z,r,h,m,n=16):self.lathe(x,y,[(z,r),(z+h,r)],m,n)
    def orb(self,x,y,z,a,b,c,m,n=8,k=5):
        self.loft([[(X,Y,z+sin(t)*c) for X,Y in oval(x,y,a*cos(t),b*cos(t),n)] for t in seq(-1.54,1.54,k)],m)
    def tube(self,pts,r,m,n=8):
        pts=[Vector(p) for p in pts]
        rings=[];U=None
        for i,p in enumerate(pts):
            axis=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            if U is None:U=axis.orthogonal().normalized()
            V=axis.cross(U).normalized();U=V.cross(axis)
            rad=r[i] if type(r) in (list,tuple) else r
            rings.append([p+rad*(U*cos(2*pi*j/n)+V*sin(2*pi*j/n)) for j in range(n)])
        self.loft(rings,m)
    def bar(self,a,b,w,h,m):
        A=Vector(a);B=Vector(b)
        D=(B-A).normalized()
        U=Vector((-D.y,D.x,0))
        if U.length<.001:U=Vector((1,0,0))
        U.normalize();V=D.cross(U)
        self.loft([[p+U*(i*w/2)+V*(j*h/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for p in (A,B)],m)
    def put(self,name,c,loc=(0,0,0),rot=0,bevel=0):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        for m in self.mats:mesh.materials.append(m)
        mesh.polygons.foreach_set("material_index",self.ix)
        mesh.update()
        obj=bpy.data.objects.new(name,mesh);c.objects.link(obj)
        obj.location=loc;obj.rotation_euler.z=rot
        if bevel:
            mod=obj.modifiers.new('棱线倒角','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE'
        return obj

def clone(obj,name,c,loc,rot=0,s=1):
    o=obj.copy();o.name=name;o.location=loc;o.rotation_euler.z=rot;o.scale=(s,s,s) if isinstance(s,(int,float)) else s
    c.objects.link(o);return o
fonts={}
def writing(name,txt,c,loc,w,h,m,font='STXINGKA.TTF',vertical=False,depth=.018):
    cv=bpy.data.curves.new(name,'FONT')
    if font not in fonts:fonts[font]=bpy.data.fonts.load('C:/Windows/Fonts/'+font)
    cv.font=fonts[font];cv.body='\n'.join(txt) if vertical else txt
    cv.align_x='CENTER';cv.align_y='CENTER'
    cv.space_character=1.1;cv.space_line=1.08
    cv.extrude=depth;cv.bevel_depth=.003
    cv.materials.append(m)
    tmp=bpy.data.objects.new('临摹',cv);c.objects.link(tmp)
    dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.curves.remove(cv)
    obj=bpy.data.objects.new(name,me);c.objects.link(obj)
    ext=[Vector(v) for v in obj.bound_box]
    a,b=ext[0],ext[6]
    me.transform(Matrix.Diagonal((w/(b.x-a.x),h/(b.y-a.y),1,1))@Matrix.Translation((-(b.x+a.x)*.5,-(b.y+a.y)*.5,0)))
    obj.location=loc;obj.rotation_euler.x=pi/2
    return obj
def railing(M,A,B,height=1,n=None):
    a,b=Vector(A),Vector(B)
    length=(a-b).length
    n=n or max(1,round(length/1.95))
    for z,w,h,m in ((.115,.24,.19,limestone),(.40,.135,.41,limestone),(.63,.16,.08,white),(.88,.16,.14,white)):
        off=Vector((0,0,z*height))
        M.bar(a+off,b+off,w*height,h*height,m)
    for i in range(n+1):
        x,y,z=a.lerp(b,i/n)
        for base,w,h in ((0,.30,.16),(.14,.21,.89),(1,.275,.09),(1.09,.195,.085),(1.17,.155,.055)):
            M.box(x,y,z+base*height,w*height,w*height,h*height,white)
        if i<n:
            u,v,t=a.lerp(b,(i+.5)/n)
            M.col(u,v,t+.615*height,.069*height,.235*height,white,8)
def steps(M,x,y,z,w,d,h,n,rails=False):
    for i in range(n):
        M.box(x,y+d*(i+.5)/n,z-.025,w,d/n+.002,h*(i+1)/n+.025,stone)
        M.box(x,y+d*i/n,z+h*(i+1)/n-.047,w,.075,.047,limestone)
    for s in [-1,1]:
        xx=x+s*w/2
        M.bar((xx,y,z+.13),(xx,y+d,z+h+.13),.35,.32,limestone)
        if rails:railing(M,(xx,y,z+.16),(xx,y+d,z+h+.16),.92)

def script(name):
    p=ROOT/(name+'.py')
    exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),globals())
script('roofs')
script('stage')
config(scene)
core=group('01  翠亨 · 纪念建筑群')
school_gate(group('01  山门 · 牌坊与连廊',core))
studio=group('03  展示 · 相机与日光')
sun=light(studio)
gatecam=cam(studio,'02  |  正门 · 题字',(-9,-29,3.45),(0,0,4.2),f=32)
if LIVE:
    scene.camera=gatecam
elif 'gate' in sys.argv:
    M=Mesh();M.box(0,0,-1,100,100,1,stone);M.put('ground',core)
    devices();snap(scene,gatecam,W/'gate.jpg.png',1152,660)
else:
    script('campus')
