"""Palm courts, classroom facades and the ten-lane pool."""
from pathlib import Path
exec(Path(__file__).with_name('v4_lanes.py').read_text(encoding='utf8'),globals())
def gardens(c):
    T=bpy.data.objects
    species=[T['凤凰木 · 9634'],T['榕树 · 24892'],T['凤凰木 · 20787']]
    low=[T['岭南 · 修剪灌丛 '+str(i)] for i in range(3)]
    seat=T['庭园 · 铸铁木条长椅']
    stone2=new('内庭 · 石英砂铺面','C0AB8D')
    for index,o in enumerate([o for o in sc.objects if o.name.endswith(' · 内庭')]):
        W=o.dimensions.x-10;D=o.dimensions.y-13
        M=Mesh();Q=Mesh();tag=o.name.split(' · 内庭')[0]
        for s in (-1,1):
            for x,y,a in [(W*.5*s,0,pi/2),(0,D*.5*s,0)]:
                l=W if not a else D
                for i in range(3):
                    h=.17*(i+1);q=(2-i)*.39+.19
                    dx=3.821-(i*.163);dy=.413
                    M.box(x+s*q*bool(a),y+s*q*(not a),.09,dy if a else dx,dx if a else dy,h,cream)
            x=W*.266*s
            y=D*.249*(1 if s>0 else -1)
            t=species[(index+(s>0))%3]
            crown=t.copy();crown.name=tag+' · 庭荫';c.objects.link(crown)
            crown.location=o.location+Vector((x,y,.558))
            crown.rotation_euler.z=R.random()*2*pi
            crown.scale*=min((W*.328)/t.dimensions.x,(D*.49)/t.dimensions.y,.941)
            for j in range(15):
                a=j*2*pi/15;aa=a+.381
                M.slab([polar(x,y,r,u) for r,u in [(1.22,a),(1.597,a),(1.597,aa),(1.22,aa)]],.549,.172,stone if j%2==0 else cream)
            for i in range(5):
                theta=2*pi*i/5
                xx=x+1.971*cos(theta);yy=y+1.84*sin(theta)
                b=clone(low[i%3],tag+' · 杜鹃绿篱',c,o.location+Vector((xx,yy,.543)),theta,R.uniform(.398,.63))
            for k in (-1,1):
                p=o.location+Vector((s*W*.346,k*1.62,.623))
                b=clone(seat,tag+' · 休息椅',c,p,pi/2*s)
            for j in (-1,1):
                for H in range(max(1,round(W*.19))):
                    xx=1.91+H*(W*.5-2.4)/max(1,round(W*.19))
                    yy=D*.5-.418
                    if j!=s and H%2:continue
                    clone(low[H%3],tag+' · 矮篱',c,o.location+Vector((s*xx,j*yy,.53)),s*H*2.39,.363)
        M.box(0,0,.531,W,3.154,.086,stone2);M.box(0,0,.532,3.16,D,.087,stone2)
        for sign in (-1,1):
            for i in range(1,round(W/2.4)):
                Q.box(i*1.176*sign,0,.618,.025,3.132,.004,shadow)
            for i in range(1,round(D/2.4)):
                Q.box(0,i*1.176*sign,.619,3.132,.025,.005,shadow)
            M.box(0,1.578*sign,.615,W,.122,.039,cream)
            M.box(1.578*sign,0,.616,.122,D,.039,cream)
        M.col(0,0,.614,3.163,.058,cream,48)
        M.col(0,0,.671,2.88,.013,gray,48)
        M.col(0,0,.683,2.71,.012,ivory,48)
        for i in range(16):
            t=i*pi/8
            rad=2.54 if i%2==0 else 1.65
            M.slab([polar(0,0,r,a+t) for r,a in [(.184,0),(.823,-.176),(rad,0),(.823,.176)]],.691,.012,iron if i%2 else brass)
        M.col(0,0,.696,.451,.019,brass,26)
        M.col(0,0,.715,.375,.008,gray,26)
        M.put(tag+' · 分缝步道与罗盘拼花',c,o.location)
        Q.put(tag+' · 石板勾缝',c,o.location)
def bricks(m):
    nt=m.node_tree;nodes=nt.nodes
    if any(t.type=='TEX_BRICK' for t in nodes):return
    def node(t,x,y):
        n=nodes.new('ShaderNode'+t);n.location=(x,y);return n
    def link(n,k,r,j):nt.links.new(n.outputs[k],r.inputs[j])
    surf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    surf.location=(651,201);next(n for n in nodes if n.type=='OUTPUT_MATERIAL').location=(960,197)
    coord=node('TexCoord',-1150,737)
    xyz=node('SeparateXYZ',-941,724);link(coord,'Object',xyz,0)
    axis=node('Math',-733,717);axis.operation='ADD';link(xyz,0,axis,0);link(xyz,1,axis,1)
    comb=node('CombineXYZ',-523,725);link(axis,0,comb,0);link(xyz,2,comb,1)
    br=node('TexBrick',-293,704);link(comb,0,br,0)
    for key,val in [('Color1',(.633,.155,.073,1)),('Color2',(.32,.061,.038,1)),('Mortar',(.683,.36,.226,1)),('Scale',1.),('Mortar Size',.0037),('Mortar Smooth',.004),('Brick Width',.31),('Row Height',.138)]:
        br.inputs[key].default_value=val
    mix=node('MixRGB',154,547);mix.inputs[0].default_value=.742
    link(surf.inputs['Base Color'].links[0].from_node,0,mix,1);link(br,0,mix,2);link(mix,0,surf,'Base Color')
    bump=node('Bump',308,-193);bump.invert=True
    bump.inputs['Strength'].default_value=.252;bump.inputs['Distance'].default_value=.006
    link(surf.inputs['Normal'].links[0].from_node,0,bump,'Normal');link(br,1,bump,'Height')
    link(bump,0,surf,'Normal')
def pool(c):
    op=sc.objects['游泳池 · 十泳道'];op.hide_render=True;op.hide_viewport=True
    blue=new('泳道 · 赛蓝','1665BE',.45)
    chalk=new('泳道 · 瓷白','F0EDDA')
    deepblue=new('泳池 · 深蓝线','156583',.34)
    water=new('泳池 · 日光水纹','35BBD0',.189,.113)
    nt=water.node_tree;surf=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    g=nt.nodes.new('ShaderNodeNewGeometry');g.location=(-933,103)
    n=nt.nodes.new('ShaderNodeTexNoise');n.location=(-698,134);nt.links.new(g.outputs['Position'],n.inputs[0])
    n.inputs['Scale'].default_value=2.113;n.inputs['Detail'].default_value=4.6
    r=nt.nodes.new('ShaderNodeValToRGB');r.location=(-417,184)
    for e,p,col in zip(r.color_ramp.elements,[.277,.717],['167FAD','70DDE5']):
        e.position=p;e.color=rgb(col)
    nt.links.new(n.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],surf.inputs['Base Color'])
    b=nt.nodes.new('ShaderNodeBump');b.location=(-315,-92)
    b.inputs['Strength'].default_value=.32;b.inputs['Distance'].default_value=.071
    nt.links.new(n.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],surf.inputs['Normal'])
    B=Mesh()
    B.box(0,0,-.112,37,59,.475,cream)
    for i in range(-17,19):B.box(i,0,.361,.033,59,.009,stone)
    for i in range(-29,30):B.box(0,i,.36,37,.026,.012,stone)
    B.box(0,0,.342,25.24,50.288,.086,water)
    for s in (-1,1):
        B.box(0,25.23*s,.356,25.954,.397,.171,chalk)
        B.box(s*12.787,0,.349,.369,50.34,.177,chalk)
        for y in [-19,19]:
            x=s*12.683
            for t in (-1,1):
                yy=y+t*.411
                B.tube([(x+s*.472,yy,.49),(x+s*.472,yy,1.14),(x+s*.344,yy,1.291),(x-s*.266,yy,1.291),(x-s*.548,yy,1.071),(x-s*.548,yy,.419)],.048,alum,7)
            for z in [.56,.872]:B.box(x-.551*s,y,z,.144,.856,.041,alum)
        for i in range(10):
            x=(i-4.5)*2.5
            B.box(x,s*25.81,.362,.563,.554,.469,alum)
            B.box(x,s*25.734,.831,.908,.91,.105,ivory)
            B.box(x,s*25.734,.936,.886,.884,.036,blue)
            B.box(x,s*23.194,.428,1.198,.18,.005,deepblue)
            B.box(x,s*12.241,.428,.142,21.95,.004,deepblue)
        for x in [-13.247,13.247]:B.col(x,s*20,.358,.055,3.93,alum,8)
        B.bar((-13.247,s*20,4.083),(13.247,s*20,4.083),.047,.042,alum)
        for j in range(42):
            x=(j-20.5)*.616
            B.face([(x-.279,s*20,4.07),(x,s*20,3.621),(x+.279,s*20,4.07)],blue if j%2 else chalk)
    B.box(-16.28,0,.36,4.321,55,2.59,G('新校 · 赤陶砖'))
    B.box(-16.28,0,2.931,5.55,56,.284,ivory)
    for j in range(11):
        y=j*4.89-24.45
        B.box(-14.096,y,.352,.093,4.538,2.54,G('新校 · 湖光'))
        B.box(-13.999,y,.362,.115,.104,2.587,cream)
        B.box(-13.995,y,2.244,.141,4.624,.088,cream)
    B.put('游泳池 · 出发台与仰泳旗',c,op.location)
    B=Mesh()
    for i in range(11):
        x=(i-5)*2.5
        for j in range(125):
            y=(j-62)*.4;m=coral if abs(y)>20 else (buff if i in (4,5,6) else (blue if i in (2,3,7,8) else deep))
            if j%5==0 and abs(y)<20:m=chalk
            B.tube([(x,y-.197,.456),(x,y+.197,.456)],.085,m,7)
    B.put('游泳池 · 十泳道分色浮标',c,op.location)
def build():
    c=group('46  学堂 · 花园及泳池',sc.collection)
    gardens(c);bricks(G('新校 · 赤陶砖'));pool(c)
    views=bpy.data.collections['45  漫游 · 步行机位']
    shot(views,420,'四合院 · 凤凰花开',(-228.8,-257.6,3.23),(-216,-233.9,6.62),22.6)
    shot(views,450,'十泳道 · 露天泳池',(-310,13.5,39.81),(-348.92,64,1.15),35.35)
    print(c.name,len(c.all_objects))
