from pathlib import Path
import post as p
import cv2 as cv,numpy as np
d=p.d
def sample(f):
 im=cv.imread(str(d/f'tests/f{f:04d}.jpg'))
 im=p.title(p.grade(cv.resize(im,(1920,1080)),f),f,1)
 return cv.resize(im,(800,450),interpolation=cv.INTER_AREA)
cv.imwrite(str(d/'look.jpg'),np.vstack([np.hstack([sample(f) for f in h]) for h in [(1210,1331),(1552,1952)]]),[cv.IMWRITE_JPEG_QUALITY,94])
