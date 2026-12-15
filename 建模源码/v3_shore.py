"""V3. Graded water depth, wind ripples, art gallery curtain wall and lotus foreground."""
from pathlib import Path
exec(Path(__file__).with_name('waterside_detail.py').read_text(encoding='utf8'),globals())
exec(Path(__file__).with_name('stage.py').read_text(encoding='utf8'),globals())
from mathutils.geometry import delaunay_2d_cdt
import numpy as np, bmesh
names=['湖区 · 曲岸与长桥','南区 · 水岸','西区 · 小湖','逸仙湖','北区 · 心镜湖']
attr='距岸 · 水深'
def water():
    m=mat('五湖 · 天光水色','298583',.092,.37)
    nt=m.node_tree
    b=next(i for i in nt.nodes if i.type=='BSDF_PRINCIPLED')
    b.inputs['IOR'].default_value=1.337
    b.inputs['Coat Weight'].default_value=.41
    b.inputs['Coat Roughness'].default_value=.068
    b.inputs['Coat IOR'].default_value=1.33
    b.location=(50,119)
    next(i for i in nt.nodes if i.type=='OUTPUT_MATERIAL').location=(380,90)
    def node(typ,x,y,label):
        n=nt.nodes.new('ShaderNode'+typ);n.location=(x,y);n.label=label
        return n
    link=nt.links.new
    a=node('Attribute',-1070,624,'湖岸距离');a.attribute_name=attr
    p=node('NewGeometry',-1500,-120,'世界坐标')
    var=node('TexNoise',-1070,330,'深浅水色')
    var.inputs['Scale'].default_value=.101;var.inputs['Detail'].default_value=3.1
    link(p.outputs['Position'],var.inputs[0])
    plus=node('Math',-803,608,'池底起伏');plus.operation='MULTIPLY_ADD'
    plus.inputs[1].default_value=.72
    link(a.outputs['Fac'],plus.inputs[0]);link(var.outputs[0],plus.inputs[2])
    sub=node('Math',-595,608,'水深分层');sub.operation='SUBTRACT'
    sub.inputs[1].default_value=.38;link(plus.outputs[0],sub.inputs[0])
    r=node('ValToRGB',-374,595,'浅岸、碧波、湖心')
    ramp=r.color_ramp;ramp.interpolation='EASE'
    ramp.elements[0].color=rgb('91AD78')
    ramp.elements[1].color=rgb('0B4852')
    for u,c in [(.295,'499984'),(.6,'197C7D')]:ramp.elements.new(u).color=rgb(c)
    link(sub.outputs[0],r.inputs[0]);link(r.outputs[0],b.inputs['Base Color'])
    last=None
    for i,(stretch,f,dist,strength,detail) in enumerate([((1.25,3.2,1),.91,.035,.36,2.1),((3.1,1.55,1),2.3,.013,.31,1.5)]):
        y=-190-i*498
        vec=node('VectorMath',-1240,y,'风向');vec.operation='MULTIPLY'
        vec.inputs[1].default_value=stretch;link(p.outputs['Position'],vec.inputs[0])
        n=node('TexNoise',-991,y,'风浪' if not i else '涟漪')
        n.inputs['Scale'].default_value=f;n.inputs['Detail'].default_value=detail;n.inputs['Distortion'].default_value=.12
        link(vec.outputs[0],n.inputs[0])
        bump=node('Bump',-681+287*i,y,'波纹法线')
        bump.inputs['Distance'].default_value=dist;bump.inputs['Strength'].default_value=strength
        link(n.outputs[0],bump.inputs['Height'])
        if last:link(last,bump.inputs['Normal'])
        last=bump.outputs[0]
    for k in ('Normal','Coat Normal'):link(last,b.inputs[k])
    return m

def surface(old,material,c):
    # Keep untouched originals for reverting. Duplicate the existing bank but replace the foam polygons.
    data=old.data;idx=next(i for i,m in enumerate(data.materials) if m.name.startswith('湖面'))
    face=max((p for p in data.polygons if p.material_index==idx and p.normal.z>.8),key=lambda p:len(p.vertices))
    outline=[data.vertices[i].co.copy() for i in face.vertices]
    z=outline[0].z
    pts=[v.xy for v in outline]
    bounds=np.array(pts,dtype=np.float64)
    pool=[Vector((x,y)) for x in np.arange(*[op(bounds[:,0]) for op in (min,max)],1.4) for y in np.arange(*[op(bounds[:,1]) for op in (min,max)],1.4)]
    vs,es,fs,*_=delaunay_2d_cdt(pts+pool,[],[list(range(len(pts)))],1,1.e-5)
    use=sorted({i for f in fs for i in f})
    lookup={j:i for i,j in enumerate(use)}
    Q=np.array([vs[i] for i in use],dtype=np.float64)
    dis=np.ones(len(Q))*1000
    for a,b in zip(bounds,np.roll(bounds,-1,axis=0)):
        u=b-a;d=Q-a
        t=np.clip((d@u)/(u@u),0.,1.)
        dis=np.minimum(dis,np.linalg.norm(d-t[:,None]*u,axis=1))
    depth=np.clip(dis/10.3,0.,1.).astype(np.float32)
    M=Mesh()
    M.part([(x,y,z) for x,y in Q],[tuple(lookup[i] for i in f) for f in fs],material)
    obj=M.put('映波 · '+old.name,c);obj.matrix_world=old.matrix_basis.copy()
    a=obj.data.attributes.new(attr,'FLOAT','POINT');a.data.foreach_set('value',depth)
    bank=old.copy();bank.data=data.copy()
    bank.name='石岸 · '+old.name
    c.objects.link(bank)
    bm=bmesh.new();bm.from_mesh(bank.data)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==idx or data.materials[f.material_index].name.startswith('水纹')],context='FACES')
    bm.to_mesh(bank.data);bm.free();bank.data.update()
    old.hide_viewport=True;old.hide_render=True
    old['说明']='光影版保留精细版原湖面，可关闭对应的石岸、映波对象后恢复。'
    return [(old.matrix_basis@p).xy for p in outline]

def facade_v3(c,sc):
    # Individual curved lights follow the existing curtain wall tessellation.
    hall=sc.objects['湖畔 · 弧形场馆']
    M=Mesh();R=random.Random(106)
    glass=[mat('馆前弧幕 · '+str(i),col,.135,.416) for i,col in enumerate(['7397A5','7C9FAA','83A4B2','8BADB8','96B5BF'])]
    mullion=mat('馆前弧幕 · 阳极氧化铝','415663',.32,.51)
    cap=mat('馆前弧幕 · 楣板','E7E4D9',.42,.13)
    def pt(a,z,q=0):return (cos(a)*(17.705+q),sin(a)*(26.31+q*1.486),z)
    def top(a):return 13.671+3.123*sin(a)-.49
    for i,(a,b) in enumerate(zip(seq(1.748,4.54,20),seq(1.748,4.54,20)[1:])):
        mid=(a+b)/2
        levels=[2.99,4.155,5.322,7.633,8.895,10.192,11.462,12.73,14.,15.27,16.66]
        for j,(z,h) in enumerate(zip(levels,levels[1:])):
            material=glass[R.choice([0,1,2]) if j<3 else R.choice([1,2,2,3,3,4])]
            for u,v in [(a,mid),(mid,b)]:
                zu,zv=top(u),top(v)
                if min(zu,zv)<z:continue
                M.face([pt(u,z),pt(v,z),pt(v,min(zv,h)),pt(u,min(zu,h))],material)
                M.tube([pt(u,z,.017),pt(v,z,.017)],.024,mullion,5)
        for u,v in [(a,mid),(mid,b)]:
            M.face([pt(u,top(u)-.018,.014),pt(v,top(v)-.018,.014),pt(v,top(v)+.485,.014),pt(u,top(u)+.485,.014)],cap)
            M.tube([pt(u,top(u)+.02,.088),pt(v,top(v)+.02,.088)],.091,cap,6)
    M.put('艺术馆 · 分格玻璃与压顶收边',c,hall.location,hall.rotation_euler.z)
def lotus(c,points,camera):
    R=random.Random(612);U=R.uniform
    greens=[mat('荷叶 · '+str(i),col,.41) for i,col in enumerate(['348657','619F45','6AA843','487E37','91B953','3B8746'])]
    vein=mat('荷叶 · 叶脉','AFBC68')
    petals=[mat('清荷 · '+str(i),col,.46) for i,col in enumerate(['E14F7E','FF8FAC','FFBDCD','FFEEF0','FFDF92'])]
    gold=mat('清荷 · 莲蓬','F6AA24')
    stem=mat('清荷 · 茎','679042')
    M=Mesh()
    def blossom(p,z,r):
        a=U(0,6.28)
        M.tube([(*p,.112),(*p,z)],r*.05,stem,7)
        for k,n in enumerate((10,8,6)):
            for j in range(n):
                ang=(j+.4*k)*2*pi/n+a
                d=Vector((cos(ang),sin(ang)));s=Vector((-d.y,d.x))
                prev=None
                for t in seq(.0,1.,5):
                    v=p+r*(.085+(1-.23*k)*t)*d
                    zz=z+r*((.56+.19*k)*t**1.45)
                    w=r*(.05+.275*sin(t*pi)**.72)*(1-.16*k)
                    row=[(*(v+w*i*s),zz+abs(i)*w*.248) for i in (-1,0,1)]
                    if prev:
                        for i in (0,1):M.face([prev[i],row[i],row[i+1],prev[i+1]],petals[min(4,int((1-t)*4)+k)])
                    prev=row
        M.orb(*p,z+r*.171,r*.225,r*.225,r*.15,gold,8,4)
        for j in range(10):
            a=j*2*pi/10
            q=p+Vector((cos(a),sin(a)))*.24*r
            M.orb(*q,z+.264*r,.044*r,.044*r,.066*r,petals[4],5,3)
    def leaf(p,r,up):
        matl=R.choice(greens);a=U(0,6.28)
        z=.164+up+U(0,.023)
        if up>.03:M.tube([(*p,.115),(*p,z)],.012,stem,5)
        profile=U(.015,.12);tilt=U(-.031,.036)+up*.53
        edge=R.uniform(.83,1.04)
        def pt(t,s):
            ang=t+a
            width=r*s*(1+.037*sin(6*t)+.029*sin(9*t+a))
            return (p.x+width*cos(ang),p.y+edge*width*sin(ang),z+s*tilt*cos(t)+s*s*r*(profile+.054*sin(4*t)+.031*sin(7*t)))
        prev=None
        for k,t in enumerate(seq(.17,6.126,24)):
            row=[pt(t,s) for s in (.51,1.)]
            if prev:
                M.face([(*p,z),prev[0],row[0]],matl)
                M.face([prev[0],prev[1],row[1],row[0]],matl)
            if k%3==0 and r>.294 and up>.07:
                M.tube([(*p,z+.003),pt(t,.51),pt(t,.92)],[.004,.003,.001],vein,4)
            prev=row
    pos=camera.location.xy
    d=(Vector((-160,-164))-pos).normalized();side=Vector((d.y,-d.x))
    bunches=[(pos+d*l+side*s,h) for l,s,h in [(5.78,-1.6,.332),(7.45,-2.81,.418),(6.6,2.44,.339),(9.1,3.35,.24),(11.65,4.73,.36),(14.2,-5.6,.275)]]
    for p,h in bunches:
        blossom(p,h+.151,U(.164,.208))
        for j in range(15):
            t=2*pi*j/15
            q=p+Vector((cos(t),sin(t)))*U(.28,1.5)
            leaf(q,U(.201,.388),U(.054,.24) if j%4==0 else 0)
    for x,y in [(-197,-185.5),(-200,-184.7),(-226,-187.4),(-222,-186.9),(-231,-188.6),(-239,-189.7),(-199,-130.7),(-188,-131),(-186,-132.6),(-214,-132.8),(-213,-131.2),(-217,-132),(-226,-132.4)]:
        p=Vector((x,y))
        for j in range(29):
            t=U(0,2*pi);q=p+Vector((2.36*cos(t),1.27*sin(t)))*U(.12,1)
            leaf(q,U(.172,.357),U(0,.25))
            if j%6==0:blossom(q,U(.42,.76),U(.132,.189))
    o=M.put('清荷 · 浮叶、花蕊与三重花瓣',c)
    for f in o.data.polygons:f.use_smooth=True
    C=Vector((-215,-159,0))
    o.data.transform(Matrix.Translation(-C));o.location=C
    # Curved reeds and ochre seed heads rooted along the far bank, away from the bridge.
    M=Mesh()
    head=mat('蒲棒 · 栗褐','93562D')
    for v,w in zip(points,points[1:]+points[:1]):
        if min(v.x,w.x)<-249 or max(v.x,w.x)>-170:continue
        d=(w-v).normalized();inside=Vector((-d.y,d.x))
        for _ in range(round((w-v).length*.64)):
            base=v.lerp(w,R.random())+inside*U(.05,.77)
            for i in range(15):
                a=U(0,2*pi);axis=Vector((cos(a),sin(a)));side=Vector((-axis.y,axis.x))
                p=base+U(.055,.61)*axis
                h=U(.57,1.32);r=U(.036,.069);reach=U(.21,.76)
                prev=None;blade=R.choice(greens)
                for t in seq(0.,1.,4):
                    q=p+reach*t*t*axis;z=.061+h*(t-.36*t*t)
                    half=r*(.97-.96*t**3)
                    row=[(*(q+s*half*side),z) for s in (-1,1)]
                    if prev:M.face(prev+row[::-1],blade)
                    prev=row
                if i%5==0:
                    H=U(.88,1.43);q=p+axis*.147
                    M.tube([(*p,.08),(*q,H)],.013,stem,5)
                    M.tube([(*q,H-.052),(*(q+axis*.04),H+.196)],[.044,.035],head,7)
    o=M.put('浅水带 · 蒲草与穗',c)
    o.data.transform(Matrix.Translation(-C));o.location=C

def build():
    sc=next(s for s in bpy.data.scenes if s.name.startswith('02') and '全校' in s.name)
    nm='31  湖畔 · 映波与清荷'
    if sc.collection.children.get(nm):return
    c=bpy.data.collections.new(nm);sc.collection.children.link(c)
    watermat=water()
    outlines=[surface(sc.objects[name],watermat,c) for name in names]
    lens=cam(c,'31  |  艺术馆 · 清荷倒影',(-216,-182.2,1.33),(-160,-163,6.),0,33)
    facade_v3(c,sc)
    lotus(c,outlines[0],lens)
    t=sc.timeline_markers.new('艺术馆 · 清荷倒影',frame=240);t.camera=lens
    return c
