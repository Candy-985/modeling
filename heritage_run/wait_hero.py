from pathlib import Path
import subprocess as sp,time,sys
d=Path(__file__).resolve().parent
while not (d/'frames/f1952.jpg').exists() or b'Blender quit' not in (d/'film1400.log').read_bytes()[-800:]:time.sleep(3)
cmd=['C:/Program Files/Blender Foundation/Blender 5.3/blender.exe','-b',str(d/'中山纪念中学_翠亨记忆.blend'),'-t','6','--python-exit-code','1','-P',str(d/'hero.py')]
sp.run(cmd,check=True)
sp.run([sys.executable,'-X','utf8',str(d/'panorama.py')],check=True)
sp.run(['node',str(d/'print_map.cjs')],check=True)
