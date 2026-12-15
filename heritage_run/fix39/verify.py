"""Decode deliverables, validate both timelines and contact sheets."""
from pathlib import Path
from subprocess import run,check_output
import hashlib,sys,json
import numpy as np,cv2 as cv
cuts=[0,1953]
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
 assert int(video['nb_frames'])==1953
 assert int(video['width'])==1920*s and int(video['height'])==1080*s
 assert abs(float(video['duration'])-65.1)<.002
 assert abs(float(audio['duration'])-65.1)<.002
 ts=check_output(['ffprobe','-loglevel','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts','-of','csv=p=0',str(file)])
 ticks=sorted(int(i) for i in ts.splitlines() if i)
 error=max(abs(t*30*eval_const(video['time_base'])-k) for k,t in enumerate(ticks))
 print('PTS jitter in frames',error)
 assert error<.01
 from scipy.io import wavfile
 fs,ref=wavfile.read(d/'mix.wav')
 a=np.frombuffer(ff(file,'-map','0:a:0','-f','s16le','-'),'<i2').reshape(-1,2)
 assert fs==48000 and len(a)>=len(ref)
 corr=np.corrcoef(a[:len(ref)].ravel(),ref.ravel())[0,1]
 print('full audio correlation',corr)
 assert corr>.97
 if s==2:
  ff(file,'-map','0:v:0','-f','null','-')
  return
 arr=np.frombuffer(ff(file,'-an','-vf','scale=320:180:flags=area','-pix_fmt','bgr24','-f','rawvideo','-'),np.uint8).reshape(-1,180,320,3)
 assert len(arr)==1953
 luma=arr.mean(axis=(1,2,3))
 contrast=arr.std(axis=(1,2,3))
 print('range',luma.min(),luma.max(),'min contrast',contrast.min(),contrast.argmin())
 assert luma.min()>5 and contrast.min()>10
 delta=np.abs(np.diff(arr.astype(np.int16),axis=0)).mean(axis=(1,2,3))
 print('peak motion',[(int(i+1),float(np.round(delta[i],2))) for i in delta.argsort()[-12:]],'growth to flight',delta[150])
 print('extra cuts',[(i+1,round(t,1)) for i,t in enumerate(delta) if t>52 and i+1 not in cuts])
 print('duplicates',np.where(delta<.025)[0])
 assert (delta>.025).all()
 print('joins',[(f,round(delta[f-1],3)) for f in [185,1126,1553]])
 samples=[17,58,135,205,266,380,420,512,552,620,670,718,786,859,929,988,1118,1210,1331,1505,1580,1650,1730,1910]
 cv.imwrite(str(d/'contact.jpg'),np.vstack([np.hstack(arr[samples[i:i+4]]) for i in range(0,len(samples),4)]),[cv.IMWRITE_JPEG_QUALITY,94])
def eval_const(st):
 a,b=st.split('/')
 return int(a)/int(b)
if __name__=='__main__':
 for s,label in [(1,'1080p'),(2,'4K')]:
  inspect(d/('纪中·翠亨记忆_'+label+'.mp4'),s)
 print('Verified')

