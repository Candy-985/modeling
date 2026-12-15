"""Gate courtyard. Carved planters, pink azaleas, individual leaves and petal clusters."""
from pathlib import Path
exec(Path(__file__).with_name('ornaments.py').read_text(encoding='utf8'),globals())
Z=Vector((0,0,1))
def rad(a):return Vector((cos(a),sin(a),0))
def build():
    title='32a  广场 · 杜鹃与石刻'
    assert title not in bpy.data.collections
    c=group(title,old())
    prev=bpy.data.objects['中山广场 · 石钵与花簇']
    prev.hide_render=prev.hide_viewport=True
    for o in bpy.data.collections['32  中轴 · 铜灯与嵌饰'].objects:
        if o.name.startswith('檐廊') and abs(o.location.y)<1:
            off=1.39 if abs(o.location.x)<1 else 1.17
            o.location.x+=off*(1 if o.location.y>0 else -1)
            o.location.y=0
    rng=random.Random(840)
    u=rng.uniform
    leaf=[new('细叶 · '+i,i,.486) for i in ['224D2E','42743B','335F2C','658B3F','94AA51']]
    petals=[new('花瓣 · '+i,i,.554) for i in ['C91138','E3315B','FC7B92','FFC5BB','FF5A63','FFADB8','FFD385']]
    def bloom(B,p,n,sz,s):
        v=n.orthogonal().normalized()
        w=n.cross(v)
        shift=u(0,pi)
        for i in range(5):
            ang=i*1.25664+shift
            e=(v*cos(ang)+w*sin(ang))*sz
            f=(w*cos(ang)-v*sin(ang))*sz
            q=sz*n*u(.68,1.11)
            B.part([p,p+e*.39-f*.25+q*.41,p+e*.42+f*.23+q*.39,
                p+e*.814-f*.481+q*.544,p+e*.813+f*.471+q*.601,
                p+e*1.047-f*.265+q*.626,p+e*1.052+f*.252+q*.65,p+e*.921+q*.632,
                p+e*.71+q*.437],[(0,1,2),(1,3,8,2),(2,8,4),(8,3,5,7),(8,7,6,4)],petals[s])
        B.orb(*(p+n*sz*.47),.017,.017,.016,petals[6],6,3)
    def leaflet(M,a,b,width,mat):
        t=b-a;v=t.cross(Z).normalized()*width
        mid=a+t*.518+Z*width*.52
        M.part([a,mid+v,mid-v,b,mid+Z*width*.49],[(1,0,4),(0,2,4),(2,3,4),(3,1,4)],mat)
    L=Mesh()
    L.lathe(0,0,[(.061,.441),(.102,.456),(.141,.451),(.166,.427),(.171,.374),(.222,.355),(.243,.326),(.312,.269),(.388,.227),(.421,.242),(.48,.314),(.553,.389),(.653,.453),(.761,.484),(.802,.487),(.819,.524),(.871,.522),(.894,.483),(.902,.453),(.875,.431)],cream,48)
    for z,r,h,m in [(.115,.46,.024,ivory),(.159,.41,.016,shadow),(.233,.352,.024,ivory),(.381,.283,.032,shadow),(.404,.29,.019,ivory),(.749,.498,.022,shadow),(.773,.51,.017,ivory),(.818,.534,.027,ivory),(.85,.53,.014,shadow)]:
        L.col(0,0,z,r,h,m,48)
    L.col(0,0,.863,.441,.026,dark,48)
    for j in range(24):
        a=j*pi/12
        T=rad(a)
        U=rad(a+pi/2)
        pts=[(T*rr+U*dx+Z*z) for z,rr,dx in [(.469,.302,0),(.531,.385,-.036),(.646,.467,-.049),(.703,.49,-.028),(.736,.49,0),(.7,.49,.033),(.646,.466,.051),(.531,.385,.035),(.628,.481,0)]]
        L.part(pts,[(i,8,(i+1)%8) for i in range(8)],ivory)
    pot=L.put('广场 · 莲瓣石钵',c,(3.09,-3.169,0),bevel=.002)
    B=Mesh()
    for i in range(57):
        a=i*2.4
        R=.52*sqrt((i+.5)/57)
        h=1.56-.328*(R/.52)**2+u(-.048,.036)
        p=rad(a)*R+Z*h
        base=rad(a)*R*.53+Z*.87
        knee=rad(a+.08)*R*.73+Z*(h-.17)
        B.tube([base,knee,p],[.016,.011,.005],leaf[0],5)
        for j in range(9):
            ang=a+j*2.4
            b=knee.lerp(p,u(-.61,.914))
            top=b+rad(ang)*u(.112,.22)+Z*u(-.105,.106)
            leaflet(B,b,top,u(.036,.082),rng.choice(leaf[:4]))
        for j in range(3):
            a0=a+j*2.094
            n=(rad(a0)*.478+rad(a)*R*1.6+Z*u(.33,1.145)).normalized()
            base=p+rad(a0)*.046
            bloom(B,base,n,u(.064,.101),rng.choice([0,1,1,1,2,2,4,5]))
    bouquet=B.put('广场 · 簇生杜鹃',c,pot.location)
    for x,y in [(-3.09,-3.169),(18.27,-4.202),(-18.27,-4.202)]:
        clone(pot,'广场 · 莲瓣石钵',c,(x,y,0))
        clone(bouquet,'广场 · 簇生杜鹃',c,(x,y,0),u(0,6))
    # Bridge the exposed tier rims with overhanging rosettes.
    B=Mesh()
    for k,(r,z) in enumerate([(3.42,.086),(2.87,.33),(2.32,.595),(1.77,.869),(1.22,1.133),(.67,1.393)]):
        for i in range(round(r*34)):
            a=2*pi*i/round(r*34)
            p=rad(a)*(r+.126)+Z*(z+u(.264,.396))
            for j in range(7):
                leaflet(B,p,p+rad(a+u(-1.31,1.31))*u(.078,.216)+Z*u(-.156,.064),u(.032,.062),rng.choice(leaf))
            if i%2==0:
                n=rad(a)*.76+Z*.65
                bloom(B,p+rad(a)*.115,n,.078,rng.choice([0,1,4]) if k%3 else 6)
    B.put('广场 · 叠翠花坛植叶',c,(0,-15.72,0))
    # Recessed stone edge between the two ground-floor stoops and the mid-level steps.
    B=Mesh()
    for j in range(884):
        a=j*2.4
        t=u(-.562,1.175)
        rt=sqrt(max(0,1-sin(t)**2))
        base=Vector((cos(a)*1.201*rt,sin(a)*1.259*rt,.213+.686*sin(t)))
        if base.z<base.y*.403-.02:continue
        for k in range(4):
            leaflet(B,base,base+rad(a+u(-1.28,1.28))*u(.163,.254)+Z*u(.024,.162),u(.052,.08),rng.choice(leaf[:4]))
    temp=None
    for s in (-1,1):
        for x in (10,14,17):
            for j in range(3):
                y=19.481+3.41*j
                loc=(s*x,y,(y-18.62)*3.64/8.94)
                if temp is None:temp=B.put('台坡 · 黄杨新叶',c,loc)
                else:clone(temp,'台坡 · 黄杨新叶',c,loc,u(-.07,.07))
    print('花境',len(c.objects),'对象',sum(len(m.polygons) for m in set(o.data for o in c.objects)),'面')
