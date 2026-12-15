import bpy,sys,math
from pathlib import Path
d=Path(__file__).resolve().parent
exec((d/'draw.py').read_text(encoding='utf-8-sig').split('out=d/')[0])
sc.frame_set(1952)
tmp=cam.copy();tmp.data=cam.data.copy();tmp.animation_data_clear();tmp.data.animation_data_clear();sc.collection.objects.link(tmp);sc.camera=tmp
tmp.rotation_mode='XYZ';tmp.rotation_euler=(0,0,0);tmp.location=(-66,-12,215)
tmp.data.type='ORTHO';tmp.data.ortho_scale=212
r.resolution_x=2120;r.resolution_y=1480;r.use_border=False;r.use_crop_to_border=False
sc.cycles.samples=10
r.filepath=str(d/'球场俯视.jpg')
bpy.ops.render.render(write_still=True,scene=sc.name)

