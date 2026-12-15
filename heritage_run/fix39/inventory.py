from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
out=d.parents[1]/'纪中成片'
def sha(f):
 with f.open('rb') as st:
  return hashlib.file_digest(st,'sha256').hexdigest()
if __name__=='__main__':
 assert out.resolve()==Path('D:/PROJECTS/modeling/纪中成片')
 hist={}
 for f in out.rglob('*'):
  if not f.is_file():continue
  n=f.relative_to(out).as_posix()
  o=d.parent/n
  if o.is_file() and f.stat().st_size==o.stat().st_size and sha(f)==(h:=sha(o)):
   hist[n]=h
  else:print('custom file',n)
 print('previous version verified',len(hist))
 (d/'baseline.json').write_text(json.dumps(hist,ensure_ascii=False,indent=2),encoding='utf8')

