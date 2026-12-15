from pathlib import Path
from subprocess import run
import sys,time,os
d=Path(__file__).resolve().parent
exe='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
for name in sys.argv[1:]:
 parts=name.split(':')
 with open(d/(name.replace(':','_')+'.log'),'wb') as file:
  code=run([exe,'-b',str(d.parent/'中山纪念中学_漫游版.blend'),'-t','9','--python-exit-code','1','-P',str(d/'render.py'),'--',*parts],stdout=file,stderr=file).returncode
 print(name,code,flush=True)

