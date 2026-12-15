import bpy
from mathutils import Vector
def build(sc):
 lamp=bpy.data.lights.new('晨曦 · 翠亨','SUN')
 lamp.angle=.11
 sun=bpy.data.objects.new('晨曦 · 翠亨',lamp)
 sc.collection.objects.link(sun)
 sun.location=(210,80,530)
 sun.rotation_euler=Vector((.68,-.55,-.53)).to_track_quat('-Z','Y').to_euler()
 world={n.label:n for n in sc.world.node_tree.nodes}
 amb=world['Ambient fill'].inputs;vis=world['Visible sky'].inputs
 for f,e,t in [(1552,0,0),(1584,.15,.04),(1650,1.35,.27),(1720,2.5,.6),(1800,3.6,.94),(1952,3.85,1)]:
  lamp.energy=e*.76;lamp.color=(1,.51+.25*t,.25+.22*t)
  for pname in ['energy','color']:lamp.keyframe_insert(data_path=pname,frame=f)
  for plug,value in [(amb[0],(.142+.27*t,.174+.31*t,.36+.29*t,1)),(amb[1],.87+.29*t),(vis[1],.96+1.6*t)]:
   plug.default_value=value
   plug.keyframe_insert(data_path='default_value',frame=f)

