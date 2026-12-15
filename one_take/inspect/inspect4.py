import bpy
from mathutils import Vector
from pathlib import Path
d=Path(__file__).parent
sc=next(s for s in bpy.data.scenes if s.name.startswith('04'))
bpy.context.window.scene=sc
deps=bpy.context.evaluated_depsgraph_get()
with open(d/'scan.txt','w',encoding='utf8') as f:
 def dump(c):
  f.write(f"# {c.name}  {len(c.objects)} hide {c.hide_render}\n")
  for ob in c.objects:
   if ob.type not in ('MESH','LIGHT'):continue
   pts=[ob.matrix_world@Vector(p) for p in ob.bound_box]
   bb=' '.join('%.2f:%.2f'%(min(v[i] for v in pts),max(v[i] for v in pts)) for i in range(3))
   if ob.type=='LIGHT':bb=str(tuple(round(fl,2) for fl in ob.matrix_world.translation))
   f.write(f"{c.name}\t{ob.name}\t{bb}\t{ob.data.name}\t{len(ob.data.vertices) if ob.type=='MESH' else 0}\t{ob.parent.name if ob.parent else 'none'}\t{ob.hide_render}\n")
  for cc in c.children:dump(cc)
 dump(sc.collection)
