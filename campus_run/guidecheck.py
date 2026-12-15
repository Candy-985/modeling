import json,cv2 as cv,re,numpy as np,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).resolve().parent
points=json.loads(re.search('const data=(.+);', (d/'建筑导览.html').read_text(encoding='utf8')).group(1))
assert len(set(x[0] for x in points))==81
font=ImageFont.truetype('msyh.ttc',16)
rows=[];size=352
for i,(n,g,f,x,y) in enumerate(points):
 if int(sys.argv[1])>i or int(sys.argv[2])<=i:continue
 img=d/'frames'/f'f{f:04d}.jpg'
 if not img.exists():continue
 im=cv.imread(str(img),cv.IMREAD_REDUCED_COLOR_2)
 loc=(round(x*im.shape[1]/100),round(y*im.shape[0]/100))
 u=im.shape[1]//2-loc[0];v=im.shape[0]//2-loc[1]
 im=cv.getRectSubPix(im,(size,144),loc)
 a=Image.fromarray(im[:,:,::-1]);q=ImageDraw.Draw(a);q.rectangle((0,0,size-1,23),fill='#142936');q.text((7,1),str(i)+' '+n+'  F'+str(f),font=font,fill='#ffdd9d')
 q.ellipse((size//2-10,62,size//2+10,82),outline='#ffce52',width=2)
 rows.append(np.array(a)[:,:,::-1])
while len(rows)%4:rows.append(np.zeros_like(rows[0]))
if rows:cv.imwrite(str(d/'checked.jpg'),np.vstack([np.hstack(rows[j:j+4]) for j in range(0,len(rows),4)]))

