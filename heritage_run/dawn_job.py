from pathlib import Path
import sys,subprocess,time
d=Path(__file__).resolve().parent
while not (d/'frames/f1552.jpg').is_file() or not (d/'film1126.log').is_file() or b'Blender quit' not in (d/'film1126.log').read_bytes()[-900:]:
 time.sleep(3)
for rep in range(2):
 print(time.ctime(),'dawn start',flush=True)
 rc=subprocess.run([sys.executable,str(d/'go.py'),'dawn','1553','1952','4']).returncode
 if not rc and all((d/'frames'/f'f{i:04d}.jpg').is_file() for i in range(1553,1953)):break
 time.sleep(2)
print(time.ctime(),'dawn rc',rc,flush=True)
sys.exit(rc)
