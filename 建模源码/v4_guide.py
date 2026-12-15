"""Embed a representative subset of finished stills, plus frame numbers for each camera."""
from pathlib import Path
import bpy
scenes=[next(s for s in bpy.data.scenes if s.name.startswith(f'{i:02}  ')) for i in range(1,5)]
base=Path(bpy.data.filepath).parent
def build():
    assert bpy.data.filepath.endswith('中山纪念中学_漫游版.blend')
    refs=bpy.data.texts['关于模型｜中山纪念中学']
    sources=refs.as_string().split('资料\n')[-1]
    items=[(2,1,'全校日景'),(4,1,'全校暮色'),(2,270,'天象馆'),(4,270,'天象馆星图'),(4,30,'艺术馆'),(4,300,'灯下球场'),(4,330,'南门'),(4,180,'桥灯倒影')]
    for scene,t,title in items:
        file=base/'漫游版预览'/f'{scene}-{t:03}.png'
        name=f'漫游 0{scene} · {t:03}   {title}'
        if bpy.data.images.get(name):continue
        image=bpy.data.images.load(str(file));image.name=name
        image.pack();image.use_fake_user=True
        image.filepath='//漫游版预览/'+file.name
        print(name,tuple(image.size),bool(image.packed_file))
    for image in bpy.data.images:
        if image.packed_file and image.name.startswith(('光影 01','光影 03')):
            image.filepath=image.filepath.replace('光影版预览','漫游版预览')
    if bpy.data.images.get('光影 02 · 240   艺术馆清荷倒影'):
        bpy.data.images['光影 02 · 240   艺术馆清荷倒影'].name='上版参考 · 艺术馆清荷倒影'
    for i,s in enumerate(scenes):
        s.render.filepath='//漫游版预览/'+['旧址','校园','暮色','全校暮色'][i]
        s.cycles.preview_samples=12
        s.cycles.use_preview_denoising=True
    preview=bpy.data.workspaces.get('光影预览') or bpy.data.workspaces['漫游预览']
    preview.name='漫游预览'
    area=next(a for a in preview.screens[0].areas if a.type=='IMAGE_EDITOR')
    area.spaces.active.image=bpy.data.images['漫游 04 · 270   天象馆星图']
    area.tag_redraw()
    title='中山纪念中学     /     翠亨校本部 · 漫游版'
    guide=[title,'','「布局」工作区可编辑模型。「漫游预览」工作区提供精选渲染图，点击左上方图像列表可切换。','右上角选择编号场景，在下方时间轴输入帧号即可切换到对应机位。小键盘 0 切换相机视图。','按 F12 渲染当前机位。灯光和水面倒影请使用渲染模式查看。','按住鼠标中键旋转，Shift + 中键平移，滚轮缩放。选中物体后按小键盘句号聚焦。','工程文件旁的「漫游版预览」内附「建筑索引.html」，可在鸟瞰图上选建筑或拖动日夜对比滑块。','','快速查看   /   02 与 04 在第 1 帧显示全校，270 帧天象馆，300 帧篮球场，330 帧南门。']
    for s in scenes:
        guide.extend(['',s.name])
        for m in sorted(s.timeline_markers,key=lambda t:t.frame):
            guide.append('    '+str(m.frame).rjust(3)+'    '+m.name)
    guide.extend(['','模型与照明说明','01 与 02 共享旧址。03 和 04 共享旧址暮色灯光。02 与 04 的主要建筑共享网格，','夜景通过独立场景灯光与材质槽呈现。编辑共享网格时，其他场景中的同一网格会一起更新。','机位是独立的静态构图。时间轴标记用于切换视角。','建筑外观根据图片和校园布局示意制作。尺寸、题字、星图、门廊与铺装、植被、灯光和配景均有估算。','室内未建。仅用于模型展示，不能用作测绘或施工依据。','','资料',sources])
    refs.clear();refs.write('\n'.join(guide))
    print('views',sum(len(s.timeline_markers) for s in scenes),preview.name,'packed',len([im for im in bpy.data.images if im.packed_file]))
