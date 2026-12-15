from pathlib import Path
import bpy,math
from mathutils import Vector
root = Path(__file__).parent
exec((root.parent / 'sky.py').read_text(encoding='utf8'))
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=1
sc.cycles.use_denoising=False
sc.render.resolution_x=864
sc.render.resolution_y=456
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.camera.location=(0,0,0)
sc.camera.data.lens=20
sc.camera.rotation_euler=Vector((0,1,.293)).to_track_quat('-Z','Y').to_euler()
bpy.data.objects['Cube'].hide_render=True
for mode in ['sunset','blue']:
    sky(sc,mode)
    sc.render.filepath=str(root/(mode+'.jpg'))
    bpy.ops.render.render(write_still=True)
