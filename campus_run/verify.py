"""Decode deliverables, validate both timelines and contact sheets."""
from pathlib import Path
from subprocess import run,check_output
import hashlib,sys,json
import numpy as np,cv2 as cv
cuts=[0,753]
d=Path(__file__).resolve().parent
reference=Path(r'E:\B.视频与照片集\AI视频\纪中建模\深职大.mp4')
def ff(file,*args):
 return check_output(['ffmpeg','-xerror','-v','error','-i',str(file),*args])
def pcm(file):
 return hashlib.sha256(ff(file,'-map','0:a:0','-f','s16le','-')).hexdigest()
def probe(file):
 return json.loads(check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_type,codec_name,width,height,duration,avg_frame_rate,nb_frames,start_time,time_base','-of','json',str(file)]))
def inspect(file,s):
 info=probe(file)
 print(file.name,info)
 video,audio=info['streams']
 assert int(video['nb_frames'])==753
 assert int(video['width'])==1920*s and int(video['height'])==1080*s
 assert abs(float(video['duration'])-25.1)<.002
 assert abs(float(audio['duration'])-25.1)<.002
 ts=check_output(['ffprobe','-loglevel','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts','-of','csv=p=0',str(file)])
 ticks=sorted(int(i) for i in ts.splitlines() if i)
 error=max(abs(t*30*eval_const(video['time_base'])-k) for k,t in enumerate(ticks))
 print('PTS jitter in frames',error)
 assert error<.01
 assert pcm(file)==pcm(reference)
 print('PCM match')
 if s==2:
  ff(file,'-map','0:v:0','-f','null','-')
  return
 arr=np.frombuffer(ff(file,'-an','-vf','scale=320:180:flags=area','-pix_fmt','bgr24','-f','rawvideo','-'),np.uint8).reshape(-1,180,320,3)
 assert len(arr)==753
 luma=arr.mean(axis=(1,2,3))
 contrast=arr.std(axis=(1,2,3))
 print('range',luma.min(),luma.max(),'min contrast',contrast.min(),contrast.argmin())
 assert luma.min()>5 and contrast.min()>10
 delta=np.abs(np.diff(arr.astype(np.int16),axis=0)).mean(axis=(1,2,3))
 print('peak motion',[(int(i+1),float(np.round(delta[i],2))) for i in delta.argsort()[-12:]],'growth to flight',delta[150])
 print('extra cuts',[(i+1,round(t,1)) for i,t in enumerate(delta) if t>52 and i+1 not in cuts])
 print('duplicates',np.where(delta<.025)[0])
 assert (delta>.025).all()
 samples=[20,55,135,195,239,270,308,348,363,382,413,436,463,504,538,576,595,637,665,734]
 cv.imwrite(str(d/'contact.jpg'),np.vstack([np.hstack(arr[samples[i:i+4]]) for i in range(0,len(samples),4)]),[cv.IMWRITE_JPEG_QUALITY,94])
def eval_const(st):
 a,b=st.split('/')
 return int(a)/int(b)
if __name__=='__main__':
 for s,label in [(1,'1080p'),(2,'4K')]:
  inspect(d/('纪中·全校飞越_'+label+'.mp4'),s)
 print('Verified')

