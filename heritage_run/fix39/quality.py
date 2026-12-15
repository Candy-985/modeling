from pathlib import Path
import sys, json,cv2 as cv,numpy as np
import post as p
d=Path(__file__).resolve().parent
def compare(fr):
 old=cv.imread(str(d.parent/'frames'/f'f{fr:04d}.jpg'))
 new=p.raw(fr)
 x,y,X,Y=p.patches[str(fr)]
 raw=cv.imread(str(d/'patches'/f'f{fr:04d}.jpg'))
 delta=cv.absdiff(raw,old[y:Y,x:X])
 h,w=delta.shape[:2]
 k=np.r_[delta[0:4].flatten() if y else [], delta[-4:].flatten() if Y!=1080 else [], delta[:,:4].flatten() if x else [],delta[:,-4:].flatten() if X!=1920 else []]
 print(fr,'edge',np.round(np.mean(k),2),'delta',np.round(np.mean(delta),2))
 out=cv.resize(p.grade(new,fr),(464,261),interpolation=cv.INTER_AREA)
 cv.putText(out,'%05.2f'%(fr/30),(8,24),cv.FONT_HERSHEY_SIMPLEX,.6,(243,245,247),1,cv.LINE_AA)
 return out
l=[compare(int(f)) for f in sys.argv[2:]]
cv.imwrite(str(d/('qa_'+sys.argv[1]+'.jpg')),np.vstack([np.hstack(l[i:i+2]) for i in range(0,len(l),2)]),[cv.IMWRITE_JPEG_QUALITY,95])

