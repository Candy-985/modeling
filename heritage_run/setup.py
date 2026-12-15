from pathlib import Path
d=Path(__file__).resolve().parent
s=(d.parent/'campus_run/scene.py').read_text(encoding='utf-8-sig')
s=s.replace('sc.frame_end=752','sc.frame_end=1552').replace("cy.samples=2 if test else 5","cy.samples=2 if test else (int(args[3]) if len(args)>3 else 5)").replace("cy.max_bounces=2","cy.max_bounces=2")
s=s[:s.index("for f,n in [(0,")]+'''indices=[(0,'地基'),(25,'砖墩'),(50,'石枋'),(75,'飞檐'),(100,'题字'),(150,'校园牌坊'),(202,'逸仙堂'),(265,'文昌阁'),(314,'东侧楼群'),(382,'哲生广场'),(410,'心境湖'),(463,'学生公寓'),(505,'西北学堂'),(532,'逸仙湖与图书馆'),(551,'庆龄广场'),(573,'小球馆'),(610,'综合教学楼'),(657,'南区学堂'),(712,'状元桥'),(779,'萧友梅艺术馆'),(852,'田径场'),(980,'天象馆'),(1116,'南门'),(1210,'纪中人'),(1331,'校训碑'),(1460,'中山广场')]
for f,n in indices:sc.timeline_markers.new(n,frame=f)
import newhall,north,plaza,monuments
newgroup=newhall.build(sc);newgroup.location=(-435,-156,.035);newgroup.scale=(.89,.89,1)
north.build(sc)
plaza.build(sc)
inscriptions=monuments.build(sc)
if (d/'gardens.py').exists():
 import gardens;gardens.build(sc)
if job=='rays':
 exec((d/'rays.py').read_text(encoding='utf-8-sig'))
 sys.exit(0)
''' +s[s.index('if intro:'):]
s=s.replace('纪中 · 全校飞越','纪中 · 翠亨记忆').replace('中山纪念中学_全校飞越.blend','中山纪念中学_翠亨记忆.blend').replace('151–752','151–1552').replace('sc.frame_set(42)','sc.frame_set(1210)')
s=s.replace("if job=='save':","""if job=='save':
 for series in [bpy.data.objects,bpy.data.meshes,bpy.data.collections]:
  for item in series:
   if item.name.startswith('晚 · 体育馆'):item.name=item.name.replace('体育馆','小球馆')
   item.name=item.name.replace('心镜湖','心境湖').replace('校史馆与大礼堂','庆龄堂').replace('山顶 · 亭','寿屏公园 · 文昌阁')
 """)
(d/'scene.py').write_text(s,encoding='utf8')
s=(d.parent/'campus_run/environs.py').read_text(encoding='utf-8-sig').replace('if -280<xx', 'if -495<xx<-377 and -225<yy<-90: continue\n  if -280<xx')
(d/'environs.py').write_text(s,encoding='utf8')

