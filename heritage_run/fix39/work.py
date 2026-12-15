from pathlib import Path
import sys,subprocess as sp
d=Path(__file__).resolve().parent
args=sys.argv[1:]
file='中山纪念中学_翠亨记忆.blend'
cmd=['C:/Program Files/Blender Foundation/Blender 5.3/blender.exe','-b',str((d if args[0] in ['verify','hero','rerender'] else d.parent)/file),'-t','8','--python-exit-code','1','-P',str(d/'patch.py'),'--',*args]
sys.exit(sp.run(cmd,stdout=open(d/(args[0]+'.log'),'wb'),stderr=sp.STDOUT).returncode)
