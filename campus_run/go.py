from pathlib import Path
import subprocess as sp,sys
d=Path(__file__).resolve().parent
args=sys.argv[1:]
res=sp.run(['C:/Program Files/Blender Foundation/Blender 5.3/blender.exe','-b',str(d.parent/'中山纪念中学_漫游版.blend'),'-t','8','--python-exit-code','1','-P',str(d/'scene.py'),'--',*args],stdout=open(d/(args[0]+'.log'),'wb'),stderr=sp.STDOUT)
sys.exit(res.returncode)
