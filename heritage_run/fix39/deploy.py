from inventory import d,out,sha
import json,os,shutil,sys
from pathlib import Path
from bundle import req,dest,check
root=Path('D:/PROJECTS/modeling')
assert d==root/'heritage_run/fix39'
assert out.resolve()==root/'纪中成片'
old=json.loads((d/'baseline.json').read_text(encoding='utf8'))
files=req+[dest.name,'SHA256.txt','中山纪念中学_翠亨记忆.blend','纪中·翠亨记忆_4K.mp4','碑刻近景.jpg']
assert not (set(old)-set(files)),set(old)-set(files)
assert len(files)==len(set(files))
prior=d/'previous';prep=d/'publish'
def safe(base,n):
 p=base/n
 assert base.resolve().is_relative_to(root) and p.resolve()==p and p.is_relative_to(base) and not p.is_symlink() and '..' not in p.parts
 return p
def stage(n,updated):
 new=safe(d,n);live=safe(out,n);prev=safe(prior,n);temp=safe(prep,n)
 assert new.is_file() and new.stat().st_size>200
 norm=sha(new)
 if live.exists():
  current=sha(live)
  if current==norm:return
  assert current==old.get(n),n+' not part of previous version'
  if prev.exists():assert sha(prev)==current,n
  else:
   prev.parent.mkdir(parents=True,exist_ok=True)
   os.link(live,prev)
 temp.parent.mkdir(parents=True,exist_ok=True)
 if temp.exists():assert sha(temp)==norm,n
 elif new.suffix in ('.mp4','.zip'):os.link(new,temp)
 else:shutil.copyfile(new,temp)
 assert sha(temp)==norm
 updated[n]=norm
def deploy():
 check()
 assert b'guide verified' in (d/'release.out').read_bytes()
 assert b'Panorama ready' in (d/'finish_pan.out').read_bytes()
 assert b'preview ready' in (d/'shortclip.out').read_bytes()
 assert b'target frame verified' in (d/'matched.out').read_bytes()
 for n in ['release','post','shortclip','finish_pan']:
  assert (d/(n+'.err')).stat().st_size==0,n
 updated={}
 for n in files:stage(n,updated)
 print('staged',list(updated),flush=True)
 if '--live' not in sys.argv:return
 done=[]
 try:
  for n in sorted(updated,key=lambda n:n.endswith('.html')):
   live=safe(out,n)
   if live.exists():assert os.path.samefile(live,safe(prior,n))
   live.parent.mkdir(parents=True,exist_ok=True)
   os.replace(safe(prep,n),live)
   done.append(n)
  for n in files:assert sha(safe(out,n))==sha(safe(d,n)),n
  for row in (out/'SHA256.txt').read_text(encoding='utf8').splitlines():
   h,n=row.split('  ',1);assert sha(safe(out,n))==h,n
 except:
  for n in reversed(done):
   live=safe(out,n);temp=safe(prep,n)
   os.replace(live,temp)
   if safe(prior,n).is_file():os.link(safe(prior,n),live)
  raise
 print('Published and matched',len(files),'files')
if __name__=='__main__':deploy()

