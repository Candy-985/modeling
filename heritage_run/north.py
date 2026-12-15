"""北区的方位及建筑组合参照本部入校路线图和 OpenStreetMap，尺寸及庭园细部为示意。
不使用贴图，保留原父子对象、所有相机与灯光动画。坐标对应 04 校区相机场景。
"""
from pathlib import Path
import json, random, math
from math import pi, sin, cos, sqrt
import bpy
from mathutils import Vector

def build(sc):
    root=Path(__file__).resolve().parent
    rng=random.Random(193410)
    guide={}
    col=bpy.data.collections.new('61  北区 · 哲生广场与教学生活区')
    sc.collection.children.link(col)
    terrain=[]; trees=[o for o in sc.objects if ' · 远景' in o.name and o.type=='MESH' and o.parent is None]
    original=list(sc.objects)
    def position(o):
        return o.matrix_world @ (sum((Vector(v) for v in o.bound_box),Vector())*.125)
    def move(src,after,xy,ang,sx,sy,sz=1,duplicate=False):
        old=sc.objects.get('晚 · '+src)
        if old is None:raise KeyError(src)
        if duplicate:
            ob=old.copy(); col.objects.link(ob)
            for item in old.children:
                sub=item.copy();sub.parent=ob;col.objects.link(sub)
        else: ob=old
        ob.location.x,ob.location.y=xy
        ob.rotation_euler.z=ang
        ob.scale=(sx,sy,sz)
        ob.name='晚 · '+after
        subs=list(ob.children)
        for sub in subs:
            if '细部' in sub.name:sub.name=ob.name+' · 建筑细部'
        if not duplicate: key=src.replace(' · ','')
        else: key=after
        guide[key]=[after,ob]
        return ob
    # The library sits south of these buildings. Keep the avenue between plaza and south wing unobstructed.
    move('膳堂与综合楼','哲生广场南楼',(-241,174),0,1.16,.87,1.04)
    move('膳堂与综合楼.001','一号食堂',(-169,275),pi/2,1.013,1.09,1.08)
    move('生活区 · 楼栋 01','生活区楼栋 01',(-143,174),pi/2,.89,.91)
    move('生活区 · 楼栋 02','学生餐厅东楼',(-132,225),pi/2,.91,.93,.87)
    move('生活区 · 楼栋 03','学生餐厅西楼',(-161.8,225),pi/2,.91,.96,.87)
    # The wing along the east flank of the plaza terminates at the lake.
    move('北区 · 临湖公寓','北区临湖公寓',(-249,293),0,.822,.87,1)
    move('北区临湖公寓','临湖公寓东翼',(-218,305),pi/2,.445,.81,1,True)
    # Courtyards on either side of the link to the pool. The braces are flush with the side walls.
    for i,(x,y,scale) in enumerate([(-346.2,173,.887),(-346.2,221,.887),(-346.2,284,.955),(-348,329,.935),(-348,367.5,.935)]):
        j=f'{i+1:02d}'
        lab=['西北学堂南楼','西北学堂北楼'][i] if i<2 else '西北区学生公寓 '+j
        wing=['西北学堂东廊','西北学堂西廊'][i] if i<2 else '西北区宿舍侧翼 '+j
        move('西北区 · 学生公寓 '+j,lab,(x,y),pi if i==0 else 0,scale,.94,.85 if i<2 else 1)
        if i<2:
            move('西北区 · 宿舍侧翼 '+j,wing,((-323.6 if i==0 else -368.9),197),pi/2 if i==0 else -pi/2,1.384,.784,.879)
        else:
            move('西北区 · 宿舍侧翼 '+j,wing,(x+23.6,y+15),pi/2,.764,.75)
    move('西北区学生公寓 03','西北区公寓连楼',(-305.4,330.5),pi/2,1.47,.73,.94,True)
    for i,(x,y,r) in enumerate([(-532,229,-.087),(-526,281,-.093),(-536,333,-.128),(-532,397,-.055),(-503,430,-.033)]):
        code=f'{i+1:02d}'
        move('北区 · 公寓 '+code,'北区公寓 '+code,(x,y),r,.94,.98)
    for i,(x,y,r) in enumerate([(-335.5,433,.1),(-305.5,435,.08),(-275.5,439,.06)]):
        suffix='' if not i else f'.{i:03d}'
        move('北山 · 教工宿舍'+suffix,f'北山教工宿舍 {i+1:02}',(x,y),pi/2+r,.965,.94)
    for i,(x,y,r) in enumerate([(21.5,226,-.115),(55.1,191,-.086),(67,221,-.09)]):
        suffix='' if not i else f'.{i:03d}'
        move('东区 · 浅色建筑组'+suffix,f'东区楼栋 {i+1:02}',(x,y),r,.916,.89,.916)
    bpy.context.view_layer.update()
    for name,(label,ob) in tuple(guide.items()):
        p=position(ob)
        bb=[ob.matrix_world@Vector(a) for a in ob.bound_box]
        terrain.append((min(q.x for q in bb),max(q.x for q in bb),min(q.y for q in bb),max(q.y for q in bb)))
        guide[name]=[label,round(p.x,2),round(p.y,2),round(p.z+ob.dimensions.z*.206,2)]
    for name in ('晚 · 映波 · 北区 · 心镜湖','石岸 · 北区 · 心镜湖'):
        q=sc.objects.get(name)
        if q:q.name=name.replace('心镜湖','心境湖')
    guide['心镜湖']=['心境湖',-226,349,.3]
    # The plaza remains open in its centre. Existing trees overlapping newly positioned wings are suppressed.
    terrain.extend([(-273,-219,194,264),(-371,-320,183,211),(-152,-142,204,244)])
    for o in original:
        if o.parent or not (o in trees or o.name.startswith(('校道 · 弧臂路灯','校道 · 夕灯'))):continue
        x,y=o.location[:2]
        if y<150:continue
        if any(l-1.0<x<r+1.0 and b-1.1<y<t+1.1 for l,r,b,t in terrain):
            o.hide_render=True; o.hide_viewport=True

    verts=[];faces=[]; slot=[];mats=[]
    def mat(name,hexstr,strength=0.):
        m=bpy.data.materials.new('哲生广场 · '+name);m.use_nodes=True
        val=[(v/255)**2.2 for v in bytes.fromhex(hexstr)]+[1.]
        m.diffuse_color=val
        s=next(s for s in m.node_tree.nodes if s.type=='BSDF_PRINCIPLED')
        s.inputs['Base Color'].default_value=val
        s.inputs['Roughness'].default_value=.72
        if strength:
            s.inputs['Emission Color'].default_value=val;s.inputs['Emission Strength'].default_value=strength
        mats.append(m);return len(mats)-1
    pave=mat('米黄细石','cebfaa',.085)
    alt=mat('米白细石','dbcebd',.08)
    red=mat('红陶细石','aa6a54',.043)
    grout=mat('灰石','84796a',.03)
    basalt=mat('芝麻青','484e4e')
    pale=mat('石座','d8d5c6')
    oak=mat('木条','934c32')
    hedge=mat('树篱','387446')
    turf=mat('草地','749657')
    iron=mat('灯杆','35484b')
    glow=mat('磨砂灯罩','ffd18e',4.9)
    brick=mat('赤陶廊柱','9f4c35',.03)
    def solid(x,y,rings,n,c,a=0,rx=1,ry=1):
        # rings are (radius, elevation)
        k=len(verts)
        for rr,z in rings:
            verts.extend([(x+rx*rr*cos(j*2*pi/n+a),y+ry*rr*sin(j*2*pi/n+a),z) for j in range(n)])
        faces.append(tuple(k+j for j in reversed(range(n))));slot.append(c)
        for i in range(len(rings)-1):
            q=k+i*n
            for j in range(n):
                j2=(j+1)%n
                faces.append((q+j,q+j2,q+j2+n,q+j+n));slot.append(c)
        faces.append(tuple(k+(len(rings)-1)*n+j for j in range(n)));slot.append(c)
    def box(x,y,w,h,z,d,c):
        solid(x,y,[(1,z),(1,z+d)],4,c,pi/4,w/sqrt(2),h/sqrt(2))
    def out(label):
        m=bpy.data.meshes.new(label);m.from_pydata(verts,[],faces);m.update()
        for mt in mats:m.materials.append(mt)
        m.polygons.foreach_set('material_index',slot)
        obj=bpy.data.objects.new(label,m);col.objects.link(obj)
        verts.clear();faces.clear();slot.clear()
        return obj
    def plant(x,y,sz=6,kind='小叶榕'):
        o=next((o for o in trees if kind in o.name and o.data),None)
        if o is None:return
        obj=o.copy();obj.name='北园 · '+kind;obj.hide_viewport=obj.hide_render=False
        col.objects.link(obj);obj.location=(x,y,.19);obj.rotation_euler.z=rng.random()*pi*2
        obj.scale*=sz/max(o.dimensions.z,.1)
    def light(x,y):
        solid(x,y,[(.21,.17),(.16,.53),(.079,.76),(.052,3.81)],9,iron)
        solid(x,y,[(.125,3.75),(.257,4.12),(.19,4.33)],9,glow)
        solid(x,y,[(.32,4.33),(.064,4.48)],9,iron)
        d=bpy.data.lights.new('北园 · 庭灯','POINT');d.energy=136;d.shadow_soft_size=.53;d.color=(1.,.69,.36)
        ob=bpy.data.objects.new('北园 · 庭灯',d);ob.location=(x,y,3.69);col.objects.link(ob)
    X,Y=-246,227
    box(X,Y,53,66,-.077,.266,grout)
    for i in range(17):
        for j in range(21):
            x=X+(i-8)*3; y=Y+(j-10)*3
            colr=red if i in (0,16) or j in (0,20) else (pave if (i//2+j//2)%2 else alt)
            box(x,y,2.965,2.965,.184,.038,colr)
    for s in (-1,1):
        for sign in (-1,1):
            x=X+s*20.9; y=Y+sign*18
            box(x,y,4.19,20,.21,.32,pale)
            box(x,y,3.8,19.55,.53,.106,hedge)
            for j in (-1,0,1):plant(x,y+j*7.28,6.7+rng.random()*1.45,'小叶榕')
            for j in (-1,1):
                for l in range(5):box(x-s*(2.4+l*.131),y+j*4.5,.112,3.22,.696,.08,oak)
                for l in (-1,1):box(x-s*2.67,y+j*4.5+l*1.32,.6,.144,.22,.5,iron)
        for j in [-27.67,-6.82,6.82,27.67]:light(X+16.94*s,Y+j)
        for k in range(4):box(X,Y+s*(31.84+k*.36),12,.4,.018,.21-.048*k,pale)
    for dx,dy,w,h in [(-282,227,19.6,5.5),(-214,227,11,5.5),(-255,193,6.9,5.3),(-246,270,6.2,21.3)]:
        box(dx,dy,w,h,-.07,.23,pave)
    out('哲生广场 · 石铺与树池')
    guide['哲生广场']=['哲生广场',X,Y,.25]
    # Courtyard, garden and side walks
    box(-346,197,37,27,-.06,.229,grout)
    for i in range(4):
        for j in range(2):
            x=-346+(i-1.5)*7.1;y=197+(j-.5)*11
            box(x,y,6.81,9,.15,.21,turf if i not in (1,2) else pave)
            if i in (0,3):plant(x,y,7.25,'凤凰木')
    for x,y in [(-359,197),(-333,197)]:light(x,y)
    box(-241,157,63,11,-.066,.222,red)
    box(-146.5,224,54,45,-.06,.165,grout)
    box(-146.5,224,6,52,.101,.04,pave)
    for s in [-1,1]:
        for y in [207,224,239]:
            plant(-146.5+3.82*s,y,6.2,'黄槐')
    # Arcade at the dining courtyard
    for y in [212.2,236.7]:
        box(-146.6,y,11,4.3,.14,.17,pale)
        for s in (-1,1):
            for i in range(4):
                x=-151.4+i*3.2
                box(x,y+s*1.75,.42,.42,.31,3.52,brick)
                box(x,y+s*1.75,.51,.51,.24,.63,grout)
                box(x,y+s*1.75,.5,.5,3.61,.25,pale)
        box(-146.6,y,11.5,4.64,3.8,.31,pale)
        box(-146.6,y,11.56,4.72,4.11,.15,basalt)
    for i in range(6):
        plant(-204.4,201+i*9.65,8.14,'香樟')
    # Paved link at the foothill, below the three low-rise eastern blocks.
    box(55.3,207,53,5.02,-.061,.216,pave)
    for i in range(5):
        x=31.7+i*11.54;plant(x,211,6.26,'榕荫')
        if not i%2:light(x,204.74)
    out('北区 · 学堂天井与餐厅连廊')
    bpy.context.view_layer.update()
    (root/'north_points.json').write_text(json.dumps(guide,ensure_ascii=False,indent=2),encoding='utf8')
    print('北区新增集合',len(col.objects),'位置信息',len(guide))
    return col
