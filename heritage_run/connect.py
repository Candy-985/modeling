from pathlib import Path
import csv,json,re
d=Path(__file__).parent
g=d/'建筑导览.html';m=d/'校园地图.html'
def base(p):
 orig=d/(p.stem+'.base.txt')
 if not orig.exists():orig.write_bytes(p.read_bytes())
 return orig.read_text(encoding='utf-8-sig')
gh=base(g);mh=base(m)
p=json.loads(re.search(r'const data=(.+);',gh).group(1))
pts={i[0]:i[2] for i in p}
geo={i['名称']:int(i['序号'])-1 for i in csv.DictReader((d/'校园定位表.csv').open(encoding='utf-8-sig'))}
names={n:n for n in geo if n in pts}
names.update({'庆龄堂（体育馆）':'庆龄堂','寿屏公园':'寿屏公园石阶','庆龄广场':'庆龄广场升旗台','丹心亭':'丹心亭（操场南）'})
ids={v:geo[k] for k,v in names.items()}
print(len(ids),'linked')
mh=mh.replace('function details(){','const inFilm='+json.dumps(names,ensure_ascii=False)+';\nfunction details(){').replace("a(href,'Google Earth')", """(inFilm[d.n]?a('./建筑导览.html#'+encodeURIComponent(inFilm[d.n]),'查看影片画面'):'')+a(href,'Google Earth')""")
mh=mh.replace('<div class="downloads">','<div class="downloads"><a href="./建筑导览.html">建筑导览 ↗</a>').replace('</style>', '.downloads{flex-wrap:wrap}@media(max-width:540px){.downloads{gap:5px}.downloads a{padding:5px}}\n</style>')
mh=mh.replace('</script></body>',"""function jump(){let id=parseInt(location.hash.substring(1));if(Number.isInteger(id)&&D[id])select(id)}
window.addEventListener('hashchange',jump);jump()
</script></body>""")
gh=gh.replace('id="film" controls','id="film" poster="./封面.jpg" controls')
gh=gh.replace('<a href="./校园地图.html"','<a id="places" href="./校园地图.html"').replace('function reset(){',"""const chapters="""+json.dumps(ids,ensure_ascii=False)+""";
function showMap(n){
 const a=el('places'),id=chapters[n];a.href='./校园地图.html'+(id?'#'+id:'');a.textContent=id?'查看地图位置 ↗':'校园地图 ↗'
}
function reset(){
 showMap('');""").replace("film.pause();dot.hidden=true;active=p;","film.pause();dot.hidden=true;active=p;showMap(p[0]);")
gh=gh.replace("el('find').oninput=draw;draw();", """el('find').oninput=draw;draw();
function jump(){
 const n=decodeURIComponent(location.hash.substring(1)),p=data.find(d=>d[0]===n);
 if(!p)return;
 el('find').value='';cat.firstElementChild.click();locate(p);
 const row=list.querySelector('[aria-pressed=true]');
 if(row)list.scrollTop=row.getBoundingClientRect().top-list.getBoundingClientRect().top-list.clientHeight/2+row.clientHeight/2;
}
window.addEventListener('hashchange',jump);jump();""")
g.write_text(gh,encoding='utf8');m.write_text(mh,encoding='utf8')

