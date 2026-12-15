"""A clickable camera-space index. Register to final frame only."""
from pathlib import Path
from urllib.parse import quote
from proj import projected
import json,re
d=Path(__file__).parent
full=(d/'晨光全景.jpg').exists()
img='晨光全景.jpg' if full else 'tests/f1952.jpg'
pos=projected(1952)
info=json.loads(re.search(r'const data=(.+);',(d/'建筑导览.html').read_text(encoding='utf8')).group(1))
dates={i[0]:i[2]/30 for i in info}
tags=[(91,535,241,'西门综合教学楼'),(24,790,241),(25,948,241),(68,1118,241),(44,1357,241,'北区学生公寓'),
 (14,271,390,'南区学堂'),(69,269,488),(89,269,550),(67,249,609),(62,222,700,'丹心亭'),
 (73,415,888),(70,595,888),(71,760,888),(0,956,888),(1,1132,888),(66,1300,888),
 (50,1714,370,'北山教工宿舍'),(80,1730,485),(83,1730,563),(53,1730,642),(59,1730,765,'东区楼群')]
def text(x,y,s,cls=''):
 return f'<text class="{cls}" x="{x}" y="{y}" text-anchor="middle">{s}</text>'
def link(n,label):
 return f'<a href="./建筑导览.html#{quote(n)}" aria-label="定位到{label}">'
def tag(i,a,b,lab=None):
 _,name,x,y=pos[i];label=lab or name
 if i==62:name='丹心亭（操场南）'
 t=dates[name];ts=f'{int(t):02d}.{int(t*10)%10} 秒'
 k='r' if 1600<a else 'l' if a<300 else 'b' if b>800 else 't'
 w=len(label)*25+48
 if k in ['r','l']:
  s=1 if k=='l' else -1
  px=a+w/2*s;py=b
  knee=x-s*min(abs(x-px)*.53,abs(y-py)*1.2+17)
  if i==83:knee=1518
  if i==14:knee=417
  path=f'M{px},{py} H{knee} L{x},{y}'
 else:
  s=1 if k=='t' else -1
  px=a;py=b+s*22
  knee=y-s*min(abs(py-y)*.6,abs(a-x)*.6+29)
  if i==71:knee=812
  if i==70:knee=789
  path=f'M{px},{py} V{knee} L{x},{y}'
  if i==71:path=f'M{px},{py} V833 L827,779 L{x},{y}'
 tone='#8de4df' if i in (69,89,80,67) else '#ffdb93'
 return link(name,label)+f'<g class="pin" style="--tone:{tone}"><title>{label}　{ts}</title><path class="under" d="{path}"/><path class="lead" d="{path}"/><circle class="point" cx="{x}" cy="{y}" r="7"/><circle fill="white" cx="{x}" cy="{y}" r="2.8"/><rect class="tab" x="{a-w/2}" y="{b-23}" width="{w}" height="46" rx="7"/>'+text(a,b+8,label,'name')+'</g></a>'
page="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>翠亨全景 · 中山纪念中学</title>
<style>
*{box-sizing:border-box}body{background:#071b1c;color:#f8f3e3;margin:0;font:16px/1.6 "Microsoft YaHei",sans-serif}a,button{color:inherit;font:inherit;text-underline-offset:6px;cursor:pointer}
nav{margin:auto;max-width:1850px;display:flex;gap:26px;align-items:center;padding:16px 3%;font-size:15px}nav strong{color:#f6d8a7}nav span{margin-right:auto;color:#afc5c4;font-size:13px}button{border:1px solid #8da2a0;border-radius:5px;padding:4px 16px;background:transparent}nav a:hover,button:hover{color:#fbca79}
.figure{width:min(100%, calc((100vh - 72px)*16/9));margin:auto}svg{width:100%;height:auto;display:block;overflow:hidden;font-family:STZhongsong,SimSun,serif;fill:#f9f6e9}
.under{fill:none;stroke:#06171d;stroke-width:4.5;opacity:.57}.lead{stroke:var(--tone);fill:none;stroke-width:1.65}.point{fill:var(--tone);stroke:#1a2430;stroke-width:2.4}.tab{fill:#06242a;fill-opacity:.91;stroke:var(--tone);stroke-width:1.4}
.name{font-size:24px;letter-spacing:1px}.pin{cursor:pointer}.pin:hover .tab,a:focus-visible .tab{fill:var(--tone);fill-opacity:1}.pin:hover .name,a:focus-visible .name{fill:#0c292e}.pin:hover .point{stroke:white;stroke-width:7}.pin:hover .lead{stroke-width:3.4}.flat .art{display:none}
.little{fill:#ffda9a;font:16px Georgia,serif;letter-spacing:5px}.head{font:72px STXingkai,KaiTi,cursive;letter-spacing:9px}.cap{letter-spacing:8px;font-size:25px}.credit{fill:#d0dcd8;font:18px 'Microsoft YaHei',sans-serif;letter-spacing:2px}
@media(max-width:850px){nav{gap:14px;font-size:13px;flex-wrap:wrap}nav span{display:none}body{overflow:auto}.figure{min-width:1000px}nav{position:sticky;left:0;width:100vw}}
</style></head>
<body><nav><strong>翠亨全景</strong><span>点击地名即可回到影片中的对应画面</span><a href="./建筑导览.html">影片导览</a><a href="./校园地图.html">校园地图</a><button id="toggle">隐藏标注</button></nav>
<main class="figure"><svg id="pic" viewBox="0 0 1920 1080" role="group" aria-label="中山纪念中学翠亨校本部三维全景">
<defs><linearGradient id="shade" x1="0" x2="0" y1="0" y2="1">
<stop offset="0" stop-color="#020e18" stop-opacity=".86"/><stop offset=".35" stop-color="#072326" stop-opacity=".05"/><stop offset=".66" stop-color="#092329" stop-opacity=".04"/><stop offset="1" stop-color="#020f19" stop-opacity=".95"/></linearGradient>
<radialGradient id="sun" cx=".08" cy=".06" r=".56"><stop offset="0" stop-color="#ffb755" stop-opacity=".35"/><stop offset="1" stop-color="#ffd99a" stop-opacity="0"/></radialGradient></defs>
<image href="__IMG__" width="1920" height="1080"/>
<g class="art"><rect width="1920" height="1080" fill="url(#shade)"/><rect width="1920" height="1080" fill="url(#sun)"/>
<text class="head" x="83" y="120">中山纪念中学</text>
<path d="M612,67 V124" stroke="#d6bb87" stroke-width="1"/>
<text class="cap" x="660" y="90">翠亨校本部</text><text class="little" x="662" y="124">CUIHENG CAMPUS</text>
<text class="cap" x="1830" y="90" text-anchor="end">三维全景导览</text><text class="little" x="1821" y="125" text-anchor="end">SINCE 1934</text>
__TAGS__
<path d="M96,974 H1824" stroke="#c4d6c0" stroke-opacity=".6"/>
<text class="credit" x="96" y="1021">广东 · 中山 · 南朗　　翠亨校本部　／　图中位置依据三维模型标注</text>
<text x="1824" y="1021" text-anchor="end" class="cap" fill="#ffdb93">天下为公　敢为人先</text>
</g></svg></main>
<script>document.getElementById('toggle').onclick=function(){let flat=document.querySelector('#pic').classList.toggle('flat');this.textContent=flat?'显示标注':'隐藏标注'}</script>
</body></html>""".replace('__TAGS__','\n'.join(tag(*args) for args in tags)).replace('__IMG__',img)
(d/'翠亨全景.html').write_text(page,encoding='utf8')
print('panorama',len(tags),img)
