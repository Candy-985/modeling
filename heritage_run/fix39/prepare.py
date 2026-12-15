from pathlib import Path
import re,sys,json,shutil
d=Path(__file__).resolve().parent
src=d.parent
release=src.parent/'纪中成片'
def rd(p):return p.read_text(encoding='utf-8-sig')
def wr(p,t):p.write_text(t,encoding='utf8')
for n in ['bundle.py','verify.py','make_release.py','panorama.py','proj.py','print_map.cjs','check_guide.cjs','mix.wav','alt.wav','titles.py','coverage.json','close.py']:
 shutil.copy2(src/n,d/n)
shutil.copytree(release/'research',d/'research',dirs_exist_ok=True)
for n in ['封面.jpg','校园地图.html','校园定位表.csv','地图库说明.md','纪中地标.kml','motto.json','build_landmarks.py','翠亨校本部_可选解说字幕.srt']:
 shutil.copy2(release/n,d/n)
rows=json.loads(rd(d/'rows.json'));a=json.loads(rd(d/'tennis.json'))[0]
for row in rows:
 if row[0]=='西区网球场':
  row[2:]=[a[1],round(100*a[2],3),round(100*a[3],3)]
rows.sort(key=lambda r:r[2])
s=rd(release/'建筑导览.html')
s=re.sub(r'const data=.+?;','const data='+json.dumps(rows,ensure_ascii=False)+';',s)
s=s.replace('<button>纪中人</button>','<button>红绿篮球场</button><button>纪中人</button>').replace('「纪中人」与','红绿篮球场按航拍估位。「纪中人」与')
wr(d/'建筑导览.html',s)
s=rd(release/'制作说明.md')
s=s.replace('工程停在第 1210 帧','工程停在第 1170 帧').replace('## 镜头索引','''## 39 秒场地校正

依照 [Google Earth 校园影像](https://earth.google.com/web/@22.44718,113.51933,14a,395d,35y,312h,0t,0r) 中三个球场中圈、天象馆、牌坊与皓东堂的相对位置重新建模。三块红绿篮球场沿斜向并排布局，六个篮架落在场边，车道、步道与链栏绕开场内。第 39 秒的相机视角升高，随后连续下降至红字石近景。可在建筑导览中选择「红绿篮球场」回看。这里的比例和落点按影像估算，未进行现场测绘。

## 镜头索引''')
(d/'制作说明.md').write_text(s,encoding='utf-8-sig')
s=rd(d/'check_guide.cjs').replace("['纪中人','校训碑','校园牌坊','状元桥']","['红绿篮球场','纪中人','校训碑','校园牌坊','状元桥']").replace("if(['状元桥','校园牌坊'","if(['红绿篮球场','状元桥','校园牌坊'").replace("../output/playwright","./screens")
wr(d/'check_guide.cjs',s)
s=rd(d/'panorama.py').replace("pos=projected(1952)","pos=projected(1952)")
wr(d/'panorama.py',s)
s=rd(d/'bundle.py').replace("req=['建筑导览.html'","req=['建筑导览.html'").replace("for s in req[:3]", "for s in req[:3]")
wr(d/'bundle.py',s)
s=rd(d/'make_release.py').replace("def alt():","def alt():").replace(" v.inspect(film,1)"," v.inspect(film,1)")
wr(d/'make_release.py',s)
print([r for r in rows if r[0] in ['红绿篮球场','西区网球场','湾岸湖亭','中山广场西楼']])

