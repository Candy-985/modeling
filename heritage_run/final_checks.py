"""Measure the projected position of each feature with the active camera and test direct sight lines."""
from pathlib import Path
import json,math,bpy
import numpy as np
from mathutils import Vector
d=Path(__file__).resolve().parent
sc=bpy.context.scene;sc.frame_set(410)
dg=bpy.context.evaluated_depsgraph_get()
read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
route=read(d/'route.json')
hits=[]
for i in range(150,len(route)-1):
 v=Vector(route[i][:3]);e=Vector(route[i+1][:3]);direction=e-v
 for offset in [(0,0,0),(.3,0,0),(-.3,0,0),(0,0,.3),(0,0,-.3)]:
  b,loc,n,idx,ob,mat=sc.ray_cast(dg,v+Vector(offset),direction.normalized(),distance=direction.length)
  if b and not ob.hide_render:hits.append((i,offset,ob.name))
print('collision',len(hits),hits[:15],flush=True)
(d/'collisions.json').write_text(json.dumps(hits,ensure_ascii=False),encoding='utf8')
