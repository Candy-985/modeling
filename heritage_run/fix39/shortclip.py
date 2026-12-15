from pathlib import Path
import subprocess as sp, json, time
d=Path(__file__).resolve().parent
s=d/'stage'
while not all((s/f'{i}.done').exists() for i in (1126,1195,1280)):
 time.sleep(2)
names=[(1126,1195),(1195,1280),(1280,1380)]
lst=s/'short.txt'
lst.write_text("".join(f"file 'v1-{start}.mp4'\nduration {(end-start)/30:.8f}\n" for start,end in names))
dest=d/'第39秒_修正片段.mp4'
sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',str(lst),'-ss','37.53333333','-i',str(d/'alt.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-af','afade=t=in:st=0:d=0.12,afade=t=out:st=7.95:d=0.50','-bsf:v','setts=pts=round(PTS/3000)*3000:dts=round(DTS/3000)*3000:duration=3000','-t','8.466667','-metadata','title=中山纪念中学 · 红绿篮球场与纪中人','-video_track_timescale','90000','-movflags','+faststart',str(dest)],check=True)
info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,nb_frames,duration,width,height,start_time','-of','json',str(dest)]))
print(info)
a,b=info['streams']
assert a['nb_frames']=='254' and abs(float(a['duration'])-float(b['duration']))<.003
sp.run(['ffmpeg','-xerror','-v','error','-y','-i',str(dest),'-vf',r'select=eq(n\,0)+eq(n\,17)+eq(n\,32)+eq(n\,44)+eq(n\,55)+eq(n\,69)+eq(n\,85)+eq(n\,100)+eq(n\,128)+eq(n\,154)+eq(n\,205)+eq(n\,253),scale=368:207,tile=3x4','-frames:v','1','-q:v','2',str(d/'short_check.jpg')],check=True)
print('preview ready')
