from PIL import Image,ImageDraw
from pathlib import Path
import sys
d=Path(__file__).resolve().parent
files=sorted([x for a in sys.argv[1:] for x in d.glob(a)])
pics={}
for f in files:
 try:
  test=Image.open(f)
  pics.setdefault(f.stat().st_size,f)
 except: pass
if not pics:exit()
W=363;H=213
cover=Image.new('RGB',(4*W,H*((len(pics)+3)//4)),'#333333')
for i,f in enumerate(pics.values()):
 im=Image.open(f).convert('RGB')
 im.thumbnail((W,H-18))
 x,y=i%4*W,i//4*H
 cover.paste(im,(x,y+18))
 ImageDraw.Draw(cover).text((x,y),f.name+' '+str(Image.open(f).size),fill='white')
cover.save(d/'reference.jpg',quality=88)

