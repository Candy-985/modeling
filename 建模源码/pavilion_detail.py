from pathlib import Path
exec(Path(__file__).with_name('ornaments.py').read_text(encoding='utf8'),globals())
def stone_balcony(M,A,B,n,h=1,face=-1,carved=True):
    u,v=Vector(A),Vector(B)
    ran=(v-u)/n
    for j in range(n+1):
        x,y,z=u+ran*j
        for f,w,H,col in [(.162,.278,.044,shadow),(.205,.243,.034,ivory),(.932,.232,.054,cream),(1.094,.254,.029,shadow),(1.127,.215,.035,ivory),(1.188,.18,.032,cream)]:
            M.box(x,y,z+f*h,w*h,w*h,H*h,col)
        M.loft([[(x+i*w*h,y+k*w*h,z+f*h) for i,k in [(-1,-1),(1,-1),(1,1),(-1,1)]] for f,w in [(1.211,.088),(1.258,.065),(1.283,.029)]],ivory)
        yy=y+.11*h*face
        M.box(x,yy,z+.275*h,.103*h,.012,.606*h,shadow)
        M.box(x,yy+face*.007,z+.294*h,.078*h,.012,.564*h,cream)
        for Z in (.34,.818):M.orb(x,yy+.012*face,z+Z*h,.026,.024,.032,ivory,7,3)
        if j==n:break
        def c(s,a,w=0):
            return u+ran*(j+s)+Vector((0,(.073*h+w)*face,a*h))
        margin=.168/abs(ran.x)
        def border(f,g,b,t,dep,col,dia):
            pts=[c(s,H,dep) for s,H in [(f,b),(g,b),(g,t),(f,t),(f,b)]]
            sweep(M,pts,dia,dia,col)
        border(margin,1-margin,.23,.573,0,shadow,.032)
        border(margin+.021,.979-margin,.252,.55,.011,ivory,.021)
        if carved:
            for s in [-1,1]:
                M.tube([c(.5+s*t,.403+.078*sin(t*9*pi),.007) for t in seq(.05,.315,16)],.014,ivory,5)
                M.tube([c(.5+s*t,.403-.064*sin(t*9*pi),.002) for t in seq(.05,.315,16)],.011,dark,5)
            M.tube([c(.5+du,.398+dt,.014) for du,dt in [(-.067,0),(0,.129),(.067,0),(0,-.129),(-.067,0)]],.018,ivory,6)
        else:
            for s in (.26,.5,.74):
                M.tube([c(s+du,.398+dt,.006) for du,dt in [(-.054,0),(0,.112),(.054,0),(0,-.112),(-.054,0)]],.012,ivory,4)
        for s in [.221,.777]:
            M.lathe(*c(s,0,-.073*h)[:2],[(c(s,t)[2],r*h) for t,r in [(.662,.082),(.697,.06),(.728,.046),(.775,.067),(.808,.095)]],ivory,8)
def knot(M,x,y,z,r,m):
    M.tube([(x+r*(1+.122*cos(8*u))*sin(u),y,z+r*(1+.122*cos(8*u))*cos(u)) for u in seq(0,2*pi,39)],.11*r,m,5)
    M.orb(x,y,z,.49*r,.189*r,.49*r,m,9,5)
def swirls(M,x,y,z,dx,dy,sc,col,r=.013):
    pts=[(x+dx*sc*a,y,z+dy*sc*b) for a,b in [(-.389,.023),(-.315,-.055),(-.169,-.093),(-.072,-.04)]]
    pts+=[(x+dx*sc*(.04+.14*(1-t*.798)*cos(3.92+t*6.62)),y,z+dy*sc*(.041+.122*(1-t*.75)*sin(3.92+t*6.62))) for t in seq(.071,1,14)]
    M.tube(pts,r,col,6)
def timber(c,parent):
    M=Mesh()
    for x in (-2.816,2.816):
        for y in (-11.96,-8.55):
            for z,r,h,m in [(4.74,.414,.046,ivory),(4.865,.345,.057,shadow),(5.052,.28,.049,ivory),(5.11,.239,.033,honey),(8.174,.238,.076,red),(8.261,.246,.034,honey),(8.301,.27,.091,deep)]:
                M.col(x,y,z,r,h,m,24)
            for k,(z,w,d,h,m) in enumerate([(8.36,.554,.532,.127,ivory),(8.482,.723,.714,.136,deep),(8.612,.875,.707,.151,red),(8.75,.741,.948,.177,ivory),(9.103,1.05,.954,.263,red)]):
                M.box(x,y,z,w,d,h,m)
            for i in (-1,1):
                for k in range(3):
                    t=.24+k*.207
                    M.box(x+i*t,y,8.426+k*.152,.252,.567,.107,ivory)
                    M.box(x+i*t,y,8.536+k*.152,.276,.59,.046,deep)
                    M.box(x,y+i*t,8.426+k*.152,.569,.25,.103,ivory)
                    M.box(x,y+i*t,8.536+k*.152,.584,.285,.045,jade)
                M.bar((x,y,8.442),(x,y+i*.762,9.056),.196,.237,deep)
        M.box(x,-10.19,8.771,.508,2.972,.106,deep)
        M.box(x,-10.194,8.889,.517,2.973,.21,jade)
        for s in (-1,1):
            M.box(x+s*.263,-10.197,8.899,.012,2.238,.183,ivory)
            M.box(x+s*.271,-10.197,8.927,.012,2.143,.122,deep)
        for i in range(2):
            for s in (-1,1):
                k=x+s*(.19+i*.145)
                M.box(k,-12.37,8.751,.091,.172,.425,red)
                M.box(k,-12.471,8.797,.047,.047,.328,ivory)
                swirls(M,k,-12.501,8.827,s,1,.282,honey,.006)
        M.box(x,-12.526,8.641,.425,.075,.517,deep)
        M.box(x,-12.573,8.684,.357,.037,.427,ivory)
        M.tube([(x+dx,-12.61,8.901+dz) for dx,dz in [(-.165,0),(0,.195),(.165,0),(0,-.195),(-.165,0)]],.022,ink,5)
        knot(M,x,-12.64,8.90,.081,azure)
    for side in (-1,1):
        x=side*1.558
        for y in [-12.408,-8.909]:
            pad(M,x,y,8.975,2.177,.561,.162,.128,ivory)
            pad(M,x,y-.071,8.975,2.102,.447,.138,.048,deep)
            frame(M,x,y-.105,8.975,2.018,.372,.115,.013,honey)
            for s in [-1,1]:
                swirls(M,x+s*.521,y-.116,8.951,-s,1,.912,ivory)
                swirls(M,x+s*.738,y-.115,9.018,s,-1,.524,ivory,.009)
                for a in range(3):
                    M.orb(x+s*(.197+a*.089),y-.12,8.981+.061*(-1)**a,.074,.018,.043,jade,6,4)
            knot(M,x,y-.119,8.975,.126,honey)
            M.box(x,y-.025,9.247,2.273,.151,.098,red)
            for u in range(12):
                swirls(M,x-1+.184*u,y-.112,9.289,1,1,.328,ivory,.006)
        M.box(.314*side,-12.944,9.308,.075,1.103,.116,red)
        M.bar((.322*side,-12.538,9.254),(.318*side,-13.342,9.018),.051,.052,amber)
    # Shadowed, coffered soffit under the canopy
    for x in [-1.781,0,1.781]:
        M.box(x,-10.278,9.293,1.774,2.698,.075,cream)
        for k,t in enumerate([.034,.127,.194]):
            w=1.686-t;d=2.639-t
            M.tube([(X,Y,9.27) for X,Y in rr(x,-10.278,w,d,.178,3)+rr(x,-10.278,w,d,.178,3)[:1]],.019,[ink,deep,honey][k],6)
    for s in (-1,1):
        M.box(0,-13.447,8.78+s*.803-.023,1.091,.183,.065,amber)
        M.tube([(.38*s,-13.472,9.564),(.38*s,-13.472,9.74)],.019,brass,6)
        for j in range(14):
            M.orb(.442*s,-13.493,8.103+.103*j,.021,.018,.021,amber,7,4)
    # Entrance door with bronze pulls and transom glazing
    for z in [.521,4.601]:
        M.box(0,-8.168,z+3.075,3.438,.195,.123,wood)
        for s in [-1,1]:
            x=.751*s
            M.box(x,-8.19,z+.914,1.485,.061,.11,wood)
            M.box(x,-8.19,z+1.562,1.481,.089,.12,wood)
            pad(M,x,-8.231,z+.86,1.269,1.166,.047,.078,wood)
            frame(M,x,-8.279,z+.866,1.192,1.088,.051,.021,brass)
            pad(M,x,-8.283,z+.867,1.087,.926,.024,.028,red)
            frame(M,x,-8.315,z+.867,.964,.808,.044,.013,amber)
            for u in (-1,1):
                M.box(x+u*.628,-8.203,z+1.829,.058,.083,1.068,wood)
                M.box(x+u*.221,-8.203,z+1.842,.038,.077,1.003,wood)
            for k in [1.835,2.319,2.825]:M.box(x,-8.217,z+k,1.264,.093,.048,wood)
            M.box(.119*s,-8.299,z+1.23,.092,.165,.422,brass)
            M.tube([(.115*s,-8.37,z+1.574),(.115*s,-8.445,z+1.541),(.115*s,-8.445,z+1.191),(.115*s,-8.371,z+1.149)],.033,gold)
    attach(M,'逸仙堂 · 三色彩枋、替木与木门',c,parent,.004)
def arch(c,parent):
    M=Mesh()
    joint=new('石券 · 拼缝','A69985')
    M.box(0,-12.567,3.712,6.686,.109,.103,shadow)
    M.box(0,-12.617,3.821,6.756,.149,.113,cream)
    M.box(0,-12.619,4.121,6.738,.168,.109,ivory)
    for s in (-1,1):
        M.box(s*2.345,-12.586,.138,1.976,.16,.134,shadow)
        M.box(s*2.344,-12.59,.267,1.979,.144,.046,ivory)
        for k in range(5):
            M.box(1.316*s,-12.627,.05+.361*k,.292,.17,.354,cream if k%2 else ivory)
        M.box(1.317*s,-12.672,1.834,.447,.33,.173,ivory)
        for j in range(10):
            z=.352+j*.328
            mn=1.485 if z<1.88 else sqrt(max(0,1.49**2-(z-1.88)**2))
            if z>3.346:mn=.211
            M.box(s*(3.32+mn)*.5,-12.553,z,3.32-mn,.013,.012,joint)
            for x in [2.05,2.867] if j%2 else [1.623,2.446]:
                M.box(x*s,-12.556,z+.011,.011,.009,.317,joint)
        for n in range(1,13):
            z=.33*n
            span=max(0,(24-ceil(z*24/4.55))*.347-.085)
            if span<.1:continue
            M.box(s*(3.33+span/2),-12.386,z,span,.019,.014,joint)
            for j in range(8):
                pos=j*1.012+.51*(1+n%2)
                if pos>span-.695:continue
                M.box(s*(3.33+pos),-12.386,z+.009,.013,.017,.321,joint)
        for x in [2.34*s]:
            frame(M,x,-12.572,2.379,1.28,1.422,.126,.038,cream)
            frame(M,x,-12.578,2.379,1.19,1.335,.096,.018,shadow)
            frame(M,x,-12.59,2.379,1.119,1.257,.076,.023,ivory)
    for j in range(19):
        tip=.105 if j==9 else 0
        a=j*pi/19+.004;b=(j+1)*pi/19-.004
        layers=[]
        for y in [-12.576,-12.737-tip*.62]:
            layers.append([(r*cos(t),y,1.88+r*sin(t)) for t,r in [(a,1.19),(a,1.456+tip),(b,1.456+tip),(b,1.19)]])
        M.loft(layers,ivory if j%3==0 else cream)
    for r,m in [(1.172,ivory),(1.478,shadow),(1.505,cream)]:
        M.tube([(cos(t)*r,-12.73,1.88+sin(t)*r) for t in seq(0,pi,42)],.026,m,6)
    attach(M,'逸仙堂 · 券石、拱脚与滴水线',c,parent,.006)
    M=Mesh()
    stone_balcony(M,(-3.34,-12.46,4.55),(3.34,-12.46,4.55),4,1.04)
    for s in (-1,1):
        for y in [-12.37,-8.365]:
            stone_balcony(M,(s*3.34,y,4.57),(s*11.67,y,.039),5,.987)
    attach(M,'逸仙堂 · 八字石阶雕栏、望柱与云纹',c,parent)
def main():
    c=group('23  逸仙堂 · 石雕与彩绘',old())
    p=bpy.data.objects['逸仙堂 · 八字石阶、拱门与彩绘梁枋']
    timber(c,p);arch(c,p)
    print(c.name,sum(len(o.data.polygons) for o in c.objects))
