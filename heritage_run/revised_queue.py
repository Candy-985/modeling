from pathlib import Path
import sys,subprocess,time
d=Path(__file__).parent
def runjob(job,*args):
 r=subprocess.run([sys.executable,str(d/'go.py'),job,*map(str,args)])
 if r.returncode:raise RuntimeError(f'Blender error: {job}')
def stage(start,end,samples):
 job='film'+str(start)
 for repeat in range(2):
  if all((d/'frames'/f'f{k:04d}.jpg').is_file() for k in range(start,end+1)):return
  print(time.ctime(),job,flush=True)
  try:runjob(job,start,end,samples)
  except Exception:
   if repeat:raise
   time.sleep(3)
 print(time.ctime(),job,'done',flush=True)
for a,b,s in [(950,1184,3),(1185,1399,4),(1400,1952,3)]:stage(a,b,s)
print(time.ctime(),'rendered',flush=True)


