"""Prepare time-accurate titles and parallel finishing passes from the previous project."""
from pathlib import Path
d=Path(__file__).resolve().parent
src=d.parent/'campus_run'
s=(src/'titles.py').read_text(encoding='utf-8-sig')
s=s[:s.index('SCENES = (')]+"""SCENES = (
 (108,161,'校园牌坊','CAMPUS ARCHWAY'),
 (176,231,'逸仙堂','YIXIAN HALL'),
 (244,294,'文昌阁','WENCHANG PAVILION'),
 (299,335,'东区','EAST CAMPUS'),
 (348,396,'哲生广场','ZHESHENG SQUARE'),
 (401,435,'心境湖','XINJING LAKE'),
 (439,492,'学生公寓','RESIDENCE HALLS'),
 (495,532,'逸仙湖','YIXIAN LAKE'),
 (534,581,'庆龄广场','QINGLING SQUARE'),
 (588,640,'综合教学楼','ACADEMIC COMPLEX'),
 (652,687,'南区学堂','SOUTH CAMPUS'),
 (690,752,'状元桥','ZHUANGYUAN BRIDGE'),
 (758,819,'萧友梅艺术馆','XIAO YOUMEI ARTS CENTER'),
 (842,947,'田径场','ATHLETICS FIELD'),
 (954,1041,'天象馆','PLANETARIUM'),
 (1082,1137,'南门','SOUTH GATE'),
 (1174,1253,'纪中人','JIZHONG COMMUNITY'),
 (1283,1392,'校训碑','SCHOOL MOTTO'),
 (1416,1465,'中山广场','ZHONGSHAN SQUARE'),
)
"""+s[s.index('@lru_cache(None)'):]
s=s.replace('if 686<=f<=752:', 'if 1474<=f<=1552:').replace('(f-685)/15','(f-1473)/16')
s=s.replace('    return _scaled(_shadow(im), scale), tuple',"""        if name=='校训碑':
            _txt(d,179,78,'祖国高于一切',MING,20,GOLD,2)
            _txt(d,179,105,'才华贡献人类',MING,20,PAPER,2)
    return _scaled(_shadow(im), scale), tuple""")
s=s.replace("if name=='校训碑':","if name=='校训碑':")
s=s.replace('im = _new(404, 125)','im = _new(490, 144)').replace("if name=='校训碑':\n            _txt(d,179,78", "if name=='校训碑':\n            _txt(d,205,63").replace("_txt(d,179,105","_txt(d,205,93")
(d/'titles.py').write_text(s,encoding='utf8')
s=(src/'post.py').read_text(encoding='utf-8-sig')
s=s[:s.index('src=')]+'''src=d/'sound.wav'
bounds=[0,150,256,375,500,600,700,800,900,1000,1126,1195,1280,1380,1480,1553]
parts=list(zip(bounds,bounds[1:]))
'''+s[s.index('cv.setNumThreads'):]
s=s.replace('f>697','f>1480').replace("f<652","f<1145").replace("f-207","f-217").replace("423-f","741-f")
s=s.replace(".189*t",".19*t").replace('f<752','f<1552').replace("min(753,end+1)","min(1553,end+1)")
s=s.replace('纪中·全校飞越','纪中·翠亨记忆').replace('中山纪念中学 · 全校飞越','中山纪念中学 · 翠亨记忆')
s=s.replace("[(0,151),(151,255),(255,385),(385,497),(497,642),(642,753)]","parts").replace("[(0,151),(642,753),(151,255),(255,385),(385,497),(497,642)]","parts")
s=s.replace("'-c','copy'","'-c:v','copy','-c:a','aac','-b:a','320k'")
s=s.replace("""  if all(part(s,start).exists() and part(s,start).stat().st_size>100000 for s in (1,2)):continue""","""  done=d/'stage'/f'{start}.done'
  if done.exists() and all(part(s,start).exists() and part(s,start).stat().st_size>100000 for s in (1,2)):continue""")
s=s.replace("  write(start,end)","  write(start,end)\n  done.write_text(str(end))")
(d/'post.py').write_text(s,encoding='utf8')

