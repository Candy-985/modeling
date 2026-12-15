"""Relief on the 1934 school motto tablet. Local axes X right, Z up, front -Y."""
from math import sin, cos, pi, radians, sqrt

import bpy


def build(collection,parent):
    colors=[]
    def paint(name,hexcol,rough=.54,metallic=.0,glow=.0):
        m=bpy.data.materials.new('校训碑 · '+name)
        srgb=[int(hexcol[i:i+2],16)/255 for i in [0,2,4]]
        c=tuple(((a+.055)/1.055)**2.4 for a in srgb)
        m.diffuse_color=(*c,1)
        m.use_nodes=True
        bs=next(node for node in m.node_tree.nodes if node.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=(*c,1)
        bs.inputs['Metallic'].default_value=metallic
        bs.inputs['Roughness'].default_value=rough
        if glow:
            bs.inputs['Emission Color'].default_value=(*c,1)
            bs.inputs['Emission Strength'].default_value=glow
        colors.append(m)
        return len(colors)-1

    stone=paint('云灰石板','BEBBB4',.77)
    marble=paint('回纹阳刻','DFDCD5',.68)
    edge=paint('石边','A09D9A',.71)
    joint=paint('嵌角','605D5B',.42,.21)
    ivory=paint('白瓷嵌线','FFFEF5',.38,.09,.22)
    red=paint('绛红釉','A70E22',.39,.10,.05)
    green=paint('墨绿釉','034332',.44,.08,.03)
    V=[];F=[];M=[];out=[]

    def add(v,f,m):
        k=len(V)
        V.extend(v)
        F.extend(tuple(i+k for i in face) for face in f)
        M.extend([m]*len(f))

    # Coordinates here use depth positive towards the viewer.
    def relief(points,base,top,m):
        pts=list(points)
        n=len(pts)
        if sum(pts[j][0]*pts[(j+1)%n][1]-pts[(j+1)%n][0]*pts[j][1] for j in range(n))<0:pts.reverse()
        v=[(x,-d,z) for d in [base,top] for x,z in pts]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
        add(v,faces,m)

    def box(x,z,w,h,base,top,m):
        relief([(x+u*w/2,z+v*h/2) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],base,top,m)

    def disc(r,base,top,m,x=0,z=0,n=128):
        relief([(x+r*cos(2*pi*j/n),z+r*sin(2*pi*j/n)) for j in range(n)],base,top,m)

    def flush(label,bevel=0):
        if not V:return
        label='校训碑 · '+label
        mesh=bpy.data.meshes.new(label)
        mesh.from_pydata(V,[],F)
        for color in colors:mesh.materials.append(color)
        mesh.polygons.foreach_set('material_index',M)
        mesh.update()
        ob=bpy.data.objects.new(label,mesh)
        collection.objects.link(ob)
        ob.parent=parent
        if bevel:
            b=ob.modifiers.new('磨边','BEVEL');b.width=bevel;b.segments=2
            b.limit_method='ANGLE'
            b.angle_limit=.349
            b.harden_normals=True
        out.append(ob)
        V.clear();F.clear();M.clear()

    box(0,0,1.26,1.307,-.095,.022,stone)
    for s in (-1,1):
        for off,w,depth,m in [(.603,.094,.048,edge),(.600,.072,.059,marble),(.557,.020,.049,edge),(.538,.018,.040,marble),(.519,.009,.034,edge),(.509,.008,.033,marble)]:
            box(s*off,0,w,2*off+.038-w,-.084,depth,m)
            box(0,s*(off+.019),2*off+w,w,-.083,depth,m)
        for t in (-1,1):
            box(.594*s,.614*t,.112,.112,-.085,.066,marble)
            box(.594*s,.614*t,.089,.089,.065,.068,joint)
            box(.594*s,.614*t,.067,.067,.067,.069,edge)
    flush('石框 · 四角镶饰',.003)

    # Eight hand-shaped scrolls and interlocking cloud collars.
    for i in range(4):
        a=i*pi/2
        for sign in [-1,1]:
            def xy(x,z):
                x*=sign
                return x*cos(a)-z*sin(a),x*sin(a)+z*cos(a)
            def scroll(q):
                def spiral(t):
                    th=t*2*pi*1.40+pi*.39
                    r=.037*(1-t)+.0015
                    return xy(q+r*cos(th),.452+r*sin(th))
                knots=[spiral(j/35) for j in range(36)]
                outer=[];inner=[]
                for j,(x,z) in enumerate(knots):
                    a,b=knots[max(0,j-1)]
                    u,v=knots[min(35,j+1)]
                    w=.0060*(1-j/37)/max(.0001,sqrt((u-a)**2+(v-b)**2))
                    k=(v-b)*w;l=(a-u)*w
                    outer.append((x+k,z+l))
                    inner.append((x-k,z-l))
                relief(outer+inner[::-1],.021,.037,marble)
            for q in [.048,.126,.204,.282,.360]:scroll(q)
            relief([xy(x,z) for x,z in [(.001,.401),(.119,.402),(.247,.375),(.308,.338),(.341,.344),(.358,.370),(.322,.379),(.248,.394),(.112,.407),(.001,.413)]],.019,.035,marble)
            relief([xy(x,z) for x,z in [(.409,.416),(.425,.447),(.463,.497),(.435,.490),(.420,.478)]],.021,.037,marble)
            relief([xy(x,z) for x,z in [(.413,.401),(.424,.372),(.462,.385),(.489,.411),(.461,.415)]],.021,.035,marble)
    flush('石面 · 如意卷云')
    for r,b,t,m in [(.382,.020,.041,edge),(.373,.039,.050,marble),(.359,.049,.058,joint),(.351,.057,.063,ivory),(.337,.062,.068,red),(.210,.067,.073,green),(.199,.072,.077,ivory)]:
        disc(r,b,t,m)
    flush('校徽 · 瓷釉同心环',.0009)
    # Simplified Yixian Hall silhouette above three receding steps.
    a0=-.046

    from math import asin
    beta=asin(abs(a0)/.196)
    arc=[(.196*cos(t),-.196*sin(t)) for t in [beta+(pi-2*beta)*j/62 for j in range(63)]]
    relief(arc,.076,.083,green)
    for j in range(3):
        box(0,-.037+j*.015,.288-j*.062,.011,.076,.084,green)
    for s in (-1,1):
        box(s*.079,.036,.027,.072,.076,.085,green)
        box(s*.042,.032,.014,.061,.076,.085,green)
        box(s*.023,.022,.018,.043,.076,.085,green)
    box(0,.060,.180,.022,.076,.084,green)
    box(0,.028,.145,.009,.082,.087,green)
    relief([(-.146,.079),(-.103,.085),(-.072,.103),(-.068,.118),(-.08,.126),(-.044,.124),(.044,.124),(.08,.126),(.068,.118),(.072,.103),(.103,.085),(.146,.079),(.121,.064),(-.121,.064)],.076,.087,green)
    relief([(-.075,.038),(-.036,.053),(.036,.053),(.075,.038),(.055,.035),(-.055,.035)],.085,.089,ivory)
    flush('校徽 · 逸仙堂与三重台阶',.0006)

    # Bake font outlines into solids for portable .blend files.
    cache={};loaded=[]
    def letter(ch,fontname,px,pz,w,h,ang,base,top):
        if ch.isspace():return
        token=(ch,fontname)
        if token not in cache:
            fp='C:/Windows/Fonts/'+fontname
            face=next((ft for ft in bpy.data.fonts if ft.filepath.lower().replace(chr(92),'/')==fp.lower()),None)
            if face is None:
                face=bpy.data.fonts.load(fp,check_existing=True)
                if face.users==0:loaded.append(face)
            cv=bpy.data.curves.new('浮雕字稿','FONT');cv.body=ch;cv.font=face
            cv.extrude=.023;cv.resolution_u=6
            ob=bpy.data.objects.new('浮雕字稿',cv)
            collection.objects.link(ob)
            mesh=ob.to_mesh()
            v=[tuple(x.co) for x in mesh.vertices]
            f=[tuple(p.vertices) for p in mesh.polygons]
            ob.to_mesh_clear()
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(cv)
            lo=list(map(min,zip(*v)));hi=list(map(max,zip(*v)))
            cache[token]=v,f,lo,hi
        v,f,lo,hi=cache[token]
        ca,sa=cos(ang),sin(ang)
        vs=[]
        for X,Z,D in v:
            x=((X-lo[0])/(hi[0]-lo[0])-.5)*w
            z=((Z-lo[1])/(hi[1]-lo[1])-.5)*h
            y=base+(top-base)*(D-lo[2])/(hi[2]-lo[2])
            vs.append((px+x*ca-z*sa,-y,pz+x*sa+z*ca))
        add(vs,f,ivory)

    for j,ch in enumerate('中山纪念中学'):
        a=radians((j-2.5)*19.3)
        letter(ch,'STXINGKA.TTF',.270*sin(a),.270*cos(a),.071,.070,-a,.067,.084)
    flush('校徽 · 中山纪念中学')
    label='SUN YAT-SEN MEMORIAL SECONDARY SCHOOL'
    for j,ch in enumerate(label):
        a=radians(-95+j*190/(len(label)-1))
        letter(ch,'arialbd.ttf',.273*sin(a),-.273*cos(a),.008 if ch=='I' else .019,.005 if ch=='-' else .032,a,.067,.079)
    for j,ch in enumerate('1934'):
        letter(ch,'timesbd.ttf',(j-1.5)*.051,-.107,.020 if ch=='1' else .033,.056,0,.082,.095)
    flush('校徽 · 环形英文与一九三四')
    for font in loaded:
        if font.users==0:bpy.data.fonts.remove(font)
    return out

