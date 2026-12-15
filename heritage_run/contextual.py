from pathlib import Path
import json
d=Path(__file__).parent
p=d/'建筑导览.html'
t=p.read_text(encoding='utf8')
facts=[
 [0, '1934 年 9 月，中山纪念中学在翠亨开课。'],
 [107,'三座门楼并排而立，东西两侧的长廊连着寿屏堂与皓东堂。'],
 [174,'拾级而上，六角形墙面嵌着孙科撰写的校记。再往上是逸仙堂。'],
 [243,'2024 年，文昌阁的钟声为纪中九十周年校庆响起。'],
 [328,'飞过哲生广场，水面在楼群之间露出来，那是心境湖。'],
 [433,'绕过学生公寓和北区球场，视线转向逸仙湖。'],
 [524,'庆龄堂与小球馆相邻，升旗台面向庆龄广场。'],
 [580,'西侧的新建综合教学楼沿用红墙绿瓦，连廊环抱天井。'],
 [666,'兰溪湖上，两条桥面在湖心相交。'],
 [737,'沿状元桥望向对岸，萧友梅艺术馆的弧形立面映在水里。'],
 [822,'越过看台，沿跑道向前，天象馆的圆顶会出现在树梢上。'],
 [957,'绕过天象馆就能看到球场，再往前，镜头将转回南门。'],
 [1071,'穿过南门，望向牌坊。校道旁的红字石写着“纪中人”。'],
 [1170,'校友返校时，常会在“纪中人”石前停下合影。'],
 [1252,'顺着校道转进小广场，银色雕塑旁就是校训碑。'],
 [1292,'祖国高于一切，才华贡献人类。'],
 [1401,'从广场望向牌坊，皓东堂在左，寿屏堂在右。'],
 [1503,'沿着牌坊向上看，蓝瓦屋顶的逸仙堂在 1936 年落成。'],
 [1622,'老校舍顺山势逐级升高。沿着湖岸，新楼和运动场向两侧展开。'],
 [1790,'天下为公，敢为人先。']]
if 'const story=' not in t:
 code="""const story=__LINES__;
const note=el('note'),intro=note.textContent;
function line(){
 const f=film.currentTime*30;
 if(!active&&film.paused&&f<2){note.textContent=intro;note.classList.remove('live');return}
 const row=story.filter(x=>x[0]<=f).pop()||story[0];
 note.classList.add('live');
 if(note.textContent!==row[1])note.textContent=row[1];
}
film.addEventListener('timeupdate',line);film.addEventListener('seeked',line);film.addEventListener('play',line);
""".replace('__LINES__',json.dumps(facts,ensure_ascii=False))
 t=t.replace('</script></body>',code+'</script></body>').replace('</style>','#note.live{color:#e4d6b3;display:block}@media(max-width:600px){#note.live{font-size:12px}}\n</style>')
 p.write_text(t,encoding='utf8')
def stamp(f):
 ms=round(f*1000/30)
 return f'00:{ms//60000:02d}:{(ms//1000)%60:02d},{ms%1000:03d}'
srt=[]
for i,(f,line) in enumerate(facts):
 e=facts[i+1][0]-3 if i+1<len(facts) else 1948
 if len(line)>21:
  mid=len(line)*.5
  j=min([j+1 for j,v in enumerate(line) if v in '，。' and j<len(line)-1],key=lambda t:abs(mid-t),default=0)
  if j:line=line[:j]+'\n'+line[j:]
 srt.append(f'{i+1}\n{stamp(f)} --> {stamp(e)}\n{line}\n')
(d/'翠亨校本部_可选解说字幕.srt').write_text('\n'.join(srt),encoding='utf-8-sig')
p=d/'制作说明.md';t=p.read_text(encoding='utf-8-sig')
if '可选解说字幕' not in t:
 t=t.replace('- [三维全景]', '- [可选解说字幕](./翠亨校本部_可选解说字幕.srt) 与两版影片同步。可拖到支持 SRT 的播放器里，或在建筑导览中边看边读画面下方的文字。\n- [三维全景]')
 t=t.replace('- 参考 [入校指引]', '- 开课时间见 [中山日报校史报道](https://zsrbapp.zsnews.cn/home/content/newsContent/1/573794)。牌坊、中轴、校记碑与逸仙堂沿革见 [中山市文化广电旅游局](https://www.zs.gov.cn/wglj/wlzs/whyc/whyc/content/post_1346305.html) 和 [孙中山故居纪念馆](https://www.sunyat-sen.org/portal/article/index.html?cid=145&id=25942)。\n- 参考 [入校指引]')
 p.write_text(t,encoding='utf-8-sig')

