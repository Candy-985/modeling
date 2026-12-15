from pathlib import Path
d=Path(__file__).parent
def swap(f,a,b):
 p=d/f;t=p.read_text(encoding='utf-8-sig')
 if a in t:p.write_text(t.replace(a,b),encoding='utf8')
swap('panorama.py','(69,269,467)','(69,269,488)')
swap('panorama.py','(89,269,539)','(89,269,550)')
swap('panorama.py','if i==71:knee=765','if i==71:knee=812')
swap('panorama.py',"  path=f'M{px},{py} V{knee} L{x},{y}'","  path=f'M{px},{py} V{knee} L{x},{y}'\n  if i==71:path=f'M{px},{py} V833 L827,779 L{x},{y}'")
swap('panorama.py','摄影机终帧投影　／　建筑与景观位置为模型示意','翠亨校本部　／　图中位置依据三维模型标注')
swap('建筑导览.html','<a id="places"', '<div class="jumpbar"><a href="./翠亨全景.html" target="_blank" rel="noopener">三维全景 ↗</a><a id="places"')
swap('建筑导览.html','校园地图 ↗</a></header>','校园地图 ↗</a></div></header>')
swap('建筑导览.html','</style>',""".jumpbar{display:flex;align-items:center;justify-content:end;gap:12px}.jumpbar a{font-size:14px;text-decoration:none;color:#f7d59c;border-bottom:1px solid #d9b67366;padding:4px 0}.jumpbar a:hover{border-color:#efc764;color:white}
@media(max-width:620px){.jumpbar{flex-direction:column;gap:1px;align-items:end;min-width:108px}.jumpbar a{font-size:13px}}
</style>""")
swap('校园地图.html','<div class="downloads"><a href="./建筑导览.html">','<div class="downloads"><a href="./翠亨全景.html">三维全景 ↗</a><a href="./建筑导览.html">')

