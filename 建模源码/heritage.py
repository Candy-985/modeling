def fen(M,x,y,z,w,h,side=0,door=False,trim=False,n=None):
    # Face normal is -Y, +X, +Y, -X for 0,1,2,3
    def box(u,v,t,W,D,H,m):
        dx,dy=((u,-v),(v,u),(-u,v),(-v,-u))[side]
        if side%2:W,D=D,W
        M.box(x+dx,y+dy,z+t,W,D,H,m)
    frame=limestone if trim else night
    if trim:
        box(0,.038,-.115,w+.36,.19,h+.235,white)
        box(0,.08,h+.12,w+.51,.33,.129,limestone)
    box(0,.083,0,w+.129,.093,h+.072,night)
    box(0,.137,.04,w-.085,.03,h-.097,glass if not door else umber)
    for u in (-w/2,w/2):box(u,.158,0,.074,.064,h,frame)
    for e in (0,h):box(0,.16,e,w+.036,.082,.05,frame)
    if door:
        box(0,.165,.05,.083,.064,h,brass)
        for s in [-1,1]:
            box(s*w*.25,.166,h*.612,w*.407,.037,.32*h,glass)
            box(s*w*.25,.169,h*.14,w*.365,.037,.325*h,coral)
            box(s*.115,.191,h*.411,.043,.07,.34,gold)
    else:
        cols=n or max(3,round(w/.415))
        for u in seq(-w/2,w/2,cols)[1:-1]:box(u,.16,0,.032,.07,h,frame)
        for e in seq(0,h,max(3,round(h/.46)))[1:-1]:box(0,.158,e,w,.055,.035,frame)
    box(0,.119,-.077,w+.25,.317,.091,limestone if trim else gray)
def wing(c,name,w=27,d=12.4,n=6):
    M=Mesh();p=M.box
    a,b=w*.5,d*.5
    p(0,0,0,w+.77,d+.65,.235,gray);p(0,0,.235,w+.43,d+.43,.195,limestone)
    end=4.64
    r=a-end
    p(0,0,.43,w-.04,d-4.51,8.82,cream)
    for s in (-1,1):
        p(s*(a-end*.5),0,.43,end,d,8.86,brick)
        for k in range(2):
            for t in (-1,1):fen(M,s*(a-end/2),t*b,2.31+k*4.26,1.34,1.25,2 if t==1 else 0)
            for j in (-1,0,1):
                fen(M,s*a,j*3.72,1.43+k*4.25,1.64 if j==0 else 1.18,2.48,1 if s>0 else 3)
    for y,f in [(-b,0),(b,2)]:
        s=1 if y>0 else -1
        p(0,y-s*1.02,4.46,r*2+.03,2.62,.28,limestone)
        p(0,y-s*1.02,4.75,r*2+.03,2.66,.068,white)
        for k in (0,1):
            for j,x in enumerate(seq(-r+.195,r-.195,n)):
                M.lathe(x,y-s*.302,[(H+4.24*k,R) for H,R in [( .43,.30),(.66,.30),(.711,.226),(.782,.198),(4.05,.174),(4.18,.26),(4.32,.265)]],limestone,14)
                p(x,y-s*.302,4.32+k*4.24,.72,.563,.158,white)
                for u in [-1,1]:M.bar((x,y-s*.302,4.075+4.24*k),(x+u*.412,y-s*.302,4.441+4.24*k),.185,.129,white)
            for j,x in enumerate(seq(-r+r/n,r-r/n/n if n==1 else r-r/n,n-1)):
                door=j in (0,n-1)
                fen(M,x,y-s*2.255,.47+k*4.24+(.0 if door else .89),1.42 if door else 1.65,2.945 if door else 2.055,f,door)
        railing(M,(-r,y,4.797),(r,y,4.797),1,n)
        for x in (-r*.724,r*.724):steps(M,x,y-.935 if s==-1 else y,0,3.1,.925,.432,3)
    for dz,add,H,m in [(8.66,.148,.213,limestone),(8.86,.197,.237,cream),(9.09,.423,.174,ochre),(9.25,.58,.214,cream),(9.46,1.06,.169,ochre)]:
        p(0,0,dz,w+add,d+add,H,m)
    main=M.put(name+' · 砖墙与双层柱廊',c)
    M=Mesh();wudian(M,w+3.25,d+3.21,9.775,4.894)
    for s in [-1,1]:
        M.col(s*(a-1.27),0,14.61,.045,2.26,brass,8)
    top=M.put(name+' · 歇山与山花',c)
    return [main,top]
def wings():
    obj=None
    for i,(label,a,z,y) in enumerate([('皓东堂',-28,0,11.2),('寿屏堂',28,0,11.2),('鹤龄堂',-28,3.64,42),('哲生堂',28,3.64,42)]):
        c=group('0'+str(i+2)+'  '+label,core)
        if not obj:
            obj=wing(c,label)
            for o in obj:o.location=(a,y,z);o.rotation_euler.z=pi/2
        else:
            for o in obj:clone(o,o.name.replace('皓东堂',label),c,(a,y,z),pi/2)
    for i,(s,label) in enumerate([(-1,'慕贞堂'),(1,'东办公楼')]):
        c=group('0'+str(7+i)+'  '+label,core)
        if not i:
            upper=wing(c,label,21.5,11.8,4)
            for o in upper:o.location=(s*30.82,77,8.76)
        else:
            for o in upper:clone(o,o.name.replace('慕贞堂',label),c,(s*30.82,77,8.76))
def arcwall(M,y0,y1,z,r,h,w,top,m):
    for s in (-1,1):
        M.box(s*(w+r)/2,(y0+y1)/2,z,w-r,y1-y0,top,m)
    for a,b in zip(seq(0,pi,22),seq(0,pi,22)[1:]):
        x1=r*cos(a);x2=r*cos(b);u=z+h+r*sin(a);v=z+h+r*sin(b)
        M.loft([[(x1,y,u),(x2,y,v),(x2,y,z+top),(x1,y,z+top)] for y in [y0,y1]],m)
        M.bar((x1,y0-.03,u),(x2,y0-.03,v),.139,.173,white)
    for s in (-1,1):
        M.box(s*r,y0-.032,z,.18,.172,h,white)
def yixian():
    c=group('06  逸仙堂 · 主楼',core)
    loc=(0,75.5,8.76)
    M=Mesh();p=M.box
    p(0,0,0,32.64,16.544,.32,gray);p(0,0,.32,32.33,16.23,.28,limestone)
    p(0,0,.60,32,16,12.06,brick)
    for k in range(3):
        for x in [-12.38,-6.25,0,6.25,12.38]:
            if x==0 and k!=2:
                fen(M,x,-8,.521+k*4.08,3.04,3.05,0,True,True)
            elif abs(x)<10:
                fen(M,x,-8,1.32+k*4.03,4.56,2.555,0,False,True)
            else:
                for t in [-1,1]:fen(M,x+1.09*t,-8,1.45+k*4.03,1.39,2.27,0,False,True)
            fen(M,x,8,1.32+k*4.033,3.71,2.55,2,False,True)
        for s in (-1,1):
            for y in [-5,0,5]:fen(M,s*16,y,1.37+k*4,2.41,2.39,1 if s>0 else 3,False,True)
        if k<2:
            for s in [-1,1]:
                p(s*6.25,-8.062,4.155+4.034*k,5.405,.244,.64,limestone)
                p(s*6.25,-8.194,4.22+4.034*k,5.445,.065,.093,white)
    for dz,ad,rise,m in [(12.32,.29,.15,white),(12.48,.438,.247,deep),(12.724,.746,.125,white),(12.836,1.04,.236,umber)]:
        p(0,0,dz,32+ad,16+ad,rise,m)
    for s in (-1,1):
        for x in seq(-15.85,15.85,16):
            p(x,s*8.351,12.22,.368,.424,.658,white)
            p(x,s*8.394,12.37,.41,.55,.242,deep)
    M.put('逸仙堂 · 五开间红砖楼',c,loc)
    M=Mesh();wudian(M,35.789,19.52,13.244,6.735,True)
    M.put('逸仙堂 · 蓝琉璃瓦与吻兽',c,loc)
    M=Mesh()
    arcwall(M,-12.55,-8.24,0,1.195,1.88,3.33,4.24,stone)
    M.box(0,-10.27,4.24,7.12,4.62,.312,limestone)
    railing(M,(-3.34,-12.46,4.55),(3.34,-12.46,4.55),1.04,4)
    for s in [-1,1]:
        for i in range(24):
            x=s*(3.32+(i+.5)*.347)
            H=4.55*(24-i)/24
            M.box(x,-10.33,0,.35,4.104,H,stone)
            M.box(x+s*.146,-10.33,H-.05,.131,4.14,.05,white)
        for y in (-12.37,-8.365):
            railing(M,(s*3.34,y,4.57),(s*11.67,y,.039),.987,5)
        for y in (-11.96,-8.55):
            x=s*2.816
            M.lathe(x,y,[(4.52,.419),(4.76,.427),(4.89,.299),(5.07,.254)],limestone)
            M.col(x,y,5,.231,4.222,coral,20)
            M.box(x,y,8.586,.592,.592,.368,white)
            for i in [-1,1]:
                M.bar((x,y,8.342),(x+i*.798,y,9.027),.315,.23,white)
                M.bar((x,y-.062,8.348),(x+i*.687,y-.062,9.01),.259,.123,deep)
        M.box(s*2.827,-10.32,8.862,.464,4.138,.563,white)
    for y in (-12,-8.55):
        M.box(0,y,8.815,6.986,.512,.618,white)
        M.box(0,y-.274,8.9,6.224,.065,.37,deep)
        for x in seq(-3.065,3.065,8):
            M.box(x,y-.315,8.931,.071,.071,.306,gold)
            M.bar((x-.104,y-.335,9.06),(x+.104,y-.335,9.06),.081,.044,white)
    M.box(0,-10.31,9.316,7.186,4.901,.426,umber)
    M.box(0,-13.378,7.971,.958,.109,1.611,gold)
    M.box(0,-13.456,8.052,.798,.087,1.451,umber)
    M.put('逸仙堂 · 八字石阶、拱门与彩绘梁枋',c,loc)
    writing('逸仙堂 · 匾额','逸仙堂',c,(0,75.5-13.519,8.76+8.778),.492,1.291,gold,'STKAITI.TTF',True)
    M=Mesh();wudian(M,8.331,5.674,9.80,1.966,True,'porch')
    M.put('逸仙堂 · 门廊与檐铃',c,(0,65.07,8.76))
