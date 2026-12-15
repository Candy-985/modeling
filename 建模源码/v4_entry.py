"""The existing South Gate at (0,-88). Preserve the original placeholder for comparison."""
from pathlib import Path
exec(Path(__file__).with_name('ornaments.py').read_text(encoding='utf8'),globals())
exec(Path(__file__).with_name('stage.py').read_text(encoding='utf8'),globals())
roof,tile,glaze=teals[:3]
limestone=cream;white=ivory;umber=red
gray=G('青石 · 收边');glass=G('新校 · 湖光');brick=G('烧结红砖 · 错缝')
steel=G('金属板 · 雾蓝');warm=new('校园灯 · 暖光玻璃','FFE8B4',.34)
roofsrc=Path(__file__).with_name('roofs.py').read_text(encoding='utf8')
exec(roofsrc[roofsrc.index('def wudian'):roofsrc.index('def lantern')],globals())
def build():
    sc=next(s for s in bpy.data.scenes if '全校沙盘' in s.name)
    key='43  校门细部'
    if sc.collection.children.get(key):return
    c=group(key,sc.collection)
    gate=sc.objects['校园南主入口 · 示意']
    sign=sc.objects['南门 · 校名']
    # Reuse the modeled calligraphy. Narrow both wings clear of the basketball enclosure.
    origin=gate.location.copy()
    def put(M,title,dx=0,dy=0,dz=0,rz=0,bevel=0):
        return M.put('南门 · '+title,c,origin+Vector((dx,dy,dz)),rz,bevel)
    gate.hide_viewport=True;gate.hide_render=True
    M=Mesh()
    for s in (-1,1):
        x=s*6.66
        M.box(x,0,.071,2.38,6.5,5.139,brick)
        for z,w,d,h,m in [(.088,2.67,6.816,.189,stone),(.271,2.57,6.74,.09,cream),(.355,2.493,6.642,.385,stone),(.723,2.599,6.762,.105,ivory),(.824,2.427,6.59,.089,gray),(4.766,2.498,6.65,.132,cream),(4.881,2.57,6.74,.183,ivory),(5.046,2.644,6.76,.104,deep),(5.133,2.722,6.84,.264,cream),(5.39,2.811,6.897,.122,ivory)]:M.box(x,0,z,w,d,h,m)
        for t in (-1,1):
            y=t*3.275
            for u in (-1,1):
                M.box(x+u*.948,y,.893,.155,.108,3.943,cream)
                M.box(x+u*.948,y+t*.058,1.075,.053,.038,3.547,gray)
            M.box(x,y,3.52,.464,.085,.565,deep)
            M.box(x,y+t*.104,3.608,.118,.212,.116,brass)
            Y=y+t*.221
            M.lathe(x,Y,[(3.267,.064),(3.37,.171),(3.791,.187),(3.835,.128)],warm,8)
            M.lathe(x,Y,[(3.817,.234),(3.862,.227),(3.947,.092),(4.03,.022)],deep,8)
            M.col(x,Y,3.322,.197,.067,brass,8)
            M.col(x,Y,3.784,.208,.06,brass,8)
            for j in range(8):
                a=j*pi*.25
                M.tube([(*polar(x,Y,.172,a),3.35),(*polar(x,Y,.199,a),3.822)],.012,deep,5)
        for y in (-2.74,0,2.74):
            M.box(s*5.393,y,4.883,.24,.283,.601,cream)
            M.bar((s*5.427,y,4.813),(s*4.74,y,5.464),.194,.201,cream)
    M.box(0,0,5.43,16.77,6.57,.186,cream)
    M.box(0,0,5.58,16.77,4.139,1.33,ivory)
    for z,d,w,h,m in [(5.417,6.644,16.991,.049,deep),(5.563,6.71,17.163,.048,amber),(5.589,4.216,16.799,.074,cream),(6.804,4.336,16.82,.136,deep),(6.926,5.161,17.15,.12,cream),(7.031,6.446,17.77,.149,ochre)]:
        M.box(0,0,z,w,d,h,m)
    for t in (-1,1):
        for s in (-1,1):
            pad(M,s*6.189,t*2.082,6.228,4.01,.824,.099,.082,deep)
            pattern(M,s*6.189,t*2.154,6.225,3.791,.632,honey,amber,.021)
            M.box(s*3.64,t*1.31,5.323,.59,.603,.124,deep)
            M.box(s*3.64,t*1.31,5.283,.516,.52,.071,warm)
        for x in seq(-7.77,7.77,22):
            M.bar((x,t*2.14,6.793),(x,t*3.009,7.098),.092,.127,ochre)
    for x in seq(-4.97,4.97,9):M.box(x,0,5.342,.118,6.561,.086,wood)
    put(M,'砖石门墩、琉璃壁灯与彩枋',bevel=.006)
    sign.location=origin+Vector((0,-2.106,6.228))
    back=sign.copy();back.name='南门 · 校内侧题字';back.location=origin+Vector((0,2.106,6.228));back.rotation_euler.z=pi;c.objects.link(back)
    M=Mesh();wudian(M,18.586,7.621,7.378,2.192,False,'gate',1.965);put(M,'中楼 · 歇山青瓦')
    for s,tag in [(-1,'西'),(1,'东')]:
        x=s*10.202
        M=Mesh();M.box(0,0,.071,4.89,4.273,3.452,brick)
        for z,w,d,h,m in [(.081,5.082,4.502,.305,stone),(.38,5.125,4.539,.091,cream),(.463,4.981,4.359,.11,gray),(3.174,5.052,4.433,.13,cream),(3.302,5.146,4.55,.173,ivory),(3.473,5.446,4.869,.226,ochre)]:M.box(0,0,z,w,d,h,m)
        for t in (-1,1):
            M.box(s*1.473,t*2.29,.086,1.533,.588,.126,stone)
            M.box(s*1.473,t*2.531,.089,1.566,.266,.068,cream)
        put(M,tag+'侧门房 · 台基与墙身',x,bevel=.006)
        M=Mesh();wudian(M,5.948,5.53,3.835,1.282,False,'gate',1.235)
        put(M,tag+'侧门房 · 瓦脊与滴水',x)
        for idx,(u,y,r) in enumerate([(x,-2.136,0),(x,2.136,pi),(x+s*2.445,0,s*pi/2)]):
            M=Mesh();p=M.box
            t=s if idx==0 else -s
            if idx!=2:
                X=t*1.473
                p(X,-.061,.207,1.19,.133,2.563,wood)
                p(X,-.14,.39,.916,.069,.677,red)
                p(X,-.146,1.221,.898,.057,1.363,glass)
                for f in (-1,1):p(X+.604*f,-.134,.218,.127,.171,2.591,cream)
                p(X,-.119,2.789,1.453,.279,.136,cream)
                p(X,-.195,1.197,.055,.07,1.41,night)
                for z in [1.619,2.046,2.51]:p(X,-.175,z,.917,.071,.039,night)
                p(X-t*.388,-.232,1.049,.033,.056,.354,brass)
                X=-t*.683;W=2.649
            else:X=0;W=2.894
            p(X,-.075,.91,W+.195,.189,1.991,cream)
            p(X,-.178,.981,W,.093,1.83,night)
            for i in range(4):
                X1=X+W*((i+.5)/4-.5)
                p(X1,-.228,1.043,W/4-.05,.054,1.71,glass)
                p(X1,-.268,2.308,W/4-.033,.06,.051,night)
                p(X1,-.285,1.679,.028,.044,.104,amber)
            p(X,-.183,.879,W+.329,.406,.112,ivory)
            p(X,-.138,2.843,W+.329,.347,.121,cream)
            p(X,-.138,2.951,W+.435,.442,.038,gray)
            put(M,tag+'侧门房 · 窗扇与门框',u,y,0,r,.004)
    M=Mesh()
    M.slab(rr(0,0,25.768,11.872,.721,8),-.17,.243,gray)
    for s in (-1,1):
        for i in range(12):
            for j in range(15):
                X=3.279+(i+.5)*.794;Y=(j-7)*.783
                if (8.14<X<12.331 and abs(Y)<1.81) or (5.89<X<7.527 and abs(Y)<2.81):continue
                M.box(s*X,Y,.07,.781,.772,.049,G('广场花岗岩 '+str((i*3+j*5)%6)))
        M.box(s*3.236,0,.07,.181,11.747,.072,stone)
        M.box(s*2.893,0,.085,.097,11.749,.009,ivory)
        for y in (-4.332,4.332):
            for x in [3.46,5.168]:
                M.lathe(s*x,y,[(.118,.139),(.217,.139),(.279,.088),(.783,.088),(.884,.074),(.909,.009)],deep,10)
                M.col(s*x,y,.738,.096,.053,honey,10)
    M.box(0,0,.069,6.39,11.79,.019,G('校道 · 铅灰'))
    for y in [-4.363,-1.504,1.355,4.214]:
        M.box(0,y,.088,.098,1.397,.009,ochre)
    M.slab([(-5.33,-11.23),(2.817,-11.23),(2.317,-5.88),(-5.33,-5.88)],.029,.056,cream)
    M.slab([(-5.39,-11.104),(1.184,-11.104),(3.199,-5.887),(-3.19,-5.887)],.082,.007,G('校道 · 铅灰'))
    for x in [-2.97,-2.156,-1.342,-.528,.286,1.10,1.914]:
        M.bar((x,-6.161,.094),(x-.782,-8.205,.094),.433,.008,ivory)
    put(M,'入口 · 花岗岩步道与路桩')
    M=Mesh()
    rng=random.Random(114)
    for s in (-1,1):
        u=s*7.024
        M.slab(rr(u,-4.381,2.694,1.235,.386),.118,.366,cream)
        M.slab(rr(u,-4.381,2.75,1.299,.386),.472,.099,ivory)
        M.slab(rr(u,-4.381,2.555,1.081,.286),.565,.085,G('花丛 · 叶片'))
        for j in range(154):
            v=u+rng.uniform(-1.122,1.122);y=-4.38+rng.uniform(-.417,.417);z=rng.uniform(.671,.876)
            M.orb(v,y,z,.161,.148,.117,G('绿篱 · 冬青'),6,4)
            M.orb(v,y,z+.108,.074,.075,.059,G('杜鹃 · '+str(rng.choice([0,1,2,2,4]))),7,4)
    put(M,'门前 · 对景花池')
    for o in sc.objects:
        x,y,z=o.location
        if '远景' in o.name and -99<y<-97.5 and -3.3<x<-1.73:
            o.location.x=-12.284;o.location.y=-94.775;o.scale*=.76
        if '远景' in o.name and -100.2<y<-99 and 5.63<x<6.25:
            o.location.x=11.969;o.location.y=-95.206;o.scale*=.85
        if '远景' in o.name and -81<y<-80 and 4.96<x<5.31:o.location.x=7.25
    spot=cam(c,'43  |  南门 · 碧瓦门楼',(0,-114.8,3.19),(0,-88.1,4.361),0,29.8)
    marker=sc.timeline_markers.new('南门 · 碧瓦门楼',frame=330);marker.camera=spot
    print(key,len(c.objects),sum(len(o.data.polygons) for o in c.objects if o.type=='MESH'))
    return c
