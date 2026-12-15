import bpy,sys
from pathlib import Path
d=Path(__file__).parent
sc=bpy.context.scene
sc.frame_set(1952)
assert sc.camera and '一镜到底' in sc.camera.name
pr=bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type='OPTIX'
pr.get_devices()
for dev in pr.devices:dev.use=(dev.type=='OPTIX')
sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=99
sc.render.filepath=str(d/'晨光全景.jpg')
sc.cycles.device='GPU';sc.cycles.samples=12;sc.cycles.denoiser='OPTIX'
sc.render.use_persistent_data=False
bpy.ops.render.render(write_still=True,scene=sc.name)
