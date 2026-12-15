from finish import *
import finish
from design import points,marks
import json
assert ready(551,626)
newdir=d/'encoded'/'revised'
newdir.mkdir(exist_ok=True)
def corrected(s,start):
 return newdir/f'v{s}_{start:04d}.mp4'
finish.dest=corrected
encode(551,626,[1,2])
for s in (1,2):
 corrected(s,551).replace(dest(s,551))
(d/'map.json').write_text(json.dumps({f:{k:list(points(f)(v)) for k,v in marks.items()} for f in range(551,626)},ensure_ascii=False),encoding='utf8')

