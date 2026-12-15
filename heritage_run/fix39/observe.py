import bpy,sys,json,re,math,numpy as np
from mathutils import Vector
from course import project
def analyze(sc,d):
 sc.frame_set(1170);dg=bpy.context.evaluated_depsgraph_get()
 R=np.array(json.loads((d/'route.json').read_text()))
 def ray(s,t):
  v=Vector(s);dv=Vector(t)-v
  h,q,_,_,o,_=sc.ray_cast(dg,v,dv.normalized(),distance=dv.length+2)
  return o.name if h else ''
 marks={a[0]:a[1:] for a in json.loads((d.parent/'coverage.json').read_text(encoding='utf8'))}
 marks['湾岸湖亭']=marks['湖亭湾岸'];marks['红绿篮球场']=[-105,-3.55,.104]
 html=(d.parent/'建筑导览.html').read_text(encoding='utf8')
 m=re.search('const data=(.+);',html);rows=json.loads(m.group(1))
 for row in rows:
  n,_,f,x,y=row
  if not 1140<=f<=1191 and n!='红绿篮球场':continue
  if n=='红绿篮球场':f=1170
  target=marks[n];uv=project(R[f],np.array([target]))[0]
  name=ray(R[f,:3],target)
  print(n,'at',f,'was',x,y,'now',uv*100,'hit',name)
  if n in ['西区网球场','湾岸湖亭','中山广场西楼']:
   data=json.loads((d.parent/'rays.json').read_text(encoding='utf8'))
   old=n if n!='湾岸湖亭' else '湖亭湾岸'
   exp=data[old][str(row[2])][1];candidates=[]
   for j in range(400,1271):
    loc=project(R[j],np.array([target]))
    if not len(loc) or not ((loc>.08)&(loc<.92)).all():continue
    if np.linalg.norm(R[j,:3]-target)>410:continue
    if ray(R[j,:3],target)==exp:
     candidates.append((np.linalg.norm(loc-.5)+.00045*np.linalg.norm(R[j,:3]-target),j,loc[0]))
   print('matches',exp,len(candidates),sorted(candidates)[:2])
   if candidates:
    _,f,uv=min(candidates)
  row[2:]=[int(f),round(float(uv[0])*100,3),round(float(uv[1])*100,3)]
 rows.sort(key=lambda r:r[2])
 (d/'rows.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
 print('Guide projections computed',flush=True)
 # Estimate the extent of the visible change by sight lines from every part of the shot.
 ang=math.radians(-47);A=math.cos(ang);B=math.sin(ang)
 samples=[[-105+A*x-B*y,-3.55+B*x+A*y,.105] for x in range(-21,22,7) for y in [-13,-7,0,7,13]]
 samples+=[[-105+A*x-B*y,-3.55+B*x+A*y,3.2] for x in [-14.8,0,14.8] for y in [-12,12]]
 samples+=[[x,y,.19] for x in range(-110,-73,9) for y in range(-14,15,7)]
 samples=np.array(samples)
 visible={}
 for i in list(range(480,1145,4))+list(range(1593,1953,4)):
  pts=project(R[i],samples)
  if not len(pts) or not ((pts>=0)&(pts<=1)).all(1).any():continue
  labs=[]
  for pt in samples:
   p=project(R[i],np.asarray([pt]))
   if not len(p) or not ((p>=0)&(p<=1)).all():continue
   v=Vector(R[i,:3]);delta=Vector(pt)-v
   ok,loc,_,_,ob,_=sc.ray_cast(dg,v,delta.normalized(),distance=delta.length+.6)
   if (ok and (loc-Vector(pt)).length<2.2) or not ok:labs.append([round(float(j),3) for j in p[0]])
  if labs:visible[i]=[len(labs),np.min(labs,0).tolist(),np.max(labs,0).tolist()]
 (d/'visible.json').write_text(json.dumps(visible))
 print([(k,v[0]) for k,v in visible.items() if k<1630])

