"""Render named cameras in the complete school model without touching the running Blender."""
import sys,bpy
from pathlib import Path
assert bpy.app.background
src=Path(__file__).resolve().parent
base=Path(bpy.data.filepath).parent
args=sys.argv[sys.argv.index('--')+1:]
for t in args:
    if t.startswith('+'):
        f=src/(t[1:]+'.py')
        d={'__file__':str(f),'__name__':'v4_module'}
        exec(compile(f.read_text(encoding='utf-8-sig'),str(f),'exec'),d)
        d['build']()
exec((src/'stage.py').read_text(encoding='utf8'),globals())
devices()
print('scenes',[(s.name,len(s.objects)) for s in bpy.data.scenes],bpy.context.scene.name,flush=True)
if 'verify' in args:
    print('files',bpy.utils.blend_paths(absolute=True),flush=True)
    print('mesh checks',len(bpy.data.meshes),sum(len(m.polygons) for m in bpy.data.meshes),[m.name for m in bpy.data.meshes if m.validate(verbose=False)],flush=True)
    for sc in bpy.data.scenes:
        bpy.context.window.scene=sc
        for m in list(sc.timeline_markers):
            sc.frame_set(m.frame)
            assert sc.camera==m.camera and m.camera in list(sc.objects)
            print('verified',sc.name,m.frame,sc.camera.name,flush=True)
out=base/('漫游版预览' if 'final' in args else '.work')
out.mkdir(exist_ok=True)
for t in args:
    if not t[0].isdigit():continue
    i,f,w,samples=[int(v) for v in t.split('-')]
    scene=next(s for s in bpy.data.scenes if s.name.startswith('0'+str(i)))
    bpy.context.window.scene=scene
    scene.frame_set(f)
    marker=next(k for k in scene.timeline_markers if k.frame==f)
    assert marker.camera==scene.camera
    print('camera',bpy.context.scene.name,scene.frame_current,scene.camera.name,flush=True)
    h=round(w*scene.render.resolution_y/scene.render.resolution_x)
    if f==210 and i==2:
        scene.camera.data.ortho_scale=938;h=round(w*1.297)
    dst=out/(f'{i}-{f:03}.png' if 'final' in args else f'v4_{i}_{f}.png')
    snap(scene,scene.camera,dst,w,h,samples)
