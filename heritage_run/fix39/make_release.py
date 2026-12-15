from pathlib import Path
import subprocess as sp,numpy as np,json,sys,time,hashlib,cv2 as cv
import verify as v
from scipy.io import wavfile
d=Path(__file__).resolve().parent
film=d/'纪中·翠亨记忆_1080p.mp4';uhd=d/'纪中·翠亨记忆_4K.mp4';org=d/'纪中·翠亨晨钟_原创配乐版.mp4'
def waitfor(fn,valid=lambda f:True):
 while not fn.exists() or not valid(fn):time.sleep(3)
def stable(f):
 size=f.stat().st_size
 if size<1000000:return False
 time.sleep(1.5)
 if size!=f.stat().st_size:return False
 try:
  probe=v.probe(f);return int(probe['streams'][0]['nb_frames'])==1953
 except: return False
def poster():
 sp.run(['ffmpeg','-v','error','-y','-ss','50.833333','-i',str(film),'-frames:v','1','-q:v','1',str(d/'封面.jpg')],check=True)
def alt():
 sp.run(['ffmpeg','-v','error','-y','-i',str(film),'-i',str(d/'alt.wav'),'-map','0:v:0','-map','1:a:0','-map_metadata','0','-metadata','title=中山纪念中学 · 翠亨晨钟','-metadata:s:a:0','title=翠亨晨钟 · 原创配乐','-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart','-video_track_timescale','90000',str(org)],check=True)
 r=v.probe(org);print('alternative',r)
 assert r['streams'][0]['nb_frames']=='1953' and abs(float(r['streams'][1]['duration'])-65.1)<.002
 a=np.frombuffer(v.ff(org,'-map','0:a:0','-f','s16le','-'),'<i2').reshape(-1,2);fs,ref=wavfile.read(d/'alt.wav')
 corr=np.corrcoef(a[:len(ref)].ravel(),ref.ravel())[0,1]
 print('alt corr',corr);assert corr>.97
 def digest(p):return v.ff(p,'-map','0:v:0','-c:v','copy','-f','hash','-hash','sha256','-').strip()
 assert digest(film)==digest(org)
 print('alternative picture stream matches')
if __name__=='__main__':
 waitfor(film,stable)
 poster()
 alt()
 v.inspect(film,1)
 waitfor(uhd,stable)
 v.inspect(uhd,2)
 print('movies verified',flush=True)
 sp.run(['node',str(d/'check_guide.cjs')],check=True)
 print('guide verified',flush=True)

