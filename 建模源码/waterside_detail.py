# -*- coding: utf-8 -*-
# 翠亨湖畔 | 斜切弧形幕墙、桥廊与浅水带
import bpy, math, random
from math import sin,cos,atan2,sqrt,pi
from mathutils import Matrix,Vector
from pathlib import Path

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


def ring(M,rx,ry,a,b,z,h,w,m,n=84):
    M.slab([(rx*cos(t),ry*sin(t)) for t in seq(a,b,n)]+[((rx-w)*cos(t),(ry-w)*sin(t)) for t in seq(b,a,n)],z,h,m)
def inscription(loc,angle):
    # Construct locally curved, raised characters. The resulting object is a plain mesh.
    fp=Path("C:/Windows/Fonts/STXINGKA.TTF")
    if not fp.exists():return
    cv=bpy.data.curves.new('馆名临摹','FONT')
    ft=bpy.data.fonts.load(str(fp),check_existing=False)
    cv.font=ft;cv.align_x='CENTER';cv.align_y='CENTER'
    cv.body='萧友梅艺术馆';cv.space_character=1.28;cv.extrude=.036;cv.bevel_depth=.007;cv.resolution_u=4
    tmp=bpy.data.objects.new('临时文字',cv);bpy.context.scene.collection.objects.link(tmp)
    dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.curves.remove(cv)
    if not bpy.data.user_map(subset={ft}).get(ft):bpy.data.fonts.remove(ft)
    for v in me.vertices:
        x,y,z=v.co;a=pi+.36+x*2.1/25.4;r=17.79+z*1.8
        v.co=(r*cos(a),r*1.486*sin(a),6.34+2.15*y)
    me.update();me.materials.append(ink)
    ob=bpy.data.objects.new('萧友梅艺术馆 · 曲面馆名',me)
    detail.objects.link(ob);ob.location=loc;ob.rotation_euler.z=angle
def facade():
    hall=next(o for o in sc.objects if o.name=='湖畔 · 弧形场馆')
    loc=hall.location.copy();angle=hall.rotation_euler.z
    P=hall.data
    if len(P.vertices)!=1500:raise RuntimeError('当前艺术馆的网格与原版不同，请核实')
    if P.users>1:hall.data=P=P.copy()
    # Recess original axial placeholder windows and rebuild tangent frames.
    for i in range(36):
        a=i*pi/18
        for k in range(8):
            v=P.vertices[720+i*8+k]
            v.co.x*=.932;v.co.y*=.932
    M=Mesh()
    for i in range(36):
        a=i*pi/18
        V=Vector((16*cos(a),25*sin(a),0))
        U=Vector((-16*sin(a),25*cos(a),0)).normalized()
        N=Vector((U.y,-U.x,0))
        def pt(u,v,z):return V+u*U+v*N+Vector((0,0,z))
        def panel(u,v,z,w,d,h,m):
            M.bar(pt(u-w/2,v,z+h/2),pt(u+w/2,v,z+h/2),d,h,m)
        panel(0,.022,6.051,1.529,.172,8.557,ink)
        panel(0,.112,6.181,1.297,.041,8.293,glass)
        for u in [-.65,.65,0]:panel(u,.156,6.13,.064,.063,8.422,iron)
        for j in range(9):panel(0,.151,6.153+j*1.026,1.382,.118,.069,bronze)
        for z in [6.027,14.534]:panel(0,.121,z,1.808,.432,.175,ivory)
        if i not in (0,1,35):
            panel(0,.543,1.362,1.321,.22,2.588,ink)
            panel(0,.661,1.465,1.147,.039,2.395,glass)
            for j in range(4):panel(0,.708,1.533+j*.721,1.16,.079,.057,iron)
            panel(0,.562,3.967,1.477,.413,.105,ivory)
    for i in range(2):
        for rx,ry,z,w,h,m in [(16.49,25.51,15.959,.64,.225,iron),(16.718,25.819,16.159,.771,.191,ivory),(16.634,25.711,17.041,.789,.364,iron),(16.793,25.821,17.389,1.076,.126,ivory),(17.02,25.771,4.719,.56,.137,iron),(17.069,25.898,5.096,.683,.107,ivory),(17.123,26.153,.941,.63,.154,ivory)]:
            ring(M,rx,ry,i*pi,(i+1)*pi,z,h,w,m,54)
    M.put('艺术馆 · 通高窄窗和分层腰线',detail,loc,angle)
    M=Mesh()
    A,B=1.748,4.54
    def top(a):return 13.671+3.123*sin(a)
    for v in list(P.vertices)[1008:]:
        x,y,z=v.co;a=atan2(y/1.486,x)%(2*pi)
        if z>12.1:v.co.z=top(a)+(z-13.478)
    P.update()
    for u in seq(A,B,20):
        x,y=17.693*cos(u),26.296*sin(u)
        M.col(x,y,2.625,.044,top(u)-2.661,iron,6)
        if round((u-A)*20/(B-A))%4==0:
            M.col(x*.974,y*.974,.429,.136,top(u)-.47,iron,8)
    for z in [4.155,5.322,7.633,8.895,10.192,11.462,12.73,14.]:
        corners=[(17.685*cos(u),26.286*sin(u),z) for u in seq(A,B,40) if z<top(u)-.243]
        if len(corners)>1:M.tube(corners,.042,iron,5)
    for r,z in [(17.71,0),(17.566,.12),(17.356,.12),(17.104,.12)]:
        M.tube([(r*cos(u),r*1.486*sin(u),top(u)+z) for u in seq(A,B,40)],.103,ivory)
    for a in [A,B]:
        M.col(17.72*cos(a),26.323*sin(a),2.601,.123,top(a)-2.496,ivory,8)
    for aa,bb in [(A,2.245),(2.51,B)]:
        for a in seq(aa,bb,round((bb-aa)*12)):
            x,y=19.21*cos(a),28.28*sin(a);M.col(x,y,.418,.052,1.046,iron,6)
        for z in [.871,1.136,1.473]:
            M.tube([(19.21*cos(a),28.28*sin(a),z) for a in seq(aa,bb,round((bb-aa)*30))],.043,iron,6)
    M.put('艺术馆 · 弧幕板缝与滨水栏杆',detail,loc,angle)
    inscription(loc,angle)
    M=Mesh()
    for i in range(-16,17):
        u=.913*i;v=24.281*sqrt(1-(u/15.59)**2)
        M.box(u,0,17.21,.051,2*v,.064,iron)
    for i in range(-5,6):
        v=i*4.32;u=15.647*sqrt(1-(v/24.57)**2)
        M.box(0,v,17.211,2*u,.065,.077,iron)
    M.box(.758,-2,17.219,9.3,15.36,.667,light)
    M.box(.758,-2,17.887,9.591,15.695,.147,ivory)
    for s in [-1,1]:
        M.bar((.758,-9.883,19.681),(.758,5.893,19.681),.282,.199,iron)
        M.slab([(s*.03+.758,-9.731),(.758+s*4.749,-9.731),(.758+s*4.749,5.724),(.758+s*.03,5.724)],18.038,.03,light)
        for i in range(19):
            M.bar((.758,-9.464+.828*i,19.684),(.758+s*4.73,-9.464+.828*i,18.115),.12,.138,ivory)
        M.face([(.758,-9.708,19.651),(.758+s*4.751,-9.708,18.047),(.758+s*4.751,5.707,18.047),(.758,5.707,19.651)][::s],glass)
        M.face([(.758,-9.712,19.658),(.758,-9.712,18.054),(.758+s*4.75,-9.712,18.054)][::s],iron)
        M.face([(.758,5.712,19.658),(.758,5.712,18.054),(.758+s*4.75,5.712,18.054)][::-s],iron)
        for i in range(3):
            x=s*3.723;y=12.219+i*2.267
            M.box(x,y,17.227,1.847,1.784,1.149,light)
            M.box(x,y,18.369,1.874,1.827,.123,ivory)
            M.col(x,y,18.491,.694,.039,ink,22)
            for u in range(-3,4):M.box(x+.162*u,y,18.524,.042,1.285,.072,iron)
            for u in range(5):M.box(x+s*.946,y,17.427+u*.142,.108,1.643,.082,iron)
    M.box(16.999,0,.479,1.25,8.818,3.853,glass)
    for u in seq(-4.31,4.31,8):M.box(17.632,u,.48,.149,.089,3.947,ivory)
    M.box(18.371,0,4.305,4.319,10.993,.279,light)
    M.box(18.371,0,4.573,4.484,11.089,.122,ivory)
    M.put('艺术馆 · 金属屋面、采光天窗和门厅',detail,loc,angle)


def bridge():
    old=next(o for o in sc.objects if o.name=='湖上十字桥 · 浅色栏杆')
    M=Mesh()
    # Draw the cross from bank to bank. Keep the former one-sided version for comparison.
    for a,b in [((-267,-58),(-262,-102)),((-262,-102),(-242,-208)),((-242,-208),(-250,-288)),((-306,-152),(-173.654,-152))]:
        X,Y=Vector(a),Vector(b);u=(Y-X).normalized();v=Vector((-u.y,u.x));L=(Y-X).length
        islong=(a[0]!=-306)
        W=3.04 if islong else 2.51
        cross=50*L/106 if a[0]==-262 else (44+50*20/106 if not islong else -999)
        def pos(t,k,z):return (*tuple(X+t*u+k*v),z)
        H=1.259 if islong else 1.22
        M.bar(pos(-.169,0,H-.287),pos(L+.169,0,H-.287),W*2,.406,iron)
        M.bar(pos(-.167,0,H-.114),pos(L+.167,0,H-.114),W*2,.161,umber)
        n=round(L/.479)
        for j in range(n):
            t=(j+.5)*L/n
            M.bar(pos(t,-W,H),pos(t,W,H),L/n-.025,.141,planks[j%4])
        for j in range(round(L/8.1)):
            t=(j+.5)*8.1
            if t>L:continue
            M.bar(pos(t,-W+.17,.777),pos(t,W-.17,.777),.583,.38,stone)
            for s in [-1,1]:M.col(*pos(t,s*W*.684,-.17),.369,1.01,stone,10)
        for s in [-1,1]:
            off=s*(W-.213)
            runs=[(0,L)] if cross<0 else [(0,cross-(2.653 if islong else 3.297)),(cross+(2.653 if islong else 3.297),L)]
            for lo,hi in runs:
                for z,w,h,m in [(.173,.251,.192,stone),(.921,.124,.106,umber),(1.237,.213,.121,umber),(1.306,.224,.056,planks[0]),(.375,.141,.111,umber)]:
                    M.bar(pos(lo,off,H+z),pos(hi,off,H+z),w,h,m)
                n=round((hi-lo)/2.764)
                for j,t in enumerate(seq(lo,hi,n)):
                    for z,w,h,m in [(0,.269,1.415,umber),(0,.359,.294,stone),(1.348,.316,.111,bronze),(1.453,.397,.113,stone)]:
                        M.bar(pos(t-w*.5,off,H+z+h/2),pos(t+w*.5,off,H+z+h/2),w,h,m)
                    if j%5==0:
                        x,y,z=pos(t,off,H+1.573)
                        M.col(x,y,z,.139,.198,iron,8);M.col(x,y,z+.193,.222,.349,ivory,8)
                        M.lathe(x,y,[(z+.538,.299),(z+.658,.095),(z+.723,.03)],iron,8)
                    if j==n:continue
                    T=(hi-lo)/n
                    for k in [.25,.5,.75]:
                        M.col(*pos(t+T*k,off,H+.29),.039,.926,bronze,5)
                    for k in [0,.5]:
                        for sign in [-1,1]:
                            M.bar(pos(t+k*T,off,H+.645+sign*.292),pos(t+(k+.5)*T,off,H+.645-sign*.292),.071,.079,umber)
        for t,s in [(0,-1),(L,1)]:
            if t==0 and a[0] in (-262,-242) or t==L and b[0] in (-262,-242):continue
            for j in range(7):
                M.bar(pos(t+s*(.417*j+.2),-W,H-.161*j),pos(t+s*(.417*j+.2),W,H-.161*j),.422,.166,stone)
    # Bridgehead ties the eastern end into the promenade, near the art hall.
    M.box(-171.743,-152,.118,6.31,6.14,.327,stone)
    M.box(-168.922,-152,.362,7.21,6.14,.104,planks[1])
    o=M.put('十字桥 · 木栈道、桥墩与交叉花栏',detail)
    C=Vector((-237,-170,0))
    o.data.transform(Matrix.Translation(-C));o.location=C
    old.hide_viewport=True;old.hide_render=True
    old['备注']='原版底稿，关闭精细桥面后可恢复显示'
def waters():
    # Plant directly against the main lake polygon rather than a bounding box.
    lake=sc.objects.get('湖区 · 曲岸与长桥')
    if not lake:return
    trans=lake.matrix_basis
    face=max((f for f in lake.data.polygons if len(f.vertices)>20 and f.normal.z>.6),key=lambda f:f.center.z)
    points=[(trans@lake.data.vertices[j].co).xy for j in face.vertices]
    R=random.Random(1912);M=Mesh()
    for a,b in zip(points,points[1:]+points[:1]):
        d=(b-a).normalized();u=Vector((-d.y,d.x));L=(b-a).length
        for j in range(max(1,int(L*1.3))):
            V=a+d*R.uniform(0,L);X,Y=V
            if X>-176 or abs(Y+152)<4.8 or abs(X+262+20*(Y+102)/106)<5:continue
            r=R.uniform(.22,.76)
            M.orb(X,Y,.139,r,r*.767,r*.49,R.choice([stone,iron,light]),6,3)
            if R.random()>.71:continue
            for j in range(13):
                q=V+d*R.uniform(-.58,.58)+u*R.uniform(-1.23,.8)
                t=R.random()*2*pi;H=R.uniform(.27,1.014)
                k=Vector((cos(t),sin(t)));p=Vector((-k.y,k.x))*.095
                M.face([(*q,.08),(*(q+p+k*.127),.47*H+.14),(*(q+k*.41),H+.133),(*(q-p+k*.127),.47*H+.14)],R.choice(green))
            if R.random()<.75:continue
            q=V+u*R.uniform(1,3)
            for j in range(10):
                p=q+Vector((R.uniform(-.98,.98),R.uniform(-.98,.98)))
                ra=R.uniform(.158,.319)
                M.face([(*p,.163)]+[(*polar(*p,ra,t),.178) for t in seq(.134,6,11)],R.choice(green))
                if j%4==0:
                    for t in seq(0,2*pi,6)[:-1]:
                        M.orb(*polar(*p,.063,t),.254,.084,.087,.114,pink,5,3)
                    M.orb(*p,.331,.063,.059,.054,bronze,6,3)
    o=M.put('浅滩 · 花石驳岸、菖蒲与睡莲',detail)
    C=Vector((-237,-170,0))
    o.data.transform(Matrix.Translation(-C));o.location=C
def build():
    global sc,detail,ink,iron,light,ivory,glass,bronze,umber,stone,planks,green,pink
    sc=next(s for s in bpy.data.scenes if s.name.startswith('02') and '全校' in s.name)
    if any('栈桥与艺术馆' in c.name for c in sc.collection.children):return
    detail=bpy.data.collections.new('精细 · 栈桥与艺术馆');sc.collection.children.link(detail)
    ink=mat('艺术馆 · 墨蓝','102639',.393,.3)
    iron=mat('艺术馆 · 深灰铝','51636B',.41,.419)
    light=mat('艺术馆 · 钛灰','97AFB6',.42,.26)
    ivory=mat('艺术馆 · 素白','EEE8D8')
    glass=mat('艺术馆 · 映天','49798E',.167,.372)
    bronze=mat('湖岸 · 拉丝铜','B78A50',.429,.26)
    umber=mat('湖岸 · 暗木','5E3731')
    stone=mat('湖岸 · 石青','B2AFA3')
    planks=[mat('栈道木板 '+str(i),c) for i,c in enumerate(['AF7051','A66048','985C44','A46750'])]
    green=[mat('浅滩绿植 '+str(i),c) for i,c in enumerate(['647F3D','839B43','3C7B4D','8CBA52'])]
    pink=mat('浅滩 · 睡莲','F6B9C8')
    facade();bridge();waters()
    return detail

