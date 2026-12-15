"""旧址窗饰。以原门窗玻璃的可见面为基准，自动生成掌钩、窗帘与槅扇。"""
from pathlib import Path
exec(Path(__file__).with_name('ornaments.py').read_text(encoding='utf8'),globals())

def windows(mesh,mat,rng):
    """Per opening UV + deterministic per window seed in a corner attribute."""
    slot=mesh.materials.find(mat.name)
    assert slot>=0
    attr=mesh.attributes.get('glazed_uv') or mesh.attributes.new('glazed_uv','FLOAT_VECTOR','CORNER')
    for poly in mesh.polygons:
        if poly.material_index!=slot or poly.area<.19:continue
        v=poly.normal.copy()
        if abs(v.z)>.001 or v.dot(poly.center)<1:continue
        u=Vector((-v.y,v.x,0))
        z=Vector((0,0,1))
        points=[mesh.vertices[i].co.copy() for i in poly.vertices]
        w=max(u.dot(p) for p in points)-min(u.dot(p) for p in points)
        h=max(p.z for p in points)-min(p.z for p in points)
        assert h>.85 and w>.46
        center=poly.center.copy()-z*h*.5
        t=rng.uniform(.01,.99)
        for i,p in zip(poly.loop_indices,points):
            attr.data[i].vector=(.5+(p-center).dot(u)/w,(p-center).z/h,t)
        def point(x,d,a):
            return center+u*x+v*d+z*a
        yield point,w,h,t
    mesh.update()

def skyglass(m):
    # The original bump is retained. V varies up each opening and W is a local phase.
    tree=m.node_tree
    b=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    if any(n.label=='窗扇坐标' for n in tree.nodes):return
    def n(name,x,y,label=''):
        nd=tree.nodes.new('ShaderNode'+name);nd.location=(x,y);nd.label=label
        return nd
    def wire(a,k,d,i):tree.links.new(a.outputs[k],d.inputs[i])
    def op(kind,src,ix,var,x,y):
        a=n('Math',x,y);a.operation=kind
        wire(src,ix,a,0)
        if isinstance(var,tuple):wire(*var,a,1)
        else:a.inputs[1].default_value=var
        return a
    attr=n('Attribute',-1810,970,'窗扇坐标');attr.attribute_name='glazed_uv'
    sep=n('SeparateXYZ',-1590,966);wire(attr,'Vector',sep,0)
    u=op('MULTIPLY',sep,0,.212,-1390,1280)
    v=op('MULTIPLY',sep,1,.44,-1390,1088)
    r=op('MULTIPLY',sep,2,.274,-1390,890)
    geo=n('NewGeometry',-1800,590)
    dist=n('TexNoise',-1570,591,'树影');dist.inputs['Scale'].default_value=1.4
    dist.inputs['Detail'].default_value=4.9;dist.inputs['Roughness'].default_value=.658
    wire(geo,'Position',dist,0)
    far=op('MULTIPLY',dist,0,.586,-1352,583)
    a=op('ADD',v,0,(u,0),-1130,1247)
    q=op('ADD',r,0,(far,0),-1130,867)
    glass=op('ADD',a,0,(q,0),-914,1042)
    ramp=n('ValToRGB',-683,1079,'窗玻璃 · 远树与晴空')
    cr=ramp.color_ramp
    cr.elements[0].position=.335;cr.elements[0].color=rgb('142731')
    cr.elements[1].position=1.;cr.elements[1].color=rgb('98BECA')
    for k,color in [(.55,'213C3C'),(.647,'294D52'),(.698,'284653'),(.753,'416475'),(.92,'6F94A8')]:
        cr.elements.new(k).color=rgb(color)
    wire(glass,0,ramp,0);wire(ramp,0,b,'Base Color')
    b.inputs['Roughness'].default_value=.159
    b.inputs['Metallic'].default_value=.397
    wire(ramp,0,b,'Emission Color')
    b.inputs['Emission Strength'].default_value=.083

def drape(M,p,w,h,rng,cloth):
    # Shallow fabric folds visible just behind the existing grille.
    for s in [-1,1]:
        reach=min(.583,w*rng.uniform(.135,.218))
        drop=rng.uniform(.05,.162)
        pinch=rng.uniform(.385,.57)
        n=4*max(2,round(reach/.084))
        rows=[]
        for z,depth in [(drop,.85),(.24,.68),(.393,pinch),(.437,pinch+.066),(.752,.885),(.997,1)]:
            row=[]
            for j in range(n+1):
                v=j/n;u=s*(w*.501-reach*v*depth)
                a=z*h+(.014*cos(j*pi*.5) if z==drop else 0)
                row.append(p(u,.008+.0058*cos(j*pi*.5),a))
            rows.append(row)
        for l,r in zip(rows,rows[1:]):
            for j in range(n):
                vs=[l[j],l[j+1],r[j+1],r[j]]
                M.face(vs if s<0 else vs[::-1],cloth)
        x=s*(w*.50-reach*pinch)
        M.bar(p(x,.016,h*.40),p(s*w*.5,.016,h*.40),.012,.049,amber)
        M.tube([p(x,.019,h*.40),p(x-.018*s,.02,h*.37),p(x-.008*s,.019,h*.322)],[.008,.006,.018],honey,5)

def locks(M,p,w,h,main):
    stile=cream if main else night
    for s in [-1,1]:
        u=s*(w*.5+.035)
        for a in [.152,.70]:
            z=h*a
            M.tube([p(u,.062,z),p(u,.062,z+.119)],.021,brass,7)
            for i in [.008,.089]:
                M.tube([p(u,.062,z+i),p(u,.062,z+i+.021)],.024,amber,7)
    x=0 if w>2.7 or not main else (w+.085)/6.
    z=h*.407
    M.bar(p(x,.057,z-.135),p(x,.057,z+.085),.053,.074,stile)
    M.tube([p(x,.083,z+.039),p(x,.151,z+.018),p(x+.039,.167,z-.012),p(x+.039,.167,z-.114),p(x,.151,z-.133)],.017,brass,7)
    M.tube([p(x,.082,z+.041),p(x,.113,z+.041)],.037,amber,9)
    if not main:
        M.bar(p(-w*.5,.05,-.046),p(w*.5,.05,-.046),.108,.062,wood)
        M.bar(p(-w*.5,.052,h+.044),p(w*.5,.052,h+.044),.105,.061,wood)
        M.bar(p(-w*.5,.053,h*.75+.023),p(w*.5,.053,h*.75+.023),.028,.041,night)
        M.bar(p(-w*.593,.031,h+.161),p(w*.593,.031,h+.161),.216,.071,cream)
        for s in [-1,1]:
            u=s*w*.462
            M.bar(p(u,.032,-.141),p(u,.032,-.022),.14,.15,cream)

def leaf(M,p,w,h,main):
    # Exposed hinges, bronze pulls, lower rails and recessed panels.
    # In local coordinates the paired leaves straddle the centre of an outer bay.
    cx=abs(p(0,0,0).x)
    bay=7.383333333333 if cx>6 else 4.5825
    side=1 if abs(abs(p(.355,0,0).x)-bay)<abs(abs(p(-.355,0,0).x)-bay) else -1
    H=h/.32
    if main:
        for r,m in [(.234,brass),(.19,amber)]:
            M.tube([p(r*(1+.13*cos(8*a))*cos(a),.139,-1.004+r*(1+.13*cos(8*a))*sin(a)) for a in seq(0,2*pi,40)],.013,m,6)
        M.tube([p(0,.139,-1.004),p(0,.173,-1.004)],.078,amber,10)
        for s in [-1,1]:
            M.bar(p(w*.494*s,.064,.006),p(w*.494*s,.064,h-.015),.04,.039,wood)
        return
    for center,height in [(-1.287,.493),(-.656,.541)]:
        for delta,d,m in [(0,.062,wood),(.049,.072,amber)]:
            r=rr(0,center,.498-delta,height-delta,.034,3)
            M.tube([p(x,d,z) for x,z in r+[r[0]]],.019 if delta==0 else .007,m,5)
    # Side of each door nearest the paired leaf.
    for a in [.14,.77]:
        z=a*H-H*.612
        M.tube([p(-side*.351,.047,z),p(-side*.351,.047,z+.147)],.022,brass,8)
    u=side*.229
    M.tube([p(u,.08,-.555),p(u,.153,-.531),p(u,.158,-.249),p(u,.08,-.216)],.021,amber,8)
    for z in [-.554,-.222]:
        M.tube([p(u,.063,z),p(u,.095,z)],.043,brass,8)
    M.bar(p(-.306,.034,-1.633),p(.306,.034,-1.633),.033,.079,brass)

def build():
    title='31  旧址 · 帘幕、槅扇与铜件'
    if bpy.data.collections.get(title):return
    c=group(title,old())
    glass=G('玻璃 · 映天')
    fabrics=[new('旧址窗帘 · '+name,col,.79) for name,col in [('青麻','839997'),('月白','BDCCCD'),('浅绢','D9CEB3')]]
    rng=random.Random(1929)
    for label,siblings in [('逸仙堂',[]),('皓东堂',['寿屏堂','鹤龄堂','哲生堂']),('慕贞堂',['东办公楼'])]:
        main=label=='逸仙堂'
        suffix=' · 五开间红砖楼' if main else ' · 砖墙与双层柱廊'
        root=bpy.data.objects[label+suffix]
        mesh=root.data
        cloth,furniture,door=Mesh(),Mesh(),Mesh()
        count=0
        for p,w,h,t in windows(mesh,glass,rng):
            count+=1
            if h<1:
                leaf(door,p,w,h,main)
                continue
            if h>1.8:
                drape(cloth,p,w,h,rng,fabrics[1+(t<.33)] if main else fabrics[int(t*3)])
                if main and w<2.6 or not main and h>2.1:continue
                locks(furniture,p,w,h,main)
        print(label,count,'扇玻璃')
        for other in siblings:
            othermesh=bpy.data.objects[other+suffix].data
            if othermesh!=mesh and not othermesh.attributes.get('glazed_uv'):
                assert sum(1 for _ in windows(othermesh,glass,rng))==count
        for obj,detail in [(cloth,'束帘与流苏'),(furniture,'窗台、合页与执手'),(door,'门扇与铜饰')]:
            ob=attach(obj,label+' · '+detail,c,root)
            for other in siblings:
                x=ob.copy();x.name=other+' · '+detail;x.parent=bpy.data.objects[other+suffix];c.objects.link(x)
    skyglass(glass)
    print(c.name,len(c.objects),sum(len(o.data.polygons) for o in c.objects))
