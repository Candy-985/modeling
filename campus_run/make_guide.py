"""Generate an entirely local 30 fps building guide from the render camera."""
import json
import numpy as np
from pathlib import Path
d=Path(__file__).resolve().parent
def read(key):
 return json.loads((d/(key+'.json')).read_text(encoding='utf-8-sig'))
marks=read('coverage')
from visible import clear_frames
vis=clear_frames()
chosen={'萧友梅艺术馆':462,'西侧教学楼':365,'鹤龄堂':169,'逸仙湖东翼':355,'山顶亭':231,'东办公楼':620,'状元桥':423,'西区网球场':376,'北区篮球场':336,'南区网球场':391,'新华学堂南楼':371,'慕贞堂':561}
p=np.load(d/'results.npy')
cam=np.array(read('route'))
assert p.shape==(len(cam),len(marks),3)
points=[]
for i,(name,*xyz) in enumerate(marks):
 available=np.array(vis[name])
 if name in chosen:
  assert chosen[name] in available,name
  available=np.array([chosen[name]])
 assert len(available)>0
 x,y,z=p[available,i].T
 fscale=cam[available,6]/z
 # Favor centered and legible views with a few adjacent unobstructed frames.
 speed=np.linalg.norm(np.gradient(p[:,i,:2],axis=0),axis=1)[available]
 stable=np.convolve(np.isin(np.arange(len(cam)),available).astype(float),np.ones(13)/13,'same')[available]
 score=np.minimum(1,np.log1p(6*fscale)/1.25)-.55*(x*x+.72*y*y)-np.minimum(.55,speed*3)+.22*stable
 score-=((x<-.32)&(y<-.4))*.48
 windows={'校园牌坊':(150,155),'逸仙堂':(185,212),'状元桥':(413,445),'萧友梅艺术馆':(456,478),'田径场':(494,538),'天象馆':(555,600),'南门':(623,649),'校史馆与大礼堂':(338,376),'体育馆':(338,376),'十泳道游泳池':(338,376)}
 if name in windows:
  lo,hi=windows[name]
  score+=1.7*((available>=lo)&(available<=hi))
 if name in ['田径场','十泳道游泳池','状元桥']:score+=.25*(cam[available,2]>50)
 j=np.argmax(score)
 f=int(available[j])
 lab={'丹心亭操场南':'丹心亭（操场南）','湖亭湾岸':'湾岸湖亭'}.get(name,name)
 if '翼廊' in name:lab=name.split('翼廊')[0]+('东廊' if '.001' in name else '西廊')
 for key in ('北山教工宿舍','膳堂与综合楼','东区浅色建筑组'):
  if name.startswith(key):lab=key+' 0'+str(1+(int(name[-1]) if '.' in name else 0))
 if i<8 or name=='南门':g='纪念建筑与校门'
 elif i in range(62,67) or i in [69,79,80]:g='水岸与园林'
 elif i in [24,68,71,72] or 73<=i<=78:g='体育与场馆'
 elif 34<=i<=57:g='生活区'
 else:g='教学与文化'
 point=[lab,g,f,round(float(x[j]+1)*50,3),round(float(1-y[j])*50,3)]
 assert 0<point[3]<100 and 0<point[4]<100
 points.append(point)
points.sort(key=lambda q:q[2])
print(len(points),points[:4],points[-4:])
html="""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>中山纪念中学 · 建筑导览</title>
<style>
*{box-sizing:border-box}body{background:#08191e;color:#f7f1de;margin:0;font:15px/1.6 "Microsoft YaHei","PingFang SC",sans-serif}main{margin:auto;width:min(94%,1480px);padding:4vh 0}header,.row,.tools,.nav{display:flex;align-items:center;justify-content:space-between;gap:10px}header{padding-bottom:20px}h1{font:600 clamp(23px,2.4vw,38px)/1.35 STZhongsong,"Songti SC",serif;margin:0;letter-spacing:2px}.gold,small{color:#f4ca85}.gold{letter-spacing:2px;font-size:13px}small{font:13px/1.5 Consolas,monospace}header>span{padding:3px 11px;border:1px solid #717154;color:#f4ca85;border-radius:3px;letter-spacing:2px;white-space:nowrap}.layout{display:grid;grid-template-columns:minmax(0,1fr) clamp(320px,26vw,394px);gap:22px}.stage{position:relative;aspect-ratio:16/9;background:#000d12;border-radius:10px;overflow:hidden;box-shadow:0 8px 30px #0004}video{display:block;width:100%;height:100%}#dot{position:absolute;width:14px;height:14px;border:2px solid #fffbea;background:#f5b650;box-shadow:0 0 0 4px #19252cbb,0 0 0 6px #ffd48999,0 0 18px #fbbb69;transform:translate(-50%,-50%);border-radius:50%;pointer-events:none}.nav{flex-wrap:wrap;min-height:54px;margin-top:10px}.nav .tools{gap:5px}h2{font:600 21px/1.4 STZhongsong,"Songti SC",serif;margin:0}button,input{font:inherit;line-height:1.4;color:inherit;background:#112a30;border:1px solid #30494c;border-radius:6px;padding:8px 12px}button{cursor:pointer}button:hover,button[aria-pressed=true]{border-color:#f5ca83;background:#243a39;color:#ffdf9c}button:focus-visible,input:focus-visible{outline:2px solid #ffd694;outline-offset:1px}#note,footer{font-size:13px;color:#acbfbd;line-height:1.7}aside{padding:17px;background:#10282e;border:1px solid #243f44;border-radius:10px;display:flex;flex-direction:column;gap:13px}input{width:100%;background:#091d22;padding:10px 12px}input::placeholder{color:#93acac}#categories{display:flex;flex-wrap:wrap;gap:5px}#categories button{font-size:13px;padding:5px 8px}#list{height:0;flex:auto;min-height:260px;overflow:auto;scrollbar-width:thin;scrollbar-color:#698483 transparent;padding:2px 6px 2px 2px}#list button{width:100%;background:transparent;border:none;border-radius:4px;padding:10px;text-align:left}#list button+button{border-top:1px solid #234044}#list button:hover,#list button[aria-pressed=true]{background:#204046;color:#ffdf9c}.bar{display:flex;flex-wrap:wrap;align-items:center;gap:8px}#alert{color:#ffdb9f}footer{border-top:1px solid #243d42;margin-top:25px;padding-top:14px}.sub{font-size:13px;color:#b4c9c7}.hero{display:flex;flex-direction:column}#play{background:#edc687;color:#11232a}#label{max-width:100%}#stamp{font-variant-numeric:tabular-nums}.row b{font-weight:400}#list .row{gap:5px}@media(max-width:910px){.layout{grid-template-columns:1fr;gap:12px}main{padding:16px 0}header{padding-bottom:12px}aside{padding:13px}#list{min-height:42vh}#note{margin:5px 0 0}.nav{gap:6px}.nav button{font-size:13px;padding:7px 9px}.hero{position:sticky;top:0;z-index:3;background:#08191e;padding:6px 0 10px}h2{font-size:18px}}@media(max-width:470px){header>span{font-size:11px}.gold{font-size:11px}#dot{width:11px;height:11px}#note{display:none}}
</style></head>
<body><main>
<header><div><div class="gold">翠亨校本部 · 全校飞越</div><h1>中山纪念中学</h1></div><span>建筑导览</span></header>
<div class="layout"><section class="hero">
<div class="stage"><video id="film" controls playsinline preload="metadata" src="./纪中·全校飞越_1080p.mp4"></video><span id="dot" hidden></span></div>
<div class="nav"><div aria-live="polite"><h2 id="label">全校飞越</h2><div class="sub" id="stamp">一镜到底　·　25.1 秒</div></div>
<div class="tools"><button id="play">播放</button><button id="restart">从头看</button><button id="half" aria-pressed="false">0.5× 慢放</button></div></div>
<p id="note">选择名称可暂停在推荐画面，金色圆点标出大致位置。播放后圆点自动隐藏。</p>
<div id="alert" hidden role="alert">请将本页与「纪中·全校飞越_1080p.mp4」放在同一文件夹，再刷新页面。</div>
</section>
<aside><div class="row"><h2>建筑与景观</h2><span class="sub" id="count"></span></div>
<input type="search" id="find" placeholder="查找校园牌坊、状元桥…" aria-label="查找建筑与景观">
<div id="categories"></div><div id="list"></div></aside></div>
<footer>按推荐画面出现的先后排序。导览依据三维校园模型和相机投影估算，点位包含楼栋、翼廊、场馆和景观。重复楼群的编号仅用于区分模型中的位置。</footer>
</main>
<script>
'use strict';
const data=__DATA__;
const el=id=>document.getElementById(id),film=el('film'),dot=el('dot'),list=el('list'),cat=el('categories');
let group='全部',active=null,pending=null;
function stamp(frame){return '00:'+Math.floor(frame/30).toString().padStart(2,'0')+'.'+Math.floor(frame%30/3)}
function promptError(){el('alert').hidden=false}
function draw(){
 const t=el('find').value.replaceAll(' ','');
 const rows=data.filter(p=>(group==='全部'||p[1]===group)&&p[0].replaceAll(' ','').includes(t));
 el('count').textContent=rows.length+' 处';list.replaceChildren();
 for(const p of rows){
  const b=document.createElement('button');b.className='row';b.dataset.name=p[0];b.setAttribute('aria-pressed',p===active);
  const name=document.createElement('b');name.textContent=p[0];const time=document.createElement('small');time.textContent=stamp(p[2]);b.append(name,time);b.onclick=()=>locate(p);list.append(b);
 }
 if(!rows.length)list.textContent='未找到匹配项，请切换分组或清空搜索。';
 list.scrollTop=0;
}
function showPin(){
 if(!active||film.seeking||!film.paused||Math.abs(film.currentTime*30-active[2]-.4)>.65)return;
 dot.style.left=active[3]+'%';dot.style.top=active[4]+'%';dot.hidden=false;film.controls=false;
}
function reset(){
 active=pending=null;dot.hidden=true;film.controls=true;
 el('label').textContent='全校飞越';el('stamp').textContent='一镜到底　·　25.1 秒';
 list.querySelectorAll('[aria-pressed=true]').forEach(b=>b.setAttribute('aria-pressed',false));
}
function locate(p){
 film.pause();dot.hidden=true;active=p;
 el('label').textContent=p[0];el('stamp').textContent=p[1]+'　·　'+stamp(p[2]);
 list.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.name===p[0]));
 if(film.readyState<1){pending=p;if(film.error)promptError();return}
 pending=null;film.currentTime=(p[2]+.4)/30;showPin();
}
for(const n of ['全部','纪念建筑与校门','教学与文化','生活区','体育与场馆','水岸与园林']){
 const b=document.createElement('button');b.textContent=n;b.setAttribute('aria-pressed',n===group);
 b.onclick=()=>{group=n;for(const k of cat.children)k.setAttribute('aria-pressed',k===b);draw()};cat.append(b)
}
film.onloadedmetadata=()=>{el('alert').hidden=true;if(pending)locate(pending)};
film.onseeking=()=>{dot.hidden=true;if(active&&Math.abs(film.currentTime*30-active[2]-.4)>.65)reset()};
film.onseeked=showPin;film.onerror=promptError;if(film.error)promptError();
film.onplay=()=>{reset();el('play').textContent='暂停'};
film.onclick=()=>{if(!film.controls&&film.paused)film.play().catch(promptError)};
film.onpause=()=>{el('play').textContent='播放'};
el('play').onclick=()=>film.paused?film.play().catch(promptError):film.pause();
el('restart').onclick=()=>{reset();film.currentTime=0;film.play().catch(promptError)};
el('half').onclick=()=>{film.playbackRate=film.playbackRate===.5?1:.5};
film.onratechange=()=>el('half').setAttribute('aria-pressed',film.playbackRate===.5);
el('find').oninput=draw;draw();
</script></body></html>"""
(d/'建筑导览.html').write_text(html.replace('__DATA__',json.dumps(points,ensure_ascii=False)),encoding='utf8')


