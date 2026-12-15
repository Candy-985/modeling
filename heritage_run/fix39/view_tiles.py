import cv2 as cv,post as p,sys,numpy as np
from pathlib import Path
d=Path(__file__).resolve().parent
for i in sys.argv[1:]:
 f=int(i);a=p.raw(f);b=p.raw(f+1) if f<1952 else a
 im=p.title(p.grade(p.blur(a,p.mini(a),p.mini(b),f),f),f,1)
 cv.imwrite(str(d/('snap'+i+'.jpg')),cv.resize(im,(912,513),interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,96])

