"""在原版校本部 .blend 上独立重现精细化步骤。只支持 Blender 后台运行，生成新文件。"""
import bpy
from pathlib import Path
from datetime import datetime
if not bpy.app.background:
    raise RuntimeError('请从命令行用 --background 运行，避免改动实时视窗')
if any(c.name.startswith('21  门楼') for c in bpy.data.collections):
    raise RuntimeError('选择中山纪念中学_翠亨校本部.blend 原版后再运行')
old=next(s for s in bpy.data.scenes if s.name.startswith('01  |  纪中'))
full=next(s for s in bpy.data.scenes if s.name.startswith('02  |  翠亨'))
base=Path(__file__).resolve().parent
bpy.context.window.scene=full
for module,steps in [('ornaments',['gate','roofs']),('pavilion_detail',['main']),('modern_detail',['build']),('sport_detail',['build']),('wing_detail',['main']),('planting_detail',['main']),('waterside_detail',['build']),('finish_detail',['main']),('courtyard_detail',['main'])]:
    p=base/(module+'.py')
    g={'__file__':str(p),'__name__':'zsjz_detail_'+module}
    exec(compile(p.read_text(encoding='utf8'),str(p),'exec'),g)
    for step in steps:
        g[step]()
        bpy.context.view_layer.update()
print('checked',len(old.objects),len(full.objects))
assert len(old.timeline_markers)==7 and len(full.timeline_markers)==8
stamp=datetime.now().strftime('%Y%m%d_%H%M%S_%f')
out=base.parent/('.work' if '--test' in __import__('sys').argv else '')/('翠亨_精细重建_'+stamp+'.blend')
out.parent.mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
