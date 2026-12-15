"""A second lighting rig with shared architectural mesh data and object material overrides."""
from pathlib import Path
exec(Path(__file__).with_name('v3_lamps.py').read_text(encoding='utf8'),globals())
exec(Path(__file__).with_name('stage.py').read_text(encoding='utf8'),globals())
def shader(nt):
    def N(t,x,y,label=''):
        n=nt.nodes.new('ShaderNode'+t)
        n.location=(x,y)
        n.label=label
        return n
    def wire(a,k,b,j):
        nt.links.new(a.outputs[k],b.inputs[j])
    def mathnode(op,a,k,v,x,y):
        n=N('Math',x,y);n.operation=op
        wire(a,k,n,0)
        if isinstance(v,tuple):wire(v[0],v[1],n,1)
        else:n.inputs[1].default_value=v
        return n
    def gradient(x,y,ns,tag):
        n=N('ValToRGB',x,y,tag)
        ramp=n.color_ramp
        for i,(t,col) in enumerate(ns):
            e=ramp.elements[i] if i<2 else ramp.elements.new(t)
            e.position=t;e.color=rgb(col) if type(col)==str else tuple(col)+(1,)
        return n
    return N,wire,mathnode,gradient
def sky(sc):
    world=bpy.data.worlds.new('蓝调时分 · 暮霞与高云')
    world.use_nodes=True;sc.world=world
    nt=world.node_tree
    N,L,F,R=shader(nt)
    out=next(n for n in nt.nodes if n.type=='OUTPUT_WORLD')
    out.location=(1100,30)
    amb=next(n for n in nt.nodes if n.type=='BACKGROUND')
    amb.location=(577,135)
    amb.inputs[0].default_value=(.101,.187,.387,1)
    amb.inputs[1].default_value=.86
    geo=N('NewGeometry',-1650,80)
    sep=N('SeparateXYZ',-1430,120)
    L(geo,'Incoming',sep,0)
    elev=F('MULTIPLY',sep,2,-1.52,-1170,256)
    p=N('VectorMath',-1277,-254);p.operation='MULTIPLY'
    p.inputs[1].default_value=(1.55,1.6,8.8)
    L(geo,'Incoming',p,0)
    noise=N('TexNoise',-1057,-255,'碎云')
    for k,v in [('Scale',3.1),('Roughness',.59),('Detail',7),('Distortion',.185)]:noise.inputs[k].default_value=v
    L(p,0,noise,0)
    offset=F('SUBTRACT',noise,0,.52,-827,-77)
    fg=F('MULTIPLY',offset,0,.326,-640,-74)
    height=F('ADD',elev,0,(fg,0),-440,172)
    ramp=R(-199,158,[(0,'FCAC76'),(.251,'FFB38A'),(.318,'DF9291'),(.423,'80709B'),(.563,'335585'),(.81,'143266'),(1,'102448')],'晚霞色阶')
    L(height,0,ramp,0)
    vis=N('Background',280,0)
    L(ramp,0,vis,0)
    vis.inputs[1].default_value=1.02
    path=N('LightPath',251,453)
    mask=F('MAXIMUM',path,'Is Camera Ray',(path,'Is Glossy Ray'),569,468)
    mix=N('MixShader',846,0)
    L(mask,0,mix,0);L(amb,0,mix,1);L(vis,0,mix,2);L(mix,0,out,0)
def em(name,col,power,base='F6BA71',rough=.435):
    m=mat('夜 · '+name,base,rough)
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Emission Color'].default_value=rgb(col)
    b.inputs['Emission Strength'].default_value=power
    return m,b
def overrides():
    glass,b=em('窗内灯火','FFDDA4',1,'624634',.22)
    N,L,F,R=shader(glass.node_tree)
    uv=N('Attribute',-1612,340,'每扇开口单独展开');uv.attribute_name='glazed_uv'
    sep=N('SeparateXYZ',-1382,277);L(uv,'Vector',sep,0)
    info=N('ObjectInfo',-1406,-9)
    seed=F('ADD',sep,2,(info,'Random'),-1110,12)
    wseed=F('FRACT',seed,0,0,-896,18)
    tone=R(-609,-64,[(0,(.004,.009,.02)),(.19,(.011,.024,.054)),(.194,(.31,.135,.047)),(.334,(.87,.495,.251)),(.338,(.20,.254,.288)),(.431,(.49,.53,.558)),(.435,(.98,.55,.235)),(.791,(.565,.259,.091)),(.795,(.218,.083,.029)),(1,(.85,.561,.271))],'冷窗与暖窗')
    L(wseed,0,tone,0);L(tone,0,b,'Emission Color')
    noise=N('TexNoise',-1029,-427,'纱帘投影')
    L(uv,0,noise,'Vector');noise.inputs['Scale'].default_value=3.8;noise.inputs['Detail'].default_value=2.1
    a=F('MULTIPLY',noise,0,1.32,-740,-421)
    high=F('MULTIPLY',sep,1,1.85,-830,393)
    intensity=F('ADD',high,0,(a,0),-564,426)
    v=F('MULTIPLY',intensity,0,.951,-320,432)
    L(v,0,b,'Emission Strength')
    b.inputs['Metallic'].default_value=.31
    lantern,b=em('朱纱宫灯','FF5618',2.7,'CA2817')
    N,L,F,R=shader(lantern.node_tree)
    facing=N('LayerWeight',-708,140)
    soft=R(-423,76,[(0,'FF5D23'),(.402,'F42507'),(1,'A00B04')],'绢纱透光')
    L(facing,'Facing',soft,0);L(soft,0,b,'Emission Color')
    mapping={'灯器 · 羊脂乳白':em('乳玉灯罩','FFC068',6.45)[0],
        '宫灯 · 朱砂':lantern,'玻璃 · 映天':glass,'匾书 · 贴金':em('匾书金箔','E47509',.039,'94410A',.47)[0]}
    for m in list(bpy.data.materials):
        if m.name.startswith('广场花岗岩 '):
            work=m.copy();mapping[m.name]=work
            work.name='夜 · '+m.name
            b=next(n for n in work.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            b.inputs['Coat Weight'].default_value=.69
            b.inputs['Coat Roughness'].default_value=.154
            b.inputs['Roughness'].default_value=.353
            N,L,F,R=shader(work.node_tree)
            geo=N('NewGeometry',-1140,599)
            n=N('TexNoise',-873,660,'石面反射');L(geo,'Position',n,'Vector')
            n.inputs['Scale'].default_value=.42;n.inputs['Detail'].default_value=6
            br=F('SUBTRACT',n,0,.265,-540,615)
            br.use_clamp=True
            L(br,0,b,'Coat Roughness')
        if m.name.startswith('旧址窗帘'):
            work=m.copy();mapping[m.name]=work
            work.name='夜 · '+m.name
            b=next(n for n in work.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            b.inputs['Emission Color'].default_value=rgb('FFC076')
            b.inputs['Emission Strength'].default_value=.093
    return mapping
def duplicate(root):
    mapping=overrides()
    originals=old()
    lookup={}
    def copytree(c,dst):
        for o in c.objects:
            if o in lookup:newob=lookup[o]
            else:
                newob=o.copy();newob.name='暮 · '+o.name;lookup[o]=newob
                for slot in newob.material_slots:
                    if slot.material and slot.material.name in mapping:
                        newmat=mapping[slot.material.name]
                        slot.link='OBJECT';slot.material=newmat
            dst.objects.link(newob)
        for sub in c.children:copytree(sub,group('暮 · '+sub.name,dst))
    copytree(originals,root)
    for o,ob in lookup.items():
        if o.parent in lookup:ob.parent=lookup[o.parent]
    print('共享建筑网格',len(lookup))
def glow(sc):
    nt=bpy.data.node_groups.new('映晕 · 柔光','CompositorNodeTree')
    nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    sc.compositing_node_group=nt
    rl=nt.nodes.new('CompositorNodeRLayers');rl.scene=sc;rl.location=(-333,1)
    g=nt.nodes.new('CompositorNodeGlare');g.location=(0,0)
    g.inputs['Type'].default_value='Fog Glow'
    for k,v in [('Threshold',1.24),('Smoothness',.22),('Size',.44),('Strength',.27)]:g.inputs[k].default_value=v
    out=nt.nodes.new('NodeGroupOutput');out.location=(372,0)
    nt.links.new(rl.outputs['Image'],g.inputs['Image'])
    nt.links.new(g.outputs['Image'],out.inputs[0])
def fixtures(sc):
    stage=group('36  暮色 · 建筑照明',sc.collection)
    main=group('36a  门楼与广场',stage)
    front=group('36b  中庭与两廊',stage)
    back=group('36c  逸仙堂',stage)
    cool=(.336,.571,1);apricot=(1,.459,.178);golden=(1,.632,.29)
    def light(c,name,kind,pos,pow,size,tint=apricot,at=None):
        d=bpy.data.lights.new(name,kind);d.energy=pow;d.color=tint
        if kind=='AREA':
            d.shape='RECTANGLE';d.size=size[0];d.size_y=size[1]
        elif kind=='SUN':d.angle=radians(12)
        else:d.shadow_soft_size=size
        o=bpy.data.objects.new(name,d);c.objects.link(o);o.location=pos
        if at:o.rotation_euler=(Vector(at)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        return o
    def area(c,label,src,aim,p,w=1,d=.26,col=apricot):
        return light(c,label,'AREA',src,p,(w,d),col,aim)
    def bulb(c,label,pos,p,r,col=apricot):
        return light(c,label,'POINT',pos,p,r,col)
    light(stage,'暮云 · 天顶','SUN',(-66,83,66),.68,0,cool,(0,0,0))
    light(stage,'霞光 · 西照','SUN',(-87,-38,49),.473,0,(1,.493,.268),(0,0,0))
    for x,w,d,h,h2 in gates():
        # Raking light for the gilt letters and eyes of the brick piers.
        area(main,'石枋洗墙',(x,-d/2-1.12,h+h2+.14),(x,-d/2,h+.38),51 if x==0 else 36,w*.88,.24,golden)
        area(main,'门脊轮廓',(x,-d/2-2.93,h+h2+2.68),(x,0,h+h2+.64),146,w,1.98,(.418,.841,1))
        for s in [-1,1]:
            X=x+s*(w-(1.46 if not x else 1.03))*.5
            area(main,'砖墩照壁',(X,-d/2-.438,1.074),(X,-d/2,3.69),27 if x else 43,.52,.112)
            bulb(main,'朱灯映红',(x+s*(w/2+.57),-d/2-.33,h+h2-.29),26,.61,(1,.099,.024))
            bulb(main,'门洞吊灯',(x+s*(1.39 if x==0 else 1.17),0,h-.609),68 if x==0 else 43,.404)
    for s in (-1,1):
        for xx in (6.45,10.7,14.87):
            area(main,'映花',(s*xx,-6.02,1.356),(s*xx,-4.46,1.856),15,1.65,.58,golden)
        for xx in (12.57,15.42,18.1,20.84):bulb(main,'短廊暗槽',(s*xx,-.137,2.74),29,.32)
        for yy in (4.55,15.41,44.84):
            x=11.279 if yy<10 else 14.27
            z=0 if yy<40 else 3.64
            area(front,'杉影',(s*(x-1.54),yy-.926,z+.352),(s*x,yy,z+5.69),125,1.15,.68,(.454,.736,.611))
        for yy,z0 in ((11.2,0),(42,3.64)):
            for xx in (-1,0,1):
                area(front,'山墙洗亮',(s*(28+xx*3.72),yy-14.1,z0+.31),(s*(28+xx*3.72),yy-13.5,z0+5.2),51,1.1,.375)
        area(back,'蓝瓦冷光',(s*8.02,60,27.7),(s*8,73,24.6),578,15.8,5.5,(.32,.548,1))
        for xx in (3.433,9.324,14.971):
            area(back,'红墙照明',(s*xx,66.346,14.22 if xx<11 else 9.16),(s*xx,67.72,20.8),59 if xx<11 else 96,1.07,.359)
        area(back,'石栏映光',(s*6.79,62.129,9.03),(s*6.79,63.61,12.202),78,4.234,.26,golden)
        area(back,'立柱投光',(s*2.474,63.266,13.753),(s*2.816,63.635,17.09),12,.355,.21)
        area(front,'校记',(s*1.472,48.153,4.249),(s*.92,49,7.057),38,.85,.23)
    for s in (-1,1):
        area(main,'叠花坛',(s*4.869,-19.786,3.78),(0,-15.72,.6),127,3.2,2.14,(1,.654,.446))
        area(main,'莲盆映光',(s*3.51,-5.007,2.91),(s*3.334,-2.79,1.02),19,1.66,1.22,golden)
        for yy in (11.2,42):
            h0=0 if yy<20 else 3.64
            area(front,'廊檐映翠',(s*15.54,yy,h0+16.71),(s*26.923,yy,h0+11.59),478,19.6,4.1,(.299,.84,1.0))
    for x,y,z in lamps():bulb(front,'中庭庭灯',(x,y,z),71,.39,golden)
    for x,y,z in arcade():bulb(front,'回廊吊灯',(x,y,z-.527),68,.32,golden)
    area(front,'中庭纪念像',(0,32.385,3.94),(0,35.51,6.586),73,1.46,.374,golden)
    bulb(back,'堂前吊灯',(0,65.1,17.47),168,.46)
    bulb(back,'石券门灯',(0,65.1,12.33),84,.37)
    area(back,'牌匾投光',(0,59.83,17.927),(0,62.6,17.53),51,3.7,.72,golden)
    area(back,'门廊瓦脊',(0,58.37,22.83),(0,65.3,19.22),224,6.8,1.2,(.332,.581,1))
    print('照明',len(stage.all_objects))
def shots(sc):
    cc=group('37  暮色 · 分镜',sc.collection)
    plan=[
        (1,'牌坊初灯',(-6.9,-17.37,3.26),(-.085,-1.21,4.919),30.5),
        (30,'中山广场',(0,-27.4,3.31),(0,1.21,4.155),23.7),
        (60,'入夜 · 中轴',(0,6.12,2.62),(0,61.43,14.67),35.41),
        (90,'逸仙堂 · 檐下',(-7.32,47.77,14.54),(-.15,63,16.405),32.7),
        (120,'廊灯与窗影',(18.89,3.228,2.083),(22.34,10.894,2.905),23.24),
        (150,'逸仙堂 · 灯火',(0,14.38,13.85),(0,65.36,16.418),38),
        (180,'暮色 · 翠亨',(-9.81,-62,33.41),(0,32,12.31),35.41)]
    plan.append((210,'宫灯与飞檐',(-6.17,-11.525,5.946),(-.847,-1.619,6.831),40.63))
    for t,label,pos,target,f in plan:
        o=cam(cc,'暮色 | '+label,pos,target,0,f)
        m=sc.timeline_markers.new(label,frame=t);m.camera=o
        if t==1:sc.camera=o
    sc.frame_end=222
    sc.frame_set(1)
def build():
    title='03  |  翠亨 · 暮色灯影'
    assert title not in bpy.data.scenes
    scene=bpy.data.scenes.new(title)
    scene.unit_settings.system='METRIC'
    config(scene)
    scene.render.resolution_x=2400;scene.render.resolution_y=1400
    scene.render.filepath='//光影版预览/暮色'
    scene.cycles.samples=48;scene.view_settings.exposure=.16
    scene.cycles.max_bounces=5
    sky(scene);glow(scene)
    duplicate(group('33  暮色 · 纪念建筑群',scene.collection))
    bg=group('34  暮色 · 远山与林冠',scene.collection)
    f=Path(__file__).with_name('v3_hills.py')
    z={'__file__':str(f)}
    exec(compile(f.read_text(encoding='utf-8-sig'),str(f),'exec'),z)
    z['build'](bg)
    # Continue the tree screen along the edges for the high camera.
    grove=group('林缘 · 榕树',bg)
    rng=random.Random(102)
    banyans=[o for o in old().all_objects if o.name.startswith('榕树 · ')]
    for sign in (-1,1):
        for j in range(15):
            y=rng.uniform(0,2)+j*7.5
            x=rng.uniform(50.3,54)
            s=rng.uniform(1.04,1.75)+(y/117)
            o=clone(banyans[j%len(banyans)],'远景 · 榕荫',grove,(x*sign,y,-3.72),rng.random()*pi*2)
            o.scale*=s
    base=group('35  暮色 · 旧址展台',scene.collection)
    for ob in bpy.data.collections['02  展台 · 旧址'].objects:
        if '背景' not in ob.name:base.objects.link(ob)
    M=Mesh()
    M.box(0,0,-4.08,3300,3300,.25,new('暮色 · 墨青底','172C37',.52))
    M.put('蓝调 · 地坪',base).hide_select=True
    fixtures(scene);shots(scene)
    bpy.context.window.scene=scene
    scene.frame_set(1)
    print('完成场景',scene.name,len(scene.objects),scene.camera.name,flush=True)
