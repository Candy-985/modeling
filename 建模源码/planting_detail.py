"""Instanced trees and shaded seating for the campus model."""
from pathlib import Path
exec(Path(__file__).with_name('ornaments.py').read_text(encoding='utf8'),globals())
tr={}
exec(Path(__file__).with_name('greenery.py').read_text(encoding='utf8'),tr)
def full_scene():return next(sc for sc in bpy.data.scenes if sc.name.startswith('02 ') and '全校' in sc.name)
def volume(typ,s,c):
    seed=1531+s*383
    T=tr['_Tree'](seed)
    u=T.u;Z=tr['Z'];rad=tr['_rad']
    conifer=typ in ('南洋杉','雪松')
    flame=typ=='凤凰木'
    T.roots(.026,4)
    leaf=tr['LEAF'] if s%3!=0 else tr['JADE']
    T.twig([Z*0,Z*.119,Z*.308+rad(.047)*.016,Z*.479,Z*.795,Z*.968],[.034,.021,.016,.015,.009,.002],8)
    if conifer:
        for j in range(10):
            tilt=T.phase+j*.627
            h=.214+j*.0748
            span=.261*(1-h*.91)
            for n in range(7):
                a=tilt+2*pi*n/7;axis=rad(a);side=rad(a+pi/2)
                start=h*Z
                end=start+axis*span*u(.75,1.107)+Z*u(.004,.041)
                T.twig([start,end],[.008,.0025],3)
                for i in range(13):
                    p=start.lerp(end,(i+.3)/14)
                    tone=min(5,max(0,int(1.2+j*.195+T.u(-.85,.59))))
                    T.tuft(p,side*(1 if i%2 else -1)*u(.024,.059)+axis*.068+Z*u(.014,.071),axis*.025,leaf[tone])
                    if i%2==1:T.tuft(p,axis*.054-Z*.024,side*.039,leaf[tone+1])
        T.crown(Z*.903,.081,.08,.123,2.9,leaf,18)
    else:
        for j in range(15):
            a=T.phase+j*2.4
            direction=rad(a)
            t=j/14;R=(.308 if flame else .279)*sqrt(1-t)
            h=(.57 if flame else .495)+t*(.234 if flame else .346)
            origin=Z*(.227+t*.32)
            end=direction*R*u(.858,1.174)+Z*(h+u(-.047,.037))
            knee=origin.lerp(end,.548)+Z*.036
            T.twig([origin,knee,end],[.017,.011,.003],5)
            for k in [0,1]:
                pt=end+rad(a+pi*k)*u(.008,.077)+Z*(k*.053)
                tone=1.23+t*2.01+(s%2)*.245+u(-.34,.34)
                T.crown(pt,.15,.135,.105 if flame else .147,tone,leaf,16,a,.027)
                if (flame or typ=='黄槐') and T.rnd.random()>.21:
                    for i in range(4):
                        axis=rad(a+i*1.571)
                        p=pt+axis*.089+Z*.106
                        for j in range(6):
                            v=rad(j*1.047)
                            T.tuft(p,v*.037+Z*u(.012,.038),v.cross(Z)*.018,tr['FLOWER'][T.rnd.randrange(1,5)] if flame else tr['LEAF'][T.rnd.choice([4,5,6])])
    obj=T.finish(c,typ+' · 层叶',0,0,0,10)
    if conifer:obj.data.transform(Matrix.Diagonal((.92,.92,1,1)))
    return obj
def tree_upgrade():
    sc=full_scene()
    c=next(c for c in sc.collection.children if c.name.startswith('15 '))
    tmp=newcol=group('乔木 · 缓存',c)
    sources={o.data for o in c.objects if '远景' in o.data.name}
    members=list(c.objects)
    for i,data in enumerate(sorted(sources,key=lambda d:d.name)):
        typ=data.name.split(' · ')[0]
        instances=[o for o in members if o.data==data]
        variations=[volume(typ,i*2+j,c) for j in range(2)]
        for j,ob in enumerate(instances):
            ob.data=variations[j%2].data
        for v in variations:bpy.data.objects.remove(v,do_unlink=True)
    bpy.data.collections.remove(tmp)
    print('林冠细化',len(members),len(sources))
def furniture():
    c=group('26  中山广场 · 园椅与树池',old())
    teak=new('园椅 · 柚木','A16337',.54)
    teak2=new('园椅 · 花梨','994E2A',.55)
    metal=new('园椅 · 墨铸铁','294039',.45,.35)
    m=Mesh()
    for s in [-1,1]:
        for t in [-1,1]:
            m.bar((s*.759,t*.278,.055),(s*.759,t*.176,.493),.059,.064,metal)
            m.box(s*.759,t*.278,.05,.146,.111,.062,metal)
        m.box(s*.759,0,.437,.081,.567,.063,metal)
        m.bar((s*.759,.181,.426),(s*.759,.327,.939),.058,.052,metal)
        m.tube([(s*.759,-.238,.462),(s*.759,-.225,.57),(s*.759,-.163,.665),(s*.759,-.096,.702),(s*.759,.222,.702)],.034,metal,8)
    for j in range(5):
        m.box(0,-.227+j*.113,.504,2.045,.098,.061,teak if j%2 else teak2)
    for j in range(3):
        m.box(0,.196+j*.039,.613+j*.123,2.048,.052,.103,teak if j%2 else teak2)
        for s in [-1,1]:m.orb(s*.756,.162+j*.039,.669+j*.123,.019,.016,.019,brass,7,4)
    bench=m.put('庭园 · 铸铁木条长椅',c,(20.286,-10.172,0),pi/2,.008)
    for s in [-1,1]:
        if s==-1:clone(bench,'庭园 · 休息椅',c,(20.286*s,-10.172,0),s*pi/2)
        for x,y,z in [(10.727,8.982,.046),(13.52,8.982,.046),(12.279,39.416,3.68),(27.97,-8.766,.044),(32.06,-8.766,.044)]:
            clone(bench,'庭园 · 休息椅',c,(s*x,y,z),pi)
    m=Mesh()
    for j in range(34):
        a,b=j*2*pi/34+.003,(j+1)*2*pi/34-.003
        m.slab([polar(0,0,r,t) for r,t in [(2.119,a),(2.487,a),(2.487,b),(2.119,b)]],.171,.139,cream if j%2 else ivory)
    rnd=random.Random(14)
    for j in range(182):
        a=rnd.random()*2*pi
        r=rnd.uniform(1.221,2.036)
        x,y=polar(0,0,r,a)
        ph=rnd.random()*2*pi
        for t in range(7):
            p=ph+t*.8976
            tip=Vector((cos(p)*.18,sin(p)*.18,rnd.uniform(.161,.335)))
            b=Vector((x,y,.316))
            L=Vector((-sin(p),cos(p),0))*.048
            m.part([b,b+tip*.61+L,b+tip,b+tip*.61-L,b+tip*.514+Vector((0,0,.048))],[(1,0,4),(2,1,4),(3,2,4),(0,3,4)],rnd.choice([G('绿篱 · 冬青'),G('叶尖 · 黄绿'),G('花丛 · 叶片')]))
    obj=m.put('庭园 · 树池与沿阶草',c,(-23,-13,0))
    for x in [-40,-35,-29,23,29,35,40]:clone(obj,'庭园 · 树池与沿阶草',c,(x,-13,0))
    return c
def paving():
    m=Mesh();c=next(c for c in old().children if c.name.startswith('26 '))
    rnd=random.Random(421)
    for s in [-1,1]:
        for i in range(2):
            x=s*(3.139 if i==0 else 6.005)
            y=-2.698
            # Stone planters at the base of the piers
            m.lathe(x,y,[(.061,.455),(.138,.455),(.158,.386),(.233,.345),(.333,.284),(.596,.363),(.776,.481),(.869,.482)],cream,16)
            m.lathe(x,y,[(.789,.489),(.81,.521),(.864,.512),(.89,.48)],ivory,16)
            m.col(x,y,.892,.413,.027,G('花丛 · 叶片'),16)
            for n in range(22):
                a=2*pi*n/22;L=rnd.uniform(.441,.782)
                m.tube([(x,y,.873),(*polar(x,y,L*.375,a),1.427),(*polar(x,y,L*.722,a),1.485),(*polar(x,y,L,a),1.197)],[.028,.054,.068,.008],G('绿篱 · 冬青'),5)
            for n in range(65):
                a=2*pi*n/65;R=rnd.uniform(.019,.407);X,Y=polar(x,y,R,a)
                m.orb(X,Y,1.515+(1-R)*.128,.077,.082,rnd.uniform(.051,.129),G('杜鹃 · '+str(rnd.choice([0,0,1,2,3]))),7,4)
    m.put('中山广场 · 石钵与花簇',c)
    m=Mesh()
    for s in [-1,1]:
        for y in (-20.526,-7.221):
            x=s*17.604
            m.box(x,y,.052,.37,1.474,.036,shadow)
            for j in range(12):m.box(x,y-.654+j*.119,.088,.281,.052,.007,night)
    m.put('广场 · 铸铁雨水篦',c)
def main():
    tree_upgrade()
    furniture();paving()
