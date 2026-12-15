"""Generate the self-contained Cuiheng campus map from the companion map layers.
All geographic input © OpenStreetMap contributors, ODbL 1.0.
"""
from pathlib import Path
from xml.etree import ElementTree as ET
import csv,json,math

d=Path(__file__).resolve().parent
records=list(csv.reader((d/'校园定位表.csv').open(encoding='utf-8-sig')))[1:]
items=ET.parse(d/'纪中地标.kml').findall('.//{*}Placemark')
assert len(items)==len(records)==51
def decode(coords):
    return [tuple(map(float,p.split(',')[:2])) for p in coords.split()]
X,Y=zip(*decode(items[0].findtext('.//{*}coordinates')))
# A local equirectangular projection at the campus latitude. Units in metres.
phi=math.radians((min(Y)+max(Y))/2)
mx=(111412.84*math.cos(phi)-93.5*math.cos(3*phi)+.118*math.cos(5*phi))
my=111132.92-559.82*math.cos(2*phi)+1.175*math.cos(4*phi)
def xy(x,y):return [round((x-min(X))*mx,2),round((max(Y)-y)*my,2)]
data=[]
for i,(row,el) in enumerate(zip(records,items)):
    index,area,name,kind,lon,lat,method,alias,note,urls,_=row
    assert name==el.findtext('{*}name') and int(index)==i+1
    shapes=[]
    for t in ('LinearRing','LineString'):
        for path in el.findall('.//{*}'+t):
            shapes.append([[*xy(*p)] for p in decode(path.findtext('{*}coordinates'))])
    links=urls.split(' | ')
    assert all(u.startswith('https://www.openstreetmap.org/') for u in links)
    data.append(dict(id=i,g=area,n=name,k=kind,ll=[lon,lat],alias=alias,method=method,note=note,url=links,p=xy(float(lon),float(lat)),sh=shapes))
page=r'''<!doctype html><html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>翠亨校园地图 · 中山纪念中学</title>
<style>
:root{--ink:#183e38;--soft:#56736b;--line:#d4ded3;--paper:#fffcf3;--red:#9b3929;--serif:STZhongsong,"Songti SC","Noto Serif CJK SC",serif}
*{box-sizing:border-box}body{margin:0;color:var(--ink);font:14px/1.6 "Microsoft YaHei",sans-serif;background:#f1f3e9}
button,input{font:inherit;color:inherit}a{color:#245e56;text-underline-offset:4px}a:hover{color:#b14b36}button{cursor:pointer;border:0;background:transparent}button:focus-visible,a:focus-visible,input:focus-visible,svg:focus-visible{outline:3px solid #cd8741;outline-offset:-2px}
main{width:min(1580px,96%);margin:auto;padding:22px 0 18px}header,.flex,.groups,.legend,.banner,footer{display:flex;align-items:center;gap:12px;flex-wrap:wrap}header,.flex,footer{justify-content:space-between}
h1,h2,p{margin:0}h1{font:600 clamp(24px,2.35vw,36px)/1.2 var(--serif);letter-spacing:.09em}h2{font:600 23px/1.4 var(--serif)}
header{margin-bottom:17px}header .name{display:flex;align-items:center;gap:15px}
.seal{display:grid;place-items:center;text-align:center;padding:3px;line-height:1.06;font:24px/1.06 STXingkai,KaiTi,serif;color:#fbf4dd;background:#963a2e;box-shadow:inset 0 0 0 2px #963a2e,inset 0 0 0 3px #f9f3e5;border-radius:4px;width:39px;height:61px;transform:rotate(-2deg)}
.over{font-size:12px;color:#537269;letter-spacing:.2em;margin:0 0 4px}.downloads{display:flex;gap:12px;align-items:center}.downloads a{background:#e5eae0;border:1px solid #cedbcf;text-decoration:none;padding:7px 12px;border-radius:6px;font-size:13px}
.mapbox,aside{background:var(--paper);border:1px solid #c7d5c7;border-radius:12px;overflow:hidden}
.groups{gap:6px;margin:0 0 13px}.groups button{border:1px solid #d2dbce;padding:6px 12px;white-space:nowrap;border-radius:30px;font-size:13px}
.groups button[aria-pressed=true]{color:#fff6dd;background:#194e43;border-color:#194e43}
.groups button:hover{box-shadow:inset 0 0 0 1px #6e9582}
#layout{display:grid;grid-template-columns:minmax(0,1fr) clamp(310px,25vw,374px);gap:15px;align-items:stretch}
#deck{position:relative;height:clamp(470px,65vh,850px);background:#f9f9ed;isolation:isolate;overflow:hidden}
#map{width:100%;height:100%;display:block;touch-action:none;cursor:grab;user-select:none}
#map.drag{cursor:grabbing}#map [data-i]{cursor:pointer}
#map .geom,#map .sym{transition:opacity .2s}.geom:not([data-i="0"]):hover .shape,.geom:hover circle{stroke:#82382c;stroke-width:2.5px}
#labels text{font:600 13px "Microsoft YaHei",sans-serif;paint-order:stroke;stroke:#fffef5;stroke-width:3.7px;stroke-linejoin:round;letter-spacing:.4px}#labels .chosen text{font-weight:700;font-size:14px;stroke:none;fill:#fffbe9}#labels g:hover text{fill:#b33d25}#labels g.chosen:hover text{fill:#ffe4b4}
#top,#tools,.compass,#scale{position:absolute;z-index:2}#top{top:15px;left:17px;border-left:3px solid #b1432d;padding-left:11px;pointer-events:none}#zone{font:600 20px/1.4 var(--serif);color:#1d4a41}
.small{font-size:12px;color:var(--soft)}#top .small,#zone{text-shadow:0 0 5px #fff,0 0 3px #fff}
#tools{right:13px;bottom:13px;display:grid;gap:4px}#tools button{width:39px;height:39px;border:1px solid #bdcdbf;border-radius:7px;font-size:23px;line-height:1;background:#fffdf3f5;box-shadow:0 2px 6px #254f4211}#tools button:hover{background:#d2e1d1}
.compass{right:19px;top:13px;pointer-events:none}#scale{bottom:13px;left:17px;pointer-events:none;font:12px/2 Consolas,monospace;text-align:center;border-bottom:2px solid var(--ink);text-shadow:0 0 5px white}#scale:before,#scale:after{content:'';position:absolute;width:2px;height:7px;bottom:0;background:var(--ink)}#scale:before{left:0}#scale:after{right:0}
.legend{gap:7px 14px;padding:11px 15px;border-top:1px solid var(--line);color:#4c675d;font-size:12px}.legend span{display:inline-flex;align-items:center;gap:5px}.dot{display:inline-block;flex:none;width:10px;height:10px;background:var(--tone);border-radius:3px}.legend .road{width:16px;height:3px}
aside{display:flex;flex-direction:column}@media(min-width:791px){aside{contain:size;min-height:0}}
#detail{background:#173f38;color:#f8f4df;padding:15px 17px 16px}#detail .over{color:#c0d9c6;letter-spacing:.1em;font-size:12px}#detail h2{display:inline}#detail .links{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:center;margin-top:8px}
#detail a{font-size:12px;color:#f9d59c}#detail a:hover{color:white}#detail .meta{color:#d2e7d9;font:13px/1.8 Consolas,monospace;margin-top:4px;word-spacing:-1px}
#detail .note{font-size:12px;color:#b5cebf;margin-top:4px}#detail .counter{font:13px Consolas;color:#f0c784}
#searchbox{display:flex;gap:7px;margin:13px 14px 8px;align-items:center;border:1px solid #cad7ce;background:#fffef8;border-radius:7px;padding:0 9px}
#q{width:100%;min-width:0;padding:9px 2px;border:0;background:none}#q::placeholder{color:#7e9287}#count{font-size:12px;white-space:nowrap;color:#567369}#list{height:0;min-height:170px;overflow:auto;flex:1;scrollbar-width:thin;scrollbar-color:#9db6a5 transparent;padding:0 9px 9px}#list button{display:flex;align-items:center;text-align:left;width:100%;gap:9px;padding:9px 8px;border-radius:6px}#list button[aria-current=true]{background:#e0eadf;font-weight:700}#list button:hover{background:#eef2e6}#list .cat{margin-left:auto;color:#58786f;font-size:12px;font-weight:400}#list .sub{padding:10px 9px 6px;border-top:1px solid #e6eadf;font:600 14px/1.6 var(--serif);color:#5c7668;letter-spacing:.06em}#list .sub:first-child{border:0}
.banner{background:#f9edda;border:1px solid #e9d3b4;border-radius:9px;margin-top:14px;padding:13px 16px;color:#704531;gap:10px 22px}.banner strong{font:600 18px/1.5 var(--serif);color:#873626}.banner p{font-size:13px;flex:1;min-width:200px}.banner a{color:#8c3b2e;white-space:nowrap;text-decoration:none;border-bottom:1px solid #cc9d88;font-weight:600}
footer{color:#56756b;font-size:12px;margin:14px 3px 0;gap:6px 12px}#empty{margin:16px 8px}#empty button{color:#9b3929;text-decoration:underline}
@media(max-width:1000px){#layout{grid-template-columns:minmax(0,1fr) 304px}.groups{overflow:auto;flex-wrap:nowrap;padding-bottom:3px;scrollbar-width:thin}.legend{gap:6px 10px}#top .small{max-width:210px}}
@media(max-width:790px){main{width:95%;padding-top:13px}header{margin-bottom:10px;gap:8px}.seal{font-size:19px;width:32px;height:52px}.downloads a{padding:4px 8px;font-size:12px}.downloads{gap:8px}
#layout{display:flex;flex-direction:column;gap:8px}.groups{margin-bottom:5px}#deck{height:clamp(315px,48vh,500px)}.mapbox{position:sticky;top:0;z-index:4;box-shadow:0 4px 20px #17473309}
#zone{font-size:16px}#top{top:10px;left:11px}#top .small{font-size:11px}.legend{font-size:11px;padding:6px 10px;gap:2px 9px}.compass{right:10px;top:6px}#tools{bottom:8px;right:8px;display:flex}#tools button{width:34px;height:34px}#list{height:33vh;flex:auto}#detail{padding:12px 15px}#detail .links{margin-top:6px}#detail h2{font-size:20px}#detail .meta{font-size:12px}#searchbox{margin-top:8px}.banner{padding:10px 12px;gap:7px 14px}.banner p{flex-basis:100%;order:3}.banner a{font-size:13px}}
@media(max-width:480px){.downloads{display:none}.over{font-size:11px}.legend{font-size:10px}.mapbox{position:relative}#deck{height:38vh;min-height:289px}}
@media(max-height:630px){.mapbox{position:relative}}
</style></head>
<body><main>
<header><div class="name"><div class="seal" aria-hidden="true">纪<br>中</div><div><p class="over">中山纪念中学　 /　 翠亨校本部</p><h1>翠亨校园地图</h1></div></div>
<div class="downloads"><a href="./纪中地标.kml" download>Google Earth 图层 ↓</a><a href="./校园定位表.csv" download>校园定位表 ↓</a></div></header>
<nav class="groups" id="groups" aria-label="选择片区"></nav>
<div id="layout"><section class="mapbox" aria-label="校园地图"><div id="deck">
<svg id="map" tabindex="0" role="group" aria-label="校园地标。方向键平移，加减键缩放，键盘可从地名列表选择地点。">
<defs><pattern id="paper" width="32" height="32" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".9" fill="#d6dfcc"/></pattern>
<pattern id="trees" width="13" height="13" patternUnits="userSpaceOnUse" patternTransform="rotate(25)"><rect width="13" height="13" fill="#bad4a6"/><path d="M0 0V13" stroke="#87b084" stroke-width="1.7"/></pattern></defs>
<rect width="100%" height="100%" fill="url(#paper)"/><g id="geos"></g><g id="labels"></g></svg>
<div id="top"><div id="zone">校园全貌</div><div class="small">拖动平移 · 滚轮缩放 · 点选地标</div></div>
<svg class="compass" aria-label="上北下南" width="36" height="60" viewBox="0 0 36 60"><text x="18" y="15" text-anchor="middle" font-size="15" fill="#173f38" font-family="serif">N</text><path d="M18 19L6 53L18 45Z" fill="#9c3425"/><path d="M18 19L30 53L18 45Z" fill="#35564d"/></svg>
<div id="scale"></div><div id="tools"><button title="放大" aria-label="放大" id="plus">+</button><button title="缩小" aria-label="缩小" id="minus">−</button><button id="reset" title="恢复校园全貌" aria-label="恢复校园全貌">⌖</button></div>
</div><div class="legend" id="legend"></div></section>
<aside><section id="detail" aria-live="polite"></section><div id="searchbox"><svg height="20" width="20" viewBox="0 0 24 24" fill="none" stroke="#5f7b70" stroke-width="2" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="M15 15L22 22"/></svg><input type="search" id="q" placeholder="搜索全校地名或类别" aria-label="搜索全校地名或类别"><span id="count"></span></div><div id="list" aria-label="地点列表"></div></aside></div>
<section class="banner"><strong>碑刻近景</strong><p>两块石碑的实地坐标尚未核实，图中暂未标点。点击名称可跳到同目录影片的对应近景。</p><a target="_blank" rel="noopener" href="./纪中·翠亨记忆_1080p.mp4#t=40.3">▶ 纪中人　00:40</a><a target="_blank" rel="noopener" href="./纪中·翠亨记忆_1080p.mp4#t=44.4">▶ 校训碑　00:44</a></section>
<footer><span>公开地图可能缺少新建设施，地名、用途与边界以现场为准。坐标采用 WGS84，外部地图需联网。</span><span><a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap contributors</a> · <a href="https://opendatacommons.org/licenses/odbl/1-0/" target="_blank" rel="noopener">ODbL 1.0</a></span></footer>
</main>
<script>
'use strict';
const D=__DATA__,by=id=>document.getElementById(id),map=by('map'),q=by('q'),ns='http://www.w3.org/2000/svg';
const groups=[...new Set(D.map(d=>d.g))],colors={'边界':['#e5eddb','#799685'],'园林':['url(#trees)','#659765'],'水域':['#8fcbda','#3a91ac'],'校道':['none','#c79546'],'广场':['#ecd095','#b88641'],'生活设施':['#b4acca','#826c9c'],'教学与场馆':['#4b988c','#246f68'],'纪念建筑':['#d47658','#a94d37'],'桥梁':['none','#b64b25']};
const priority=['状元桥','逸仙堂','中山广场','天象馆','萧友梅艺术馆','文昌阁','图书馆','庆龄堂（体育馆）','心境湖','逸仙湖','兰溪湖','哲生广场','丹心亭','庆龄广场','寿屏公园','香山书房','小球馆','科学馆','一号食堂','校友楼','职工宿舍','高三理科','艺术馆','寿屏堂','皓东堂'];
let area=0,active=0,rows=D.slice(1),W=1,H=1,S=1,minS=1,cx=0,cy=0,drag=null;
const box=a=>{let v=a.flatMap(d=>d.sh.length?d.sh.flat():[d.p]),X=v.map(p=>p[0]),Y=v.map(p=>p[1]);return [Math.min(...X),Math.min(...Y),Math.max(...X),Math.max(...Y)]};
const full=box([D[0]]);
function svg(tag,attrs,parent){let a=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))a.setAttribute(k,v);parent.appendChild(a);return a}
function geo(d){
 let g=svg('g',{'data-i':d.id,class:'geom'},by('geos'));d.el=g;
 const [fill,stroke]=colors[d.k];
 if(d.id!==0)svg('title',{},g).textContent=d.n;
 for(const part of d.sh){
  const line=d.k==='校道'||d.k==='桥梁';
  const path='M'+part.map(v=>v.join(',')).join('L')+(line?'':'Z');
  if(line)svg('path',{d:path,stroke:'#fff8e6','stroke-width':d.k==='桥梁'?6:4,fill:'none','vector-effect':'non-scaling-stroke'},g);
  svg('path',{d:path,fill,stroke,'stroke-width':line?d.k==='桥梁'?3.4:1.9:1.2,'stroke-linejoin':'round','vector-effect':'non-scaling-stroke',class:'shape'},g);
  if(line)svg('path',{d:path,stroke:'transparent','stroke-width':8,fill:'none','vector-effect':'non-scaling-stroke'},g);
 }
 if(!d.sh.length)svg('circle',{cx:d.p[0],cy:d.p[1],r:6,fill,stroke},g);
}
for(let k of Object.keys(colors))for(let d of D)if(d.k===k)geo(d);
function dot(k){return '<i class="dot '+(k==='校道'||k==='桥梁'?'road':'')+'" style="--tone:'+colors[k][1]+'"></i>'}
by('legend').innerHTML=['纪念建筑','教学与场馆','生活设施','广场','水域','园林','桥梁','校道'].map(k=>'<span>'+dot(k)+k+'</span>').join('');
function fit(a,focus=false){
 let [x,y,u,v]=box(a.length?a:[D[0]]);
 let margin=W<500?25:49;
 S=Math.max(minS,Math.min((W-2*margin)/Math.max(1,u-x),(H-110)/Math.max(1,v-y),focus?4.9:2.35));
 cx=(x+u)/2;cy=(y+v)/2;render()
}
function render(){
 const padX=.28*W/S,padY=.28*H/S;
 cx=Math.max(full[0]-padX,Math.min(full[2]+padX,cx));cy=Math.max(full[1]-padY,Math.min(full[3]+padY,cy));
 const T=W/2-cx*S,U=H/2-cy*S;
 by('geos').setAttribute('transform','translate('+T+' '+U+') scale('+S+')');
 const allowed=new Set(rows.map(x=>x.id));
 const filtered=area!==0||q.value.trim()!=='';
 for(let d of D){
  d.el.style.opacity=!d.id?1:d.id===active?1:!allowed.has(d.id)?(active?.56:.32):active?.78:.94;
  for(let p of d.el.querySelectorAll('.shape')){p.style.stroke=active&&active===d.id?'#9d2b1e':'';p.style.strokeWidth=active&&active===d.id?'3.4':''}
 }
 const L=by('labels');L.replaceChildren();
 const rank=d=>d.id===active?-1:priority.includes(d.n)?priority.indexOf(d.n):100+d.id;
 const occupied=[[0,0,Math.min(W*.7,230),63],[W-56,0,W,76],[0,H-43,157,H],[W-142,H-51,W,H],[W-56,H-151,W,H]];
 let a=(active?D.slice(1):rows).filter(d=>d.k!=='校道'||d.id===active||(allowed.has(d.id)&&filtered)||S>1.3).sort((a,b)=>rank(a)-rank(b));
 for(let d of a){
  const x=d.p[0]*S+T,y=d.p[1]*S+U,sel=d.id===active;
  if(x<1||y<1||x>W-1||y>H-1)continue;
  if(!sel&&!filtered&&S<.7&&rank(d)>Math.max(7,Math.floor(S*37)))continue;
  let t=d.n.replace('（体育馆）',''),w=t.length*(sel?15.5:13.5)+(sel?16:5),h=sel?25:21;
  const spaced=sel||S>1,dy=spaced?24:15;
  let options=[[0,-dy],[0,dy],[w/2+10,0],[-w/2-10,0],[w/2+8,-dy],[-w/2-8,-dy],[w/2+8,dy],[-w/2-8,dy]];
  let ok=false,ax,ay;
  for(let [dx,sy] of options){
   ax=x+dx;ay=y+sy;let b=[ax-w/2-2,ay-h/2,ax+w/2+2,ay+h/2];
   if(b[0]<3||b[1]<5||b[2]>W-3||b[3]>H-4)continue;
   if(occupied.some(z=>b[0]<z[2]&&b[2]>z[0]&&b[1]<z[3]&&b[3]>z[1]))continue;
   occupied.push(b);ok=true;break;
  }
  if(!ok)continue;
  let g=svg('g',{'data-i':d.id,class:sel?'chosen':'sym'},L);
  if(sel)svg('circle',{cx:x,cy:y,r:12,fill:'#b8412833',stroke:'#ab3b26','stroke-width':1.5},g);
  svg('path',{d:'M'+x+' '+y+'L'+ax+' '+ay,fill:'none',stroke:sel?'#a53421':'#5c7263','stroke-width':sel?1.5:.9},g);
  svg('circle',{cx:x,cy:y,r:sel?6:3.1,fill:sel?'#b73521':colors[d.k][1],stroke:'#fffdf5','stroke-width':1.4},g);
  svg('rect',{x:ax-w/2,y:ay-h/2,width:w,height:h,rx:4,fill:sel?'#a03926':'transparent'},g);
  svg('text',{x:ax,y:ay+.4,'text-anchor':'middle','dominant-baseline':'central',fill:d.k==='水域'?'#205d70':d.k==='校道'?'#845a23':'#193e36'},g).textContent=t;
 }
 if(active&&L.querySelector('.chosen'))L.appendChild(L.querySelector('.chosen'));
 const m=[500,200,100,50,20,10,5,2,1].find(n=>n*S<=Math.min(125,W*.35))||1;by('scale').style.width=m*S+'px';by('scale').textContent=m+' 米';
}
function details(){
 let d=D[active],home=!active;
 let dst=home?1870:d.k==='校道'?980:520;
 let href='https://earth.google.com/web/@'+d.ll[1]+','+d.ll[0]+',16a,'+dst+'d,35y,0h,0t,0r';
 let a=(url,txt)=>'<a target="_blank" rel="noopener" href="'+url+'">'+txt+' ↗</a>';
 const grp=area?groups[area]:'翠亨校本部';const info=area||q.value.trim()?(q.value.trim()?'全校搜索':'本组')+'　·　'+rows.length+' 项':'39 处地标与景观　·　11 条校道';
 by('detail').innerHTML='<div class="over">'+(home?grp:d.g+'　·　'+d.k)+'</div><div class="flex"><h2>'+(home?'中山纪念中学':d.n)+'</h2><span class="counter">'+(home?'WGS84':String(d.id).padStart(2,'0')+' / 50')+'</span></div><div class="meta">'+(home?info:d.ll[0]+'° E　'+d.ll[1]+'° N')+'</div><div class="note">'+(home?'选择地名可查看位置、坐标和地图来源。':d.method+'。'+d.note)+'</div><div class="links">'+a(href,'Google Earth')+d.url.map((u,i)=>a(u,d.url.length>1?'来源 '+(i+1):'OpenStreetMap')).join('')+'</div>';
}
function select(i){
 if(i===0){reset();return}
 if(!rows.some(d=>d.id===i)){area=0;q.value='';refresh()}
 active=i;by('zone').textContent=D[i].n;details();fit([D[i]],true);
 for(let b of by('list').querySelectorAll('button')){let ok=Number(b.dataset.i)===i;b.setAttribute('aria-current',ok);if(ok){const r=b.getBoundingClientRect(),s=by('list').getBoundingClientRect();if(r.top<s.top||r.bottom>s.bottom)by('list').scrollTop+=r.top-s.top-s.height*.42}}
 if(W<770&&by('deck').getBoundingClientRect().top<0)by('deck').scrollIntoView({block:'start'});
}
function refresh(){
 active=0;let t=q.value.replace(/\s/g,'').trim();
 rows=D.slice(1).filter(d=>(!area||d.g===groups[area])&&[d.n,d.g,d.k,d.alias].some(s=>s.includes(t)));
 by('zone').textContent=t?'搜索结果':area?groups[area]:'校园全貌';
 by('count').textContent=rows.length+' 项';
 for(let b of by('groups').children)b.setAttribute('aria-pressed',Number(b.dataset.g)===area);
 let L=by('list');L.replaceChildren();L.scrollTop=0;
 let group='';
 for(let d of rows){
  if(group!==d.g){const sub=document.createElement('div');sub.className='sub';sub.textContent=group=d.g;L.appendChild(sub)}
  const b=document.createElement('button');b.dataset.i=d.id;b.innerHTML=dot(d.k)+'<span>'+d.n+'</span><span class="cat">'+d.k+'</span>';b.onclick=()=>select(d.id);L.appendChild(b)
 }
 if(!rows.length){L.innerHTML='<div id="empty">'+(/纪中人|校训|碑|祖国|才华/.test(t)?'石碑的坐标尚未核实，近景见下方影片。':'没有找到对应地名，请尝试较短的关键词。')+'<button>查看全部</button></div>';L.querySelector('button').onclick=reset}
 details();fit(area||t?rows:[D[0]],rows.length===1);
}
function reset(){area=0;q.value='';refresh();by('groups').scrollLeft=0}
groups.forEach((s,i)=>{let b=document.createElement('button');b.textContent=i?s:'全校';b.dataset.g=i;b.onclick=()=>{area=i;q.value='';refresh()};by('groups').appendChild(b)});
q.oninput=()=>{area=0;refresh()};q.onkeydown=e=>{if(e.key==='Enter'&&rows.length)select(rows[0].id);if(e.key==='Escape')reset()};
function zoom(r,x=W/2,y=H/2){
 let old=S;S=Math.max(minS,Math.min(14,S*r));cx+=(x-W/2)*(1/old-1/S);cy+=(y-H/2)*(1/old-1/S);render();
}
by('plus').onclick=()=>zoom(1.55);by('minus').onclick=()=>zoom(1/1.55);by('reset').onclick=reset;
map.onwheel=e=>{e.preventDefault();let r=map.getBoundingClientRect();zoom(Math.exp(Math.max(-.43,Math.min(.43,-e.deltaY*.003))),e.clientX-r.left,e.clientY-r.top)};
map.onpointerdown=e=>{if(e.button!==0)return;drag=[e.clientX,e.clientY,cx,cy,e.target.closest('[data-i]')?.dataset.i];map.setPointerCapture(e.pointerId)};
map.onpointermove=e=>{if(!drag)return;let [x,y,a,b]=drag,dx=e.clientX-x,dy=e.clientY-y;if(Math.hypot(dx,dy)<4)return;map.classList.add('drag');cx=a-dx/S;cy=b-dy/S;render()};
map.onpointerup=e=>{let p=drag;drag=null;map.classList.remove('drag');if(p&&p[4]&&Math.hypot(e.clientX-p[0],e.clientY-p[1])<5)select(Number(p[4]))};
map.onpointercancel=()=>{drag=null;map.classList.remove('drag')};
map.onkeydown=e=>{let k=e.key;if(k.startsWith('Arrow')){e.preventDefault();cx+=((k==='ArrowRight')-(k==='ArrowLeft'))*70/S;cy+=((k==='ArrowDown')-(k==='ArrowUp'))*70/S;render()}else if(k==='+'||k==='=')zoom(1.5);else if(k==='-')zoom(1/1.5);else if(k==='Home'||k==='Escape')reset()};
function size(){W=map.clientWidth;H=map.clientHeight;minS=Math.min((W-18)/(full[2]-full[0]),(H-30)/(full[3]-full[1]))*.8;if(active)fit([D[active]],true);else fit(area||q.value.trim()?rows:[D[0]])}
size();refresh();new ResizeObserver(size).observe(map);
</script></body></html>'''
target=d/'校园地图.html'
target.write_text(page.replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':'))),encoding='utf8')
print(target, target.stat().st_size, len(data))

