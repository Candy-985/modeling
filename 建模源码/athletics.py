"""中山纪念中学 · 运动区和天象馆。单位为米，北向为 +Y。"""
from math import pi, sin, cos, tau, asin, acos, atan2, sqrt

import bpy
from mathutils import Vector


def _material(name, color, roughness=.7):
    def linear(c):
        v = int(c, 16) / 255.0
        return v / 12.92 if v < .04045 else ((v + .055) / 1.055) ** 2.4

    rgba = tuple(linear(color[i:i+2]) for i in (0, 2, 4)) + (1.,)
    m = bpy.data.materials.new('运动区 · ' + name)
    m.diffuse_color = rgba
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    return m


class _Part:
    """用局部原点组织部件。相同类别的构件在一个网格中，便于沙盘编辑。"""

    def __init__(self, group, name, x, y, z=0):
        self.group, self.name, self.origin = group, name, Vector((x, y, z))
        self.v, self.f, self.indices, self.mats = [], [], [], []

    def mesh(self, mat, points, faces):
        if mat not in self.mats:
            self.mats.append(mat)
        base = len(self.v)
        self.v.extend(points)
        self.f.extend(tuple(i+base for i in face) for face in faces)
        self.indices.extend([self.mats.index(mat)] * len(faces))

    def finish(self):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', self.indices)
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        obj.location = self.origin
        self.group.objects.link(obj)

    def strip(self, mat, a, b, close=False):
        n = len(a)
        self.mesh(mat, a+b, [(j, (j+1)%n, (j+1)%n+n, j+n) for j in range(n-1+close)])

    def prism(self, mat, xy, z, h):
        n = len(xy)
        self.mesh(mat, [(x,y,k) for k in (z,z+h) for x,y in xy],
                  [tuple(reversed(range(n))), tuple(range(n,2*n))] +
                  [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])

    def box(self, mat, x,y,z, w,d,h, angle=0):
        c,s = cos(angle),sin(angle)
        self.prism(mat, [(x+c*a-s*b,y+c*b+s*a) for a,b in
                         [(-w*.5,-d*.5),(w*.5,-d*.5),(w*.5,d*.5),(-w*.5,d*.5)]],z,h)

    def rod(self, mat, a, b, radius=.05, n=6):
        a,b = Vector(a),Vector(b)
        axis = (b-a).normalized()
        u = axis.orthogonal().normalized() * radius
        v = axis.cross(u)
        pts = [origin + u*cos(i*tau/n) + v*sin(i*tau/n) for origin in (a,b) for i in range(n)]
        self.mesh(mat, pts, [tuple(reversed(range(n))),tuple(range(n,2*n))] +
                  [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])

    def line(self, mat, a,b, z, w=.235):
        x,y = a
        dx,dy = b[0]-x,b[1]-y
        length = sqrt(dx*dx+dy*dy)
        u,v = -dy/length*w*.5, dx/length*w*.5
        self.mesh(mat, [(x-u,y-v,z),(x+dx-u,y+dy-v,z),(x+dx+u,y+dy+v,z),(x+u,y+v,z)],
                  [(0,1,2,3)])

    def arc(self, mat, x,y,z, r,w=.235, a=0,b=tau, n=48):
        angles = [a+(b-a)*i/n for i in range(n+1)]
        outer,inner = [[(x+cos(t)*k,y+sin(t)*k,z) for t in angles] for k in (r+w*.5,r-w*.5)]
        self.strip(mat, outer,inner)

    def disk(self, mat, x,y,z,r,h,n=64):
        self.prism(mat, [(x+r*cos(i*tau/n),y+r*sin(i*tau/n)) for i in range(n)],z,h)


def build(collection):
    """向指定集合加入运动区，不切换活动场景、模式、相机或灯光。"""
    white = _material('球场白线','FDF8E9')
    cream = _material('米白混凝土','E2D8BF')
    paving = _material('浅灰铺地','B7B6AB')
    brick = _material('红砖','AC5747')
    glass = _material('茶灰窗玻璃','354751',.27)
    wood = _material('栗色窗框','684237')
    gold = _material('赭金檐枋','CF9757')
    tile = _material('碧色琉璃','396D59',.4)
    ridge = _material('浅绿瓦垄','60907A',.37)
    metal = _material('深青钢构','3F5E5C',.42)
    steel = _material('铝灰','AFB8B8',.38)
    track = _material('红土跑道','B65749')
    track2 = _material('砖红跑道','BF5E50')
    track3 = _material('枣红缓冲带','97463E')
    turf = _material('足球场草皮','77A063')
    turf2 = _material('草皮修剪纹','80A86A')
    court = _material('湖绿球场','5D9A8D')
    court2 = _material('豆青球场','76A997')
    canvas = _material('象牙白挑篷','F1EBD9')
    red = _material('看台绛红','883D38')
    orange = _material('看台陶红','C86E4D')

    def oval(r):
        # 直段为 84.39 m。第一道测量线半径 36.8 m，一圈约为 400 m。
        return [(r*cos(i*pi/72),side*42.195+r*sin(i*pi/72))
                for side,start in [(1,0),(-1,72)] for i in range(start,start+73)]

    def band(part, mat, r1, r2, z):
        part.strip(mat, [(x,y,z) for x,y in oval(r2)], [(x,y,z) for x,y in oval(r1)], True)

    def trackpart(name):
        return _Part(collection, '田径场 · '+name,-52,-198.5)

    p = trackpart('塑胶场地与径赛八道')
    p.prism(paving,oval(50.5),.006,.065)
    p.box(paving,-42.5,0,.01,16.,132.,.058)
    p.prism(track3,oval(48.5),.07,.044)
    p.box(track3,-41.64,0,.07,13.8,124.,.041)
    p.prism(track,oval(36.55),.114,.011)
    for i in range(8):
        r = 36.5+i*1.22
        band(p,track if i%2==0 else track2,r,r+1.22,.127)
        p.box(track if i%2==0 else track2,-r-.61,0,.112,1.22,120,.014)
    p.finish()
    p = trackpart('弯道标线与分道起点')
    for i in range(9):
        r = 36.5+1.22*i
        band(p,white,r-.074,r+.074,.145)
        p.line(white,(-r,-60),(-r,60),.143,.148)
        if i<8:
            t = pi + (tau*(1.22*i-(.1 if i else 0)))/(r+.61)
            p.line(white,(r*cos(t),-42.195+r*sin(t)),((r+1.22)*cos(t),-42.195+(r+1.22)*sin(t)),.16,.16)
            for a in (0,pi):
                p.line(white,(r*cos(a),42.195),((r+1.22)*cos(a),42.195),.16,.14)
    for y in (-55,-47,55):
        p.line(white,(-46.26,y),(-36.5,y),.161,.15)
    for s in (-1,1):
        p.box(paving,0,s*65,.13,16,3.1,.05)
        p.box(cream,0,s*65,.18,15.55,2.7,.02)
        p.line(white,(-23,59*s),(23,59*s),.14,.17)
        p.line(white,(0,60*s),(0,76*s),.14,.16)
    p.finish()

    p = trackpart('足球场与草坪条纹')
    for i in range(18):
        p.box(turf if i%2 else turf2,0,-54.4+(i+.5)*108.8/18,.126,68.2,108.8/18,.046)
    p.finish()
    p = trackpart('足球场标线')
    # 缩进边线，保留弯道内沿的通行宽度。
    z = .19
    for y in (-52.5,0,52.5):
        p.line(white,(-33.,y),(33.,y),z)
    p.arc(white,0,0,z+.004,9.15,n=72)
    p.disk(white,0,0,z+.005,.28,.008,16)
    for s in (-1,1):
        p.line(white,(33*s,-52.5),(33*s,52.5),z+.002)
        for w,h in [(20.16,16.5),(9.16,5.5)]:
            for u in (-1,1):
                p.line(white,(u*w,s*52.5),(u*w,s*(52.5-h)),z+.002)
            p.line(white,(-w,s*(52.5-h)),(w,s*(52.5-h)),z)
        p.disk(white,0,s*41.5,z,.24,.01,16)
        a = acos(5.5/9.15)
        p.arc(white,0,s*41.5,z+.003,9.15,.235,-s*pi/2-a,-s*pi/2+a)
        for u in (-1,1):
            t = atan2(-s,-u)
            p.arc(white,u*33,s*52.5,z+.004,1.1,.16,t-pi/4,t+pi/4,12)
    p.finish()
    for s in (-1,1):
        p = trackpart('北球门' if s==1 else '南球门')
        y = 52.5*s
        for x in (-3.66,3.66):
            p.rod(white,(x,y,.19),(x,y,2.63),.083,8)
            p.rod(steel,(x,y,2.63),(x,y+1.78*s,.19),.043)
            p.rod(steel,(x,y,.19),(x,y+1.78*s,.19),.043)
        p.rod(white,(-3.7,y,2.63),(3.7,y,2.63),.083,8)
        for i in range(21):
            x = -3.66+7.32*i/20
            p.rod(white,(x,y,2.63),(x,y+1.78*s,.19),.014,4)
        for i in range(8):
            v,k = y+1.78*s*i/7,2.63-2.44*i/7
            p.rod(white,(-3.66,v,k),(3.66,v,k),.014,4)
        p.finish()
    p = trackpart('四角照明塔')
    for x in (-1,1):
        for y in (-1,1):
            a,b = x*48.5,y*60
            p.box(cream,a,b,.03,1.25,1.25,1.)
            p.rod(steel,(a,b,1),(a,b,17.),.18,10)
            p.box(metal,a,b,16.3,.45,4.8,2.25)
            for i in range(5):
                for j in range(2):
                    p.box(white,a-.33*x,b+.92*(i-2),16.55+j,.24,.76,.76)
    p.finish()

    # 田径场西侧的分段看台与浅色弧形钢架雨篷。
    def standpart(name):
        return _Part(collection,'西看台 · '+name,-116,-199)

    p = standpart('红砖后厅与台阶')
    p.box(paving,0,0,.005,23.8,126,.065)
    p.box(brick,-8.1,0,.07,5.1,118,6.2)
    for i in range(24):
        y = -57.5+5*i
        p.box(cream,-10.66,y,.07,.42,.48,6.36)
        p.box(glass,-10.68,y+2.0,1.2,.15,3.3,3.65)
        p.box(brick,-10.83,y+2.0,3.7,.2,3.4,.16)
    p.box(cream,-8.1,0,6.27,6,119,.28)
    for i in range(12):
        x,h = 8.2-i*1.22,(i+1)*.51
        p.box(cream,x,0,.07,1.22,118,h)
    for i in range(9):
        y = -58.4+14.6*i
        for j in range(12):
            p.box(paving,8.2-j*1.22+.9,y,.07+j*.51,.62,1.65,.26)
    p.finish()
    p = standpart('分区座席与护栏')
    for i in range(8):
        y = -51.1+i*14.6
        for j in range(12):
            m = (red,orange,brick)[(i+j//4)%3]
            x,z = 8.2-j*1.22,.58+j*.51
            for k in (-1,1):
                p.box(m,x,y+3.2*k,z,.78,6.28,.22)
                p.box(m,x-.38,y+3.2*k,z+.2,.14,6.28,.26)
        p.rod(metal,(10,y-6.2,1.1),(10,y+6.2,1.1),.062)
        for j in range(5):
            p.rod(metal,(10,y+(j-2)*3.1,.07),(10,y+(j-2)*3.1,1.1),.054)
    p.finish()
    p = standpart('挑篷桁架与立柱')
    for i in range(9):
        y = -58.4+i*14.6
        p.box(brick,-7.95,y,6.4,1.1,1.,4.1)
        p.box(cream,-7.95,y,10.45,1.48,1.44,.42)
        p.rod(metal,(-10.4,y,10.72),(10.3,y,11.78),.13)
        p.rod(metal,(-7.95,y,7.6),(2.4,y,11.39),.14)
        p.rod(metal,(-7.95,y,7.6),(-10.4,y,10.72),.11)
        for j in range(1,5):
            x = j*2-8
            p.rod(metal,(x,y,7.6+(x+7.95)*.366),(x,y,10.72+(x+10.4)*.051),.07)
    p.finish()
    p = standpart('象牙白分跨顶棚')
    for i in range(8):
        def rib(j, layer):
            y = -58.4+14.6*i+14.6*j/8
            z = 10.86+layer+.83*sin(pi*j/8)
            return [(-10.7,y,z),(10.5,y,z+1.08)]
        for j in range(8):
            a,b = rib(j,0),rib(j+1,0)
            c,d = rib(j,.16),rib(j+1,.16)
            p.mesh(canvas,a+b+c+d,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(1,3,7,5),(0,4,6,2)])
        p.rod(steel,*rib(0,.18),.085)
    p.finish()

    # 天象馆，三重圆檐，米白环廊、茶色窗带和放射状瓦垄。
    def domepart(name):
        return _Part(collection,'天象馆 · '+name,-88,-61)

    p = domepart('环廊与基座')
    for i in range(4):
        p.disk(cream if i else paving,0,0,.01+i*.16,17.2-.42*i,.16,96)
    p.disk(brick,0,0,.65,12.55,11.5,96)
    for i in range(36):
        a = i*tau/36
        x,y = 14.94*cos(a),14.94*sin(a)
        for z,r,h in [(.65,.38,.3),(.95,.25,6.0),(6.95,.39,.35)]:
            p.disk(cream,x,y,z,r,h,12)
        p.box(glass,12.54*cos(a),12.54*sin(a),.65,.12,1.65,4.7,a)
        p.box(wood,12.65*cos(a),12.65*sin(a),.65,.07,.07,4.7,a)
    p.finish()
    p = domepart('环形窗带与立柱')
    for z,r,h in [(8.25,12.72,3.95),(14.6,10.93,3.6)]:
        p.disk(brick,0,0,z,r,h,96)
        p.disk(cream,0,0,z,r+.16,.57,96)
        p.disk(cream,0,0,z+h-.26,r+.16,.25,96)
        for i in range(16):
            a = tau*i/16
            p.box(cream if z>10 else brick,(r-.025)*cos(a),(r-.025)*sin(a),
                  z+.49,.42,.64 if z>10 else 1.13,h-.61,a)
            for k in range(7):
                t = a+(k+.5)*tau/112
                p.box(glass,(r+.014)*cos(t),(r+.014)*sin(t),z+.61,.1,r*tau/112-.046,h-.92,t)
                p.box(wood,(r+.065)*cos(t),(r+.065)*sin(t),z+.61,.055,.05,h-.92,t)
        if z < 10:
            p.disk(cream,0,0,z+2.34,r+.17,.18,96)
    p.finish()

    def roof(name,z,r1,r2,rise,count):
        p = domepart(name)
        for k,mat,r,h in [(-.42,wood,r1-.58,.28),(-.19,gold,r1-.22,.18),
                          (-.045,cream,r1-.06,.11),(.05,gold,r1,.16)]:
            p.disk(mat,0,0,z+k,r,h,128)
        def coord(a,t,lift=0):
            r = r1+(r2-r1)*t
            return (r*cos(a),r*sin(a),z+.19+rise*(.68*t+.32*t*t*t)+lift)
        for j in range(8):
            p.strip(tile,*[[coord(i*tau/count,k/8) for i in range(count)] for k in (j,j+1)],True)
        for i in range(count):
            a = tau*i/count
            for direction in (-1,1):
                u = [coord(a,k/8,.074-.039*k/8) for k in range(9)]
                v = [coord(a+direction*.71/count,k/8) for k in range(9)]
                if direction < 0:
                    p.strip(ridge,u,v)
                else:
                    p.strip(ridge,v,u)
            if not i%2:
                p.box(cream,(r1-.22)*cos(a),(r1-.22)*sin(a),z-.23,.23,.125,.17,a)
        p.finish()
    roof('底层回廊瓦檐',7.2,16.,12.46,1.52,216)
    roof('中层碧瓦圆檐',12.1,14.39,10.78,2.31,204)
    roof('攒尖琉璃瓦顶',18,12.2,.49,7.62,196)
    p = domepart('宝顶')
    for z,r,h,m in [(25.8,.78,.26,gold),(26.,.61,.35,tile),(26.33,.32,.24,gold),
                    (26.55,.52,.68,tile),(27.22,.59,.19,ridge),(27.4,.44,.15,tile),
                    (27.54,.048,.72,steel)]:
        p.disk(m,0,0,z,r,h,32)
    p.finish()

    # 北部运动区，南排篮球、北排排球。
    p = _Part(collection,'球场 · 红色缓冲带与围栏',-37.5,-63)
    p.box(paving,0,0,.01,48.95,61.95,.06)
    p.box(track,0,0,.07,48.2,61.1,.048)
    for x in (-24,24):
        for i in range(21):
            y = -30+i*3
            p.rod(metal,(x,y,.12),(x,y,3.35),.067)
        for z in (.62,1.62,2.62,3.35):
            p.rod(metal,(x,-30,z),(x,30,z),.04)
    p.finish()
    for i in range(3):
        p = _Part(collection,'篮球场 · '+str(i+1),-53.5+16*i,-78)
        p.box(court,0,0,.118,15,27.6,.026)
        p.disk(track,0,0,.145,1.8,.008,32)
        p.arc(white,0,0,.16,1.8,.115)
        p.line(white,(-7.5,0),(7.5,0),.165,.115)
        for s in (-1,1):
            p.box(track,0,10.9*s,.145,4.9,5.8,.008)
            p.line(white,(-7.5,s*13.8),(7.5,s*13.8),.161,.115)
            p.line(white,(s*7.5,-13.8),(s*7.5,13.8),.163,.115)
            p.line(white,(-2.45,s*8),(2.45,s*8),.161,.115)
            p.arc(white,0,s*8,.161,1.8,.115)
            t = asin(1.65/6.75)
            p.arc(white,0,s*12.15,.161,6.75,.115,-s*pi/2-pi/2-t,-s*pi/2+pi/2+t)
            for u in (-1,1):
                p.line(white,(u*2.45,s*8),(u*2.45,s*13.8),.16,.115)
            p.box(metal,0,s*14.58,.118,.43,.5,2.8)
            p.rod(steel,(0,s*14.58,2.5),(0,s*12.6,3.45),.09)
            p.box(white,0,s*12.6,2.97,1.84,.09,1.08)
            p.box(metal,0,s*12.53,3.12,.68,.07,.49)
            p.arc(orange,0,s*12.26,3.14,.246,.085,n=16)
        p.finish()
    for i in range(4):
        p = _Part(collection,'排球场 · '+str(i+1),-55.5+12*i,-47.3)
        p.box(court2,0,0,.118,10.2,21.2,.028)
        for y in (-9,-3,0,3,9):
            p.line(white,(-4.5,y),(4.5,y),.16,.12)
        for x in (-4.5,4.5):
            p.line(white,(x,-9),(x,9),.165,.12)
            p.rod(metal,(x*1.12,0,.15),(x*1.12,0,2.7),.066)
        for j in range(6):
            p.rod(white if j==5 else metal,(-5.04,0,1.55+j*.2),(5.04,0,1.55+j*.2),.032,4)
        for j in range(41):
            p.rod(metal,(-5+j*.25,0,1.55),(-5+j*.25,0,2.55),.014,4)
        p.finish()
