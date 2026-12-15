import subprocess as sp,sys,time
from pathlib import Path
d=Path(__file__).resolve().parent
while not (d/'frames/f1279.jpg').exists() or b'Blender quit' not in (d/'main.log').read_bytes()[-800:]:
 time.sleep(3)
print('Starting patches',flush=True)
cmd=['C:/Program Files/Blender Foundation/Blender 5.3/blender.exe','-b',str(d/'中山纪念中学_翠亨记忆.blend'),'-t','8','--python-exit-code','1','-P',str(d/'draw.py'),'--']
for k in range(2):
 res=sp.run(cmd,stdout=open(d/f'draw{k}.log','wb'),stderr=sp.STDOUT)
 if res.returncode==0:break
print('crop done',res.returncode,flush=True)
sp.run([sys.executable,'-X','utf8',str(d/'work.py'),'hero'],check=True)
print('hero done',flush=True)

