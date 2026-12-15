from pathlib import Path
d=Path(__file__).resolve().parent
f=d/'建筑导览.html'
s=f.read_text(encoding='utf8')
if '球场方位.jpg' not in s:
 s=s.replace("const aliases={","const aliases={'红绿篮球场':'球场操场三联篮球场39秒',")
 s=s.replace("const a=el('places'),id=chapters[n];a.href=", """const a=el('places'),id=chapters[n];
 if(['红绿篮球场','校训碑','纪中人','银色雕塑'].includes(n)){
  a.href='./球场方位.jpg';a.textContent='球场俯视图 ↗';return
 }
 a.href=""")
 s=s.replace(" const row=story.filter(x=>x[0]<=f).pop()||story[0];",""" const row=(active&&active[0]==='红绿篮球场'&&film.paused)
   ?[1170,'三片红绿篮球场斜向并排，校道从场边绕过，前方花坛里立着“纪中人”石。']
   :story.filter(x=>x[0]<=f).pop()||story[0];""")
 f.write_text(s,encoding='utf8')
f=d/'制作说明.md';s=f.read_text(encoding='utf8')
if '球场方位.jpg' not in s:
 s=s.replace('## 39 秒场地校正','''## 39 秒场地校正

[跳到第 39 秒](./建筑导览.html#红绿篮球场)　·　[查看球场俯视图](./球场方位.jpg)　·　[修正前后对比](./场地修正对比.jpg)''')
 f.write_text(s,encoding='utf8')
f=d/'bundle.py';s=f.read_text(encoding='utf-8-sig')
if '球场方位.jpg' not in s:s=s.replace("'motto.json']","'motto.json','球场方位.jpg','场地修正对比.jpg']")
f.write_text(s,encoding='utf8')
f=d/'deploy.py';s=f.read_text(encoding='utf-8-sig')
s=s.replace("'碑刻近景.jpg','场地修正对比.jpg']","'碑刻近景.jpg']")
f.write_text(s,encoding='utf8')

