from pathlib import Path
import numpy as np,cv2 as cv
d=Path(__file__).resolve().parent
def frame(f):
 p=d/'frames'/f'f{f:04d}.jpg'
 img=cv.resize(cv.imread(str(p)),(360,202),interpolation=cv.INTER_AREA)
 cv.putText(img,f'{f/30:.2f}',(7,19),cv.FONT_HERSHEY_SIMPLEX,.48,(255,255,255),1,cv.LINE_AA)
 return img
a=[1144,1150,1157,1163,1170,1176,1182,1189,1195,1203,1210,1220]
cv.imwrite(str(d/'fly.jpg'),np.vstack([np.hstack(list(map(frame,a[i:i+3]))) for i in range(0,len(a),3)]),[cv.IMWRITE_JPEG_QUALITY,96])

