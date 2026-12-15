# 歇山顶。沿坡长取样，筒瓦于垂脊收口，檐角单独起翘。
def wudian(M,w,d,z,h,azure=False,style='hall',q=None):
    base,roll,dark=(blue,lblue,dblue) if azure else (roof,tile,glaze)
    a,b=w/2,d/2
    small=style in ('gate','porch','link')
    q=q if q!=None else (b if small else b*.365)
    eave=umber if azure else ochre
    step=.255 if small else .29
    radius=step*.272
    flare=(.34 if small else .76) if style!='link' else .175
    def elev(r):
        t=r/b
        return z+h*(.31*t+.69*t*t)
    def pt(i,l,r,delta=0):
        long,wide=(a,b) if i%2==0 else (b,a)
        e=min(r,q)
        # A narrow roll-up at the junction of two eaves
        toe=max(0,1-r/(q*1.1))**1.65*min(1,abs(l)/(long-e+.0001))**(5 if small else 7)
        X,Y=l,-wide+(r if i%2==0 else e)
        return ((X,Y),(-Y,X),(-X,-Y),(Y,-X))[i]+(elev(r)+flare*toe+delta,)
    for i in range(4):
        L=a if i%2==0 else b
        maximum=b if i%2==0 else q
        rows=seq(0,q,5)+ (seq(q,b,6)[1:] if maximum>q else [])
        ns=24
        pts=[pt(i,u*(L-min(r,q)),r) for r in rows for u in seq(-1,1,ns)]
        faces=[(j,j+1,j+ns+2,j+ns+1) for j in range(len(rows)-1) for j in range(j*(ns+1),j*(ns+1)+ns)]
        M.part(pts,faces,base)
        M.part([(x,y,H-.144) for x,y,H in pts],[f[::-1] for f in faces],eave)
        rim=[pt(i,u,0,-.067) for u in seq(-L,L,ns)]
        M.tube(rim,.093,dark)
        # Lines of cylindrical tiles with circular end pieces
        for j,l in enumerate(seq(-L+.06,L-.06,max(2,round(2*L/step)))):
            end=maximum if L-abs(l)>q-.01 else L-abs(l)
            path=[pt(i,l,r,.036) for r in seq(0,end,max(2,round(9*end/maximum)))]
            M.tube(path,radius,roll,7)
            x,y,t=path[0]
            dx,dy=[(0,-1),(1,0),(0,1),(-1,0)][i]
            M.tube([(x-.04*dx,y-.04*dy,t),(x+.035*dx,y+.035*dy,t)],radius*1.18,roll,9)
            if small:
                M.tube([(x+.039*dx,y+.039*dy,t),(x+.048*dx,y+.048*dy,t)],radius*.57,dark,8)
                M.orb(x+.051*dx,y+.051*dy,t,.023,.023,.023,roll,6,3)
                M.face([(x+dx*.02,y+dy*.02,t-.02),(x+dy*.121+dx*.023,y-dx*.121+dy*.023,t-.15),(x+dy*.235+dx*.02,y-dx*.235+dy*.02,t-.02)],roll)
            if j%2==0:
                P=pt(i,l,0,-.21);Q=pt(i,l*.78 if small else l*.902,min(.8 if small else 1.65,end+.7),-.41)
                M.bar(P,Q,.15,.158,eave)
                if small:
                    M.bar(P,(P[0]+dx*.038,P[1]+dy*.038,P[2]),.11,.11,limestone if not azure else gold)
                    M.bar(P,(P[0]+dx*.04,P[1]+dy*.04,P[2]),.068,.068,deep if not azure else umber)
        if i%2 and q<b:
            sign=1 if i==1 else -1
            R=b-q
            def tri(x,wide,z0,tip,col):
                f=[(x*sign,-wide,z0),(x*sign,wide,z0),(x*sign,0,tip)]
                M.face(f if sign>0 else f[::-1],col)
            xx=a-q-.12;low=elev(q)-.05
            tri(xx,R+.1,low,z+h,white)
            tri(xx+.017,R*.72,low+.235,z+h-.58,night)
            for s in [-1,1]:
                M.bar((sign*(xx+.04),s*R*.73,low+.22),(sign*(xx+.04),0,z+h-.59),.12,.11,gray)
                line=[(sign*(a-q),s*(b-r),elev(r)+.045) for r in seq(q,b,8)]
                M.tube(line,.116,roll)
                M.tube([(u,v,t-.252) for u,v,t in line],.105,eave)
            for j in range(8):
                M.box(sign*(xx+.066),0,low+.33+(z+h-low-.99)*j/8,.05,1.33*R*(1-j/8),.052,glass)
            M.box(sign*(xx+.04),0,low+.18,.16,1.52*R,.14,limestone)
            M.tube([(sign*(a-q),-R,low+.12),(sign*(a-q),R,low+.12)],.13,dark)
    for s in [-1,1]:
        for t in [-1,1]:
            def hip(r):
                return pt(0 if t==-1 else 2,s*(-t)*(a-r),r,.118)
            line=[hip(r) for r in seq(0,q,11)]
            M.tube(line,.136,dark,9)
            M.tube([(x,y,H+.144) for x,y,H in line],.062,roll,8)
            for j,r in enumerate([q*.13,q*.285,q*.44]):
                X,Y,Z=hip(r)
                M.orb(X,Y,Z+.23,.109,.118,.158,dark,8,4)
                M.orb(X+s*.055,Y+t*.055,Z+.36,.077,.08,.09,roll,8,4)
            if style=='porch':
                x,y,H=line[0];x*=.926;y*=.926
                M.col(x,y,H-1,.015,.68,brass,6)
                M.lathe(x,y,[(H-1.08,.139),(H-1,.098),(H-.88,.092),(H-.83,.045)],brass)
                M.orb(x,y,H-1.12,.043,.043,.048,brass)
    k=a-q
    if k>.06:
        for off,r,c in ((.04,.16,dark),(.23,.091,roll),(.345,.075,dark)):
            M.tube([(x,0,z+h+off+.104*(abs(x)/k)**6) for x in seq(-k,k,18)],r,c,10)
        if style!='link':
            for s in (-1,1):
                # Curled finials at the ridge ends
                X=s*k;Z=z+h+.18
                M.tube([(X+s*u,0,Z+t) for u,t in [(-.28,.02),(-.095,.16),(0,.54),(.09,.75),(.24,.773),(.33,.67),(.29,.558),(.19,.572)]],[.195,.215,.172,.119,.093,.076,.062,.042],dark,10)
                M.tube([(X-s*.18,0,Z+.18),(X-s*.36,0,Z+.37),(X-s*.376,0,Z+.55)],[.146,.097,.024],roll)
                M.orb(X-s*.095,-.14,Z+.44,.063,.06,.08,roll)
def lantern(M,x,y,z):
    M.col(x,y,z-1.75,.016,1.77,brass,8)
    for k in [z-.51,z-1.22]:
        M.orb(x,y,k,.376,.376,.267,red,18,9)
        for H in [k-.283,k+.24]:M.col(x,y,H,.15,.065,gold)
        for i in range(12):
            u=i*pi/6
            M.tube([(*polar(x,y,.377*cos(v),u),k+.266*sin(v)) for v in seq(-1.18,1.18,9)],.006,letter,4)
    M.lathe(x,y,[(z-1.92,.072),(z-1.65,.04),(z-1.62,.084),(z-1.54,.028)],letter,10)
def school_gate(c):
    for i,(x,w,d,h,H) in enumerate(((0,7.35,3.88,5.62,1.56),(-8.36,5.9,3.48,4.32,1.27),(8.36,5.9,3.48,4.32,1.27))):
        name=['中门','西门','东门'][i];M=Mesh()
        p=1.46 if i==0 else 1.03
        cz=1.31 if not i else .94
        for s in (-1,1):
            X=s*(w-p)/2
            M.box(X,0,.81,p,d,h-.81,brick)
            for z0,add,rise in ((0,.39,.17),(.17,.31,.16),(.33,.155,.41),(.74,.28,.13),(.87,.41,.13)):
                M.box(X,0,z0,p+add,d+add,rise,limestone)
            M.box(X-s*(p/2+.026),0,h-1.32,.062,d-.4,1.34,limestone)
            if i==0:
                M.box(X,-d/2-.025,1.64,1.05,.072,.76,umber)
                M.box(X,-d/2-.072,1.64+.046,.938,.034,.665,brass)
                for j in range(4):M.box(X,-d/2-.1,1.81+j*.103,.72 if j!=3 else .58,.017,.015,gold)
        M.box(0,0,h,w,d,cz,white if not i else limestone)
        for dz,extra,th,col in ((0,.18,.1,limestone),(.095,.31,.185,cream),(.28,.47,.108,ochre),(.385,.65,.13,cream),(.5,.79,.18,ochre)):
            M.box(0,0,h+cz+dz,w+extra,d+extra,th,col)
        M.put(name+' · 红砖方墩与石枋',c,(x,0,0),bevel=.017)
        M=Mesh();wudian(M,w+1.76,d+1.71,h+cz+.622,H,style='gate')
        for s in (-1,1):lantern(M,s*(w/2+.57),-d/2-.48,h+cz+.568)
        M.put(name+' · 翠瓦门楼与宫灯',c,(x,0,0))
    writing('宋庆龄题校名 · 字体拟写','中山纪念中学',c,(-.15,-1.965,6.288),5.52,.97,letter)
    writing('题名 · 落款','宋庆龄',c,(2.996,-1.964,6.237),.236,.869,letter,'STKAITI.TTF',True)
    for s in (-1,1):
        for x0,x1,n in [(3.32,5.71,1),(10.91,22.2,4)]:
            w=x1-x0;cx=s*(x1+x0)/2
            M=Mesh()
            for x in seq(-w/2,w/2,n)[1:-1]:
                M.box(x,0,.225,.54,1.24,2.902,brick)
                M.box(x,0,0,.74,1.43,.27,limestone)
                M.box(x,0,2.99,.725,1.41,.18,limestone)
            M.box(0,0,3.12,w,1.74,.535,limestone)
            M.box(0,0,3.664,w,2,.234,cream)
            for x in seq(-w/2+.6,w/2-.6,round(w/1.43)):
                for t in (-1,1):M.box(x+t*.35,-.887,3.228,.043,.072,.32,white)
                M.bar((x-.12,-.9,3.372),(x,-.9,3.506),.063,.052,white)
                M.bar((x,-.9,3.506),(x+.12,-.9,3.372),.063,.052,white)
                M.bar((x+.12,-.9,3.372),(x,-.9,3.24),.063,.052,white)
                M.bar((x,-.9,3.24),(x-.12,-.9,3.372),.063,.052,white)
            wudian(M,w+.08,2.42,3.88,.74,style='link',q=.67)
            M.put('连廊 · 石枋与菱纹',c,(cx,0,0))
