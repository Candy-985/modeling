"""Material layers and named stills for both scenes."""
from pathlib import Path
exec(Path(__file__).with_name('ornaments.py').read_text(encoding='utf8'),globals())
exec(Path(__file__).with_name('stage.py').read_text(encoding='utf8'),globals())
orig,full=[next(s for s in bpy.data.scenes if s.name.startswith(f'{i:02}  ')) for i in [1,2]]
def surface(m,freq,spread,amt,dist,stretch=(1,1,1)):
    nt=m.node_tree
    b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    col=b.inputs['Base Color']
    if col.is_linked:return
    def node(t,x,y):
        n=nt.nodes.new('ShaderNode'+t)
        n.location=(x,y)
        return n
    g=node('NewGeometry',-1160,50);mul=node('VectorMath',-964,60);mul.operation='MULTIPLY'
    mul.inputs[1].default_value=stretch
    n=node('TexNoise',-734,30)
    n.inputs['Scale'].default_value=freq;n.inputs['Detail'].default_value=4.5;n.inputs['Roughness'].default_value=.66
    ramp=node('ValToRGB',-462,103);ramp.color_ramp.elements[0].position=.19;ramp.color_ramp.elements[1].position=.79
    for i,s in enumerate([1-spread,1+spread]):
        ramp.color_ramp.elements[i].color=tuple(v*s for v in col.default_value[:3])+(1,)
    nt.links.new(g.outputs['Position'],mul.inputs[0]);nt.links.new(mul.outputs[0],n.inputs[0])
    nt.links.new(n.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],col)
    B=node('Bump',-396,-268)
    B.inputs['Strength'].default_value=amt;B.inputs['Distance'].default_value=dist
    nt.links.new(n.outputs[0],B.inputs['Height']);nt.links.new(B.outputs[0],b.inputs['Normal'])
def textures():
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        if m.name.startswith(('石雕 ·','汉白玉 ·','花岗岩 ·','广场花岗岩','石券 ·','纪中浮雕 · 毛面','浅滩 · 石','新校 · 暖灰墙')):
            surface(m,9.9,.22,.29,.012)
        if m.name.startswith(('新校 · 赤陶砖','新校 · 赭石')):
            surface(m,3.05,.198,.26,.018,(.54,.54,1.8))
        if m.name.startswith(('草地 ·','半山 ·','校园 · 草木','运动区 · 草皮')):
            surface(m,.546,.47,.37,.094)
        if m.name.startswith(('栈道木板','园椅 · 柚木','广漆 · ','园椅 · 花梨')):
            surface(m,3.2,.38,.26,.014,(1,5,2))
        if m.name.startswith(('霁青 ·','孔雀绿 ·','新校 · 青瓷瓦')):
            surface(m,2.96,.16,.075,.007)
        if m.name.startswith(('运动区 · 砖红跑道','校道 ·','步道 ·')):
            surface(m,4,.25,.26,.038)
        if m.name.startswith(('湖面 ·','泳池 ·')):
            m.diffuse_color=rgb('378991' if '湖面' in m.name else '44B8C4')
            p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            p.inputs['Base Color'].default_value=m.diffuse_color
            p.inputs['Roughness'].default_value=.237
            p.inputs['Metallic'].default_value=.212
            surface(m,.824,.272,.411,.096,(.529,2.7,1))
        if m.name.startswith(('玻璃 ·','新校细部 · 玻璃','新校 · 湖光','艺术馆 · 映天','运动区 · 茶灰窗玻璃')):
            surface(m,.21,.65,.065,.006)
            p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            p.inputs['Roughness'].default_value=.164
            p.inputs['Metallic'].default_value=.457
    for ob in orig.objects:
        if '砖墙与双层' in ob.name or '八字石阶、' in ob.name or '五开间' in ob.name or '三道石阶' in ob.name:
            b=ob.modifiers.new('细磨边','BEVEL');b.width=.009;b.segments=2;b.angle_limit=.73
            b.use_clamp_overlap=True;b.harden_normals=True
    print('细部材质完成')
def cameras():
    # Static camera bookmarks can be browsed from the timeline without keyframing objects.
    C=group('27  特写 · 旧址',orig.collection)
    D=group('28  特写 · 全校',full.collection)
    shots=[
    (C,7,'飞檐与门额',(-7.6,-14.88,7.65),(-.31,-.87,6.51),0,41),
    (C,8,'逸仙堂 · 彩绘石栏',(-6.596,48.22,14.44),(-.06,63,15.39),0,39.6),
    (C,9,'寿屏堂 · 柱廊',(12.74,-11.918,5.36),(24.585,5.74,5.316),0,31),
    (D,10,'十字桥 · 艺术馆',(-266,-216,51),(-181.6,-164.38,6.4),95,45),
    (D,11,'学堂 · 滨湖庭院',(-301,-219,96),(-205,-86,8.7),118,43),
    (D,12,'天象馆',(-139,-113,38),(-88,-61,11.93),59,45),
    (D,13,'运动场 · 西看台',(-12,-258,58),(-104,-199,4.3),158,42),
    (D,14,'新校舍 · 北区',(-457,162,105),(-350,299,11.35),149,42),
    (D,15,'湖区 · 栈桥与水岸',(-278,-181,23),(-239,-154,2.087),0,32),
    (C,16,'中轴 · 三重台地',(-8,-66,40.337),(0,28,7.43),0,48)]
    for c,i,name,pos,at,scale,lens in shots:cam(c,f'{i:02}  |  '+name,pos,at,scale,lens)
    for sc,ids in [(orig,[1,4,7,8,9,3,16]),(full,[5,10,11,12,13,14,15,6])]:
        sc.render.filepath='//精细版预览/'+('旧址' if sc==orig else '校园')
        sc.render.resolution_x=2400;sc.render.resolution_y=1640
        sc.frame_set(1)
        for j,i in enumerate(ids):
            o=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(f'{i:02} '))
            t=1 if j==0 else 30*j
            marker=sc.timeline_markers.new(o.name.split('|  ')[1],frame=t);marker.camera=o
        sc.frame_set(1)
        print(sc.name,sc.camera.name)
    # Use a safe landscape sensor width for the overview.
    orig.camera.data.ortho_scale=169
    intro=bpy.data.texts.get('关于模型｜中山纪念中学')
    if intro:
        intro.clear();intro.write('''中山纪念中学    /    翠亨校本部 · 精细版
在右上角选择校园场景，按小键盘 0 进入相机视图，点击时间轴上的相应帧可查看特写。场景 01 与 02 共享老校区建筑。
帧号      01  纪中 · 旧址中轴       02  翠亨 · 全校沙盘
  1        旧址建筑群                全校鸟瞰
 30        中山广场                  湖畔艺术馆
 60        校门与瓦当                学堂
 90        逸仙堂门廊                天象馆
120        寿屏堂柱廊                运动场与看台
150        逸仙堂正立面              北区楼群
180        三层台地                  十字桥
210                                  校园总平面

要编辑，按小键盘 0 退出相机视图，按 Shift + Alt + Z 打开叠加层。
选中建筑后按小键盘小数点聚焦。模型以米为单位，按外观制作，室内未建。
瓦当、檐饰、浮雕、碑文、门窗、馆名和校名题字按照片近似表现。
现代楼体、道路、水岸、高差、屋面设施和座椅数量为估算，不能代替测绘数据。

资料
中山市文化广电旅游局 https://www.zs.gov.cn/wglj/wlzs/whyc/whyc/content/post_1346305.html
孙中山故居纪念馆 https://www.sunyat-sen.org/portal/article/index.html?cid=145&id=25942
校园示意图 https://m.zs.bendibao.com/edu/37697.shtm
校园航拍 https://zsrbapp.zsnews.cn/upload/20210624/863c7c80be251532168b12b9b6c79592.jpg
''')
def main():
    textures();cameras()
