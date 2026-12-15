"""翠亨新校舍。向现有建筑添加可单独隐藏的表面构件，保留原楼模型。"""
import bpy
from math import pi, cos, sin

def seq(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]

class Batch:
    def __init__(self):
        self.v=[]; self.f=[]; self.colors=[]
    def append(self,vertices,faces,mat):
        k=len(self.v)
        self.v.extend(vertices)
        self.f.extend(tuple(k+i for i in f) for f in faces)
        self.colors.extend([mat]*len(faces))
    def face(self,points,mat):
        self.append(points,[range(len(points))],mat)
    def box(self,x,y,z,w,d,h,m):
        self.append([(x+i*w/2,y+j*d/2,z+k*h) for k in (0,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
            [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def disc(self,x,y,z,r,m):
        self.face([(x+r*cos(t*pi/8),y+r*sin(t*pi/8),z) for t in range(16)],m)
    def data(self,name,palette):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        for m in palette:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',self.colors)
        mesh.update()
        return mesh

def frame(M,x,y,z,w,h,opposite=False,side=False):
    # Raised strips folded along the middle, with a glass transom and sill.
    s=1 if opposite else -1
    def V(u,v,t):
        return (x+s*v,y-s*u,z+t) if side else (x-s*u,y+s*v,z+t)
    def rect(u,t,b,d,dep,m):
        M.face([V(u+i*b/2,dep,t+j*d) for i,j in [(-1,0),(1,0),(1,1),(-1,1)]],m)
    rect(0,h*.72,w,h*.28,.004,7)
    for u in seq(-w/2,w/2,2 if side else 4):
        a=.041 if abs(u)==w/2 else .027
        M.append([V(u+i*a,.062 if i==0 else .009,t) for t in [0,h] for i in [-1,0,1]],
                 [(0,1,4,3),(1,2,5,4)],0)
    for t in [h*.72,h,.015]:
        M.append([V(u,.062 if i==0 else .011,t+i*.036) for i in [-1,0,1] for u in [-w/2,w/2]],
                 [(0,1,3,2),(2,3,5,4)],0)
    if side:
        M.box(x+s*.087,y,z+h,.19,w+.14,.079,1)
    else:
        M.box(x,y+s*.092,z+h,w+.161,.25,.079,1)

def entrance(M,b,openway,large=False):
    dep=-b-(1.51 if openway else .362)
    span=5.54 if not large else 9.91
    n=6 if not large else 10
    M.box(0,dep+.06,.343,span,.247,2.815,2)
    M.box(0,dep-.064,.466,span-.207,.051,2.613,3)
    for q in seq(-span*.489,span*.489,n):
        M.box(q,dep-.122,.396,.089,.096,2.747,0)
    for z in [.453,1.325,2.437,3.043]:
        M.box(0,dep-.122,z,span,.098,.072,0)
    for i in [-1,1]:
        M.box(i*.169,dep-.225,1.137,.052,.093,.648,6)
        M.box(i*(span*.5+.141),dep+.59,.344,.315,1.61,2.825,1)
    if large:
        M.box(0,-b-2,.01,13.54,4.786,.346,1)
        M.box(0,-b-2,3.147,14.21,4.376,.358,1)
        for t in [-6,6]:M.box(t,-b-3.634,.334,.431,.427,2.951,0)
    e=4.188 if large else 3.756
    span=14.21 if large else 7.41
    M.box(0,-b-e,3.203,span,.116,.202,4)
    M.box(0,-b-e-.062,3.363,span,.066,.029,6)
    for j in range(4):
        M.box(0,-b-e+.506-j*.273,.021,span-.59,.295,.324-j*.084,1)
    M.box(0,-b-e*.63,.016,span-.584,2.02,.341,1)
    for x in seq(-span*.364,span*.364,3):
        M.box(x,-b-e+.79,3.084,.383,.174,.065,6)

def tiled(M,w,d,H):
    a=w/2+1.068;b=d/2+1.447;g=min(b*.51,a*.32)
    z=H+.775;h=min(d*.239,4.216)
    stages=[0,g,b*.75,b-.038]
    def R(t):
        for t0,t1 in zip(stages,stages[1:]):
            if t<=t1:
                f=(t-t0)/(t1-t0)
                return z+h*((1-f)*(t0/b)**1.46+f*(t1/b)**1.46)
        return z+h
    # Three-sided ceramic cap profiles follow the actual slope breakpoints.
    def rows(s,side=False):
        radius=b if side else a
        for u in seq(-radius+.251,radius-.251,round((2*radius-.502)/.397)):
            tmax=min(radius-abs(u)-.058,g) if side or radius-abs(u)<g+.081 else b-.082
            def V(t,off,dz):
                return (s*(a-t),u+off-.48,R(t)+dz) if side else (u+off,s*(b-t)-.48,R(t)+dz)
            T=[.044]+[r for r in stages[1:] if r<tmax]+[tmax]
            vs=[V(t,v,r) for t in T for v,r in [(-.082,.003),(0,.084),(.082,.003)]]
            fs=[(i,i+1,i+4,i+3) for k in range(len(T)-1) for i in [3*k,3*k+1]]
            if (s>0)!=side:fs=[f[::-1] for f in fs]
            M.append(vs,fs,5)
    for s in [-1,1]:
        rows(s);rows(s,True)
        # Stone-edged gable vents and louvres.
        x=s*(a-g+.021);u=(b-g)*.68;y=-.48
        lo=R(g)+.156;hi=R(b)-.462
        for dx,sz,dz,m in [(0,1,0,1),(.03,.78,.098,2)]:
            tri=[(x+s*dx,y+v,t) for v,t in [(-u*sz,lo+dz),(u*sz,lo+dz),(0,lo+(hi-lo)*sz)]]
            M.face(tri if s>0 else tri[::-1],m)
        for i in range(5):
            M.box(x+s*.062,y,lo+.21+(hi-lo)*.114*i,.091,u*(1.18-.20*i),.061,0)
        M.box(s*(a-g),y,R(g)+.068,.29,2*(b-g),.102,4)
        M.box(0,s*b-.48,z-.234,w+2.18,.124,.078,1)
        M.box(s*a,y,z-.234,.123,b*2,.078,1)
    M.box(0,-.48,z+h+.26,2*(a-g),.215,.123,5)

def deck(M,w,d,H):
    a=w/2;b=d/2;z=H+.578
    for s in [-1,1]:
        M.box(0,s*(b+.56)-.54,z-.099,w+.356,.228,.596,1)
        M.box(0,s*(b+.56)-.54,z+.47,w+.401,.313,.089,0)
        M.box(s*a,-.54,z-.099,.226,d+1.23,.599,1)
        M.box(s*a,-.54,z+.47,.327,d+1.33,.094,0)
        x=s*(a-4)
        M.box(x,0,H+2.681,5.76,5.5,.232,1)
        for j in [-1,1]:
            M.box(x,2.58*j,z+.16,3.68,.09,1.434,2)
            for k in range(8):M.box(x,2.642*j,z+.239+k*.173,3.66,.119,.062,0)
        M.box(x,0,H+2.923,4.911,4.735,.069,8)
    for s in (-1,1):
        M.box(0,s*3.21,z,w-3,.263,.168,8)
    n=max(1,min(7,round((w-13)/3.35)))
    for j in range(n):
        x=(j-(n-1)*.5)*2.872
        M.box(x,1.495,z,2.27,2.51,.222,2)
        M.box(x,1.495,z+.207,1.981,2.104,1.01,0)
        M.box(x,.439,z+.302,1.75,.052,.793,2)
        for k in range(4):M.box(x,.409,z+.42+k*.183,1.757,.059,.042,8)
        M.disc(x,1.495,z+1.23,.751,2)
        M.disc(x,1.495,z+1.254,.176,0)
        for k in range(-2,3):
            M.box(x+k*.228,1.495,z+1.235,.044,1.458-k*k*.087,.032,8)
    for x in seq(-a+1,a-1,max(2,round(w/4.515))):
        M.box(x,-b/2-.93,z+.015,.034,b-.91,.018,8)

def building(w,d,H,openway,flat):
    M=Batch();a=w/2;b=d/2;floors=round((H-.422)/3.55)
    N=max(3,round((w-4)/4.62));unit=(w-4)/N
    for f in range(floors):
        z=.45+3.55*f
        for s in [-1,1]:
            if s<0 and openway:
                M.box(0,-b-.098,z+.245,w-3.154,.019,3.031,9)
                M.box(0,-b-1.336,z+1.337,w-3.076,.096,.076,2)
                M.box(0,-b-1.435,z+.827,w-3.048,.059,.052,1)
                for u in seq(-a+1.612,a-1.612,N):
                    M.box(u,-b-1.335,z+3.269,.51,.364,.208,1)
                    M.box(u,-b-1.335,z+1.096,.314,.295,.076,0)
                    if u<a-1.621:
                        for k in [1,2,3]:
                            M.box(u+k*(w-3.224)/N/4,-b-1.336,z+1.09,.056,.057,.261,2)
                for j,u in enumerate(seq(-a+2.187+unit/2,a-2.187-unit/2,N-1)):
                    frame(M,u,-b-.172,z+1.035,unit*.63,1.569)
                    if j%2==0:
                        x=u+unit*.47
                        M.box(x,-b-.155,z+.193,unit*.251,.119,2.49,2)
                        M.box(x,-b-.229,z+1.453,unit*.19,.041,.911,3)
                        M.box(x+unit*.089,-b-.251,z+1.078,.055,.088,.266,6)
            else:
                for u in seq(-a+2+unit/2,a-2-unit/2,N-1):
                    frame(M,u,s*(b+.15),z+.989,unit*.798,3.55*.552,s>0)
                if f and f%2==0:M.box(0,s*(b+.132),z+.02,w+.397,.139,.094,0)
            for v in seq(-b+1.745,b-1.745,max(1,round(d/4.74)-1)):
                frame(M,s*(a+.138),v,z+.91,1.94,3.55*.572,s>0,True)
            M.box(s*(a+.081),0,z,.17,d+.155,.106,1)
    for s in [-1,1]:
        M.box(s*(a-.684),b+.134,.51,.144,.148,H-.313,0)
        M.box(s*(a-.785),-b-(1.319 if openway else .167),.498,.124,.16,H-.312,0)
        for i in range(floors):
            M.box(s*(a-.684),b+.138,i*3.55+1.121,.22,.197,.081,2)
        M.box(0,s*(b+.251),H-.335,w+.441,.548,.187,1)
    entrance(M,b,openway)
    (deck if flat else tiled)(M,w,d,H)
    return M

def hall(w,d):
    M=Batch()
    for s in [-1,1]:
        for x in seq(-w/2+1,w/2-1,round(w/5)):
            frame(M,x,s*(d/2+.121),3.498,3.524,6.949,s>0)
            for z in [5.066,6.776]:M.box(x,s*(d/2+.182),z,3.524,.162,.094,0)
        for y in seq(-d/2+1,d/2-1,round(d/5)):
            frame(M,s*(w/2+.188),y,4,2.976,5.521,s>0,True)
            M.box(s*(w/2+.254),y,6.369,.187,2.976,.112,0)
        for x in seq(-w/2+7,w/2-7,5):
            M.box(x,s*d*.231,13.615,7.44,2.541,.222,1)
            M.box(x,s*d*.231,13.837,7.152,2.237,.069,3)
            for u in seq(-3.531,3.531,6):M.box(x+u,s*d*.231,13.884,.096,2.29,.085,8)
    entrance(M,d/2,False,True)
    return M

def material(name,color):
    key='新校细部 · '+name
    if key in bpy.data.materials:return bpy.data.materials[key]
    m=bpy.data.materials.new(key)
    m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    m.diffuse_color=p.inputs['Base Color'].default_value=tuple((int(color[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
    p.inputs['Roughness'].default_value=.26 if name in ('玻璃','高窗','瓦陇') else .57
    return m

def build():
    sc=next(s for s in bpy.data.scenes if s.name.startswith('02') and '全校沙盘' in s.name)
    label='21  新校舍 · 窗棂、廊栏与屋面'
    if sc.collection.children.get(label):return sc.collection.children[label]
    c=bpy.data.collections.new(label)
    sc.collection.children.link(c)
    colors=[('铝合金','B8C4BF'),('石材','EBDBBD'),('墨铝','283940'),('玻璃','426777'),('铜绿','195A4B'),
            ('瓦陇','448B76'),('黄铜','CDA456'),('高窗','6A939D'),('屋面','7D918E'),('廊墙','BB936F')]
    palette=[material(*pair) for pair in colors]
    cache={}
    for src in list(sc.collection.children):
        if not src.name.startswith(('12  湖畔','13  北区')):continue
        for ob in src.objects:
            if ob.type!='MESH' or any(k in ob.name for k in ('内庭','游泳池','弧形场馆','临水平台')):continue
            if len(ob.data.vertices)<15:continue
            w,d,H=[round(float(v),4) for v in ob.data.vertices[14].co]
            is_hall=ob.name in ('校史馆与大礼堂','体育馆')
            if is_hall:w,d=[round(float(v),4) for v in ob.data.vertices[6].co[:2]]
            elif not (w>5 and d>4 and 9<H<40 and abs(ob.data.vertices[0].co.z-.06)<.01):continue
            slot={m.name for m in ob.data.materials if m}
            key=(2*w,2*d,H,'新校 · 阴廊' in slot,'金属板 · 雾蓝' in slot)
            name=ob.name+' · 建筑细部'
            if key not in cache:
                M=hall(w*2,d*2) if is_hall else building(*key)
                cache[key]=M.data(name,palette)
            obj=bpy.data.objects.new(name,cache[key])
            c.objects.link(obj)
            obj.parent=ob
    print('新校楼体',len(c.objects),'新增独立面',sum(len(m.polygons) for m in cache.values()),'实例面',sum(len(o.data.polygons) for o in c.objects))
    return c
