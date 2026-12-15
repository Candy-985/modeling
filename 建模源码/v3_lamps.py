"""Small fittings on the century-old court. All coordinates in metres."""
from pathlib import Path
exec(Path(__file__).with_name('ornaments.py').read_text(encoding='utf8'),globals())
def gates():
    return [(0,7.35,3.88,5.62,1.31),(-8.36,5.9,3.48,4.32,.94),(8.36,5.9,3.48,4.32,.94)]
def lamps():
    for s in (-1,1):
        for j in [0,1,2,5,6,7]:
            yield s*7.041,3.7+5.788*j,(0 if j<4 else 3.64)+2.453
def arcade():
    for s in (-1,1):
        for y,z in [(11.2,0),(42,3.64)]:
            for u in [-5.907,0,5.907]:
                for h in (4.46,8.66):yield s*23.031,y+u,h+z
        for u in [-4.55,0,4.55]:
            for h in (4.46,8.66):yield 30.82*s+u,72.26,h+8.76
def build():
    assert '32  中轴 · 铜灯与嵌饰' not in bpy.data.collections
    c=group('32  中轴 · 铜灯与嵌饰',old())
    opal=new('灯器 · 羊脂乳白','FFE8BB',.32,.024)
    metal=new('灯器 · 乌铜','3D342C',.29,.63)
    copper=new('灯器 · 锤纹铜','BB8248',.34,.58)
    trim=new('灯器 · 浅金','E7B964',.28,.51)
    def pendant():
        L=Mesh()
        # Canopy, short stem, finial, hexagonal frosted diffuser and framed brass lattice.
        L.lathe(0,0,[(-.171,.03),(-.103,.036),(-.084,.096),(-.059,.114),(-.052,.156),(.006,.156)],metal,16)
        L.col(0,0,-.057,.158,.014,copper)
        L.lathe(0,0,[(-.242,.208),(-.222,.216),(-.196,.196),(-.167,.093),(-.143,.068)],metal,6)
        L.lathe(0,0,[(-.532,.141),(-.485,.177),(-.24,.196)],opal,6)
        for z,r in [(-.246,.218),(-.268,.205),(-.47,.186),(-.51,.177)]:
            L.col(0,0,z,r,.015,copper,6)
        for j in range(6):
            a=j*pi/3
            L.tube([(*polar(0,0,r,a),z) for r,z in [(.204,-.245),(.183,-.48),(.137,-.543),(.048,-.555)]],.011,metal,6)
            A,B=[Vector((*polar(0,0,.197,t),-.372)) for t in (a,a+pi/3)]
            O=(A+B)*.5+Vector((.007*cos(a+pi/6),.007*sin(a+pi/6),0))
            U=(A-B)*.409;V=Vector((0,0,.067))
            L.tube([O+V,O+U,O-V,O-U,O+V],.0065,copper,5)
            L.orb(*O,.014,.014,.014,trim)
        L.lathe(0,0,[(-.607,.011),(-.57,.026),(-.562,.049),(-.535,.147),(-.516,.17)],metal,6)
        L.orb(0,0,-.592,.022,.022,.032,copper)
        return L
    L=pendant()
    for k,(x,y,z) in enumerate(list(arcade())+[(0,65.1,18.076),(0,65.1,13.0)]+[(x,y,h) for x,w,d,h,t in gates() for y in (-.82,.82)]):
        if not k:t=L.put('檐廊 · 六棱铜吊灯',c,(x,y,z))
        else:clone(t,'檐廊 · 六棱铜吊灯',c,(x,y,z),0,1.28 if k>=36 else 1)
    L=Mesh()
    L.orb(0,0,0,.241,.241,.247,opal,28,16)
    for j in range(8):
        a=j*pi/4
        L.tube([(*polar(0,0,.243*cos(u),a),.248*sin(u)) for u in seq(-.928,1.02,13)],.006,metal,5)
    L.lathe(0,0,[(.19,.156),(.215,.165),(.234,.13),(.249,.134),(.302,.052),(.348,.021)],deep,16)
    L.orb(0,0,.348,.036,.036,.046,copper,10)
    for z,r,h,m in [(.212,.167,.014,copper),(-.221,.165,.019,metal),(-.194,.169,.022,copper),(-.352,.078,.036,copper),(-1.731,.091,.035,copper),(-1.83,.112,.064,metal),(-2.335,.206,.042,copper)]:
        L.col(0,0,z,r,h,m)
    for j in range(10):
        a=j*pi*.2
        L.tube([(*polar(0,0,.192,a),-2.31),(*polar(0,0,.151,a),-1.988)],.013,metal,5)
    for k,pos in enumerate(lamps()):
        if not k:t=L.put('甬道 · 乳白球罩与铸铜束腰',c,pos)
        else:clone(t,'甬道 · 乳白球罩与铸铜束腰',c,pos)
    # Recessed step guides. Face plates sit just behind the nosing.
    for y,z,d,rise,count,centres in [(18.46,0,9.15,3.711,23,[-5.845,5.845]),(49,3.64,11.08,5.19,31,[-8.859,-4.408,4.408,8.859])]:
        B=Mesh()
        for x in centres:
            for i in range(1,count,3):
                yy=y+i*d/count;zz=z+(i+.412)*rise/count
                pad(B,x,yy-.006,zz,.531,.077,.024,.016,metal)
                pad(B,x,yy-.016,zz,.432,.028,.012,.006,opal)
                B.box(x,yy-.024,zz+.019,.476,.026,.008,copper)
                for s in (-1,1):
                    B.orb(x+s*.238,yy-.016,zz,.006,.005,.006,trim,6,3)
        B.put('踏步 · 黄铜嵌灯与防眩片',c)
    # Grated uplight trim at each gate and under the arch.
    B=Mesh()
    for x,w,d,H,t in gates():
        r=(w-(1.46 if not x else 1.03))*.5
        for s in (-1,1):
            X=x+s*r
            B.box(X,-d/2-.232,H+t-.033,w*.104,.157,.059,metal)
            B.box(X,-d/2-.232,H+t-.035,w*.092,.118,.012,opal)
            yy=-d/2-.431
            B.col(X,yy,.055,.113,.014,metal,24)
            B.col(X,yy,.068,.087,.005,opal,24)
            for i in range(-3,4):
                B.box(X+i*.023,yy,.071,.007,.165,.005,metal)
    B.put('三门 · 洗墙灯与地灯格栅',c,bevel=.001)
    print('灯具',len(c.objects),'件',sum(len(m.polygons) for m in set(o.data for o in c.objects)),'面')
