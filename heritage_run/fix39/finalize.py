from pathlib import Path
d=Path(__file__).parent
p=d/'adjust.py';t=p.read_text(encoding='utf-8-sig')
t=t.replace('(-63,-2.6),(-70,-4),(-76,-2.85),(-98.5,21.2),(-105.5,24.5),(-114,29)','(-62,-2.4),(-70,-3.1),(-75,-1.9),(-98.5,21.2),(-105.5,24.5),(-114,29)')
t=t.replace(' stripe(route,8.321',""" def softer(line):
  inside=line[1:7];return [line[0]]+[tuple(a*.75+b*.25) for i in range(1,7) for a,b in [(Vector(line[i]),Vector(line[i-1])),(Vector(line[i]),Vector(line[i+1]))]]+line[7:]
 route=softer(route)
 stripe(route,8.321""")
t=t.replace("border(street[:7])","border(street[:13])").replace("zip(route[:6],route[1:7])","zip(route[:12],route[1:13])")
t=t.replace("a,b=Vector(a),Vector(b);u=(b-a).normalized();length=(b-a).length","a,b=Vector(a),Vector(b);u=(b-a).normalized();length=(b-a).length\n  if length<3.82:continue")
t=t.replace("m.emit(C,'改道", """stripe([(-67,-15.48),(-73.98,-15.55),(-80.67,-19.57)],2.26,-.075,.060,path)
 stripe([(-86.6,14.69),(-81.5,17.1),(-69.6,17.1)],2.7,-.088,.055,path)
 stripe([xy(0,14.2),xy(0,19.7)],2.94,-.095,.078,walk)
 stripe([xy(0,-14.2),xy(0,-19.4)],2.94,-.095,.062,walk)
 m.emit(C,'改道""")
t=t.replace("(-113.2,-36,4.7)","(-115.6,-34.1,4.5)").replace('(-74,-25.6,4.3)','(-74,-25.6,4.3),(-76.2,-11.4,4.4),(-80,13.5,5.1),(-86.6,21.7,5.3),(-73.3,23,4.9),(-102,-14,0.01)').replace(',(-102,-14,0.01)','')
t=t.replace(' for i in range(28):',' for i in range(28):')
t=t.replace(" if hedge:\n  for i", """ if hedge:
  for j in range(53):
   u=-21.5+j*.824
   if abs(u)<2.1:continue
   x,y=xy(u,-15.46)
   q=hedge.copy();C.objects.link(q);q.location=(x,y,-.05);q.rotation_euler.z=j*1.62;q.scale*=(.56+.04*sin(j))/hedge.dimensions.z;q.name='球场 · 低篱'
  for i""")
t=t.replace('  if q.dot(cam.rotation_quaternion)<0:q.negate()','  sc.frame_set(f)\n  if q.dot(cam.rotation_quaternion)<0:q.negate()\n  cam.location=(x,y,z)')
t=t.replace(" fix(sc,d)\n if job=='trial':",""" if job not in ['verify','hero','rerender']:fix(sc,d)
 if job=='main':
  sc.cycles.samples=5;sc['场地校正']='三块并列红绿篮球场，天象馆与皓东堂之间。校道、路缘线及护链沿场地外缘绕行，角度和距离按航拍估算。'
  sc.timeline_markers.new('红绿篮球场',frame=1170)
  sc.frame_set(1170)
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(d/'中山纪念中学_翠亨记忆.blend'),compress=True,copy=True)
  top('corrected')
 if job in ['main','rerender']:
  r.resolution_x=1920;r.resolution_y=1080;r.use_overwrite=False
  r.filepath=str(d/'frames/f')
  sc.frame_start=int(args[1]);sc.frame_end=int(args[2]);sc.cycles.samples=int(args[3])
  sc.frame_set(sc.frame_start)
  bpy.ops.render.render(animation=True,scene=sc.name)
 if job=='verify':
  for name in ['check_blend.py','final_checks.py']:
   exec((d.parent/name).read_text(encoding='utf-8-sig'),{'__file__':str(d/name)})
  import observe;observe.analyze(sc,d)
 if job=='hero':
  exec((d.parent/'hero.py').read_text(encoding='utf-8-sig'),{'__file__':str(d/'hero.py')})
 if job=='trial':""")
p.write_text(t,encoding='utf8')
p=d/'work.py';p.write_text(p.read_text(encoding='utf-8-sig').replace("['verify','hero']","['verify','hero','rerender']"),encoding='utf8')

