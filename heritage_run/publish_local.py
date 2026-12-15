from bundle import *
from shutil import copy2,disk_usage
out=d.parent/'纪中成片'
def release():
 out.mkdir(exist_ok=True)
 publish=req+[dest.name,'中山纪念中学_翠亨记忆.blend','纪中·翠亨记忆_4K.mp4','SHA256.txt','碑刻近景.jpg']
 free=disk_usage(out).free
 assert free>sum((d/f).stat().st_size for f in publish)+2_000_000_000
 for f in publish:
  a=d/f;b=out/f
  b.parent.mkdir(parents=True,exist_ok=True)
  if not b.exists():
   copy2(a,b)
  with a.open('rb') as x,b.open('rb') as y:
   assert hashlib.file_digest(x,'sha256').digest()==hashlib.file_digest(y,'sha256').digest(),f
  print(b.name,b.stat().st_size)
 print('copied',len(publish),'assets OK')
if __name__=='__main__':
 make();release()

