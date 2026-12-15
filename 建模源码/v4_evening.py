"""An independent lit campus. Windows share original meshes, with colour selected by bay and floor."""
from pathlib import Path
exec(Path(__file__).with_name('v3_dusk.py').read_text(encoding='utf8'),globals())
day=next(s for s in bpy.data.scenes if s.name.startswith('02  '))
oldnight=next(s for s in bpy.data.scenes if s.name.startswith('03  '))
def windows():
    mat1,b=em('教学楼 · 自习灯','FFE2A7',1,'234362',.212)
    nt=mat1.node_tree
    N,L,F,R=shader(nt)
    coord=N('TexCoord',-2092,183)
    sep=N('SeparateXYZ',-1845,179)
    L(coord,'Object',sep,0)
    floor=F('DIVIDE',sep,2,3.55,-1577,308)
    level=F('FLOOR',floor,0,0,-1394,306)
    # Corner attributes are constant across the window, with a continuous vertical falloff.
    tag=N('Attribute',-1504,75,'窗格常量')
    tag.attribute_name='bay_id'
    info=N('ObjectInfo',-1374,-166)
    vec=N('CombineXYZ',-1117,215)
    L(tag,'Fac',vec,0);L(level,0,vec,1);L(info,'Location',vec,2)
    rng=N('TexWhiteNoise',-899,227,'逐间点灯')
    L(vec,0,rng,0)
    r=R(-552,216,[(0,(.003,.007,.016)),(.285,(.025,.048,.085)),(.289,(.79,.318,.074)),(.571,(1,.67,.342)),(.575,(.357,.467,.554)),(.718,(.75,.825,.885)),(.723,(.261,.096,.046)),(1,(.83,.493,.229))],'暖灯与天光')
    L(rng,0,r,0);L(r,0,b,'Emission Color')
    fraction=F('FRACT',floor,0,0,-1148,581)
    rise=F('MULTIPLY',fraction,0,1.86,-880,581)
    amt=F('ADD',rise,0,.47,-570,581)
    L(amt,0,b,'Emission Strength')
    b.inputs['Metallic'].default_value=.216
    return mat1
def lightmats():
    room=windows()
    a={k:room for k in ['新校 · 湖光','新校细部 · 高窗','新校细部 · 玻璃','运动区 · 茶灰窗玻璃','玻璃 · 映天','艺术馆 · 映天']}
    a['校园灯 · 暖光玻璃']=em('校园 · 路灯灯罩','FFC166',12.43)[0]
    a['背景 · 暖灰']=mat('夜 · 蓝黑展台','163655',.862)
    a['泳池 · 日光水纹']=em('泳池 · 水底蓝光','2BB4D0',.535,'218BB0',.184)[0]
    a['新校细部 · 黄铜']=em('廊间铜灯','FFCA71',.367)[0]
    a['孔雀绿 · 正脊']=em('屋脊 · 松石','6AA995',.074,'11675A')[0]
    a['运动区 · 赭金檐枋']=em('檐下金边','FFB349',.237,'B5762E')[0]
    a['艺术馆 · 素白']=em('檐头轮廓','FFDB90',.49,'F8F4E0')[0]
    for i in range(5):
        m,b=em('玻璃弧幕 '+str(i),['436D91','4A708B','415D7F','477790','306783'][i],.337,'295973',.142)
        b.inputs['Metallic'].default_value=.44
        a['馆前弧幕 · '+str(i)]=m
    a['馆前弧幕 · 楣板']=em('艺术馆灯带','FFDD9F',1.429,'FFEABB')[0]
    a['五湖 · 天光水色']=G('五湖 · 天光水色').copy()
    a['五湖 · 天光水色'].name='夜 · 碧波'
    b=next(n for n in a['五湖 · 天光水色'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Metallic'].default_value=.256;b.inputs['Roughness'].default_value=.151
    a['匾书 · 贴金']=em('南门题字','DD7B1A',.048,'924009')[0]
    hall,b=em('天象馆 · 琥珀玻璃','FFCF8E',1,'273D4D',.261)
    N,L,F,R=shader(hall.node_tree)
    geo=N('NewGeometry',-1240,244)
    wave=N('TexNoise',-940,180);wave.inputs['Scale'].default_value=.209;wave.inputs['Detail'].default_value=1.94
    L(geo,'Position',wave,0)
    warmth=R(-558,195,[(.21,(.087,.055,.064)),(.407,(.29,.136,.054)),(.627,(.989,.547,.209)),(.8,(1.459,.931,.504))],'暖光')
    L(wave,0,warmth,0);L(warmth,0,b,'Emission Color')
    a['运动区 · 茶灰窗玻璃']=hall
    a['星穹 · 金砂']=em('星盘铜线','FFC865',.89,'DF9C46')[0]
    a['星穹 · 鎏金']=em('宝顶珠','FFD67B',.69,'DDA336')[0]
    return a
def prepare(mesh,mapping):
    if mesh.attributes.get('bay_id'):return
    found={i for i,m in enumerate(mesh.materials) if m and m.name in mapping and mapping[m.name].name.startswith('夜 · 教学楼')}
    if not found:return
    a=mesh.attributes.new('bay_id','FLOAT','FACE')
    vals=[0.]*len(mesh.polygons)
    for p in mesh.polygons:
        if p.material_index in found:
            v=p.center
            vals[p.index]=round(v.x*1.1)+73*round(v.y*1.1)
    a.data.foreach_set('value',vals)
    mesh.update()
def linked(sc):
    m=lightmats()
    flood=em('田径场 · 塔灯','DFEFFF',13.1,'EEEEEE')[0]
    lit=em('萧友梅 · 题字','FFE8B9',1.595,'EAC770')[0]
    sc.collection.children.link(bpy.data.collections['33  暮色 · 纪念建筑群'])
    sc.collection.children.link(bpy.data.collections['36  暮色 · 建筑照明'])
    group_root=group('51  夜校 · 建筑与景观',sc.collection)
    lookup={}
    def traverse(src,c):
        for o in src.objects:
            if o.type!='MESH' or o.hide_render:continue
            changes={}
            for j,slot in enumerate(o.material_slots):
                original=slot.material
                if not original:continue
                nm=original.name
                if nm in m and m[nm]!=original:changes[j]=m[nm]
                if '四角照明塔' in o.name and nm=='运动区 · 球场白线':changes[j]=flood
                if '曲面馆名' in o.name:changes[j]=lit
                if o.name.startswith('南门 · ') and nm=='新校 · 湖光':changes[j]=m['运动区 · 茶灰窗玻璃']
            if changes or o.parent:
                q=o.copy();lookup[o]=q;q.name='晚 · '+o.name
                prepare(o.data,m)
                for i,ma in changes.items():
                    slot=q.material_slots[i];slot.link='OBJECT';slot.material=ma
                c.objects.link(q)
            else:c.objects.link(o)
        for child in src.children:
            traverse(child,group('晚 · '+child.name,c))
    for src in day.collection.children:
        if src.name.startswith(('01  ','16  ','28  ','45  ')):continue
        if src.name.startswith('15  '):group_root.children.link(src)
        else:traverse(src,group('晚 · '+src.name,group_root))
    for o,ob in lookup.items():
        if o.parent in lookup:ob.parent=lookup[o.parent]
    print('夜间材质',len(lookup))
def campuslights(sc):
    c=group('52  校园 · 夜间照明',sc.collection)
    amber=(1,.473,.146)
    warm=(1,.629,.276)
    blue=(.395,.721,1.)
    def place(name,pos,watts,r,tint,aim=None):
        d=bpy.data.lights.new(name,'AREA' if aim else 'POINT')
        d.energy=watts;d.color=tint
        if aim:
            d.shape='DISK';d.size=r
        else:d.shadow_soft_size=r
        o=bpy.data.objects.new(name,d);c.objects.link(o);o.location=pos
        if aim:o.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    for o in day.objects:
        if o.name.startswith('校道 · 弧臂路灯'):
            pt=o.matrix_world@Vector((1.41,0,4.857))
            place('校道 · 夕灯',pt,388,1.21,warm,pt-Vector((0,0,5)))
        if o.name.startswith('十字桥 · 八角栏灯'):
            place('桥头 · 暖灯',o.location+Vector((0,0,.33)),84,.452,amber)
    for i in [-1,1]:
        for j in [-1,1]:
            x,y=-52+48.5*i,-198.5+60*j
            place('夜训 · 高杆照明',(x-i*1.62,y,17.85),6860,5.91,(.816,.916,1),(-52+i*11,-198.5+j*36,0))
        for j in range(6):
            y=-199+(j-2.5)*19.4
            if i>0:place('看台 · 顶灯',(-110.17,y,9.17),623,4.71,warm,(-115,y,4))
        for y in [-176,-160]:
            place('南湖 · 檐灯',(-151.81+17.93*i,y,4.402),143,2.6,amber)
        place('南门 · 迎宾光',(i*4.87,-93.764,4.45),217,3.72,warm,(i*4.685,-90.336,5))
        place('南门 · 廊灯',(i*3.65,-88,5.09),145,1.132,amber)
        for x in [-325,-340,-355,-370]:
            place('体育馆 · 洗墙灯',(x,-50+i*21.42,1.139),83,1.32,amber,(x,-50+i*19.2,7))
    for i in range(18):
        t=2*pi*i/18
        x,y=cos(t),sin(t)
        place('天象馆 · 台阶投光',(-88+x*16.58,-61+y*16.58,.64),61,1.19,warm,(-88+x*12.295,-61+y*12.295,6.8))
        if i%2==0:place('天象馆 · 瓦顶反光',(-88+16*x,-61+16*y,16.31),147,2.8,blue,(-88+9*x,-61+9*y,18.8))
    for i in range(15):
        t=i*pi*2/15;x=cos(t);y=sin(t)
        place('艺术馆 · 檐下',(-151.81+x*18.38,-166+y*27.35,2.67),146,.852,warm,(-151.81+x*16.66,-166+y*25,2.019))
    for o in day.objects:
        if ' · 内庭' in o.name and o.name.endswith(' · 内庭'):
            place('校园 · 庭院',o.location+Vector((1,0,6.57)),268,3,warm)
        if o.name.startswith(('湖亭 · 湾岸','山顶 · 亭','西园 · 湖亭','丹心亭','北园 · 休憩亭')):
            place('花园 · 亭下',o.location+Vector((0,0,3.82)),324,.879,warm)
        if o.name.endswith(' · 建筑细部') and o.parent:
            place('楼前 · 门廊灯',o.matrix_world@Vector((0,-o.parent.dimensions.y*.5-.28,2.57)),86,.706,amber)
    place('星盘 · 地景光',(-88,-86.2,6.5),275,4.46,(.587,.801,1),(-88,-84,0))
    place('天象馆 · 金字',(-88,-81.1,7.17),90,3.2,warm,(-88,-76.5,5.9))
    for x in [-26,-56]:
        for y in [-39,-73]:place('球场 · 夜练',(x,y,13.271),1226,5.46,(.759,.882,1),(x,y,0))
    for p in [(-43,-198,33),(-62,-198,36)]:
        place('跑道 · 天光',p,3275,19,(.67,.78,.94),(-52,-198,0))
    for x,y,L in [(-218,-248,8),(-279,-246,8),(-345,-161,8),(-205,-89,5)]:
        for side in (-1,1):
            place('内庭 · 树影',(x+side*L-1.86,y+side*L*.69,.881),61,1.02,warm,(x+side*L,y+side*L*.69,4.11))
    print('校园照明',len(c.all_objects))
def cameras(sc):
    C=group('53  校园 · 暮色相机',sc.collection)
    for f,day_f,label in [(1,1,'翠亨 · 华灯初上'),(30,240,'清荷映灯'),(60,360,'桥上 · 向晚'),(90,90,'天象馆 · 夜色'),(120,480,'田径场与旧址'),(150,420,'晚自习 · 学堂'),(180,180,'十字桥 · 浮光'),(210,120,'灯下 · 西看台'),(240,60,'湖岸 · 晚读')]:
        source=next(m.camera for m in day.timeline_markers if m.frame==day_f)
        o=source.copy();o.name='暮色  |  '+label;C.objects.link(o)
        t=sc.timeline_markers.new(label,frame=f);t.camera=o
        if f==1:sc.camera=o
    sc.frame_set(1)
    for f,source_f,title in [(270,270,'天象馆 · 星图'),(300,300,'球场之夜'),(330,330,'南门 · 灯火')]:
        cam0=next(m.camera for m in day.timeline_markers if m.frame==source_f)
        ob=cam0.copy();ob.name='暮色  |  '+title;C.objects.link(ob)
        mk=sc.timeline_markers.new(title,frame=f);mk.camera=ob
    sc.frame_end=355
def build():
    name='04  |  全校 · 华灯初上'
    assert name not in bpy.data.scenes
    sc=bpy.data.scenes.new(name)
    sc.unit_settings.system='METRIC'
    config(sc)
    sc.world=oldnight.world.copy()
    sc.world.name='入夜 · 湖上晚霞'
    nt=sc.world.node_tree
    sky=next(n for n in nt.nodes if n.type=='BACKGROUND' and n.inputs[0].is_linked)
    ray=next(n for n in nt.nodes if n.type=='LIGHT_PATH')
    # Reduce moonlit hot spots in water viewed from the south.
    F=shader(nt)[2]
    a=F('MULTIPLY',ray,'Is Glossy Ray',-.51,-73,-458)
    b=F('ADD',a,0,1.037,141,-458)
    nt.links.new(b.outputs[0],sky.inputs[1])
    glow(sc)
    sc.render.resolution_x=2400;sc.render.resolution_y=1590
    sc.render.filepath='//漫游版预览/夜校'
    sc.view_settings.exposure=.166
    sc.cycles.samples=40;sc.cycles.preview_samples=10;sc.cycles.use_preview_denoising=True
    linked(sc);campuslights(sc);cameras(sc)
    bpy.context.window.scene=sc;sc.frame_set(1)
    print(sc.name,len(sc.objects))
