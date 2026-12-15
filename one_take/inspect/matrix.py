import bpy
from mathutils import Vector
from pathlib import Path
d=Path(__file__).parent
sc=next(s for s in bpy.data.scenes if s.name.startswith('04'))
bpy.context.window.scene=sc
with open(d/'xform.txt','w',encoding='utf8') as f:
 for o in bpy.data.collections['33  暮色 · 纪念建筑群'].all_objects:
  if o.type!='MESH' or o.parent or o.hide_render:continue
  if o.users_collection[0].name[4:6] in ['10','09','26','29','31','32']:continue
  f.write(f"{o.name}\t{tuple(round(i,3) for i in o.location)} {tuple(round(i,3) for i in o.rotation_euler)} {tuple(round(i,3) for i in o.scale)} M={o.data.users} mods={[m.type for m in o.modifiers]}\n")
  if '中门 · 红砖方墩' in o.name:
   for j in range(0,len(o.data.vertices),8):
    p=[o.matrix_world@v.co for v in o.data.vertices[j:j+8]]
    f.write(f"  {j} {min(v.x for v in p):.2f} {max(v.x for v in p):.2f}  {min(v.z for v in p):.2f} {max(v.z for v in p):.2f}\n")
