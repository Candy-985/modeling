import numpy as np,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).resolve().parent/'research'
raw=json.loads((d/'places.json').read_text(encoding='utf8'))
coords={n:(np.asarray(x)-[113.518,22.446])*[102956,110755] for n,(uid,x) in raw.items()}
def center(a):return (np.max(a,0)+np.min(a,0))/2
a=center(coords['逸仙堂']);b=center(coords['中山广场'])
e=(a-b)/np.linalg.norm(a-b)
mat=np.array([[e[1],e[0]],[-e[0],e[1]]])
print(a,b,mat)
canvas=Image.new('RGB',(1300,1530),'#15252b')
draw=ImageDraw.Draw(canvas)
font=ImageFont.truetype('msyh.ttc',14)
def uv(x):return tuple(np.round(x*[1.56,-1.56]+[948,855]).astype(int))
for n,c in coords.items():
 p=(c-a)@mat+[0,74]
 if abs(center(p)[0]+240)>390 or abs(center(p)[1])>540:continue
 print(n,*np.round(center(p),1),np.round(p.max(0)-p.min(0),1))
 v=[uv(x) for x in p]
 if n=='中山纪念中学': draw.line(v,'#ae8966',2)
 elif len(v)>1 and v[0]==v[-1]:draw.polygon(v,fill='#265b6d' if '湖' in n else '#465555',outline='#6c9184')
 elif len(v)>1:draw.line(v,'#567584',2)
for n,c in coords.items():
 if n=='中山纪念中学':continue
 p=(c-a)@mat+[0,74]
 draw.text(uv(center(p)),n,font=font,fill='#f8ddae',anchor='mm')
canvas.save(d/'osm.png')
