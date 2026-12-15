# Give isolated pieces local origins and make copies of repeated classroom wings independently editable.
for i in [*near.objects,*far.objects,*land.objects,*park.objects,*sports.objects,*garden.objects,*basecol.objects]:
    if i.type!='MESH' or len(i.data.vertices)<3 or i.data.users>1: continue
    if '背景' in i.name or '题' in i.name or '石碑' in i.name:continue
    lo=Vector(i.bound_box[0]);hi=Vector(i.bound_box[6])
    center3=(lo+hi)*.5;center3.z=lo.z
    if center3.length<2:continue
    pos=i.matrix_world @ center3
    i.data.transform(Matrix.Translation(-center3))
    i.location=pos
for index in [2,3,4,5,7,8]:
    collection=next(c for c in core.children if c.name.startswith('%02d '%index))
    for ob in collection.objects:
        if ob.data.users>1:ob.data=ob.data.copy()
        ob.data.name=ob.name
def viewtarget(camera,at):
    camera.rotation_euler=(Vector(at)-camera.location).to_track_quat('-Z','Y').to_euler()
gatecam.location=(-11.2,-22.18,3.237)
viewtarget(gatecam,(0,0,4.468))
gatecam.data.lens=31
wide.location=(-960,-353,949)
viewtarget(wide,(-223,44,4))
wide.data.ortho_scale=1078
plan.data.ortho_scale=1195
scene.render.resolution_x=2400;scene.render.resolution_y=2090
full.render.resolution_x=2880;full.render.resolution_y=1944
scene.camera=overview;full.camera=wide
for sc in (scene,full):
    sc.render.film_transparent=False
    sc.cycles.samples=36
    sc.render.filepath='//预览/'+('旧址' if sc==scene else '全校')
    sc['说明']='按校园图、航拍及公开照片搭建的示意模型。单位为米，各楼尺寸与台地高差为估算，未作测绘。'
    sc['编辑']='两个校园场景共享旧址集合，编辑后同步显示。树木使用关联副本。'
    nt=sc.world.node_tree
    for node in nt.nodes:
        if node.type=='NEW_GEOMETRY':node.location=(-1150,120)
        elif node.type=='SEPXYZ':node.location=(-890,110)
        elif node.type=='MATH':node.location=(-710,110)
        elif node.type=='VALTORGB':node.location=(-486,100)
        elif node.type=='BACKGROUND':
            node.location=(-170,220 if node.inputs[0].is_linked else 420)
        elif node.type=='LIGHT_PATH':node.location=(65,835)
        elif node.type=='MIX_SHADER':node.location=(319,317)
        elif node.type=='OUTPUT_WORLD':node.location=(569,317)
for src in list(fonts.values()):
    if not bpy.data.user_map(subset={src}).get(src):bpy.data.fonts.remove(src)
fonts.clear()
intro=bpy.data.texts.new('关于模型｜中山纪念中学')
intro.write("""中山纪念中学    ·    广东中山  /  翠亨校本部
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
01  纪中 · 旧址中轴
三重台地与校门、皓东堂、寿屏堂、鹤龄堂、哲生堂、逸仙堂、慕贞堂、东侧办公楼。
相机 01 至 04 依次为旧址轴测、牌坊近景、逸仙堂、中山广场。

02  翠亨 · 全校沙盘
含旧址与教学、生活、山林、运动及湖区。正投影总平面上方为示意图的上方。
相机 05 和 06 为鸟瞰和总平面。若单独输出总平面，建议改用竖幅。

使用
右上角场景菜单切换两个视图。小键盘 0 查看活动相机，F12 渲染。
选择相机后按 Ctrl + 小键盘 0 设为活动相机。默认用实体着色和材质色。
若希望看到选中轮廓与编辑网格，可按 Shift + Alt + Z 或点击视窗的叠加层按钮。
旧址集合同步出现在两个场景。建筑网格按构件分组。树木共享网格数据。
建筑按外观塑造，未建室内。校园道路、水岸、楼层、运动设施及高程按图片估计。
匾额用行楷近似，浮雕作几何概括，碑文以纹理示意。请勿用于工程、测绘或导航。

参考
中山市文化广电旅游局 · 中山纪念中学旧址
https://www.zs.gov.cn/wglj/wlzs/whyc/whyc/content/post_1346305.html
孙中山故居纪念馆 · 民国建筑群
https://www.sunyat-sen.org/portal/article/index.html?cid=145&id=25942
校园示意图
https://m.zs.bendibao.com/edu/37697.shtm
中山日报 · 校园航拍
https://zsrbapp.zsnews.cn/upload/20210624/863c7c80be251532168b12b9b6c79592.jpg
""")
intro.use_fake_user=True
show(scene,(0,36.5,5.65),(.341,1,-.656),141)
