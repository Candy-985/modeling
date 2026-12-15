from pathlib import Path
import json,sys
d=Path(__file__).parent
s=(d.parent/'post.py').read_text(encoding='utf-8-sig')
s=s[:s.index('def raw(')]+"""import json
patches=json.loads((d/'zones.json').read_text())
def ready(f):
 if f>1952:return True
 if 1144<=f<=1279:q=d/'frames'/f'f{f:04d}.jpg'
 elif str(f) in patches:q=d/'patches'/f'f{f:04d}.jpg'
 else:return True
 return q.exists() and q.stat().st_size>500
def raw(f):
 full=1144<=f<=1279
 a=cv.imread(str((d if full else d.parent)/'frames'/f'f{f:04d}.jpg'))
 if a is None or a.shape!=(1080,1920,3):raise IOError(f'Missing full frame {f}')
 if not full and str(f) in patches:
  q=d/'patches'/f'f{f:04d}.jpg'
  patch=cv.imread(str(q));x0,y0,x1,y1=patches[str(f)]
  H,W=y1-y0,x1-x0
  assert patch is not None and patch.shape==(H,W,3),(f,H,W,None if patch is None else patch.shape)
  X=np.arange(W)[None,:];Y=np.arange(H)[:,None]
  weight=np.minimum(np.minimum(X+(x0==0)*50,W-X-1+(x1==1920)*50),np.minimum(Y+(y0==0)*50,H-Y-1+(y1==1080)*50))
  u=(np.clip(weight/22.,0.,1.)**2).astype('f')[:,:,None]
  u=u*(3-2*np.sqrt(u))
  org=a[y0:y1,x0:x1]
  org[:]=np.clip(patch*u+org*(1.-u)+.5,0,255).astype(np.uint8)
 return a
"""+s[s.index('def mini('):]
s=s[:s.index("if __name__=='__main__':")]+"""if __name__=='__main__':
 import os,shutil
 parts_order=sorted(parts,key=lambda p: ([1195,1126,1000,900,800,600,500,375,1553,1653,1753,1853].index(p[0]) if p[0] in [1195,1126,1000,900,800,600,500,375,1553,1653,1753,1853] else -1))
 finished=set()
 while len(finished)<len(parts):
  for start,end in parts_order:
   if start in finished:continue
   done=d/'stage'/f'{start}.done'
   if done.exists() and all(part(s,start).exists() and part(s,start).stat().st_size>100000 for s in (1,2)):
    finished.add(start);continue
   if not any((str(k) in patches or 1144<=k<=1279) for k in range(start,end+1)):
    for s in [1,2]:
     if not part(s,start).exists():shutil.copy2(d.parent/'stage'/part(s,start).name,part(s,start))
    print('preserved',start,end,flush=True)
   else:
    if not all(ready(f) for f in range(start,end+1)):continue
    time.sleep(.65)
    write(start,end)
   done.write_text(str(end))
   finished.add(start)
  time.sleep(2)
 for s in (1,2):mux(s)
 print('encoded',flush=True)
"""
(d/'post.py').write_text(s,encoding='utf8')

