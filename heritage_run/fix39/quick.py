from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import post as p,cv2 as cv,numpy as np
d=Path(__file__).resolve().parent
def frame(folder,f):
 a,b=[cv.imread(str(folder/'frames'/f'f{j:04d}.jpg')) for j in (f,f+1)]
 return Image.fromarray(cv.cvtColor(p.title(p.grade(p.blur(a,p.mini(a),p.mini(b),f),f),f,1),cv.COLOR_BGR2RGB))
f=1170
pair=Image.new('RGB',(1280,1474),'#091b20')
for k,t in enumerate(['原版   /   00:39.000','修正版   /   00:39.000']):
 im=frame(d if k else d.parent,f)
 if k:im.save(d/'第39秒_校正.jpg',quality=97)
 im=im.resize((1280,720),Image.Resampling.LANCZOS)
 a=ImageDraw.Draw(im);a.rounded_rectangle((21,19,285,75),7,fill='#0b282a')
 a.text((40,31),t,fill='#fff5cc',font=ImageFont.truetype('msyh.ttc',22))
 pair.paste(im,(0,k*754))
pair.save(d/'场地修正对比.jpg',quality=95)

