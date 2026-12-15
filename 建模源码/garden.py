import greenery, memorial
greenbelt=group('10  园林 · 南洋杉与凤凰木',core)
garden=group('09  中山广场 · 三层台地',core)
basecol=group('02  展台 · 旧址',scene.collection)
bg=mat('背景 · 暖灰','CCD4D0',.9)
bronze=mat('展台 · 墨青','164041',.44,.17)
edge=mat('铜质收边','D89F56',.31,.6)
earth=mat('台地断面 · 黄土','B69875')
grout=mat('铺地缝隙','8C887E')
stonevar=[mat('广场花岗岩 '+str(i),t) for i,t in enumerate(['D0C9B9','C6C2B7','D2C7B7','DCD2BF','CBC7BA','C9BFB0'])]
def podium(c):
    M=Mesh()
    for z,w,d,th,m in [(-3.81,93.45,128.45,.389,bronze),(-3.421,93.42,128.41,.135,edge),(-3.29,93.51,128.5,2.673,bronze),(-.617,93.67,128.667,.122,edge),(-.495,93.699,128.699,.411,limestone)]:
        M.slab(rr(0,36.5,w,d,3.6,12),z,th,m)
    M.put('墨青展座 · 铜线',c,bevel=.042)
    writing('展座 · 校名','中 山 纪 念 中 学',c,(0,-27.819,-1.955),17,1.82,gold,depth=.058)
    M=Mesh()
    for s in (-1,1):
        M.box(s*19,-27.778,-2,16,.07,.058,edge)
        M.bar((s*9.557,-27.792,-1.946),(s*9.756,-27.792,-1.745),.069,.07,edge)
        M.bar((s*9.557,-27.792,-1.946),(s*9.756,-27.792,-2.147),.069,.07,edge)
    M.put('展座 · 饰线',c)
    M=Mesh();M.box(0,0,-4.12,3600,3600,.293,bg)
    o=M.put('背景 · 柔灰',c);o.hide_select=True
def paver(M,x,y,z,w,d,dim=1.45):
    nx,ny=round(w/dim),round(d/dim)
    M.box(x,y,z-.058,w,d,.092,grout)
    for j in range(ny):
        for i in range(nx):
            M.box(x-w/2+w/nx*(i+.5),y-d/2+d/ny*(j+.5),z+.031,w/nx-.027,d/ny-.027,.029,rng.choice(stonevar))
def terrace():
    M=Mesh()
    M.slab(rr(0,36.5,93,128,3.5,10),-.128,.128,grass)
    for y0,y1,z,h in [(18.62,27.56,0,3.64),(49.25,60,3.64,5.12)]:
        Y=100.5
        low=2 if z==0 else 2.01
        w=93 if z==0 else 92.95
        def ring(f):
            return [(x,y,z+f*h-.025*(1-f)) for x,y in rr(0,(Y+y0+(y1-y0)*f)/2,w,Y-y0-(y1-y0)*f,3.5,10)]
        M.loft([ring(0),ring(1)],earth)
        M.slab([(x,y) for x,y,z0 in ring(1)],z+h-.081,.092,grass2 if z==0 else grass)
        M.face([(-w/2+.1,y0,z+.002),(w/2-.1,y0,z+.002),(w/2-.1,y1,z+h+.018),(-w/2+.1,y1,z+h+.018)],grass2)
    M.put('三重台地 · 依山而上',garden)
    M=Mesh();paver(M,0,-11.692,0,72,30.32,1.226)
    for s in [-1,1]:
        M.box(17*s,-12.16,.056,.209,29.24,.03,gray)
        M.box(17.33*s,-12.16,.056,.08,29.24,.03,limestone)
    for j in range(2):
        z=j*3.64
        paver(M,0,[11,38.55][j],z,13.36,[15.1,22][j])
        for s in (-1,1):
            paver(M,s*14.41,[10,40.58][j],z,15.46,3.598)
            paver(M,s*20.47,[10.9,38.58][j],z+.018,2.93,[14.87,21.77][j])
    paver(M,0,64.88,8.76,85.19,9.71,1.51)
    paver(M,0,85.8,8.76,85.25,4,1.5)
    for s in [-1,1]:
        paver(M,18.05*s,76.75,8.76,3.61,14.428,1.56)
        for z0,center,length in [(0,8,20.1),(3.64,38.34,21.29),(8.76,74.38,28.45)]:M.box(s*43.18,center,z0,2.399,length,.052,stone)
    M.put('中山广场 · 分缝石铺与甬道',garden)
    M=Mesh();steps(M,0,18.46,0,13.42,9.15,3.711,23)
    for s in [-1,1]:
        steps(M,43.11*s,18.28,0,2.571,9.4,3.7,23,True)
        steps(M,43.11*s,48.86,3.64,2.571,11.22,5.18,31,True)
        steps(M,6.686*s,49,3.64,6.03,11.08,5.19,31,True)
        railing(M,(s*9.73,60.08,8.8),(s*41.689,60.08,8.8),.914)
    M.put('三道石阶 · 石栏',garden)
    M=Mesh()
    for w,d,z,h,col in [(7.65,11.08,3.648,.315,gray),(7.56,10.978,3.942,.34,limestone),(7.319,10.922,4.24,4.154,stone),(7.53,11.063,8.394,.211,white),(7.795,11.185,8.60,.213,limestone)]:
        M.slab([(-w/2,60.1),(-w/2,60.1-d+1.15),(-w/2+1.21,60.1-d),(w/2-1.21,60.1-d),(w/2,60.1-d+1.15),(w/2,60.1)],z,h,col)
    railing(M,(-2.566,48.98,8.816),(2.566,48.98,8.816),1.015,3)
    for s in (-1,1):railing(M,(s*2.566,48.98,8.816),(s*3.861,50.067,8.816),1.015,1)
    M.box(0,49.075,4.687,4.077,.268,3.343,limestone)
    M.box(0,48.92,4.894,3.732,.104,2.954,gray)
    for x in seq(-1.563,1.563,26):
        for j in range(15):
            if rng.random()>.063:M.box(x,48.856,5.184+j*.127,.037,.029,rng.uniform(.061,.111),shade)
    M.put('六角碑壁 · 总理故乡纪念学校记',garden)
    writing('校记 · 碑题','總理故鄉紀念學校記',garden,(0,48.808,7.466),2.968,.316,white,'STKAITI.TTF')
    memorial.build(garden,0,35.42,3.697)
tree_cache={}
def tree(kind,x,y,z,h,c=None):
    c=c or greenbelt
    key=(kind,rng.randrange(2))
    if key not in tree_cache:
        obj=greenery.make_tree(c,kind,x,y,z,h,108+rng.randrange(39000))
        tree_cache[key]=(obj,h)
    else:
        src,h0=tree_cache[key]
        obj=clone(src,src.name.split(' · ')[0],c,(x,y,z),0,h/h0)
    obj.rotation_euler.z=rng.random()*2*pi
    return obj
def hedgebox(M,x,y,z,w,d,h,col=hedge):
    M.slab(rr(x,y,w,d,min(.25,w*.45,d*.45),3),z,h,col)
    for k in range(round(w*d*2.9)):
        u=x+rng.uniform(-.476,.476)*w;v=y+rng.uniform(-.476,.476)*d
        M.orb(u,v,z+h-.055,.258,.226,.143,rng.choice([col,col,hedge2]),5,3)
def blossom(M,x,y,z,r,m):
    for i in range(5):
        a=i*1.25664+z*15
        pts=[(x,y,z)]+[(*polar(x,y,r*k,a+t),z+u*r) for k,t,u in [(.59,-.62,.23),(1,-.31,.471),(1,.33,.532),(.59,.63,.26)]]
        M.part(pts,[(0,1,2),(0,2,3),(0,3,4)],m)
    M.orb(x,y,z+.185*r,.232*r,.232*r,.209*r,flw[3],5,2)
def shrubs():
    M=Mesh()
    for s in [-1,1]:
        x=s*10.7
        for w,d,z,h,m in [(13,3.52,0,.361,limestone),(13.15,3.673,.358,.109,white),(12.768,3.273,.465,.129,fol)]:
            M.slab(rr(x,-4.348,w,d,.783,7),z,h,m)
        for j in range(720):
            X=x+rng.uniform(-6.19,6.19);Y=-4.348+rng.uniform(-1.48,1.48)
            H=rng.uniform(.571,.732)
            M.orb(X,Y,H,.227,.195,.132,hedge if j%2 else fol,5,3)
            cm=rng.choice(flw[:3])
            for t in (0,2.1,4.2):blossom(M,X+.103*cos(t),Y+.108*sin(t),H+rng.uniform(.119,.171),rng.uniform(.078,.139),cm)
        for t in (-1,0,1):tree('podocarpus',x+t*4.2,-4.281,.529,rng.uniform(3.68,4.246))
        for y,z,l in [(11,0,13.243),(38.63,3.64,21.064)]:
            for u in [-1,1]:
                hedgebox(M,7.317*s,y+l*.287*u,z,.784,l*.398,.589)
        for x0 in [8.1,11.24,14.415,17.5]:
            tree('cypress',x0*s,30.729+rng.random(),3.64,rng.uniform(4.3,6.293))
        for y,H in [(4.55,18.412),(15.41,16.309),(44.84,17.9)]:
            tree('pine',s*(11.279 if y<10 else 14.27),y,3.64 if y>27 else 0,H+rng.uniform(-1.576,1.873))
        for y in (7,14,32.75,44.2,48):
            tree('palm',17.61*s,y,3.64 if y>27 else 0,rng.uniform(7,11.23))
        for y in [47,42,36]:
            tree('cypress',s*9.64,y,3.64,rng.uniform(5.578,7.24))
        for j in range(6):
            tree('palm',s*(13.7+j*2.7),59.86,8.584,rng.uniform(8.727,12.54))
        for y in (-12,-3,6,13,29,38,46,63,72,80):
            tree('flame' if y in [-3,38,72] else 'broad',s*(38.8+rng.random()*2),y,0 if y<19 else 3.64 if y<50 else 8.76,rng.uniform(7.437,11.773))
        for j in range(8):
            y=3.7+5.788*j
            if 18<y<28:continue
            x=s*7.041;z=0 if y<21 else 3.64
            M.lathe(x,y,[(z,.196),(z+.48,.147),(z+.559,.074),(z+2.215,.048),(z+2.27,.154)],deep,10)
            M.orb(x,y,z+2.453,.233,.233,.239,white,12,6)
            M.col(x,y,z+2.66,.112,.064,deep,10)
        for x in [10,14,17]:
            for j in range(3):
                y=19.481+j*3.41
                M.orb(s*x,y,(y-18.62)*3.64/8.94+.237,1.291,1.345,.706,hedge if j%2 else hedge2,12,5)
    M.put('花圃 · 杜鹃、冬青与庭灯',garden)
    M=Mesh()
    for k,(r,z,m) in enumerate([(3.42,.086,4),(2.87,.33,0),(2.32,.595,1),(1.77,.869,4),(1.22,1.133,0),(.67,1.393,3)]):
        M.col(0,-15.72,z,r,.271,fol,60)
        n=round(r*22)
        for j in range(n):
            x,y=polar(0,-15.72,r,2*pi*j/n)
            M.lathe(x,y,[(z,.094),(z+.18,.136),(z+.224,.142)],white if k==0 else hedge,7)
            M.orb(x,y,z+.277,.204,.202,.196,hedge,6,4)
            for t in range(8):
                rad=.147 if t else 0
                blossom(M,x+rad*cos(t*.8976),y+rad*sin(t*.8976),z+.487-rad*.42+rng.uniform(-.023,.026),rng.uniform(.081,.128),flw[m])
    M.orb(0,-15.72,1.67,.634,.633,.273,hedge2,14,6)
    M.put('中山广场 · 叠彩花坛',garden)
    for x in seq(-41,41,10):
        for y in [90.62,96.53]:
            tree(rng.choice(['broad','flame','broad','pine']),x+rng.uniform(-2.6,2.6),y,8.728,rng.uniform(10,17))
    for s in (-1,1):
        for x in [23,29,35,40]:
            tree('flame' if x==29 else 'broad',s*x,-12.68-rng.random()*1.8,0,rng.uniform(7,10.3))
            M=Mesh();M.col(s*x,-13,0,2.43,.179,limestone,24);M.col(s*x,-13,.18,2.214,.17,hedge,24)
            M.put('庭树 · 石池',garden)
podium(basecol)
terrace()
shrubs()
