"""Daytime cloud texture and the in-file scene guide."""
from pathlib import Path
exec(Path(__file__).with_name('v3_dusk.py').read_text(encoding='utf8'),globals())
def cloud(world):
    nt=world.node_tree;N,L,F,R=shader(nt)
    if any(n.label=='晴空薄云' for n in nt.nodes):return
    def first(k):return next(n for n in nt.nodes if n.type==k)
    a=first('NEW_GEOMETRY');a.location=(-1420,100)
    sep=first('SEPXYZ');sep.location=(-1165,200)
    mul=first('MATH');mul.location=(-927,222);mul.inputs[1].default_value=-2.21
    sky=first('VALTORGB');sky.location=(-671,280)
    sky.color_ramp.elements[0].color=rgb('C0E3F3')
    sky.color_ramp.elements[1].color=rgb('2279BC')
    geo=N('VectorMath',-1160,-121);geo.operation='MULTIPLY'
    geo.inputs[1].default_value=(1.22,1.23,4.79);L(a,'Incoming',geo,0)
    n=N('TexNoise',-891,-121,'晴空薄云')
    L(geo,0,n,'Vector')
    for k,v in [('Scale',4.5),('Detail',7.),('Roughness',.625),('Distortion',.234)]:n.inputs[k].default_value=v
    r=R(-614,-108,[(.444,(0,0,0)),(.68,(.756,.756,.756))],'云影浓淡')
    r.color_ramp.interpolation='EASE'
    L(n,0,r,0)
    cam=next(n for n in nt.nodes if n.type=='BACKGROUND' and n.inputs[0].is_linked)
    mix=N('MixRGB',-280,22)
    mix.inputs[2].default_value=rgb('FFFBF0')
    L(r,0,mix,0);L(sky,0,mix,1);L(mix,0,cam,0)
    cam.location=(0,-65)
    next(n for n in nt.nodes if n.type=='BACKGROUND' and n!=cam).location=(0,154)
    first('LIGHT_PATH').location=(0,600)
    first('MIX_SHADER').location=(312,141);first('OUTPUT_WORLD').location=(561,143)
def build():
    scenes=[next(s for s in bpy.data.scenes if s.name.startswith('0'+str(i)+'  ')) for i in [1,2,3]]
    for s in scenes[:2]:
        cloud(s.world)
        s.render.filepath='//光影版预览/'+('旧址' if s==scenes[0] else '全校')
    for s,frame in zip(scenes,[90,240,30]):
        bpy.context.window.scene=s
        s.frame_set(frame)
        print(s.name,s.camera.name)
        s.cycles.preview_samples=12;s.cycles.use_preview_denoising=True
    doc=bpy.data.texts.get('关于模型｜中山纪念中学')
    refs=doc.as_string().split('资料\n')[-1]
    doc.clear()
    doc.write("""中山纪念中学   /   翠亨校本部   ·   光影版
右上角场景菜单选 01、02、03。在下方时间轴输入帧号，相机会跳到相应机位。
小键盘 0 进出相机视图。Z 菜单选择「渲染」可查看灯光，F12 渲染当前帧。
在实体模式中可流畅编辑，灯光和倒影以渲染效果为准。Alt + Shift + Z 切换叠加层。

帧       01 旧址中轴           02 全校沙盘            03 暮色灯影
  1      旧址建筑群            全校鸟瞰               牌坊初灯
 30      中山广场              十字桥与艺术馆         中山广场
 60      校门飞檐              滨湖学堂               入夜中轴
 90      逸仙堂彩绘            天象馆                 逸仙堂檐下
120      寿屏堂柱廊            运动场与看台           廊灯与窗影
150      逸仙堂正面            北区新校舍             逸仙堂灯火
180      三层台地              湖区栈桥               暮色全景
210                           校园总平面             宫灯与飞檐
240                           艺术馆清荷倒影

01 与 02 共享旧址建筑。03 使用独立灯光、世界、材质槽与相机，旧址网格与白天共享。
编辑网格顶点会同步影响日景与暮景。仅编辑场景 03 时，请先将对应网格设为单用户。
定位细节可在大纲选择物体，鼠标回到 3D 视图按小键盘句号。
单位为米。根据照片和示意图近似制作建筑外观，室内未建。尺寸、台地、题字、碑文、
植栽与设施为示意。暮景照明与远山为展示设计。不可用于测绘或施工。

资料
"""+refs)
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active
            v.use_local_camera=False;v.camera=scenes[2].camera
            v.region_3d.view_perspective='CAMERA'
            v.region_3d.view_camera_zoom=23
            v.region_3d.view_camera_offset=(0,0)
            v.overlay.show_overlays=False;v.shading.type='SOLID'
            a.tag_redraw()
