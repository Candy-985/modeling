"""西南综合教学楼。外部比例参考中山市住建局 2025-09-02 航拍与中山日报 2025-08 报道估计。
https://jsj.zs.gov.cn/ztzj/gab/zwdt/content/post_2545258.html
https://zsrbapp.zsnews.cn/home/content/newsContent/93/683295
局部地块为 115 × 138。原点为地块中心，朝校内方向为 +X。
"""
import bpy
from math import pi, cos, sin, sqrt
from random import Random
from mathutils import Vector

def build(scene):
    R=Random(6534)
    def rand(a,b):return R.uniform(a,b)
    C=bpy.data.collections.new('西门 · 综合教学楼及天井花园')
    scene.collection.children.link(C)
    root=bpy.data.objects.new('综合教学楼 · 西门新校舍',None);C.objects.link(root)
    root.empty_display_type='PLAIN_AXES'
    root['依据']='中山市住房和城乡建设局 2025-09-02 航拍'
    root['说明']='五层五栋及连廊、近景屋面和天井花园。尺度、朝向、窗数和道路为估算。'
    palette=[]
    def paint(name,h,glow=0,rough=.72):
        m=bpy.data.materials.new('西门 · '+name)
        m.use_nodes=True
        rgb=tuple(((c/255+.055)/1.055)**2.4 for c in bytes.fromhex(h))+(1.,)
        m.diffuse_color=rgb
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value=rgb;b.inputs['Roughness'].default_value=rough
        if glow:
            b.inputs['Emission Color'].default_value=rgb
            b.inputs['Emission Strength'].default_value=glow
        palette.append(m);return len(palette)-1
    brick=paint('清水红砖','B35B49',.042)
    edge=paint('砖柱','D1795D',.035)
    base=paint('基座','887468')
    buff=paint('廊道石材','E3BE99',.055)
    white=paint('山花线角','F2E5CA',.074)
    grey=paint('女儿墙','C8B4A2')
    dark=paint('铝合金窗框','293540',.015,.36)
    roof=paint('绿琉璃','347C68',.055,.36)
    rib=paint('屋面瓦垄','44917D',.065,.35)
    jade=paint('脊线','79AE8F',.10,.35)
    lamps=[paint('教室灯光'+str(i),k,e,.27) for i,(k,e) in enumerate([('F6BB76',.82),('FFEAC2',1.35),('F8D295',.51),('84AEC0',.17),('394F68',.07),('BFD3DA',.50)])]
    tar=paint('沥青','434854');paving=paint('石阶','B49E91'); grass=paint('草坪','567346')
    leaves=[paint('树冠'+str(i),s,.022) for i,s in enumerate(['296040','41793F','1F553D','487E45','728D42'])]
    wood=paint('树干','684B36')
    warm=paint('庭院灯','FFD291',4.6)
    roadline=paint('路标','E7D6AE',.15)
    V=[];F=[];K=[]
    O=(0,0);Q=False
    def axis(x=0,y=0,swap=False):
        nonlocal O,Q
        O=(x,y);Q=swap
    def geo(pts,faces,m):
        i=len(V);a,b=O
        if Q: V.extend((a-y,b+x,z) for x,y,z in pts)
        else: V.extend((a+x,b+y,z) for x,y,z in pts)
        for face in faces:
            F.append(tuple(i+n for n in face));K.append(m)
    def quad(pts,m):geo(pts,[tuple(range(len(pts)))],m)
    def box(x,y,z,w,d,h,m):
        # bottom face at z
        l,r=x-w*.5,x+w*.5;a,b=y-d*.5,y+d*.5
        geo([(l,a,z),(r,a,z),(r,b,z),(l,b,z),(l,a,z+h),(r,a,z+h),(r,b,z+h),(l,b,z+h)],
            [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def tube(A,B,r,m,n=6):
        A,B=Vector(A),Vector(B);v=(B-A).normalized()
        u=v.orthogonal().normalized()*r;w=v.cross(u)
        pts=[p+u*cos(i*pi*2/n)+w*sin(i*pi*2/n) for p in (A,B) for i in range(n)]
        geo(pts,[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))],m)
    def flush(name):
        me=bpy.data.meshes.new('综合楼 · '+name);me.from_pydata(V,[],F)
        for mat in palette:me.materials.append(mat)
        me.polygons.foreach_set('material_index',K);me.update()
        ob=bpy.data.objects.new(me.name,me);C.objects.link(ob);ob.parent=root
        V.clear();F.clear();K.clear()
    def crown(x,y,z,r,h):
        n=8;pts=[(x,y,z-h*.76)];faces=[]
        for j,(zz,s) in enumerate([(-.44,.78),(.06,1),(.62,.73)]):
            for i in range(n):
                a=i*2*pi/n+j*.45
                p=r*s*rand(.77,1.18)
                pts.append((x+cos(a)*p,y+sin(a)*p,z+h*(zz+rand(-.16,.16))))
        pts.append((x,y,z+h))
        for i in range(n):
            a=i+1;b=(i+1)%n+1
            faces.extend([(0,b,a),(a,b,b+n,a+n),(a+n,b+n,b+2*n,a+2*n),(a+2*n,b+2*n,3*n+1)])
        geo(pts,faces,R.choice(leaves))
    def tree(x,y,h):
        tube((x,y,.20),(x,y,h*.65),h*.023,wood,7)
        for i in range(6):
            a=i*2.4;r=h*rand(.12,.26)
            tx=x+r*cos(a);ty=y+r*sin(a);tz=h*rand(.59,.85)
            tube((x,y,h*.39),(tx,ty,tz),h*.011,wood,5)
            crown(tx,ty,tz,h*.242,h*.202)
        crown(x,y,h*.91,h*.27,h*.25)
    def tiled(L,D,z):
        a=L*.5+1.15;b=D*.5+1.18
        # Flat underside with stepped eaves and a hip-and-gable main ridge.
        box(0,0,z-.34,L+.41,D+.48,.29,white)
        box(0,0,z-.13,2*a,2*b,.18,roof)
        box(0,0,z,2*a+.18,2*b+.18,.118,rib)
        for s in (-1,1):
            def v(x,y,h):return (s*x,s*y,z+h)
            quad([v(-a,-b,.12),v(a,-b,.12),v(a-2.30,-b+2.30,.85),v(-a+2.30,-b+2.30,.85)],roof)
            quad([v(-a+2.30,-b+2.30,.85),v(a-2.30,-b+2.30,.85),v(a-2.30,0,3.58),v(-a+2.30,0,3.58)],roof)
            quad([v(a,-b,.12),v(a,b,.12),v(a-2.30,b-2.30,.85),v(a-2.30,-b+2.30,.85)],roof)
            quad([v(a-2.32,-b+2.30,.845),v(a-2.32,b-2.30,.845),v(a-2.32,0,3.58)],dark)
            for j in (-1,1):
                tube(v(a,j*b,.181),v(a-2.3,j*(b-2.3),.89),.124,jade)
                tube(v(a-2.20,j*(b-2.30),.9),v(a-2.20,0,3.57),.19,white)
                tube(v(a-2.21,j*(b-2.30),1.08),v(a-2.21,0,3.75),.10,roof)
            tube(v(a-2.18,-b+2.3,.94),v(a-2.18,b-2.3,.94),.132,white)
            n=round((2*a-4.6)/.445)
            for k in range(n+1):
                x=-a+2.3+k*(2*a-4.6)/n
                tube(v(x,-b,.149),v(x,-b+2.30,.886),.045,rib,4)
                tube(v(x,-b+2.30,.886),v(x,0,3.61),.045,rib,4)
            for k in range(-11,12):
                tube(v(a,k*.445,.14),v(a-2.30,k*.445,.88),.044,rib,4)
            for x in [a-2.3,a-2.0,a-1.7]:
                box(s*x,0,z+3.55,.30,.34,.30+(x-a+2.3)*.41,roof)
        tube((-a+1.66,0,z+3.67),(a-1.66,0,z+3.67),.191,jade,8)
    def block(i,x,y,L,D,swap):
        axis(x,y,swap)
        a=L/2;b=D/2; bays=round(L/4.2);pitch=(L-1.22)/bays
        box(0,0,.12,L+1.2,D+1.2,.50,base)
        box(0,0,.55,L+1.34,D+1.34,.21,buff)
        for k in range(5):
            z=.76+3.91*k
            box(0,0,z,L+.36,D+.32,.245,grey)
            box(0,0,z+.22,L-(5 if k==0 and i in (0,1,2) else 0),D-.45 if k>0 else D-3.1,3.68,brick)
            for s in (-1,1):
                box(s*(a-.13),0,z+.18,.4,D-.48,3.74,brick)
                box(s*(a+.097),0,z+.31,.045,3.1,3.34,dark)
                for t in (-1,1):
                    box(s*(a+.136),t*.729,z+.50,.056,1.29,2.91,R.choice(lamps))
                    box(s*(a-.32),t*(b-.24),z+.19,.78,.77,3.8,edge)
                box(0,s*(b+.046),z+3.73,L+.62,.39,.17,buff)
                for j in range(bays):
                    X=-a+.61+(j+.5)*pitch
                    if k==0 and i in (0,1,2):
                        box(X,s*(b-.20),z+.21,.58,.58,3.7,edge)
                        if 0<j<bays-1:
                            box(X,s*(b-1.53),z+.24,pitch-.27,.1,3.28,dark)
                            box(X,s*(b-1.46),z+.48,pitch-.53,.07,2.87,R.choice(lamps))
                        box(X,s*(b-.58),z+3.61,.33,.33,.089,warm)
                        continue
                    Y=s*(b-.168);W=pitch-.78
                    box(X,Y,z+.94,W,.14,2.39,dark)
                    box(X,Y+s*.096,z+1.05,W-.22,.055,2.136,R.choice(lamps))
                    for j0 in (-1,1):box(X+j0*(W-.19)/6,Y+s*.165,z+1,.065,.069,2.28,dark)
                    box(X,Y+s*.165,z+2.64,W,.06,.072,dark)
                    box(X,s*(b+.118),z+.77,W+.24,.47,.177,buff)
                    if j%2==0:box(X-pitch/2,s*(b-.034),z+.19,.361,.44,3.725,edge)
        tiled(L,D,.76+3.91*5)
        flush('五层校舍 '+str(i+1))
    def bridge(x,y,L,north):
        axis(x,y,north)
        for s in (-1,1):
            for j in range(5):
                box((L-.4)*(j/4-.5),s*1.78,.24,.45,.48,19.85,edge)
        for k in range(5):
            z=.76+3.91*k
            box(0,0,z,L,4.15,.28,buff)
            for s in (-1,1):
                box(0,s*1.86,z+.28,L,.24,.75,brick)
                box(0,s*1.86,z+1.11,L,.22,.12,white)
                box(0,s*1.86,z+1.34,L,.08,.065,dark)
                box(0,s*1.92,z+3.65,L,.08,.065,lamps[0])
        box(0,0,20.28,L,4.55,.285,roof)
        for s in (-1,1):quad([(s*-L/2,s*-2.2,20.565),(s*L/2,s*-2.2,20.565),(s*L/2,0,21.42),(s*-L/2,0,21.42)],roof)
        tube((-L/2,0,21.4),(L/2,0,21.4),.129,jade)
        flush('架空连廊')
    box(0,0,-1.24,115,138,1.29,base)
    box(0,0,.05,115,138,.053,grass)
    box(0,0,.103,110,130,.067,tar)
    box(0,0,.17,94,111,.095,paving)
    for s in (-1,1):
        box(s*47,0,.272,.295,111,.195,white)
        box(0,s*55.5,.272,94,.295,.195,white)
        for i in range(16):
            box(s*51.2,-59+i*7.78,.171,.145,3,.014,roadline)
        for i in range(12):box(-44+i*8,s*60,.171,3,.144,.014,roadline)
    box(51,30,.19,12,9,.135,paving)
    box(0,63,.19,12,11,.125,paving)
    for s in (-1,1):
        for i in range(4):
            box(29.2,25.5+s*(15-.47*i),.24+i*.124,25,.514,.125,buff)
    flush('西门环路与铺地')
    for i,X in enumerate((-32,0,32)):block(i,X,-16,47.6,13.4,True)
    for i,Y in enumerate((23.5,43.5)):block(3+i,-16,Y,37,12.6,False)
    for x in (-16,16):
        for y in (-33,4): bridge(x,y,18.82,False)
    for x in (-31,0):
        bridge(x,12.5,10.2,True);bridge(x,33.5,8.06,True)
    axis()
    for x in (-16,16):
        for y in (-23.5,-6):
            box(x,y,.26,14,13,.37,buff)
            box(x,y,.63,13.6,12.6,.041,grass)
            for s in (-1,1):
                tree(x+3*s,y+rand(-2.2,2.2),rand(6.6,9.6))
                for j in range(10):
                    crown(x+rand(-5.8,5.8),y+5.5*s,.9,.78,.64)
                box(x+6.84*s,y,.27,.148,.148,2.74,dark)
                box(x+6.84*s,y,2.93,.37,.37,.32,warm)
                box(x+6.84*s,y,3.25,.47,.47,.081,dark)
        for n in range(7):box(x,-14.8+n*.226,.274,17.8,.064,.018,white)
    for x in (-43.6,43.6):
        for j in range(9):
            y=-46+j*11.22
            box(x,y,.252,5.26,8.2,.28,grass);tree(x,y,rand(7.7,12.36))
    for j in range(7):
        x=-38+12.65*j
        box(x,-48,.264,9.8,6.24,.21,grass);tree(x,-48,rand(6.48,10.52))
    box(27,25,.26,25,27,.49,buff)
    for x in (17,37):
        for y in (16,33):
            box(x,y,.74,4.5,6,.35,grass);tree(x,y,8.28)
    for i in range(63):
        a=i*pi*2/63
        b=a+pi*2/63
        quad([(27+r*cos(t),25+r*sin(t),.756) for r,t in ((6,a),(6.38,a),(6.38,b),(6,b))],white)
    flush('天井花园 · 连廊庭树与灯带')
    return root
