import subprocess as sp, time,sys
from pathlib import Path
d=Path(__file__).resolve().parent
while b'Blender quit' not in (d/'speed1110.log').read_bytes()[-900:] and (len(list((d/'patches').glob('*.jpg')))<699):
 time.sleep(1)
cmd=['C:/Program Files/Blender Foundation/Blender 5.3/blender.exe','-b',str(d/'中山纪念中学_翠亨记忆.blend'),'-t','6','--python-exit-code','1','-P',str(d/'surveyshot.py'),'--']
sp.run(cmd,stdout=open(d/'surveyshot.log','wb'),stderr=sp.STDOUT,check=True)
sp.run(['ffmpeg','-loglevel','error','-y','-i',str(d/'球场俯视.jpg'),'-vf','scale=1060:-2','-q:v','2',str(d/'plan_thumb.jpg')],check=True)
print('view done')
