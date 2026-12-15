"""Select direct line-of-sight candidates from the final Blender geometry."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent
def clear_frames():
 rays=json.loads((root/'rays.json').read_text(encoding='utf8'))
 clean=lambda a:a.replace(' · ','').replace(' ','')
 keys={0:('中门',),67:('艺术馆','弧形场馆'),68:('游泳池',),72:('看台细部','西看台'),73:('田径场','足球场'),74:('篮球场',),75:('篮球场组',),76:('网球场组.002',),77:('网球场组.001',),78:('网球场组',)}
 usable={}
 for i,(name,entries) in enumerate(rays.items()):
  best=[]
  for f,(dist,ob) in entries.items():
   label=clean(ob)
   if any((key in label and key+'.00' not in label) for key in keys.get(i,(clean(name),))):
    if i>=73 and dist>4:continue
    if '看台北楼' in label and i==72:continue
    best.append(int(f))
  if __name__=='__main__':print(i,name,len(best),best[:1],best[-1:])
  assert best,name
  usable[name]=best
 return usable
if __name__=='__main__':clear_frames()

