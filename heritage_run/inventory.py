import bpy,sys
from mathutils import Vector
from pathlib import Path
sc=next(s for s in bpy.data.scenes if s.name.startswith('04'))
bpy.context.window.scene=sc
t=Path(__file__).with_name('objects.txt').open('w',encoding='utf8')
for o in sc.objects:
 if o.hide_render or o.type not in {'MESH','CURVE','FONT','LIGHT'}:continue
 p=o.matrix_world@Vector([sum(x[k] for x in o.bound_box)/8 for k in range(3)]) if o.type!='LIGHT' else o.location
 print(o.name,' '.join('%.2f'%k for k in list(p)+list(o.dimensions)+[o.rotation_euler.z]),file=t)
t.close()
