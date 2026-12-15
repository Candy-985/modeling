from pathlib import Path
import time,subprocess as sp,sys,json
d=Path(__file__).resolve().parent
while not (d/'plan_thumb.jpg').exists() and not (d/'runview.err').stat().st_size:
 time.sleep(1)
zones=json.loads((d/'zones.json').read_text())
miss=[int(k) for k in zones if 913<=int(k)<=958 and not (d/'patches'/f'f{int(k):04d}.jpg').exists()]
print('remaining',len(miss))
if len(miss)>20:
 sp.run([sys.executable,'-X','utf8',str(d/'drive_fast.py'),'913','958','1'],check=True)

