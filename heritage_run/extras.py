from pathlib import Path
import json,re
d=Path(__file__).parent
read=lambda p:p.read_text(encoding='utf-8-sig')
for name in ['建筑导览.html','建筑导览.base.txt']:
 p=d/name;t=read(p)
 match=re.search('const data=(.+);',t);data=json.loads(match.group(1))
 for n,entries in json.loads(read(d/'supplemental.json')):
  if n in [row[0] for row in data]:continue
  f=1275 if n=='银色雕塑' else 1258
  score,k,x,y,_=next(e for e in entries if e[1]==f)
  data.append([n,'碑刻与广场' if n=='银色雕塑' else '体育与场馆',f,x,y])
 assert len(data)==100
 p.write_text(t.replace(match.group(1),json.dumps(sorted(data,key=lambda i:i[2]),ensure_ascii=False)),encoding='utf8')
p=d/'check_guide.cjs';p.write_text(read(p).replace('98 处','100 处').replace('rows.length,98','rows.length,100'),encoding='utf8')
p=d/'制作说明.md';p.write_text(read(p).replace('98 个片中定位点','100 个片中定位点'),encoding='utf-8-sig')

