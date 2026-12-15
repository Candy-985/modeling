from pathlib import Path
from PIL import Image,ImageDraw
import sys
d=Path(__file__).parent
a,b=map(int,sys.argv[1:3])
paths=sorted(p for p in (d/(sys.argv[3] if len(sys.argv)>3 else 'tests')).glob('f*.*') if a<=int(p.stem[1:])<=b)
if len(sys.argv)>4:paths=paths[::int(sys.argv[4])]
o=Image.new('RGB',(1500,((len(paths)+4)//5)*180),(5,11,20))
for i,p in enumerate(paths):
 im=Image.open(p).convert('RGBA').resize((300,169))
 x=i%5*300;y=i//5*180
 o.paste(im,(x,y),im)
 ImageDraw.Draw(o).text((x+5,y+150),p.stem,fill='white',stroke_width=1,stroke_fill='black')
o.save(d/'sheet.jpg',quality=93)
