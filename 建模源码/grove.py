# Lower complexity trees for the campus-scale plan. Cached mesh variants keep orbiting responsive.
def bounds(o):
    q=[o.matrix_world @ Vector(i) for i in o.bound_box]
    return min(v.x for v in q),max(v.x for v in q),min(v.y for v in q),max(v.y for v in q)
bpy.context.view_layer.update()
obstacles=[bounds(o) for o in [*near.objects,*far.objects,*sports.objects] if o.type=='MESH']
obstacles.extend([(-46.4,46.4,-27.5,100.5),(-81,-22,-341,-307),(-268,-221,-12,22),(-465,-414,160,201),(-16,16,-92,-83),(-377,-298,-101,-86),(-308,-241,-156,-149)])
roadpolys=[strip2d(path,w+2.25) for path,w in roads]
def boxof(p):
    xs,ys=zip(*p)
    return min(xs),max(xs),min(ys),max(ys)
exempt=[(boxof(p),p) for p in lakes+roadpolys]
def fits(x,y,r):
    return all(inside(x+u,y+v,outline) for u,v in [(r,0),(-r,0),(0,r),(0,-r)])
def allowed(x,y,r):
    if any(a-r<x<b+r and c-r<y<d+r for a,b,c,d in obstacles):return False
    if any(a<x<b and c<y<d and inside(x,y,p) for (a,b,c,d),p in exempt):return False
    if not fits(x,y,r*.76):return False
    if hill_z(x,y)>.1:
        if abs(x-3)<4 or abs(((x-3)/56)**2+((y-141)/32)**2-1)<.113:return False
    return True
leaf_mats=[[mat('校园乔木 · '+str(i)+'-'+str(j),s) for j,s in enumerate(t)] for i,t in enumerate([
    ('365D37','47783E','6A9449'),('296352','407E53','66994E'),('52782C','739C37','89AE4D'),('436533','61843B','87A146'),('2A6341','3E7844','558947')])]
flower=mat('凤凰花 · 远景','E36233')
shorttrees={}
def tuft(x,y,z,h,i):
    if i in shorttrees:
        obj=shorttrees[i]
        return clone(obj,obj.name.split('.')[0],trees,(x,y,z),rng.uniform(0,6.28),h/10)
    M=Mesh();leaf=leaf_mats[i%len(leaf_mats)]
    M.lathe(0,0,[(0,.378),(.654,.208),(6.97,.125)],umber,7)
    if i in (3,7):
        for k in range(7):
            r=2.18-k*.249
            M.lathe(0,0,[(2.1+k*.855,r*.21),(2.36+k*.855,r),(5.4+k*.82,.097)],leaf[min(k//3,2)],10)
    else:
        for j in range(9):
            a=j*2.4;u,v=polar(0,0,2.451 if j<6 else 1.224,a)
            t=6.587+rng.uniform(-.756,.655)+(j>=6)*1.735
            if j<6:M.tube([(0,0,3.58),(u,v,t)],[.156,.073],umber,5)
            M.orb(u,v,t,2.17,2.181,1.957,leaf[rng.choice([0,1]) if j<6 else 2],8,5)
            if i==8:
                for n in range(5):
                    X,Y=polar(u,v,1.52,1.256*n)
                    M.orb(X,Y,t+1.415,.733,.664,.557,flower,6,3)
            else:
                for n in range(2):
                    X,Y=polar(u,v,1.598,rng.random()*6)
                    M.orb(X,Y,t+.934,1.182,1.15,1.018,leaf[1 if j<6 else 2],6,3)
        M.orb(0,0,8.598,2.22,2.217,1.948,leaf[2],8,5)
    o=M.put(['小叶榕','香樟','木棉','南洋杉','榕荫','木麻黄','黄槐','雪松','凤凰木'][i]+' · 远景',trees,(x,y,z))
    shorttrees[i]=o;o.scale=(h/10,)*3
    return o
grid={}
def plant(x,y,h,i):
    r=h*(.228 if i in (3,7) else .391)
    g,k=int(x//10),int(y//10)
    for a in range(g-1,g+2):
        for b in range(k-1,k+2):
            if any((x-X)**2+(y-Y)**2<(.861*(r+R))**2 for X,Y,R in grid.get((a,b),[])):return False
    if not allowed(x,y,r*.84):return False
    grid.setdefault((g,k),[]).append((x,y,r))
    tuft(x,y,hill_z(x,y)-.118,h,i)
    return True
def avenue():
    for j,(path,w) in enumerate(roads):
        for A,B in zip(path,path[1:]):
            u,v=Vector(A),Vector(B)
            side=(v-u).normalized()
            for t in [-1,1]:
                if (w<=5 or j in [3,9]) and t==-1:continue
                for i in range(round((v-u).length/11)):
                    x,y=u+side*(4+i*11)+Vector((-side.y,side.x))*t*(w/2+2.784)
                    plant(x,y,rng.uniform(6.27,9.32),rng.choice([0,1,2,4,4,5,6,8]))
    for path in lakes:
        cx=sum(v[0] for v in path)/len(path)
        cy=sum(v[1] for v in path)/len(path)
        for x,y in path:
            plant(x+(x-cx)*.119,y+(y-cy)*.154,rng.uniform(5.3,9.5),rng.choice([0,1,4,5,8]))
    for j in range(170):
        x=rng.uniform(-55,54);y=rng.uniform(104,173)
        if hill_z(x,y)>1.2:plant(x,y,rng.uniform(7.374,12.41),rng.choice([0,0,1,4,3,6,7,8]))
def scatter():
    for i in range(930):
        x,y=rng.choice(outline)
        if x>-124 and y<-130:continue
        f=rng.uniform(.037,.106)
        plant(x-(x+220)*f,y-(y-40)*f,rng.uniform(7,12.2),rng.choice([0,1,3,4,5,6,7]))
    for i in range(680):
        x=rng.uniform(-558,87);y=rng.uniform(-333,467)
        if not allowed(x,y,3.67):continue
        for j in range(rng.randint(2,4)):
            plant(x+rng.uniform(-6,6),y+rng.uniform(-6,6),rng.uniform(6,12.1),rng.choice([0,1,1,2,3,4,5,6,8]))
avenue()
