from pathlib import Path
import subprocess as sp,sys
d=Path(__file__).resolve().parent
cmd=['C:/Program Files/Blender Foundation/Blender 5.3/blender.exe','-b',str(d/'中山纪念中学_翠亨记忆.blend'),'-t','6','--python-exit-code','1','-P',str(d/'fastbatch.py'),'--',*sys.argv[1:]]
sys.exit(sp.run(cmd,stdout=open(d/('speed'+sys.argv[1]+'.log'),'wb'),stderr=sp.STDOUT).returncode)


