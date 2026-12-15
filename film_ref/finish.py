"""Generate the two deliverables after each shot has finished rendering."""
import subprocess as sp,math,time,sys
from design import *
from PIL import Image
src=Path(r'E:\B.视频与照片集\AI视频\纪中建模\深职大.mp4')
folder=d/'encoded'
folder.mkdir(exist_ok=True)
def dest(scale,start):
 return folder/f'v{scale}_{start:04d}.mp4'
def export(scale):
 return d/('中山纪念中学·翠亨飞越_'+('1080p' if scale==1 else '4K')+'.mp4')
def ready(start,end):
 for f in range(start,end):
  p=d/'frames'/('f%04d.'%f+('png' if f<151 or 551<=f<626 else 'jpg'))
  if not p.exists() or p.stat().st_size<8192 or time.time()-p.stat().st_mtime<1:return False
 return True
def encode(start,end,scales):
 writers={}
 for s in scales:
  filename=dest(s,start)
  if filename.exists():continue
  cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-filter_threads','2','-f','rawvideo','-r','30','-pixel_format','bgr24','-video_size',f'{W*s}x{H*s}','-i','-','-vf','scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','fast' if s==1 else 'veryfast','-threads','6' if s==2 else '4','-crf','16' if s==1 else '17','-video_track_timescale','90000','-an',str(filename.with_suffix('.partial.mp4'))]
  writers[s]=sp.Popen(cmd,stdin=sp.PIPE)
 if not writers:return
 print('encoding',start,end,list(writers),flush=True)
 for f in range(start,end):
  a=frame(f,letter=False)
  # Upscale the photographic plate first so titles and lines are native in both versions.
  for s,w in writers.items():
   hi=cv.resize(a,(W*2,H*2),interpolation=cv.INTER_LANCZOS4) if s==2 else a.copy()
   pts={k:tuple(s*points(f)(v)) for k,v in marks.items()} if 551<=f<626 else None
   overlay_alpha(hi,overlay(f,W*s,H*s,pts))
   w.stdin.write(hi.data)
   if s==1 and f in [4,23,51,90,136,172,215,239,268,310,343,406,447,486,521,591,643,648,673,731]:
    cv.imwrite(str(d/'look'/('master_%04d.jpg'%f)),hi,[cv.IMWRITE_JPEG_QUALITY,96])
 for s,w in writers.items():
  w.stdin.close();assert w.wait()==0
  filename=dest(s,start)
  filename.with_suffix('.partial.mp4').replace(filename)
 print('encoded',start,end,flush=True)
def join(s):
 ff=folder/f'list{s}.txt'
 ff.write_text(''.join(f"file '{dest(s,a).name}'\nduration {(b-a)/30:.8f}\n" for a,b in zip(cuts,cuts[1:])))
 name=export(s)
 cmd=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(ff),'-i',str(src),'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-metadata','title=中山纪念中学 · 翠亨飞越','-metadata','comment=翠亨校本部 | 三维校园漫游','-c','copy','-movflags','+faststart','-video_track_timescale','90000',str(name)]
 sp.run(cmd,check=True)
 print('Saved',name,flush=True)
if __name__=='__main__':
 (d/'look').mkdir(exist_ok=True)
 scales=[1,2]
 pending=list(zip(cuts,cuts[1:]))
 while pending:
  pair=next((pair for pair in pending if ready(*pair)),None)
  if not pair:
   if 'watch' not in sys.argv:break
   time.sleep(2);continue
  encode(*pair,scales)
  pending.remove(pair)
 if not pending:
  for s in scales:join(s)

