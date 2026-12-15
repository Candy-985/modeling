import bpy,sys,math,json
from pathlib import Path
d=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
sc=bpy.context.scene;cam=sc.camera;r=sc.render
pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.get_devices()
for dev in pr.devices:dev.use=dev.type=='OPTIX'
sc.cycles.device='GPU';sc.cycles.denoiser='OPTIX'
sc.cycles.samples=3
r.use_persistent_data=True;r.resolution_percentage=100
r.image_settings.file_format='JPEG';r.image_settings.quality=98
r.use_border=True;r.use_crop_to_border=True;r.resolution_x=1920;r.resolution_y=1080
out=d/'patches';out.mkdir(exist_ok=True)
zones=json.loads((d/'zones.json').read_text())
def render(f):
 path=out/f'f{f:04d}.jpg'
 if path.exists() and path.stat().st_size>1000:return
 x,y,u,v=zones[str(f)]
 sc.frame_set(f)
 r.filepath=str(path)
 r.border_max_x=1;r.border_max_y=1
 r.border_min_x=(x+.0625)/1920;r.border_min_y=(1080-v+.0625)/1080
 r.border_max_x=min(1,(u+.0625)/1920);r.border_max_y=min(1,(1080-y+.0625)/1080)
 bpy.ops.render.render(write_still=True,scene=sc.name)
for fr in sorted(map(int,zones),key=lambda i:(0 if 995<=i<=1143 else 1 if i<995 else 2,i)):
 if len(args)>=2 and not int(args[0])<=fr<=int(args[1]):continue
 render(fr)

