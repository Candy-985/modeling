from pathlib import Path
import cv2,numpy as np
import post as p
import subprocess as sp
import verify as v
d=Path(__file__).parent
p.parts=[(a,b) for a,b in p.parts if b<=1000]
p.export=lambda s:d/'stage'/f'check{s}.mp4'
p.mux(1)
f=p.export(1); print(v.probe(f))
ts=sp.check_output(['ffprobe','-loglevel','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts','-of','csv=p=0',str(f)])
t=sorted(int(i) for i in ts.splitlines() if i)
print('time errors',len([x for i,x in enumerate(t) if x!=3000*i]))
arr=np.frombuffer(v.ff(f,'-an','-vf','scale=320:180:flags=area','-pix_fmt','bgr24','-f','rawvideo','-'),np.uint8).reshape(-1,180,320,3)
print('decoded',arr.shape,'luma range',arr.mean((1,2,3)).min(),arr.mean((1,2,3)).max())
delta=np.abs(np.diff(arr.astype(np.int16),axis=0)).mean(axis=(1,2,3))
print('peak',np.argmax(delta),delta.max(),'min',np.argmin(delta),delta.min(),'joins',[(i,round(delta[i-1],2)) for i in (150,185,256,375,500,600,700,800,900,950)])
samples=[20,54,126,210,267,313,380,414,461,512,554,620,670,718,790,893,930,980]
cv2.imwrite(str(d/'audit.jpg'),np.vstack([np.hstack(arr[samples[i:i+3]]) for i in range(0,len(samples),3)]),[cv2.IMWRITE_JPEG_QUALITY,95])

