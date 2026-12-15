"""Second pass, drawing ornaments in local metres over the existing hall components."""
from math import *
from mathutils import Matrix,Vector
from pathlib import Path
import random,bpy
src=(Path(__file__).with_name('model.py')).read_text(encoding='utf-8-sig')
exec(src[src.index('def rgb'):src.index('def clay')],globals())
exec(src[src.index('def seq'):src.index('def writing')],globals())
def new(name,col,r=.65,metal=0):
    return bpy.data.materials.get(name) or mat(name,col,r,metal)
def G(name):
    return bpy.data.materials[name]
stone,cream,ivory,shadow=[G(i) for i in ['花岗岩 · 踏步','花岗岩 · 浅米','汉白玉 · 栏板','石雕 · 凹面']]
red,coral,deep,brass,gold,night=[G(i) for i in ['柚木 · 暗红','朱漆 · 立柱','墨绿 · 彩画','风铃 · 黄铜','描金 · 阳文','窗扇 · 玄青']]
teals=[G('孔雀绿 · '+i) for i in ['板瓦','筒瓦','正脊']]+[new('瓦脊 · 翡翠釉','54B2A0',.27,.1)]
blues=[G('霁青 · '+i) for i in ['板瓦','筒瓦','正脊']]+[new('滴水 · 缥色釉','7596C5',.26,.12)]
pale=new('彩枋 · 雪青','CBD7CF')
dark=new('石刻 · 深线','8D7B68')
ochre=G('明黄 · 椽子')
wood=new('广漆 · 栗色','562925',.33)
honey=new('彩绘 · 贴金','F3CD73',.35,.27)
amber=new('门钉 · 古铜','B9782E',.36,.45)
ink=new('彩绘 · 松烟','3C2922')
azure=new('彩枋 · 石青','206071')
jade=new('彩绘 · 石绿','388163')
def group(name,c):
    g=bpy.data.collections.new(name);c.children.link(g);return g
def old():
    return next(c for c in bpy.data.collections if c.name.startswith('01  翠亨'))
def attach(M,label,c,parent,bevel=0):
    o=M.put(label,c,bevel=bevel);o.parent=parent;return o
def sweep(M,pts,w,h,m):
    for A,B in zip(pts,pts[1:]):M.bar(A,B,w,h,m)
def pad(M,x,y,z,w,h,r,d,m):
    ring=rr(x,z,w,h,r,3)
    M.loft([[(X,t,Z) for X,Z in ring] for t in (y+d/2,y-d/2)],m)
def frame(M,x,y,z,w,h,r,t,m):
    pts=rr(x,z,w,h,r,2)
    M.tube([(X,y,Z) for X,Z in pts+[pts[0]]],t,m,5)
def pattern(M,x,y,z,w,h,m,d,t=.013):
    for u in [-1,1]:
        for s in [-1,1]:
            pts=[(x+u*(w/2-h*.345),y,z+s*h*.5),(x+u*w/2,y,z+s*h*.5),(x+u*w/2,y,z+s*h*.116),(x+u*(w/2-h*.252),y,z+s*h*.116),(x+u*(w/2-h*.252),y,z+s*h*.348),(x+u*(w/2-h*.115),y,z+s*h*.348)]
            sweep(M,pts,t*2,t*2,m)
        M.box(x,y,z+u*h/2-t*.6,w-.68*h,t*1.9,t*1.2,m)
    M.bar((x-h*.3,y,z),(x,y,z+h*.29),t*2,t*2,d)
    M.bar((x,y,z+h*.29),(x+h*.3,y,z),t*2,t*2,d)
    M.bar((x+h*.3,y,z),(x,y,z-h*.29),t*2,t*2,d)
    M.bar((x,y,z-h*.29),(x-h*.3,y,z),t*2,t*2,d)
    M.orb(x,y,z,h*.09,t,h*.09,d,6,3)
# Sculpted ridge ornaments. The fan-shaped, ribbed backs and muzzle follow the flying eaves.
def guardian(M,pos,out,sc,colors):
    body,light,dk,hi=colors
    pos=Vector(pos);u=Vector(out).normalized();v=Vector((-u.y,u.x,0))
    def p(x,y,z):return pos+sc*(u*x+v*y+Vector((0,0,z)))
    def bulge(x,y,z,a,b,h,col):
        M.loft([[p(x+a*cos(t)*cos(q),y+b*cos(t)*sin(q),z+h*sin(t)) for q in seq(0,2*pi,10)[:-1]] for t in seq(-1.49,1.49,6)],col)
    def stroke(pts,r,col,n=6):M.tube([p(*k) for k in pts],[(t*sc) for t in r] if isinstance(r,list) else r*sc,col,n)
    bulge(-.097,0,.197,.225,.149,.197,body)
    bulge(.134,0,.365,.138,.137,.184,light)
    bulge(.246,0,.341,.127,.102,.062,dk)
    bulge(.262,0,.391,.108,.102,.064,body)
    bulge(.295,0,.432,.065,.08,.045,light)
    stroke([(-.146,0,.113),(-.362,0,.275),(-.411,0,.497),(-.332,0,.721),(-.204,0,.818),(-.079,0,.739)],[.136,.132,.127,.091,.063,.019],body)
    for s in [-1,1]:
        for k in range(5):
            stroke([(-.003,s*.128,.164+k*.052),(-.172,s*.149,.238+k*.046),(-.383+k*.031,s*.121,.35+k*.062),(-.331+k*.033,s*.103,.562+k*.041),(-.187+k*.024,s*.077,.681+k*.018)],[.013,.026,.027,.021,.004],light)
        bulge(.185,.126*s,.446,.04,.021,.039,hi)
        bulge(.19,.145*s,.449,.017,.009,.024,dk)
        stroke([(.245,.09*s,.471),(.165,.125*s,.512),(.04,.127*s,.51),(-.032,.139*s,.569)],[.018,.033,.026,.006],dk)
        stroke([(.079,.046*s,.493),(-.001,.066*s,.573),(.017,.072*s,.661)],[.052,.028,.009],body)
        stroke([(.214,.118*s,.329),(.047,.148*s,.301),(-.03,.131*s,.365)],[.009,.026,.009],hi)
        stroke([(-.18,.08*s,.198),(-.239,.124*s,.074),(-.167,.116*s,.008)],[.078,.055,.046],light)
        stroke([(.071,.08*s,.242),(.155,.113*s,.065),(.237,.099*s,.055)],[.064,.043,.04],body)
    for i in range(3):bulge(.357,(i-1)*.034,.318,.01,.014,.021,hi)
def tiles(M,w,d,z,h,isblue=False,small=False):
    colors=blues if isblue else teals
    base,lit,dk,hi=colors
    a,b=w*.5,d*.5
    q=b if small else b*.365
    flare=.34 if small else .76
    step=.255 if small else .29
    def H(r):return z+h*(r/b)*(.31+.69*r/b)
    for side in range(4):
        L,J=(a,b) if side%2==0 else (b,a)
        U=Vector(((1,0,0),(0,1,0),(-1,0,0),(0,-1,0))[side])
        V=Vector((U.y,-U.x,0));Z=Vector((0,0,1))
        def place(l,r,t=0):
            toe=max(0,1-r/(q*1.1))**1.65*min(1,abs(l)/(L-min(r,q)+.0001))**(5 if small else 7)
            return U*l+V*(J-r)+Z*(H(r)+flare*toe+t)
        stop=b if not side%2 else q
        count=max(2,round(2*L/step))
        # Steps between overlapping courses, with narrow glazed leading edges.
        line=seq(-L+.06,L-.06,count)
        for k,r in enumerate(seq(0,stop,max(3,round(stop/.359)))[1:-1]):
            lim=L-min(q,r)
            if lim<.052:continue
            spans=range(count) if small else range(0,count,2)
            for j in spans:
                x1=max(-lim,line[j]);x2=min(lim,line[min(j+(1 if small else 2),count)])
                if x2-x1<.03:continue
                l=place(x1,r,.025);p=place(x2,r,.025)
                M.face([l-Z*.035,p-Z*.035,p,l],dk)
                M.face([l,p,place(x2,r+.051,.013),place(x1,r+.051,.013)],lit)
            if small:
                for j,l in enumerate(line):
                    if abs(l)>lim-.031:continue
                    a0=place(l,r,.041)
                    M.tube([a0,place(l,r+.027,.041)],.079,base,7)
        for j,x in enumerate(line):
            at=place(x,0,.036)
            # tile disk, lotus relief, pendant ceramic
            M.tube([at+V*.039,at+V*.069],.083 if small else .1,base if not isblue else hi,10)
            if small:
                path=[]
                for k in range(21):
                    u=k*2*pi/20
                    path.append(at+V*.074+(.045+.011*cos(5*u))*(U*cos(u)+Z*sin(u)))
                M.tube(path,.008,hi,4)
                M.tube([at+V*.071,at+V*.084],.018,dk,8)
            else:
                M.tube([at+V*.071,at+V*.079],.056,lit,8)
            if j!=count:
                B=(place(line[j+1],0,.036)+at)*.5+V*.043
                pts=[B+U*t+Z*y for t,y in [(-.118,-.039),(-.106,-.121),(-.072,-.155),(0,-.199),(.072,-.155),(.106,-.121),(.118,-.039)]]
                M.loft([[k+V*t for k in pts] for t in (-.059,.034)],lit if not isblue else pale)
                if small:
                    M.tube([B+V*.039+U*t+Z*y for t,y in [(-.084,-.072),(-.052,-.108),(0,-.155),(.052,-.108),(.084,-.072)]],.009,dk,4)
            if j%2==0:
                # A second tier of painted purlins
                Z0=place(x,0,-.21)
                end=Z0-V*.104-Z*.106
                back=place(x*(.688 if small else .91),.754 if small else 1.494,-.694)
                M.tube([back,end],.081,coral if isblue else ochre,8)
                M.tube([end,end+V*.012],.073,honey,9)
                M.tube([end+V*.013,end+V*.019],.048,ink if isblue else red,8)
                if small:M.tube([end+V*.019,end+V*.025],.019,honey,7)
        # Sub-ridge cap beads and spiral ends.
        r0=.026
        start=place(-L+r0,r0,.37)
        guardian(M,start,tuple(V-U),.76 if small else 1.09,colors)
        if not small:
            for r in [.54,1.013]:
                guardian(M,place(-L+r,r,.323),tuple(V-U),.655,colors)
    for s in (-1,1):
        k=a-q
        guardian(M,(s*(k-.196),0,z+h+.33),(-s,0,0),1.135 if small else 1.748,colors)
        for j in range(1,6):
            M.tube([(s*(k-.535-.095*j),-.133,z+h+.083),(s*(k-.4-.095*j),-.172,z+h+.292),(s*(k-.405-.095*j),-.075,z+h+.407)],.028,lit,6)
        if not small:
            R=b-q
            for u in [-1,1]:
                for step1,clr in ((.06,ivory),(.146,cream),(.237,ochre)):
                    M.bar((s*(k-.008),u*(R*.732+step1),H(q)+.215),(s*(k-.008),0,z+h-.59+step1),.085,.073,clr)
            for j in range(-3,4):
                xj=R*.169*j
                M.box(s*(k-.017),xj,H(q)+.231,.116,.093,(z+h-H(q)-.893)*(1-abs(j)*.231),cream)
def gate():
    c=group('21  门楼 · 琉璃瓦、滴水与瑞兽',old())
    for i,(label,w,d,h,H) in enumerate([('中门',7.35,3.88,5.62,1.56),('西门',5.9,3.48,4.32,1.27),('东门',5.9,3.48,4.32,1.27)]):
        top=bpy.data.objects[label+' · 翠瓦门楼与宫灯']
        wall=bpy.data.objects[label+' · 红砖方墩与石枋']
        cap=1.31 if i==0 else .94
        z=h+cap
        M=Mesh()
        tiles(M,w+1.76,d+1.71,z+.622,H,False,True)
        attach(M,label+' · 釉瓦分垄、莲花瓦当与走兽',c,top)
        M=Mesh()
        for sign in [-1,1]:
            x=sign*(w/2+.57);y=-d/2-.48
            for k in [z+.058,z-.652]:
                for m in range(24):
                    a=m*pi/12
                    M.tube([(*polar(x,y,.38*cos(t),a),k+.271*sin(t)) for t in seq(-1.18,1.18,12)],.0076,amber,5)
                for m in [-1,1]:
                    M.col(x,y,k+m*.25-.012,.169,.029,honey)
                    M.col(x,y,k+m*.307-.018,.109,.036,red)
            for j in range(18):
                u=2*pi*j/18;cx,cy=polar(x,y,.062,u)
                M.tube([(cx,cy,z-1.061),(*polar(x,y,.092,u),z-1.44-.018*(j%3))],.009,coral if j%2 else honey,4)
            col=1.46 if not i else 1.03
            X=sign*(w-col)/2
            for t,wd,hh,m in [(.165,.42,.035,shadow),(.289,.331,.034,ivory),(.364,.178,.042,shadow),(.715,.19,.055,ivory),(.824,.326,.03,shadow),(.987,.457,.044,cream)]:
                M.box(X,0,t,col+wd,d+wd,hh,m)
            if not i:
                frame(M,X,-d/2-.118,2.018,1.001,.708,.048,.018,honey)
                for t in [-1,1]:
                    for s in [-1,1]:M.orb(X+t*.422,-d/2-.112,2.018+s*.29,.025,.021,.025,gold)
        # eaves frieze, including a narrow course of repeated lozenges
        for t in [-1,1]:
            y=t*(d/2+.213)
            for j in range(int(w/.332)):
                x=(j-(int(w/.332)-1)/2)*.332
                M.box(x,y,z+.157,.167,.152,.116,ochre)
                M.box(x,y+t*.079,z+.173,.132,.009,.082,cream)
            for x in [-1,1]:
                M.box(x*(w/2-.13),t*d/2,h-.091,.271,.168,.123,cream)
        attach(M,label+' · 挂穗、灯骨、线脚与门墩',c,wall,.005)
    print(c.name, sum(len(ob.data.polygons) for ob in c.objects))
def roofs():
    c=group('22  旧址 · 脊兽与飞椽',old())
    for name,w,d,z,h,blue,small in [('逸仙堂 · 蓝琉璃瓦与吻兽',35.789,19.52,13.244,6.735,True,False),('逸仙堂 · 门廊与檐铃',8.331,5.674,9.8,1.966,True,True),('皓东堂 · 歇山与山花',30.25,15.61,9.775,4.894,False,False),('慕贞堂 · 歇山与山花',24.75,15.01,9.775,4.894,False,False)]:
        M=Mesh();tiles(M,w,d,z,h,blue,small)
        src=attach(M,name.split(' · ')[0]+(' · 抱厦彩椽与脊饰' if small else ' · 叠瓦、垂脊与斗尖'),c,bpy.data.objects[name])
        for label in (['寿屏堂','鹤龄堂','哲生堂'] if name.startswith('皓') else ['东办公楼'] if name.startswith('慕') else []):
            ob=src.copy();ob.name=label+' · 叠瓦、垂脊与斗尖';ob.parent=bpy.data.objects[label+' · 歇山与山花'];c.objects.link(ob)
    print(c.name,sum(len(ob.data.polygons) for ob in c.objects))
