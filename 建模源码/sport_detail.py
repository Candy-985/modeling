"""中山纪念中学 · 体育细部补模，适用于既有校园工程。"""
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




def build():
    campus = next(s for s in bpy.data.scenes if s.name.startswith("02") and "全校" in s.name)
    group_name = "24  体育区细部 · 天象馆与运动场"
    if campus.collection.children.get(group_name):
        return campus.collection.children.get(group_name)
    c = bpy.data.collections.new(group_name)
    campus.collection.children.link(c)

    def material(n):
        return bpy.data.materials["运动区 · "+n]

    cream,white,red,brick,steel,metal,glass,wood,tile,ridge,gold = map(material,(
        '米白混凝土','球场白线','看台绛红','红砖','铝灰','深青钢构','茶灰窗玻璃',
        '栗色窗框','碧色琉璃','浅绿瓦垄','赭金檐枋'))
    amber=_material('径赛黄','F0BD41')
    sky=_material('径赛蓝','4B9FB2')
    coral=_material('分区座椅','D65A39')
    vermilion=_material('角旗红','CD3729')
    seat=_material('主看台','A63831')
    brass=_material('檐珠','F6CB7E',.42)
    dark=_material('仿铜窗棂','322E29')
    jade=_material('筒瓦端头','3D775C',.34)
    pearl=_material('乳白瓦当','F4D8A0')
    seal=_material('瓦缝','244D41')
    def pt(r,a,z):return (r*cos(a),r*sin(a),z)
    def ring(p,m,r,z,h,n=160):
        p.strip(m,[pt(r,i*tau/n,z) for i in range(n)],[pt(r,i*tau/n,z+h) for i in range(n)],True)
    def dome(name):return _Part(c,"天象馆细部 · "+name,-88,-61)
    def stand(name):return _Part(c,"看台细部 · "+name,-116,-199)
    def pitch(name):return _Part(c,"体育场细部 · "+name,-52,-198.5)
    def panel(p,m,r,t,z,d,w,h):
        p.box(m,r*cos(t),r*sin(t),z,d,w,h,t)

    # 按原瓦半径及三次曲线补上横向搭接缝、端瓦和挑檐下的椽列。
    for label,z,R,end,h,n,m in [('下檐',7.2,16.,12.46,1.52,216,10),
                                ('中檐',12.1,14.39,10.78,2.31,204,12),
                                ('攒尖顶',18.,12.2,.49,7.62,196,35)]:
        p=dome(label+' · 卷边瓦当与筒瓦')
        def height(t):
            k=min(7,int(t*8))
            a=k/8
            b=(k+1)/8
            return z+.19+h*(.68*t+.32*(a**3+(b**3-a**3)*(t-a)*8))
        for j in range(1,m):
            t=j/m
            if t>.927 and m>20:break
            r=R+(end-R)*t
            p.strip(seal,[pt(r,i*tau/n,height(t)+.009) for i in range(n)],
                    [pt(r-.025,i*tau/n,height(t+.025/(R-end))+.009) for i in range(n)],True)
            p.strip(jade,[pt(r-.025,i*tau/n,height(t+.025/(R-end))+.012) for i in range(n)],
                    [pt(r-.067,i*tau/n,height(t+.067/(R-end))+.012) for i in range(n)],True)
        for j in range(n):
            a=tau*j/n
            p.rod(jade,pt(R-.18,a,z+.202),pt(R+.078,a,z+.127),.11,9)
            p.rod(seal,pt(R+.067,a,z+.127),pt(R+.093,a,z+.127),.079,9)
            p.rod(ridge,pt(R+.087,a,z+.127),pt(R+.116,a,z+.127),.038,7)
            # 瓦口间的下垂滴水与椽子端面。
            t=a+pi/n
            p.mesh(pearl,[pt(R+.004,a+.36*pi/n,z+.168),pt(R+.005,t,z-.014),pt(R+.004,a+1.64*pi/n,z+.168)],[(0,1,2)])
            if j%2==0:
                p.rod(wood,pt(R-1.17,a,z-.375),pt(R-.122,a,z-.213),.093,8)
                panel(p,brass,R-.08,a,z-.267,.07,.119,.11)
                panel(p,seal,R-.036,a,z-.24,.036,.061,.053)
        for off,t,th,material_ in [(.008,-.048,.061,brass),(-.198,-.185,.061,gold),
                                  (-.549,-.388,.068,brass),(-.534,-.433,.041,dark)]:
            ring(p,material_,R+off,z+t,th,n)
        p.finish()

    p=dome('落地门扇、环窗与朱柱')
    for i in range(36):
        a=tau*i/36
        for ds in [-.825,.825]:
            p.box(wood,12.659*cos(a)-ds*sin(a),12.659*sin(a)+ds*cos(a),.665,.094,.089,4.74,a)
        for j in (1.052,3.758,4.48,5.31):
            panel(p,wood,12.661,a,j,.093,1.71,.078)
        if i%3==0:
            for ds in (-.128,.128):
                p.box(brass,12.698*cos(a)-ds*sin(a),12.698*sin(a)+ds*cos(a),1.51,.122,.055,.547,a)
        else:
            panel(p,wood,12.65,a,.665,.09,1.66,.389)
        X,Y=14.94*cos(a),14.94*sin(a)
        for z,r,h,ma in [(.655,.472,.12,cream),(.881,.404,.13,steel),(1.004,.308,.128,cream),
                         (6.318,.293,.132,cream),(6.435,.362,.1,gold),(6.528,.404,.15,cream)]:
            p.disk(ma,X,Y,z,r,h,14)
        for sign in (-1,1):
            p.rod(cream,(X,Y,6.18),(X-sign*.653*sin(a),Y+sign*.653*cos(a),6.82),.104)
        if i%3!=0:
            for z in (1.13,1.533):
                p.rod(wood,pt(15.366,a,z),pt(15.366,a+tau/36,z),.044,6)
            for t in (a,a+pi/36):
                p.rod(steel,pt(15.366,t,.645),pt(15.366,t,1.644),.052,7)
    for z,r,h in [(8.25,12.72,3.95),(14.6,10.93,3.6)]:
        for i in range(112):
            a=tau*(i+.5)/112
            for t in [z+.648,z+h-.443,z+h-.954]:
                panel(p,dark,r+.111,a,t,.075,r*tau/112,.058)
        for offset,d in [(0,.079),(.447,.092)]:
            ring(p,cream,r+.205,z+offset,d)
        for i in range(16):
            a=tau*i/16
            panel(p,cream,r+.18,a,z+.56,.126,.671,.24)
            panel(p,cream,r+.18,a,z+h-.548,.162,.834,.252)
    p.finish()

    # 将原有整排座板外形分解为独立靠背、坐垫和分区过道。
    for i in range(8):
        p=stand('第 %02d 区 · 组合座椅'%(i+1))
        y0=-51.1+i*14.6
        for j in range(12):
            x=8.2-j*1.22; z=.58+j*.51
            for k in range(20):
                y=y0+(k-9.5)*.631
                color=cream if j in (3,8) else seat if i in (3,4) else coral
                p.box(color,x+.025,y,z+.214,.704,.572,.096)
                p.box(color,x-.328,y,z+.272,.126,.558,.326)
                p.box(color,x-.352,y,z+.594,.131,.488,.067)
                p.box(dark,x-.26,y,z+.475,.028,.201,.044)
        for z in (.405,.734,1.087):
            p.rod(metal,(10,y0-6.255,z),(10,y0+6.255,z),.038)
        for j in range(31):
            y=y0+(j-15)*.403
            p.rod(steel,(10,y,.183),(10,y,1.064),.017,5)
        p.finish()

    p=stand('弧梁、交叉斜撑与檐槽')
    for i in range(8):
        y0=-58.4+i*14.6
        def rib(x,t,z):return (x,y0+t*14.6,10.86+1.08*(x+10.7)/21.2+.83*sin(pi*t)+z)
        for j in range(8):
            t,u=j/8,(j+1)/8
            p.strip(red,[rib(10.523,v,.152) for v in (u,t)],[rib(10.523,v,-.318) for v in (u,t)])
            for a in (10.523,-10.711):
                p.rod(steel,rib(a,t,-.328),rib(a,u,-.328),.052,6)
                p.rod(steel,rib(a,t,.154),rib(a,u,.154),.046,6)
            for a in (-9.96,-4.84,.15,5.11,10.083):
                p.rod(metal,rib(a,t,-.785),rib(a,u,-.785),.059)
                p.rod(steel,rib(a,t,-.77),rib(a,u,-.122),.04)
                p.rod(steel,rib(a,u,-.77),rib(a,t,-.122),.04)
            p.rod(steel,rib(-10.673,t,.168),rib(10.525,t,.168),.024)
        for j in range(1,9):
            p.rod(metal,rib(-9.71,j/9,-.09),rib(10.21,j/9,-.09),.072)
        for d in (-1,1):
            p.rod(metal,rib(-9.72,.5,-.786),rib(10.28,.5+.498*d,-.086),.041)
    for i in range(9):
        y=-58.4+i*14.6
        p.rod(steel,(-10.993,y,.54),(-10.993,y,10.73),.104,9)
        p.rod(steel,(-10.993,y,10.73),(-10.29,y,10.83),.102,9)
        p.rod(metal,(9.26,y,1.192),(-5.488,y,7.323),.049,7)
        for j in range(7):
            x=9.26-j*2.44
            p.rod(metal,(x,y,.263+j*1.02),(x,y,1.192+j*1.02),.042,6)
    for j in range(24):
        y=-55.5+5*j
        for d in (-1.5,-.5,.5,1.5):
            p.box(cream,-10.786,y+d,1.19,.081,.067,3.711)
        for z in (1.12,2.494,4.82):p.box(cream,-10.796,y,z,.224,3.415,.086)
    p.finish()

    return c
