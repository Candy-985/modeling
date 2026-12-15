from pathlib import Path
import numpy as np,cv2 as cv,json,sys
d=Path(__file__).resolve().parent
p=np.load(d/'results.npy')
imgs=[]
for t in sys.argv[1:]:
 i,f=map(int,t.split('/'))
 a=cv.imread(str(d/'frames'/f'f{f:04d}.jpg'),cv.IMREAD_REDUCED_COLOR_4)
 if a is None: continue
 x,y=p[f,i,:2];xy=(int((x+1)*240),int((1-y)*135))
 cv.circle(a,xy,7,(56,205,255),1,cv.LINE_AA)
 cv.putText(a,t,(10,18),0,.54,(150,255,255),1,cv.LINE_AA)
 imgs.append(a)
while len(imgs)%3:imgs.append(np.zeros_like(a))
cv.imwrite(str(d/'inspected.jpg'),np.vstack([np.hstack(imgs[j:j+3]) for j in range(0,len(imgs),3)]))

