from pathlib import Path
import numpy as np, cv2 as cv,json,sys,time,subprocess as sp
from verify import probe
d=Path(__file__).resolve().parent
clip=d/'第39秒_修正片段.mp4'
movies=[d/name for name in ('纪中·翠亨记忆_1080p.mp4','纪中·翠亨晨钟_原创配乐版.mp4','纪中·翠亨记忆_4K.mp4')]
def read(f,i):
 a=sp.check_output(['ffmpeg','-v','error','-ss','%.8f'%(i/30),'-i',str(f),'-map','0:v:0','-vf','scale=960:540:flags=area','-frames:v','1','-pix_fmt','bgr24','-f','rawvideo','-'])
 return np.frombuffer(a,'uint8').reshape(540,960,3)
src=read(clip,44)
old=read(d.parent/movies[0].name,1170)
print('Changed area from old version',cv.absdiff(old,src).mean())
assert cv.absdiff(old,src).mean()>10
ref=cv.resize(cv.imdecode(np.frombuffer((d/'第39秒_校正.jpg').read_bytes(),np.uint8),1),(960,540),interpolation=cv.INTER_AREA)
print('Mean error vs source',cv.absdiff(ref,src).mean())
assert cv.absdiff(ref,src).mean()<5
print('preview matched',flush=True)
while not all(f.exists() for f in movies) or b'encoded' not in (d/'post.out').read_bytes()[-600:]:
 time.sleep(2)
for i,mov in enumerate(movies):
 for _ in range(90):
  try:
   if int(probe(mov)['streams'][0]['nb_frames'])==1953: break
  except Exception:pass
  time.sleep(2)
 a=read(mov,1170)
 diff=cv.absdiff(a,src).mean()
 print(mov.name,diff)
 assert diff<(3.5 if i==2 else 0.0001)
for i in [0,7,25,42,65,99,130,178,241,253]:
 b=read(movies[0],i+1126)
 assert np.array_equal(read(clip,i),b)
print('video segment matches full take',flush=True)
print('target frame verified',flush=True)


