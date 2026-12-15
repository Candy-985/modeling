from pathlib import Path
exec(Path(__file__).with_name('pavilion_detail.py').read_text(encoding='utf8'),globals())
def fluted_window(M,x,y,z,w,h,facing):
    V=Vector(facing);U=Vector((-V.y,V.x,0));Z=Vector((0,0,1))
    X=Vector((x,y,z))
    def p(a,b,h):return X+a*U+b*V+h*Z
    for j in (-1,1):
        q=w*.5*j
        M.bar(p(q,.02,-.08),p(q,.255,-.08),.126,.145,cream)
        M.bar(p(q,.217,-.055),p(q,.217,h+.078),.135,.111,dark)
        M.bar(p(q,.207,0),p(q,.207,h+.028),.092,.139,night)
    for t,depth,dz,m in [(-.141,.182,.053,dark),(-.077,.217,.081,ivory),(h+.075,.189,.135,cream),(h+.15,.263,.041,ivory)]:
        M.bar(p(-w/2-.167,depth,t),p(w/2+.167,depth,t),.271,dz,m)
    for s in (-1,1):
        for k in (-1,1):
            pts=[p(s*(w*.5-a),.227,(h-b if k>0 else b)) for a,b in [(.12,.016),(.12,.286),(.376,.286),(.376,.187),(.247,.187),(.247,.043)]]
            sweep(M,pts,.029,.031,night)
    if h<2:return
    # One or two casements in the open position in front of the original steel grille.
    for side in ([-1,1] if w>1.24 else [-1]):
        theta=radians(56 if side==-1 else 42)
        hinge=p(side*w*.5,.214,.306)
        a=hinge
        b=a+(V*sin(theta)-U*side*cos(theta))*min(.612,w*.469)
        for v in [a,b]:
            M.bar(v,v+Z*1.761,.04,.041,night)
        for i in range(5):M.bar(a+Z*.44*i,b+Z*.44*i,.052,.039,night)
        for i in [0,1]:
            v=a+Z*(.257+i*1.217);M.tube([v,v+Z*.168],.041,brass,7)
        m=a.lerp(b,.5)
        M.bar(m,m+Z*1.76,.031,.036,night)
def portico(M,w,d,n):
    a,b=w/2,d/2
    r=a-4.64
    for sign in (-1,1):
        y=sign*b
        stone_balcony(M,(-r,y,4.797),(r,y,4.797),n,1,sign,False)
        for j in range(2):
            z=4.24*j
            for x in seq(-r+.195,r-.195,n):
                for h,R,h2,col in [(.644,.323,.049,cream),(.729,.272,.073,shadow),(.805,.226,.062,ivory),(4.035,.218,.077,shadow),(4.126,.274,.052,ivory),(4.213,.292,.058,cream)]:
                    M.col(x,y-.302*sign,z+h,R,h2,col,16)
                for t in (-1,1):
                    M.box(x+t*.28,y-.3*sign,z+4.252,.147,.423,.144,cream)
                    M.box(x+t*.467,y-.3*sign,z+4.339,.224,.485,.091,ivory)
                    M.col(x+t*.232,y-.3*sign,z+4.169,.077,.12,shadow,8)
                M.box(x,y-.097*sign,z+4.251,.327,.197,.174,cream)
                M.orb(x,y+.004*sign,z+4.331,.078,.035,.078,shadow,8,4)
            for idx,x in enumerate(seq(-r+r/n,r-r/n,n-1)):
                if idx in [0,n-1]:
                    yy=sign*(b-2.255)
                    for t in [-1,1]:
                        for k in [.787,1.523,2.272]:
                            M.box(x+t*.356,yy+.198*sign,z+.47+k,.612,.049,.055,wood)
                        M.box(x+t*.356,yy+.196*sign,z+2.341,.049,.047,.995,wood)
                        M.box(x+t*.119,yy+.238*sign,z+1.681,.067,.067,.418,honey)
                else:
                    for t in [-1,1]:M.box(x+t*.852,sign*(b-2.05),z+1.291,.079,.211,2.204,ivory)
            for s in (-1,1):
                fluted_window(M,s*(a-2.32),y,2.31+j*4.26,1.34,1.25,(0,sign,0))
            for k in [-1,0,1]:
                fluted_window(M,sign*a,k*3.72,1.43+j*4.25,1.64 if k==0 else 1.18,2.48,(sign,0,0))
        for z,dz,h,col in [(4.475,.314,.072,shadow),(4.534,.348,.053,ivory),(4.711,.356,.048,cream),(4.755,.383,.048,ivory),(8.846,.192,.064,shadow)]:
            M.box(0,y+sign*dz,z,r*2,.119,h,col)
        for u in seq(-r+.417,r-.417,2*n):
            M.box(u,y+sign*.338,4.613,.074,.099,.088,cream)
        # short stone entrance balusters
        for t in (-1,1):
            x=r*.724*t
            for k in [-1,1]:
                for offset,base in [(.896,.078),(.048,.435)]:
                    u=x+k*1.476;v=y+sign*offset
                    M.box(u,v,base,.184,.191,.834,cream)
                    M.box(u,v,base+.754,.231,.224,.092,ivory)
                    M.orb(u,v,base+.908,.092,.092,.087,ivory,10,5)
                u=x+k*1.476
                M.bar((u,y+sign*.929,.787),(u,y+sign*.021,1.185),.105,.115,ivory)
    for j in (-1,1):
        for s in (-1,1):
            x=(a-.28)*j;y=(b-.28)*s
            M.col(x,y,8.648,.154,.376,ochre,12)
def main():
    c=group('25  旧址 · 窗棂、望柱与石栏',old())
    for label,w,d,n,other in [('皓东堂',27,12.4,6,['鹤龄堂','哲生堂','寿屏堂']),('慕贞堂',21.5,11.8,4,['东办公楼'])]:
        M=Mesh();portico(M,w,d,n)
        parent=bpy.data.objects[label+' · 砖墙与双层柱廊']
        ob=attach(M,label+' · 凿石廊柱、镂花石栏及外开钢窗',c,parent)
        for tag in other:
            p=ob.copy();p.name=ob.name.replace(label,tag)
            p.parent=bpy.data.objects[tag+' · 砖墙与双层柱廊'];c.objects.link(p)
    p=bpy.data.objects['逸仙堂 · 五开间红砖楼']
    M=Mesh()
    for s in [-1,1]:
        for k in range(2):
            z=4.155+4.034*k
            frame(M,s*6.25,-8.209,z+.38,5.059,.349,.081,.021,cream)
            frame(M,s*6.25,-8.217,z+.38,4.93,.264,.062,.014,shadow)
            pattern(M,s*6.25,-8.246,z+.381,4.841,.161,shadow,ivory,.012)
        for k in range(3):
            for y in [-5,0,5]:fluted_window(M,s*16,y,1.37+k*4,2.41,2.39,(s,0,0))
            x=6.25*s;z=1.32+k*4.03
            for t in [-1,1]:
                M.box(x+t*2.297,-8.214,z-.082,.152,.119,2.696,cream)
                M.box(x+t*2.326,-8.283,z+.045,.047,.044,2.436,ivory)
                M.box(x+t*2.175,-8.221,z+2.652,.248,.296,.185,ivory)
                M.box(x+t*1.864,-8.151,z-.233,.237,.337,.154,cream)
                M.box(x+t*1.864,-8.143,z-.283,.156,.185,.063,shadow)
            for u in [-1,0,1]:M.box(x+u*1.242,-8.203,z,.058,.089,2.576,cream)
            M.box(x,-8.18,z+1.734,4.584,.105,.066,cream)
            M.box(x,-8.24,z-.103,4.988,.192,.117,ivory)
            M.box(x,-8.291,z+2.77,5.217,.219,.052,cream)
    attach(M,'逸仙堂 · 窗楣、窗台与挑托',c,p)
    print(c.name,len(c.objects),sum(len(o.data.polygons) for o in c.objects))
