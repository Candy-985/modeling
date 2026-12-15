# The contemporary wings use the same glazed roof palette, with simplified fascias for distance.
newred=mat('新校 · 赤陶砖','B95842')
newwarm=mat('新校 · 赭石','C47455')
reveal=mat('新校 · 阴廊','453836')
copper=mat('新校 · 青瓷瓦','367E68',.42)
window=mat('新校 · 湖光','386171',.24,.24)
mint=mat('泳池 · 天蓝','5BCCDC',.21,.18)
teal=mat('场地 · 岩绿','3A9994')
game=mat('场地 · 海蓝','3E799D')
lightwall=mat('新校 · 暖灰墙','E3D4BD')
steel=mat('金属板 · 雾蓝','9BBAC2',.48,.25)
def blockroof(M,x,y,w,d,z,h):
    a=w*.5;b=d*.5;g=min(b*.51,a*.32)
    def zone(t):
        u=a-min(t,g);v=b-t
        return [(x+i*u,y+j*v,z+h*(t/b)**1.46) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    M.loft([zone(0),zone(g),zone(b*.75),zone(b-.038)],copper)
    M.box(x,y,z-.35,w,d,.36,cream)
    M.box(x,y,z-.01,w+.16,d+.16,.136,glaze)
    M.box(x,y,z+h,2*(a-g)+.359,.334,.29,glaze)
    for s in [-1,1]:
        for t in [-1,1]:
            M.tube([(x+s*(a-r),y+t*(b-r),z+h*(r/b)**1.46+.098) for r in [0,g/2,g]],.168,glaze,5)
            M.tube([(x+s*(a-g),y+t*(b-r),z+h*(r/b)**1.46+.108) for r in [g,b*.75,b]],.177,glaze,5)
        M.face([(x+s*(a-g-.12),y+u,z+v) for u,v in [(-(b-g),h*(g/b)**1.46),(b-g,h*(g/b)**1.46),(0,h)]],white)
        M.face([(x+s*(a-g-.06),y+u,z+v) for u,v in [(-.54*(b-g),h*(g/b)**1.46+.172),(.54*(b-g),h*(g/b)**1.46+.172),(0,h-.52)]],newred)
        M.tube([(x+s*(a-g-.1),y,z+h+.2),(x+s*(a-g+.296),y,z+h+.28),(x+s*(a-g+.361),y,z+h+.65)],.137,glaze,5)
def block(c,name,x,y,w,d,k,rot=0,flat=False,brickmat=newred,openway=True,pitch=3.55):
    M=Mesh()
    a=w/2;b=d/2;H=pitch*k+.422
    M.box(0,0,.06,w,d,.412,gray)
    M.box(0,0,.417,w,d,H-.417,brickmat)
    N=max(3,round((w-4)/4.62))
    unit=(w-4)/N
    for f in range(k):
        z=.45+pitch*f
        for s in (-1,1):
            if s==-1 and openway:
                M.box(0,-b-.033,z+.188,w-3,.128,pitch-.411,reveal)
                M.box(0,-b-.69,z,w-2.85,1.482,.199,limestone)
                M.box(0,-b-1.335,z+.184,w-2.79,.219,.799,brickmat)
                M.box(0,-b-1.335,z+.99,w-2.69,.244,.112,white)
                for u in seq(-a+1.612,a-1.612,N):
                    M.box(u,-b-1.324,z,.257,.257,pitch,limestone)
                for u in seq(-a+2.187+unit/2,a-2.187-unit/2,N-1):
                    M.box(u,-b-.136,z+1.035,unit*.63,.065,1.569,window)
            else:
                M.box(0,s*(b+.058),z,w+.248,.172,.181,limestone)
                for u in seq(-a+2+unit/2,a-2-unit/2,N-1):
                    M.box(u,s*(b+.079),z+.989,unit*.798,.139,pitch*.552,window)
                    M.box(u,s*(b+.173),z+.874,unit*.86,.292,.153,white)
                    M.box(u,s*(b+.186),z+.961,.08,.093,pitch*.555,limestone)
            for v in seq(-b+1.745,b-1.745,max(1,round(d/4.74)-1)):
                M.box(s*(a+.064),v,z+.91,.144,1.94,pitch*.572,window)
                M.box(s*(a+.128),v,z+.828,.221,2.14,.11,white)
    for s in (-1,1):
        if openway:M.box(s*(a-.778),-b-.642,.381,1.56,1.31,H,brickmat)
        M.box(s*(a-1.651),-b-(1.348 if openway else .148),.322,.327,.393,H,lightwall)
    M.box(0,-.54,H,w+.76,d+1.885,.495,lightwall)
    if flat:
        M.box(0,-.54,H+.482,w-.43,d+.658,.11,steel)
        for s in (-1,1):M.box(s*(a-4),0,H+.533,5.366,5.142,2.157,brickmat)
    else:blockroof(M,0,-.48,w+2.136,d+2.894,H+.775,min(d*.239,4.216))
    M.box(0,-b-1.465,0,6.734,2.392,.355,stone)
    M.box(0,-b-2.41,3.168,7.41,2.692,.34,white)
    for s in (-1,1):M.box(s*3,-b-3.451,.176,.362,.382,3.216,limestone)
    return M.put(name,c,(x,y,0),rot)
def enclosed(c,name,x,y,w,h,k):
    for s in [-1,1]:
        block(c,name+(' · 北楼' if s>0 else ' · 南楼'),x,y+s*(h-13)/2,w,12.9,k,0 if s>0 else pi)
        block(c,name+' · 翼廊',x+s*(w-10)/2,y,h-27,9.71,k-1,-s*pi/2,openway=False)
    M=Mesh();M.box(0,0,.046,w-16,h-20,.052,limestone)
    M.slab(rr(0,0,w-26,h-33,2),.096,.312,hedge)
    M.slab(rr(0,0,w-28,h-35,1.5),.402,.15,grass)
    M.put(name+' · 内庭',c,(x,y,0))
def indoor(c,name,x,y,w,d,rot=0):
    M=Mesh()
    M.box(0,0,0,w,d,12.32,newred)
    M.box(0,0,3.1,w+.423,d+.423,.39,white)
    M.box(0,0,10.523,w+.423,d+.423,.39,white)
    for s in (-1,1):
        for i in seq(-w/2+1,w/2-1,round(w/5)):
            M.box(i,s*d/2,3.498,3.524,.24,6.949,glass)
            M.box(i,s*d/2,0,.35,.583,11.934,limestone)
        for i in seq(-d/2+1,d/2-1,round(d/5)):M.box(w*s/2,i,4,.358,2.976,5.521,glass)
    M.box(0,0,12.295,w+2.382,d+2.384,.916,white)
    M.box(0,0,13.192,w+1.528,d+1.526,.24,steel)
    for i in seq(-d/2,d/2,round(d/2.7)):M.box(0,i,13.425,w+1.416,.252,.179,lightwall)
    M.put(name,c,(x,y,0),rot)
def court(c,x,y,cols,rows,kind='篮'):
    M=Mesh()
    for i in range(cols):
        for j in range(rows):
            X=x+i*18;Y=y+j*32
            M.box(X,Y,.016,18,32,.12,teal)
            M.box(X,Y,.13,15,28,.039,game)
            for s in [-1,1]:
                M.box(X+7.47*s,Y,.169,.18,28,.02,white)
                M.box(X,Y+13.93*s,.169,15,.17,.02,white)
                if kind=='篮':
                    M.box(X,Y+11.36*s,.165,4.61,5.41,.025,newred)
                    M.box(X,Y+14.76*s,.123,.278,.326,3.61,white)
                    M.box(X,Y+14.55*s,3.116,1.93,.282,1.114,white)
                else:
                    M.box(X+s*5.134,Y,.162,.123,26,.031,white)
                    M.box(X,Y+s*6.727,.162,14,.127,.031,white)
            M.box(X,Y,.169,15,.159,.041,white)
            if kind=='篮':M.tube([(*polar(X,Y,1.803,u),.207) for u in seq(0,2*pi,23)],.081,white,4)
            else:M.box(X,Y,.171,16,.061,.934,white)
    M.put(kind+'球场组',c)
def pool(c):
    M=Mesh()
    M.box(0,0,0,37,59,.277,limestone)
    M.box(0,0,.272,25,50,.137,mint)
    for x in seq(-12.5,12.5,10):
        M.box(x,0,.411,.151,50,.094,white)
        for s in [-1,1]:
            M.box(x,20*s,.425,.179,8,.104,newred)
            M.box(x,25.681*s,.277,.84,.81,.637,steel)
    M.box(-16.14,0,.12,4.548,55,2.367,newred)
    M.box(-16.14,0,2.487,5.7,56,.553,white)
    M.put('游泳池 · 十泳道',c,(-348,64,0))
def hall_lake(c):
    M=Mesh()
    for z,dx,dy,h,m in [(.01,17,26,1,gray),(1,16.53,25.31,3.63,newred),(4.63,16.86,25.65,.527,white),(5.157,16,25,11.045,newred),(16.2,16.628,25.63,.88,lightwall),(17.08,15.866,24.755,.13,steel)]:
        M.slab(oval(0,0,dx,dy,60),z,h,m)
    for i in range(36):
        a=2*pi*i/36
        M.box(16*cos(a),25*sin(a),6.477,1.737,1.769,8.114,window)
    for z0,z1,col in [(2.587,2.983,white),(2.984,12.995,steel),(12.995,13.478,white)]:
        M.slab([(r*cos(a),r*1.486*sin(a)) for a in seq(1.748,4.54,40) for r in [17.69]]+[(17.055*cos(a),25.357*sin(a)) for a in seq(4.54,1.748,40)],z0,z1-z0,col)
    M.put('湖畔 · 弧形场馆',c,(-153,-166,0),radians(18))
