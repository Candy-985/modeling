from pathlib import Path
import subprocess as sp,time,sys
d=Path(__file__).parent
while b'Blender quit' not in (d/'save.log').read_bytes()[-500:]:time.sleep(1)
cmd=['C:/Program Files/Blender Foundation/Blender 5.3/blender.exe','-b',str(d/'中山纪念中学_翠亨记忆.blend'),'-t','5','--python-exit-code','1','-P',str(d/'check_blend.py'),'-P',str(d/'survey.py')]
r=sp.run(cmd,stdout=open(d/'check2.txt','wb'),stderr=sp.STDOUT)
print('inspect',r.returncode)
if not r.returncode:
 sp.run([sys.executable,str(d/'guide_extra.py')],check=True)
 (d/'建筑导览.base.txt').write_bytes((d/'建筑导览.html').read_bytes())
 sp.run([sys.executable,str(d/'connect.py')],check=True)

