# Fit the paths and the south school courts to the simplified survey.
for c in (land,):
    for o in list(c.objects):
        if o.name in ('校道 · 车道与浅色路肩','湖上十字桥 · 浅色栏杆'):
            bpy.data.objects.remove(o,do_unlink=True)
roads[0]=([(-414,-149),(-388,-85),(-386,47),(-398,131),(-398,244),(-382,253),(-299,253),(-279,267),(-276,348),(-236,393),(-193,381),(-191,355),(-224,280),(-187,189),(-188,169),(-216,153),(-297,146),(-303,132),(-277,3),(-263,-58),(-172,-59),(-144,-71),(-125,-122),(-131,-197),(-122,-288),(-85,-358)],8.3)
roads[2]=([(-123,-121),(-206,-120),(-262,-117),(-306,-119),(-378,-113),(-397,-128)],5.8)
roads[5]=([(-278,-3),(-249,-9),(-202,-12),(-190,-32),(-139,-12),(-88,3)],5)
roads[7]=([(-395,31),(-283,31)],5)
roads[10]=([(-391,241),(-482,242)],6)
roads[14]=([(-146,115),(-85,110),(-52,103),(-41,89)],4.1)
roads[15]=([(-65,54),(-68,114),(-89,172),(-105,216)],4)
roads[18]=([(-391,-63),(-380,-135),(-384,-179),(-352,-250),(-282,-286),(-166,-295),(-118,-284)],4)
roads+=[
([(-111,-340),(-37,-330),(-31,-304),(-75,-303),(-101,-326)],4),
([(-363,129),(-353,167),(-300,162),(-297,211),(-312,252)],3),
([(-282,321),(-318,313),(-391,311)],4),
([(-490,205),(-563,207),(-561,377),(-494,371)],4),
([(-195,268),(-97,202),(-60,159),(-24,131),(-8,97)],4),
([(-194,130),(-166,86),(-159,40),(-204,29),(-216,49)],4),
([(-16,-25),(-30,-26),(-71,-20),(-108,-24),(-127,-59)],4),
([(-296,121),(-346,118),(-355,111),(-372,116)],3),
([(-380,-78),(-379,-105),(-365,-108),(-282,-110)],3),
([(-412,175),(-421,203),(-456,216),(-487,186)],3.5),
([(-426,362),(-458,364),(-463,256),(-408,260)],4.3),
([(-173,-289),(-159,-261),(-162,-218)],3)]
paths()
for obj in list(sports.objects):
    if obj.name.startswith('网球场组.001'):
        obj.scale.y=.44;obj.location.y=-12.93
    if obj.name=='网球场组':
        obj.scale.x=.78;obj.location.x=-36
for obj in near.objects:
    if obj.name.startswith('看台北楼'):obj.location.x=-111.9
    if obj.name=='湖畔 · 弧形场馆':obj.location.x=-151.81
for obj in far.objects:
    if '生活区' in obj.name:obj.scale.x=.895
    if obj.name=='北区 · 临湖公寓':obj.location.y=286
park=group('17  山径 · 亭台与校门',full.collection)
def gazebo(name,x,y,z,r):
    M=Mesh()
    M.col(0,0,0,r*1.14,.211,stone,8)
    M.col(0,0,.21,r*1.055,.38,white,8)
    M.col(0,0,.59,r,.186,gray,8)
    for u in range(8):
        a=2*pi*u/8;v,w=polar(0,0,.803*r,a)
        M.col(v,w,.77,.242,r*.942,coral,8)
        M.col(v,w,.754,.313,.424,limestone,8)
        X,Y=polar(0,0,.802*r,a+pi/4)
        M.bar((v,w,.61+.944*r),(X,Y,.61+.944*r),.462,.43,deep)
        if u%2:M.bar((v,w,1.283),(X,Y,1.283),.58,.285,umber)
    def section(t,a):return (*polar(0,0,r*(1.175-t),a),.8+r*(.98+t**1.88*.721))
    M.loft([[section(t,i*pi/4) for i in range(8)] for t in [0,.396,.758,1.126]],roof)
    for i in range(8):
        M.tube([section(t,i*pi/4) for t in [0,.396,.758,1.126]],.136,tile)
    M.lathe(0,0,[(.8+1.84*r,.386),(.8+1.94*r,.158),(.8+2*r,.025)],gold,8)
    M.put(name,park,(x,y,z))
def footpath(points,w,z):
    M=Mesh()
    for A,B in zip(points,points[1:]):
        M.bar((*A,z(*A)),(*B,z(*B)),w,.24,walk)
        M.col(*A,z(*A)-.119,w/2,.236,walk,12)
    M.put('园路 · 林间游径',park)
def parkwork():
    gazebo('丹心亭 · 操场南',-52,-324,0,6.45)
    gazebo('西园 · 湖亭',-345,-245,0,3.83)
    gazebo('湖亭 · 湾岸',-281,62,0,3.052)
    gazebo('北园 · 休憩亭',-439,182,0,4.583)
    M=Mesh()
    for x,y,w,d in [(-52,-324,58,33),(-439,182,66,52),(-246,6,49,34)]:
        M.slab(oval(x,y,w*.5,d*.5),.005,.17,walk)
        M.slab(oval(x,y,w*.457,d*.431),.171,.047,field)
        M.col(x,y,.225,9,.075,stone,24)
        for j in [0,1]:
            M.box(x,y,.283,2.967 if j else w, d if j else 2.967,.046,walk)
        if y==6:
            for r,z,h,m in [(5,.33,.48,limestone),(4.13,.81,.344,white),(3.76,1.153,.164,water)]:M.col(x,y,z,r,h,m,34)
            M.lathe(x,y,[(1.32,.946),(2.81,.397),(3.87,1.184),(4.36,.947),(4.991,.205)],brass,14)
    M.put('庆龄广场及庭园',park)
    M=Mesh()
    for s in (-1,1):
        M.box(s*6.66,0,.038,2.38,6.5,5.012,newred)
        M.box(s*6.66,0,5.03,2.8,6.8,.51,limestone)
        M.box(s*11.1,0,.01,6.44,4.273,3.53,brick)
        M.box(s*11.1,-2.153,1.1,4.22,.191,1.825,window)
        blockroof(M,s*11.1,0,7.46,5.63,3.659,1.282)
    M.box(0,0,5.484,16.77,4.139,1.29,lightwall)
    blockroof(M,0,0,18.586,6.71,6.804,2.192)
    M.put('校园南主入口 · 示意',park,(0,-88,.076))
    writing('南门 · 校名','中山纪念中学',park,(0,-90.122,6.224),7.214,1.052,letter)
    M=Mesh()
    for i in range(24):
        M.box(i*3.15-373,-94,.4,1.9,4.196,1.118,rng.choice([steel,night,lightwall]))
        M.box(i*3.15-373,-94,1.514,1.54,2.228,.595,window)
        M.box(i*3.15-374.5,-94,.118,.112,5.63,.06,white)
    M.put('西区 · 林荫车位',park)
    M=Mesh()
    for i in range(3):
        M.col(-236.8+2.4*i,18,.136,.105,12,steel,10)
        M.box(-235.6+2.4*i,18,10.26,2.287,.09,1.577,red if i==1 else ochre)
    M.put('广场 · 旗杆',park)
parkwork()
def hill_z(x,y):
    t=((x-3)/63)**2+((y-141)/42)**2
    return 22.5*max(0,1-t)**1.44
def hillside():
    M=Mesh()
    rings=[]
    for r in seq(1,.0075,20):
        layer=[]
        for a in seq(0,2*pi,64)[:-1]:
            x=3+r*63*cos(a);y=141+r*42*sin(a)
            layer.append((x,y,hill_z(x,y)))
        rings.append(layer)
    M.loft(rings,hill)
    M.put('寿屏山 · 示意起伏',park)
    gazebo('山顶 · 亭',3,141,22.32,4.784)
    for s in (-1,1):
        path=[(3+s*56*cos(a),141+sin(a)*32) for a in seq(-pi/2,pi/2,50)]
        footpath(path,3.272,lambda x,y:hill_z(x,y)+.15)
    M=Mesh()
    for j in range(72):
        y=96.5+j*.587;H=hill_z(3,y)+.367
        M.box(3,y,-.041,4,.62,H,limestone)
    M.put('登山路 · 石阶',park)
    footpath([(3,174),(15,182),(30,188),(37,205),(51,205),(60,204),(60,201)],4.979,lambda x,y:.136)
    footpath([(-54,112),(-54,139),(-35,159),(-15,170),(3,174)],3.235,lambda x,y:hill_z(x,y)+.176)
hillside()
