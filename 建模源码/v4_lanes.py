"""Campus-scale streets, classroom courtyards and a new set of eye-level views."""
from pathlib import Path
exec(Path(__file__).with_name('ornaments.py').read_text(encoding='utf8'),globals())
exec(Path(__file__).with_name('stage.py').read_text(encoding='utf8'),globals())
sc=next(s for s in bpy.data.scenes if '全校沙盘' in s.name)
Z=Vector((0,0,1))
warm=new('校园灯 · 暖光玻璃','FFE8B4',.34)
iron=new('校园灯 · 墨绿烤漆','23423C',.337,.384)
alum=new('银铝 · 灯具','ADBAC1',.34,.55)
porcelain=new('校园 · 米白划线','F7F2DB',.71)
buff=new('校园 · 浅黄划线','FFD15A',.65)
gray=new('道路 · 芝麻灰花岗岩','AFAFA2',.65)
R=random.Random(1119)
def road_edges():
    o=sc.objects['校道 · 车道与浅色路肩']
    runs=[]
    for p in o.data.polygons:
        if p.normal.z<.99 or p.material_index==0:continue
        v=[o.matrix_world@o.data.vertices[i].co for i in p.vertices]
        n=len(v)//2;centers=[((v[j]+v[-j-1])*.5).xy for j in range(n)]
        w=(v[0]-v[-1]).length
        for i,(a,b) in enumerate(zip(centers,centers[1:])):
            edge=(v[i].xy-a);end=(v[i+1].xy-b)
            runs.append((p.index,a,b,edge,end,(b-a).length,w,v[0].z,p.material_index))
    return runs
def along(c):
    lamp=Mesh()
    lamp.lathe(0,0,[(-.19,.23),(.19,.205),(.338,.154),(.419,.123),(4.977,.073),(5.055,.114),(5.16,.091)],iron,10)
    for i,r in [(.201,.215),(.423,.131),(4.795,.091),(4.965,.099)]:lamp.col(0,0,i,r,.043,brass,10)
    lamp.tube([(0,0,4.536),(.36,0,4.72),(.69,0,5.017)],.036,iron,6)
    lamp.tube([(0,0,4.918),(.46,0,5.016),(1.31,0,5.148)],[.082,.061,.039],iron,8)
    lamp.orb(1.412,0,5.126,.423,.192,.091,iron,12,5)
    lamp.orb(1.411,0,5.067,.388,.176,.079,warm,12,5)
    lamp.orb(0,0,5.146,.087,.087,.102,brass,8,5)
    M=Mesh();bulbs=[]
    paths=road_edges()
    skip=[(a,(b-a)/L,L,w*.5,pid) for pid,a,b,e,g,L,w,z,m in paths]
    def cross(P,idx,margin=1):
        for a,v,L,r,k in skip:
            if k==idx:continue
            t=max(0,min(L,(P-a).dot(v)))
            if (P-a-v*t).length<r+margin:return True
        return False
    def outside(P):
        x,y=P
        if x>-20 and -113<y<-75 or -134<x<-92 and -268<y<-128:return True
        if x>-70 and y<-35 or x>-47 and y<107:return True
        if -273<x<-237 and -295<y<-61:return True
        if -178<x<-136 and -195<y<-137:return True
        return False
    k=0
    for idx,a,b,e,g,L,w,z,m in paths:
        if m!=1:continue
        U=(b-a).normalized()
        def P(t,d):return a+U*t+e.lerp(g,t/L)*d/(w*.5)
        def stripe(lo,hi,d,wd,h,mat,ht):
            M.bar((*P(lo,d),z+ht),(*P(hi,d),z+ht),wd,h,mat)
        sections=round(L/2.54)
        for s in (-1,1):
            for j in range(sections):
                lo=L*j/sections;hi=L*(j+1)/sections
                q=P((lo+hi)/2,s*(w*.5+.21))
                if cross(q,idx,2) or outside(q):continue
                stripe(lo+.017,hi-.017,s*(w*.5+.122),.19,.141,gray,.014)
                stripe(lo,hi,s*(w*.5-.288),.112,.009,porcelain,.012)
        if w>6.5:
            for t in seq(3,L-3,max(1,round(L/6.41)-1)):
                if not cross(P(t,0),idx,3) and not outside(P(t,0)):
                    stripe(t-1.22,t+1.22,0,.131,.01,buff,.012)
        if L>29:
            for d in (8.3,L-8.3):
                if d>L/2 and L<47:continue
                if not cross(P(0 if d<L/2 else L,0),idx,3.4) or cross(P(d,0),idx,1.69) or outside(P(d,0)):continue
                for off in seq(-w*.5+.78,w*.5-.78,round((w-1.56)/.701)):
                    stripe(d-1.273,d+1.273,off,.376,.012,porcelain,.026)
        count=max(1,round(L/21.83))
        for j in range(count):
            t=(j+.5)*L/count
            s=1 if (k+j)%2==0 else -1
            q=P(t,s*(w/2+.426))
            if cross(q,idx,2) or outside(q) or any((q-u).length<11.3 for u in bulbs):continue
            ctr=P(t,0)
            angle=atan2(ctr.y-q.y,ctr.x-q.x)
            if not bulbs:source=lamp.put('校道 · 弧臂路灯',c,(*q,.081),angle)
            else:clone(source,'校道 · 弧臂路灯',c,(*q,.081),angle)
            bulbs.append(q)
        k+=1
    M.put('校园路网 · 路缘石与行人过街线',c)
    print(len(bulbs),'盏校道灯')
def car(c,style):
    M=Mesh()
    rubber=new('车轮 · 胎壁','20252A',.76)
    glass=new('汽车 · 镀膜玻璃','234155',.18,.38)
    stop=new('汽车 · 尾灯','C32827',.22,.21)
    body=new('汽车 · 清漆','495767',.24,.49)
    sil=style==1
    M.loft([[(x,y,z) for x,y in rr(0,0,w,l,r,4)] for w,l,r,z in [(1.65,4.25,.32,.218),(1.83,4.45,.345,.426),(1.82,4.459,.347,.772),(1.742,4.31,.373,.909),(1.64,4.02,.36,.958)]],body)
    M.loft([[(x,y,z) for x,y in rr(0,off,w,l,r,4)] for off,w,l,r,z in [( .208,1.695,3.25,.345,.922),(.346,1.385,2.31 if sil else 1.948,.274,1.508 if sil else 1.394)]],glass)
    z=1.508 if sil else 1.394
    M.slab(rr(0,.346,1.417,2.31 if sil else 1.96,.274,4),z-.012,.059,body)
    for s in (-1,1):
        M.tube([(s*.848,.21,.862),(s*.69,.217,z)],.057,rubber,6)
        M.orb(s*.947,-.847,1.052,.123,.092,.074,body)
        M.bar((s*.884,-1.201,.927),(s*.884,1.573,.927),.021,.042,alum)
        for f in (-1,1):
            M.bar((s*.721,.212+f*1.529,.924),(s*.589,.346+f*(1.063 if sil else .89),z),.078,.077,body)
            y=f*1.407
            M.tube([(s*.716,y,.334),(s*.959,y,.334)],.314,rubber,16)
            M.tube([(s*.935,y,.334),(s*.968,y,.334)],.214,alum,12)
            M.tube([(s*.964,y,.334),(s*.981,y,.334)],.131,iron,10)
            for i in range(5):
                a=2*pi*i/5
                M.tube([(s*.976,y,.334),(s*.978,y+.153*cos(a),.334+.153*sin(a))],.027,alum,5)
            M.box(s*.539,f*2.221,.604,.398,.049,.126,stop if f==1 else warm)
            M.box(s*.914,f*.593+.264,.811,.017,.173,.039,alum)
        M.box(0,s*2.218,.387,.675,.068,.189,rubber)
        M.box(0,s*2.254,.408,.398,.014,.112,glass)
    return M.put('林荫车位 · '+('旅行车' if sil else '轿车'),c)
def parking(c):
    orig=sc.objects['西区 · 林荫车位']
    orig.hide_render=True;orig.hide_viewport=True
    tarmac=new('停车位 · 透水铺装','697675',.83)
    M=Mesh()
    M.slab(rr(-336.83,-93.91,78.11,15.42,2.21),-.081,.147,tarmac)
    M.box(-336.83,-90.99,.056,75.73,.204,.099,gray)
    for x in (-375.99,-297.81):M.box(x,-94,.031,.231,11.79,.146,gray)
    for x in (-367.8,-339.3,-305.6):M.box(x,-99.41,.067,2.3,.089,.018,porcelain)
    colors=[new('汽车清漆 · '+col,col,.25,.46) for col in ('ECEDE6','2E4851','ABC2CC','AD3731','DDC89B','C0C2BB','223756')]
    models={}
    for i in range(25):
        x=-373+3.15*i
        M.box(x-1.575,-94,.067,.116,5.73,.017,porcelain)
        if i==24:continue
        for s in (-1,1):
            M.box(x+.747*s,-91.846,.066,.504,.257,.126,iron)
            M.box(x+.747*s,-91.846,.192,.331,.229,.012,buff)
        if i in (1,4,8,9,13,18,22):continue
        style=i%2
        if style not in models:
            o=car(c,style);models[style]=o
        else:
            o=models[style].copy();c.objects.link(o)
        idx=o.data.materials.find('汽车 · 清漆')
        slot=o.material_slots[idx];slot.link='OBJECT'
        slot.material=R.choice(colors+[colors[0],colors[0],colors[2]])
        o.location=(x+R.uniform(-.14,.14),-94+R.uniform(-.162,.127),.062)
        o.rotation_euler.z=R.uniform(-.034,.034)+(pi if i%3==1 else 0)
    M.put('林荫车位 · 透水铺地与限位挡',c)
def bridge(c):
    B=Mesh()
    B.lathe(0,0,[(-.009,.176),(.046,.179),(.139,.157),(.207,.249)],iron,8)
    B.lathe(0,0,[(.194,.231),(.543,.24)],warm,8)
    for j in range(8):
        a=j*pi/4;B.tube([(*polar(0,0,.232,a),.194),(*polar(0,0,.245,a),.544)],.014,iron,5)
    B.lathe(0,0,[(.524,.254),(.563,.322),(.681,.112),(.707,.061),(.749,.018)],iron,8)
    for t in [.214,.333,.508,.533]:B.col(0,0,t,.251,.019,brass,8)
    B.orb(0,0,.762,.042,.042,.049,brass)
    cnt=0
    for a,b,h,width in [((-262,-102),(-242,-208),1.259,3.04),((-306,-152),(-173.654,-152),1.22,2.51),((-242,-208),(-250,-288),1.259,3.04),((-267,-58),(-262,-102),1.259,3.04)]:
        X,Y=Vector(a),Vector(b)
        u=(Y-X).normalized();v=Vector((-u.y,u.x));L=(Y-X).length
        cross=50*L/106 if a[0]==-262 else (44+50*20/106 if a[0]==-306 else -999)
        runs=[(0,L)] if cross<0 else [(0,cross-(3.297 if a[0]==-306 else 2.653)),(cross+(3.297 if a[0]==-306 else 2.653),L)]
        for lo,hi in runs:
            n=round((hi-lo)/2.764)
            for t in seq(lo,hi,n)[::5]:
                for s in (-1,1):
                    loc=(*(X+t*u+v*s*(width-.213)),h+1.573)
                    if not cnt:source=B.put('十字桥 · 八角栏灯',c,loc)
                    else:clone(source,'十字桥 · 八角栏灯',c,loc)
                    cnt+=1
def shot(col,f,name,pos,at,lens,ortho=0):
    ob=cam(col,str(f)+'  |  '+name,pos,at,ortho,lens)
    mk=sc.timeline_markers.new(name,frame=f);mk.camera=ob
    return ob
def build():
    c=group('44  校道 · 小径与灯具',sc.collection)
    along(c)
    parking(group('44a  西区 · 林荫停车场',c))
    bridge(group('44b  湖上 · 廊桥灯盏',c))
    sc.frame_end=451
    views=group('45  漫游 · 步行机位',sc.collection)
    shot(views,360,'栈桥 · 湖心向东',(-236.91,-152.26,3.12),(-166.72,-156.58,7.153),37)
    shot(views,390,'林荫 · 西区校道',(-379.813,-101.348,3.329),(-337.64,-86.69,6.016),32)
    print(c.name,len(c.all_objects))
