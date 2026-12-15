import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
d=Path(__file__).resolve().parent
sys.path[:0]=[str(d),str(d.parent)]
args=sys.argv[sys.argv.index('--')+1:]
job=args[0];sc=bpy.context.scene;cam=sc.camera;r=sc.render
sc.frame_set(1170)
pr=bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type='OPTIX';pr.get_devices()
for dev in pr.devices:dev.use=dev.type=='OPTIX'
sc.cycles.device='GPU';sc.cycles.denoiser='OPTIX'
sc.cycles.samples=2
r.use_persistent_data=True;r.resolution_percentage=100
r.image_settings.file_format='JPEG';r.image_settings.quality=96
def top(name):
 old=sc.camera;tmp=old.copy();tmp.data=old.data.copy();tmp.animation_data_clear();tmp.data.animation_data_clear();sc.collection.objects.link(tmp);sc.camera=tmp
 tmp.rotation_mode='XYZ';tmp.rotation_euler=(0,0,0);tmp.location=(-86,-12,160)
 tmp.data.type='ORTHO';tmp.data.ortho_scale=167
 r.resolution_x=1150;r.resolution_y=973
 r.filepath=str(d/(name+'.jpg'))
 bpy.ops.render.render(write_still=True,scene=sc.name)
 sc.camera=old
if job=='inspect':
 for nm in ['校道 · 车道与浅色路肩','校道 · 园路衔接','校园路网 · 路缘石与行人过街线']:
  ob=sc.objects[nm];print(nm,ob.matrix_world,len(ob.data.polygons), [s.material.name for s in ob.material_slots])
  if '路网' in nm:continue
  for p in ob.data.polygons:
   if p.normal.z<.9:continue
   pts=[ob.matrix_world@ob.data.vertices[i].co for i in p.vertices]
   if not any(-165<a.x<-50 and -47<a.y<40 for a in pts):continue
   print(p.index,p.material_index,len(pts),[[round(k,2) for k in a] for a in pts if -179<a.x<-23 and -74<a.y<66])
 top('before')
else:
 import adjust
 adjust.run(sc,job,args,d,top)

