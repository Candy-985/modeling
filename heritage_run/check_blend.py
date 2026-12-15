import bpy,sys,json,math
from mathutils import Quaternion, Vector
from pathlib import Path
d=Path(__file__).parent
sc=bpy.context.scene
print(sc.name,sc.camera.name,sc.frame_start,sc.frame_end,len(sc.timeline_markers),sc.render.fps)
assert sc.frame_start==0 and sc.frame_end==1952 and '一镜到底' in sc.camera.name
obj=sc.camera
print('shape keys',sum(len(o.data.shape_keys.key_blocks) for o in sc.objects if o.type=='MESH' and o.data.shape_keys))
print('timeline camera switches',sum(1 for t in sc.timeline_markers if t.camera))
print('linked',bpy.utils.blend_paths(absolute=True))
data=json.loads((d/'route.json').read_text())
def tracks(block):
 return {fc.data_path+str(fc.array_index):fc for bag in block.animation_data.action.layers[0].strips[0].channelbags for fc in bag.fcurves}
key=tracks(obj);lens=tracks(obj.data)
errs=[]
prev=None;delta=0
for f,line in enumerate(data):
 a,b,c,yaw,pitch,bank,l=line
 p=Vector([key['location'+str(k)].evaluate(f) for k in range(3)])
 q=Quaternion([key['rotation_quaternion'+str(k)].evaluate(f) for k in range(4)])
 if prev:delta=max(delta,prev.rotation_difference(q).angle)
 prev=q
 assert (Vector((a,b,c))-p).length<.0001
 assert abs(lens['lens0'].evaluate(f)-l)<.00001
print('all 1953 frames matched. Maximum angular step:',math.degrees(delta))
for f in [0,24,50,88,105,151,274,566,752,1125,1210,1331,1552,1620,1745,1952]:
 sc.frame_set(f)
 print('test',f,sc.camera.name,'hidden',sum(1 for o in sc.objects if o.hide_render),'lens',sc.camera.data.lens)
 assert sc.camera==obj
print('verified')



