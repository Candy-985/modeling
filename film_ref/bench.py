import bpy,sys,time,collections
from pathlib import Path
d=Path(__file__).parent
exec((d.parent/'建模源码'/'stage.py').read_text(encoding='utf8'))
devices()
for s in bpy.data.scenes:
 print(s.name,collections.Counter(o.type for o in s.objects),s.render.engine,flush=True)
 for m in sorted(s.timeline_markers,key=lambda x:x.frame):
  o=m.camera
  print(m.frame,o.name,tuple(round(v,2) for v in o.location),round(o.data.lens,1),o.data.type)
 print('largest',[(o.name,list(map(round,o.dimensions))) for o in sorted(s.objects,key=lambda v:v.dimensions.length,reverse=True)[:9]])
sc=next(s for s in bpy.data.scenes if s.name.startswith('04'))
bpy.context.window.scene=sc
sc.camera=next(m.camera for m in sc.timeline_markers if m.frame==60)
sc.timeline_markers.clear()
sc.cycles.samples=4;sc.cycles.denoiser='OPTIX';sc.cycles.use_denoising=True;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=1;sc.cycles.device='GPU'
r=sc.render;r.use_persistent_data=True;r.use_compositing=False;r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100;r.image_settings.file_format='JPEG';r.image_settings.quality=94;r.filepath=str(d/'bench')
sc.frame_start=1;sc.frame_end=5
bpy.ops.render.render(animation=True,scene=sc.name)
