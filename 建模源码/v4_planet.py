"""天象馆 · 示意性星图、环廊与三重檐彩画。仅用于校园外观表现。"""
from pathlib import Path
exec(Path(__file__).with_name('ornaments.py').read_text(encoding='utf8'),globals())
exec(Path(__file__).with_name('stage.py').read_text(encoding='utf8'),globals())

def build():
    sc=next(s for s in bpy.data.scenes if s.name.startswith('02') and '全校' in s.name)
    name='41  天象馆细部'
    if name in sc.collection.children:return
    c=group(name,sc.collection)
    base=Vector((-88,-61,0))
    Z=Vector((0,0,1))
    R=random.Random(4719)
    def dye(n,x,r=.62,m=0):return new('星穹 · '+n,x,r,m)
    blue=dye('靛蓝石','255066',.405)
    bottle=dye('苍青石','467879',.486)
    snow=dye('石英','ECDFBF',.54)
    aqua=dye('青花','A2D6C7',.38)
    deepsea=dye('墨绿彩枋','10464B',.32)
    glaze=dye('碧釉','328E72',.27)
    goldleaf=dye('鎏金','F5B954',.305,.388)
    ocher=dye('金砂','E3AD5E',.412,.12)
    ash=dye('青灰石缝','6F7B74',.73)
    cinnabar=dye('朱砂','963D2E',.376)
    glaze2=dye('白釉','FCEDD4',.394)
    copper=dye('铜压线','B7834E',.355,.46)
    granite=[dye('浅石 '+str(i),x,.619) for i,x in enumerate(('D1C4B3','CABEA9','DBCDB9','DBCEBA','C8BDAC'))]
    def unit(a):return Vector((cos(a),sin(a),0))
    def p(r,a,h=0):return unit(a)*r+Z*h
    def obj(m,tag,pos=base,b=0):
        return m.put('星穹 · '+tag,c,pos,bevel=b)
    def line(m,a,b,d,ma):
        m.bar(a,b,d,.004,ma)
    def band(m,r,z,w,ma,n=192):
        m.part([p(rr,2*pi*i/n,z) for rr in (r+w*.5,r-w*.5) for i in range(n)],
            [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],ma)
    def trim(m,r,z,h,ma,n=144):
        m.part([p(r,2*pi*i/n,zz) for zz in (z,z+h) for i in range(n)],
            [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],ma)
    def segment(m,r,a,t,h,ma):m.face([p(r[1],a,h),p(r[1],t,h),p(r[0],t,h),p(r[0],a,h)],ma)
    def radial(m,r,t,off,z,w,d,h,ma):
        u=p(r,t,z+h/2)+unit(t+pi/2)*off
        m.bar(u-unit(t)*d/2,u+unit(t)*d/2,w,h,ma)
    M=Mesh()
    M.col(0,0,-.074,20.98,.113,ash,180)
    # The entrance apron meets the existing road to the south.
    for j in range(4):
        for i in range(144):
            a=tau*(i+.5*(j%2))/144
            segment(M,(17.162+j*.95,18.101+j*.95),a+.00035,a+tau/144-.00035,.041,R.choice(granite))
    for z,r,ma,w in [(.044,20.784,blue,.322),(.045,20.765,ocher,.048),(.044,17.58,blue,.139),(.045,17.58,ivory,.029)]:
        band(M,r,z,w,ma,288)
    M.box(0,-27.683,-.072,9.888,14.85,.118,ash)
    for j in range(14):
        for k in range(10):
            M.box((k-4.5)*.985,-20.814-1.058*j,.045,.977,1.047,.012,R.choice(granite))
    for s in (-1,1):
        M.box(4.654*s,-27.685,.056,.322,14.851,.005,bottle)
        M.box(4.586*s,-27.685,.061,.045,14.851,.004,ocher)
    for j in range(4):
        r=17.2-.42*j;z=.17+.16*j
        for dz,th,ma in [(-.091,.022,ash),(-.057,.031,ivory),(-.022,.016,snow)]:
            trim(M,r+.005,z+dz,th,ma,96)
        for i in range(96):
            a=tau*i/96
            line(M,p(r-.021,a,z+.002),p(r-.42 if j<3 else 12.58,a,z+.002),.013,ash)
        for u,d,mt in [(r-.135,.062,ash),(r-.084,.018,shadow)]:
            band(M,u,z+.004,d,mt,96)
    obj(M,'弧形台阶与花岗石甬道')
    M=Mesh()
    M.col(0,0,.038,4.412,.034,blue,160)
    for r,w,ma in [(4.37,.066,snow),(4.235,.027,ocher),(3.878,.058,ocher),(3.785,.022,snow),(3.527,.394,bottle),
                    (3.336,.042,ocher),(2.91,.028,aqua),(2.398,.015,aqua),(1.812,.015,aqua),(1.214,.022,aqua),(.673,.094,ocher)]:
        band(M,r,.074,w,ma)
    for i in range(120):
        a=i*tau/120
        line(M,p(4.19,a,.077),p(3.939 if i%5==0 else 4.061,a,.077),.038 if i%5==0 else .018,snow)
        if i%10==0:
            M.col(*p(3.526,a,.078)[:2],.078,.114,.005,ocher,12)
            M.col(*p(3.526,a,.078)[:2],.083,.062,.004,snow,12)
            line(M,p(.725,a,.078),p(3.266,a,.078),.016,bottle)
    for i in range(16):
        a=i*tau/16
        A=p(.528,a-pi/16,.085)
        B=p(.528,a+pi/16,.085)
        C=p(2.67 if i%4==0 else 1.921 if i%2==0 else 1.261,a,.085)
        D=p(.205,a,.085)
        M.face([D,A,C],ocher)
        M.face([D,C,B],snow)
    M.col(0,0,.083,.483,.006,blue,64)
    M.col(0,0,.089,.375,.004,ocher,64)
    for j in range(8):
        prev=None
        for k in range(6):
            v=p(R.uniform(2.21,3.15),j*pi/4+.111+.117*k,.081)
            if prev is not None:line(M,prev,v,.017,aqua)
            M.col(v.x,v.y,.082,R.uniform(.029,.072),.004,snow,9)
            prev=v
    obj(M,'星轨石拼花与方位玫瑰',base+Vector((0,-21.693,0)))
    M=Mesh()
    for j in range(36):
        t=tau*j/36
        x,y=p(14.94,t)[:2]
        for z,r,h,ma in [(1.129,.294,.031,shadow),(1.161,.312,.052,cream),(1.216,.274,.035,snow),
                          (6.152,.262,.054,snow),(6.207,.28,.029,copper),(6.236,.28,.079,cream),(6.311,.313,.035,snow),
                          (6.409,.368,.037,shadow),(6.51,.381,.036,goldleaf)]:
            M.col(x,y,z,r,h,ma,20)
        for u in (-1,1):
            radial(M,14.94,t,.447*u,6.586,.428,.396,.127,cream)
            radial(M,14.94,t,.532*u,6.714,.616,.444,.064,ivory)
        for x in (-.411,.411):
            for z in [1.392,3.096,4.774]:
                radial(M,12.649,t,x,z,.783,.055,.048,wood)
            radial(M,12.656,t,x,3.766,.054,.057,1.55,wood)
            radial(M,12.687,t,x,1.083,.706,.041,.212,cinnabar)
            radial(M,12.711,t,x,1.171,.669,.013,.03,ocher)
        for sign in (-1,1):
            for z in (1.406,3.102):
                radial(M,12.692,t,sign*.773,z,.052,.054,.659,wood)
            for z in (1.499,1.953):
                radial(M,12.748,t,sign*.128,z,.093,.095,.086,copper)
            if j%3==0:
                a=p(12.804,t,1.534)+unit(t+pi/2)*(.128*sign)
                M.tube([a,a+Z*.464],.029,goldleaf)
        if j%3:
            for k in range(1,10):
                a=(j+k*.1)*tau/36
                radial(M,15.318,a,0,1.126,.041,.038,.416,deepsea)
    obj(M,'束腰柱头 · 门扇格栅与镶铜拉手')
    M=Mesh()
    for n,z,r in [(36,6.71,15.04),(32,11.603,13.41),(32,17.503,11.472)]:
        for j in range(n):
            a=tau*(j+.5)/n
            length=2*r*tan(pi/n)
            for dz,w,d,ma in [(-.344,.337,.265,deepsea),(-.382,.036,.281,goldleaf),(-.439,.054,.237,cinnabar),
                              (-.072,.066,.284,glaze),(-.013,.094,.292,goldleaf)]:
                radial(M,r,a,0,z+dz,length,d,w,ma)
            for side in (-1,1):
                radial(M,r+.143,a,side*length*.257,z-.226,length*.308,.025,.034,ocher)
                for v in (-1,1):
                    radial(M,r+.143,a,side*length*.396,z-.209+.048*v,.253,.026,.028,aqua)
            center=p(r+.157,a,z-.206)
            u=unit(a+pi/2)
            for k in range(6):
                vec=u*cos(k*pi/3)+Z*sin(k*pi/3)
                M.bar(center+vec*.037,center+vec*.126,.046,.054,goldleaf)
            M.orb(*center,.058,.058,.058,snow,8,4)
    obj(M,'三重檐下 · 金线团花彩枋')
    M=Mesh()
    for z,r,h in [(8.25,12.72,3.95),(14.6,10.93,3.6)]:
        for i in range(16):
            a=i*tau/16
            for t in (-1,1):
                radial(M,r+.173,a,t*(.485 if z<10 else .287),z+.71,.057,.058,h-1.203,snow)
            radial(M,r+.247,a,0,z+.68,.484,.053,.071,copper)
            radial(M,r+.246,a,0,z+h-.553,.922,.081,.051,goldleaf)
        for dz,w,ma in [(.549,.034,ocher),(.501,.031,glaze2),(.304,.057,shadow)]:
            trim(M,r+.214,z+dz,w,ma)
        for i in range(112):
            a=tau*i/112
            radial(M,r+.079,a,0,z+.691,.058,.08,h-.987,copper)
    obj(M,'环带窗 · 竖向铜压条与石线脚')
    M=Mesh()
    for z,r in [(25.842,.792),(26.031,.64),(26.292,.64),(27.183,.581),(27.362,.611),(27.516,.448)]:
        M.col(0,0,z,r,.064,goldleaf,48)
    for i in range(24):
        a=tau*i/24
        M.tube([p(r,a,z) for r,z in [(.309,26.523),(.528,26.59),(.575,26.768),(.55,27.047),(.516,27.217)]],.024,copper,6)
    M.lathe(0,0,[(27.516,.404),(27.687,.287),(27.731,.226),(27.75,.226),(27.798,.154),(27.861,.084)],glaze,36)
    M.orb(0,0,27.932,.178,.178,.187,goldleaf,22,14)
    obj(M,'宝顶 · 莲瓣与鎏金珠')
    # The front hall name occupies two bays below the lowest roof.
    M=Mesh()
    pad(M,0,-15.481,5.874,3.792,1.048,.136,.122,wood)
    pad(M,0,-15.556,5.874,3.678,.944,.126,.055,deepsea)
    frame(M,0,-15.596,5.874,3.571,.84,.096,.024,goldleaf)
    for s in (-1,1):
        for k in range(4):
            M.orb(s*(1.381+(k%2)*.147),-15.603,5.808+.134*(k//2),.033,.022,.033,honey,8,4)
    obj(M,'环廊入口 · 描金馆额')
    exec(src[src.index('def writing'):src.index('def railing')].replace('cv.bevel_depth=.003','cv.bevel_depth=0;cv.resolution_u=5'),globals())
    writing('星穹 · 天象馆题字','天象馆',c,base+Vector((0,-15.606,5.875)),2.12,.618,honey,'STKAITI.TTF')
    # Keep the existing avenue tree on the verge rather than in the new paving.
    tree=sc.objects.get('榕荫 · 远景.116')
    if tree and abs(tree.location.x+84.9)<.2 and abs(tree.location.y+93)<.2:
        tree.location.x=-80.671
    lens=cam(c,'41  |  天象馆 · 星图前庭',(-88,-96.88,4.163),(-88,-61.,7.512),0,20.423)
    m=sc.timeline_markers.new('天象馆 · 星图前庭',frame=270);m.camera=lens
    print('天象馆',len(c.objects),sum(len(o.data.polygons) for o in c.objects if o.type=='MESH'))
