"""Render selected timeline cameras of the enhanced model in a background Blender process."""
import bpy, sys
from pathlib import Path
base=Path(bpy.data.filepath).parent
out=base/'精细版预览'
out.mkdir(exist_ok=True)
exec(Path(__file__).with_name('stage.py').read_text(encoding='utf8'),globals())
devices()
print('scenes',[(s.name,len(s.objects)) for s in bpy.data.scenes],bpy.context.scene.name,flush=True)
print('files',bpy.utils.blend_paths(absolute=True),flush=True)
print('mesh checks',len(bpy.data.meshes),sum(len(m.polygons) for m in bpy.data.meshes),[m.name for m in bpy.data.meshes if m.validate(verbose=False)],flush=True)
jobs=[(1,90,'门廊彩绘',2080),(1,60,'三座牌坊',2048),(2,30,'艺术馆与十字桥',2048),(2,120,'运动场看台',1800),(1,180,'三层台地',2200),(1,30,'中山广场',2064),(2,60,'滨湖学堂',1800),(2,90,'天象馆',1800),(2,1,'全校鸟瞰',2550),(1,150,'逸仙堂',1920),(1,1,'旧址建筑群',2200),(1,120,'双层柱廊',1800),(2,180,'水岸栈桥',1800),(2,150,'北区楼群',1800),(2,210,'校园总平面',1800)]
for i,f,title,w in jobs:
    if '--' in sys.argv and f'{i}-{f}' not in sys.argv:continue
    scene=next(s for s in bpy.data.scenes if s.name.startswith('0'+str(i)))
    bpy.context.window.scene=scene
    scene.frame_set(f)
    marker=next(k for k in scene.timeline_markers if k.frame==f)
    assert marker.camera==scene.camera
    print('camera',bpy.context.scene.name,scene.frame_current,scene.camera.name,flush=True)
    if f==210:scene.camera.data.ortho_scale=945
    h=int(w*(1.297 if f==210 else .68333))
    snap(scene,scene.camera,out/f'{i}-{f:03} {title}.png',w,h,16 if w>=2000 else 12)
