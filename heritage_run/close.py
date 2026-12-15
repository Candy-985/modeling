from pathlib import Path
import cv2 as cv, numpy as np
import post as p
d=Path(__file__).parent
items=[]
for f in (1210,1331):
 a=p.raw(f)
 b=p.raw(f+1)
 out=p.title(p.grade(p.blur(a,p.mini(a),p.mini(b),f),f),f,1)
 items.append(cv.resize(out,(960,540),interpolation=cv.INTER_AREA))
(d/'碑刻近景.jpg').write_bytes(cv.imencode('.jpg',np.vstack(items),[cv.IMWRITE_JPEG_QUALITY,96])[1].tobytes())

