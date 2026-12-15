"""Build a local guide for the 30 fps film with direct first-hit checks."""
import json
from pathlib import Path
import numpy as np

d = Path(__file__).resolve().parent

def read(key):
    return json.loads((d / (key + '.json')).read_text(encoding='utf-8-sig'))

marks, rays = read('coverage'), read('rays')
cam = np.asarray(read('route')[:1553])
p = np.load(d / 'results.npy')[:1553]
assert p.shape == (len(cam), len(marks), 3) == (1553, 98, 3)
chosen = {'纪中人':1210, '校训碑':1331, '状元桥':718, '萧友梅艺术馆':779,
          '西门综合教学楼':620, '文昌阁':266, '哲生广场':380}
starts = {0:'中门', 66:'文昌阁', 67:'艺术馆', 68:'游泳池', 69:'状元桥', 70:'南门',
          71:'天象馆', 72:'西看台', 73:'田径场', 74:'篮球场', 83:'哲生广场',
          84:'六角碑壁', 85:'纪中人', 86:'校训碑', 87:'中山广场', 88:'庆龄广场',
          92:'综合楼 · 天井花园'}
exact = {75:'篮球场组', 76:'网球场组.002', 77:'网球场组.001', 78:'网球场组', 
         79:'映波 · 逸仙湖', 80:'映波 · 北区 · 心境湖', 89:'映波 · 湖区 · 曲岸与长桥', 
         90:'登山路 · 石阶', 91:'综合楼 · 五层校舍 2',
         **{i:'综合楼 · 五层校舍 '+str(i-92) for i in range(93,98)}}

def clean(s):
    return s.replace(' ', '').replace('·', '')

def direct(i,name,ob):
    obj = ob.removeprefix('晚 · ').removeprefix('暮 · ').removesuffix(' · 建筑细部')
    if i in exact:
        return obj == exact[i]
    if i in starts or 1 <= i <= 7:
        return obj.startswith(starts.get(i, name)+' · ') and '侧门房' not in obj
    return clean(name) == clean(obj)

def category(i):
    if i <= 7 or i in (66,70): return '纪念建筑与校门'
    if 83 <= i <= 88: return '碑刻与广场'
    if 62 <= i <= 65 or i in (69,79,80,89,90): return '水岸与园林'
    if i in (24,25,68) or 71 <= i <= 78: return '体育与场馆'
    if 38 <= i <= 51 or 53 <= i <= 57 or i in (81,82): return '生活区'
    return '教学与文化'

windows = {0:(150,155), 1:(185,220), 4:(165,174), 5:(165,174), 84:(171,200), 
           87:(1430,1459), 90:(240,270), 68:(492,535), 24:(530,585), 25:(512,544),
           79:(510,555), 88:(510,555), 89:(645,720), 62:(840,875), 73:(843,896),
           72:(820,825), 70:(1105,1117), 71:(966,1030), 74:(1045,1082),
           **dict.fromkeys(range(59,62),(288,337)), **dict.fromkeys(range(38,58),(350,506)),
           **dict.fromkeys(range(34,38),(378,520)), **dict.fromkeys(range(91,98),(590,645)),
           **dict.fromkeys(range(16,20),(568,650)), **dict.fromkeys(range(8,16),(645,690))}
points = []
for i,(name,*xyz) in enumerate(marks):
    available = np.array([int(fr) for fr,(_,ob) in rays[name].items()
                          if 150 <= int(fr) < 1460 and direct(i,name,ob)], dtype=int)
    assert len(available), name
    x,y,z = p[available,i].T
    scale = cam[available,6]/z
    speed = np.linalg.norm(np.gradient(p[:,i,:2],axis=0),axis=1)[available]
    stable = np.convolve(np.isin(np.arange(len(cam)),available).astype(float),np.ones(13)/13,'same')[available]
    score = np.minimum(1,np.log1p(6*scale)/1.25)-.55*(x*x+.72*y*y)-np.minimum(.55,speed*3)+.22*stable
    score -= ((x<-.32)&(y<-.4))*.48 + .2*(np.maximum(abs(x),abs(y))>.78)
    if i in windows:
        a,b = windows[i]
        score += .23*((available>=a)&(available<=b))
    if i in (68,73): score += .25*(cam[available,2]>50)
    if i == 94: score -= .65*(abs(available-620)<10)
    f = chosen.get(name,int(available[np.argmax(score)]))
    assert f in available, name
    x,y,z = p[f,i]
    lab = {'丹心亭操场南':'丹心亭（操场南）','湖亭湾岸':'湾岸湖亭'}.get(name,name)
    if '翼廊' in name:
        lab = name.split('翼廊')[0]+('东廊' if '.001' in name else '西廊')
    point = [lab,category(i),f,round(float(x+1)*50,3),round(float(1-y)*50,3)]
    assert 0<point[3]<100 and 0<point[4]<100 and z>0, name
    points.append(point)
points.sort(key=lambda q:q[2])
assert len(set(q[0] for q in points)) == 98
html=r'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>中山纪念中学 · 建筑导览</title>
<style>
*{box-sizing:border-box}body{background:#08191e;color:#f7f1de;margin:0;font:15px/1.6 "Microsoft YaHei","PingFang SC",sans-serif}main{margin:auto;width:min(94%,1480px);padding:4vh 0}header,.row,.tools,.nav{display:flex;align-items:center;justify-content:space-between;gap:10px}header{padding-bottom:20px}h1{font:600 clamp(23px,2.4vw,38px)/1.35 STZhongsong,"Songti SC",serif;margin:0;letter-spacing:2px}.gold,small{color:#f4ca85}.gold{letter-spacing:2px;font-size:13px}small{font:13px/1.5 Consolas,monospace}header>a{padding:3px 11px;border:1px solid #717154;color:#f4ca85;border-radius:3px;letter-spacing:2px;white-space:nowrap}.layout{display:grid;grid-template-columns:minmax(0,1fr) clamp(320px,26vw,394px);gap:22px}.stage{position:relative;aspect-ratio:16/9;background:#000d12;border-radius:10px;overflow:hidden;box-shadow:0 8px 30px #0004}video{display:block;width:100%;height:100%}#dot{position:absolute;width:14px;height:14px;border:2px solid #fffbea;background:#f5b650;box-shadow:0 0 0 4px #19252cbb,0 0 0 6px #ffd48999,0 0 18px #fbbb69;transform:translate(-50%,-50%);border-radius:50%;pointer-events:none}.nav{flex-wrap:wrap;min-height:54px;margin-top:10px}.nav .tools{gap:5px}h2{font:600 21px/1.4 STZhongsong,"Songti SC",serif;margin:0}button,input{font:inherit;line-height:1.4;color:inherit;background:#112a30;border:1px solid #30494c;border-radius:6px;padding:8px 12px}button{cursor:pointer}button:hover,button[aria-pressed=true]{border-color:#f5ca83;background:#243a39;color:#ffdf9c}button:focus-visible,input:focus-visible{outline:2px solid #ffd694;outline-offset:1px}#note,footer{font-size:13px;color:#acbfbd;line-height:1.7}aside{padding:17px;background:#10282e;border:1px solid #243f44;border-radius:10px;display:flex;flex-direction:column;gap:13px}input{width:100%;background:#091d22;padding:10px 12px}input::placeholder{color:#93acac}#categories{display:flex;flex-wrap:wrap;gap:5px}#categories button{font-size:13px;padding:5px 8px}#list{height:0;flex:auto;min-height:260px;overflow:auto;scrollbar-width:thin;scrollbar-color:#698483 transparent;padding:2px 6px 2px 2px}#list button{width:100%;background:transparent;border:none;border-radius:4px;padding:10px;text-align:left}#list button+button{border-top:1px solid #234044}#list button:hover,#list button[aria-pressed=true]{background:#204046;color:#ffdf9c}.bar{display:flex;flex-wrap:wrap;align-items:center;gap:8px}#alert{color:#ffdb9f}footer{border-top:1px solid #243d42;margin-top:25px;padding-top:14px}.sub{font-size:13px;color:#b4c9c7}.hero{display:flex;flex-direction:column}#play{background:#edc687;color:#11232a}#label{max-width:100%}#stamp{font-variant-numeric:tabular-nums}.row b{font-weight:400}#list .row{gap:5px}@media(max-width:910px){.layout{grid-template-columns:1fr;gap:12px}main{padding:16px 0}header{padding-bottom:12px}aside{padding:13px}#list{min-height:42vh}#note{margin:5px 0 0}.nav{gap:6px}.nav button{font-size:13px;padding:7px 9px}.hero{position:sticky;top:0;z-index:3;background:#08191e;padding:6px 0 10px}h2{font-size:18px}}@media(max-width:470px){header>a{font-size:11px}.gold{font-size:11px}#dot{width:11px;height:11px}#note{display:none}}
header>a{text-decoration:none;padding:6px 12px;border-radius:6px}header>a:hover{background:#f4ca85;color:#10282e}#dot{width:17px;height:17px;background:#f4ca8522;box-shadow:0 0 0 2px #08191eaa,0 0 0 5px #efb353,0 0 0 6px #16201c99,0 0 14px 6px #f4b34360}
#shortcuts{justify-content:flex-start;margin-top:8px}#shortcuts button{font-size:13px;padding:6px 10px;border-color:#435558}
#note{margin:12px 0 2px}
@media(min-width:911px){aside{contain:size;min-height:0}#list{min-height:100px}}
@media(max-width:560px){#shortcuts button{padding:4px 7px}#shortcuts .sub{display:none}#shortcuts{gap:4px}#dot{width:11px;height:11px;box-shadow:0 0 0 1px #08191eaa,0 0 0 3px #efb353}}@media(max-height:510px) and (max-width:910px){.hero{position:static}}
</style></head>
<body><main>
<header><div><div class="gold">翠亨记忆　/　建筑导览</div><h1>中山纪念中学</h1></div><a href="./校园地图.html" target="_blank" rel="noopener">校园地图 ↗</a></header>
<div class="layout"><section class="hero">
<div class="stage"><video id="film" controls playsinline preload="metadata" src="./纪中·翠亨记忆_1080p.mp4"></video><span id="dot" hidden></span></div>
<div class="nav"><div aria-live="polite"><h2 id="label">翠亨记忆</h2><div class="sub" id="stamp">一镜到底　·　65.10 秒</div></div>
<div class="tools"><button id="play">播放</button><button id="restart">从头看</button><button id="half" aria-pressed="false">0.5× 慢放</button></div></div>
<p id="note">点选地标可暂停在对应画面。金圈标出模型位置，播放后自动隐藏。</p>
<div id="shortcuts" class="bar"><span class="sub">直达</span><button>校园牌坊</button><button>状元桥</button><button>纪中人</button><button>校训碑</button></div>
<div id="alert" hidden role="alert">请将本页与「纪中·翠亨记忆_1080p.mp4」放在同一文件夹，再刷新页面。</div>
</section>
<aside><div class="row"><h2>建筑与景观</h2><span class="sub" id="count"></span></div>
<input type="search" id="find" placeholder="查找校园牌坊、状元桥…" aria-label="查找建筑与景观">
<div id="categories"></div><div id="list"></div></aside></div>
<footer>导览按影片时间排序。定位依据三维模型与镜头投影计算，非实地测绘数据。重复楼栋的编号仅供示意。「纪中人」与「祖国高于一切，才华贡献人类」校训碑的位置为估计值。</footer>
</main>
<script>
'use strict';
const data=__DATA__;
const el=id=>document.getElementById(id),film=el('film'),dot=el('dot'),list=el('list'),cat=el('categories');
let group='全部',active=null,pending=null;
function stamp(frame){return '00:'+Math.floor(frame/30).toString().padStart(2,'0')+'.'+Math.floor(frame%30/3)}
function promptError(){el('alert').hidden=false}
const aliases={'校训碑':'祖国高于一切，才华贡献人类','庆龄堂':'体育馆','纪中人':'纪中人碑','校记碑':'总理故乡纪念学校记','校园牌坊':'中门'};
const normalize=s=>s.replace(/[，,。\s、（）]/g,'');
function draw(){
 const t=normalize(el('find').value);
 const rows=data.filter(p=>(group==='全部'||p[1]===group)&&normalize(p[0]+(aliases[p[0]]||'')).includes(t));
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
 el('label').textContent='翠亨记忆';el('stamp').textContent='一镜到底　·　65.10 秒';
 list.querySelectorAll('[aria-pressed=true]').forEach(b=>b.setAttribute('aria-pressed',false));
}
function locate(p){
 film.pause();dot.hidden=true;active=p;
 el('label').textContent=p[0];el('stamp').textContent=p[1]+'　·　'+stamp(p[2]);
 list.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.name===p[0]));
 if(film.readyState<1){pending=p;if(film.error)promptError();return}
 pending=null;film.currentTime=(p[2]+.4)/30;showPin();
}
for(const n of ['全部','纪念建筑与校门','碑刻与广场','教学与文化','生活区','体育与场馆','水岸与园林']){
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
for(const b of el('shortcuts').querySelectorAll('button')){
 b.onclick=()=>{
  const item=data.find(p=>p[0]===b.textContent);
  el('find').value='';cat.firstElementChild.click();locate(item);
  const row=list.querySelector('[aria-pressed=true]');
  if(row)list.scrollTop=row.getBoundingClientRect().top-list.getBoundingClientRect().top-list.clientHeight/2+row.clientHeight/2;
 };
}
el('find').oninput=draw;draw();
</script></body></html>'''
(d/'建筑导览.html').write_text(html.replace('__DATA__',json.dumps(points,ensure_ascii=False)),encoding='utf8')
print(len(points),points[0],points[-1])

