"""Build the three gateways in their original object space using keyed shape keys.
All animation lives inside the .blend. Each component reaches its rest mesh at value zero.
"""
import numpy as np
from mathutils import Matrix
from collections import defaultdict
core=bpy.data.collections['33  暮色 · 纪念建筑群']
rig=bpy.data.collections.new('00  |  生长 · 墨蓝地台与金线')
sc.collection.children.link(rig)
rng=random.Random(1984)
def keyval(ob,attr,f,v):
 setattr(ob,attr,v);ob.keyframe_insert(data_path=attr,frame=f)
def motion(ob,name,keys):
 for f,val in keys:keyval(ob,name,f,val)
def show(ob,f):
 motion(ob,'hide_render',[(0,True),(f,False)])
 motion(ob,'hide_viewport',[(0,True),(f,False)])
def gone(ob,f):
 motion(ob,'hide_render',[(0,False),(f,True)])
 motion(ob,'hide_viewport',[(0,False),(f,True)])
def ms(ob,groups):
 ob.data=ob.data.copy()
 arr=np.empty(len(ob.data.vertices)*3,dtype='f')
 ob.data.vertices.foreach_get('co',arr)
 arr=arr.reshape((-1,3))
 ob.shape_key_add(name='原形',from_mix=False)
 for label,idx,start,end,bias,piv,scale in groups:
  ids=np.asarray(idx,dtype=int)
  if not len(ids):continue
  sk=ob.shape_key_add(name=label,from_mix=False)
  a=arr.copy()
  a[ids]=(arr[ids]-piv)*scale+piv+np.array(bias)
  sk.data.foreach_set('co',a.ravel())
  motion(sk,'value',[(start,1.),(end,0.)])
def parts(me):
 # Partition disconnected solid components, retaining the fine roof ornaments intact.
 n=len(me.vertices);par=list(range(n));edges=np.empty(len(me.edges)*2,np.int32);me.edges.foreach_get('vertices',edges)
 def root(i):
  while par[i]!=i:
   par[i]=par[par[i]];i=par[i]
  return i
 for a,b in edges.reshape(-1,2).tolist():
  u=root(a);v=root(b)
  if u!=v:par[v]=u
 ids=defaultdict(list)
 for i in range(n):ids[root(i)].append(i)
 pts=np.empty(3*n,dtype='f');me.vertices.foreach_get('co',pts);pts=pts.reshape(-1,3)
 for vs in ids.values():
  b=pts[vs]
  yield vs,b.min(0),b.max(0)
def stud(o,dt,main):
 n=104 if main else 56;h=5.62 if main else 4.32
 g=[]
 for j in (0,1):
  m=n*j;sign=j*2-1;x=sign*(2.945 if main else 2.435)
  k=dt+3*j
  for a in range(5):
   st=k+a*2
   g.append(('石础 %d.%d'%(j,a),range(m+8*(1+a),m+8*(2+a)),st,st+11,(0,0,-.18),(x,0,0),(.18,.18,0)))
  g.append(('墩柱放样 %d'%j,range(m,m+8),k+6,k+14,(0,0,0),(x,0,0),(.0005,.0005,1)))
  g.append(('砌筑 %d'%j,range(m,m+8),k+10,k+37,(0,0,-.015),(x,0,.81),(1,1,0)))
  g.append(('嵌饰 %d'%j,range(m+48,m+n),k+26,k+40,(0,0,-.12),(x,0,1),(.001,.001,0)))
 for j in range(6):
  st=dt+32+j*2
  g.append(('石枋 %d'%j,range(n*2+j*8,n*2+(j+1)*8),st,st+14,(0,0,1.15 if j else .32),(0,0,h),(0,0,0)))
 ms(o,g)
def tiles(o,dt,main,detail):
 low=7.55 if main else 5.88;groups=defaultdict(list)
 for vs,mn,mx in parts(o.data):
  x,_,z=(mn+mx)*.5
  lamp=mx[2]<low-.05
  if lamp:step=8
  elif mx[2]-mn[2]>1.85 or mx[0]-mn[0]>5.7:step=0
  else:step=min(7,int(max(0,z-low)*1.83+abs(x)*.55))
  groups[step].extend(vs)
 g=[]
 for a,ids in groups.items():
  k=dt+45+a*2+(4 if detail else 0)
  if a==8:
   g.append(('宫灯',ids,k+8,k+24,(0,0,.15),(0,0,low),(.001,.001,0)))
  elif a:
   g.append(('瓦垄 %d'%a,ids,k,k+18,(0,0,1.2+.15*a),(0,0,low),(.001,.001,0)))
  else:
   g.append(('翠瓦生檐',ids,k,k+18,(0,0,.18),(0,0,low),(.001,.001,0)))
 ms(o,g)
def erect(o,t0,t1,base,way='grow'):
 loc=o.location.copy();s=o.scale.copy()
 show(o,t0)
 if way=='lift':
  motion(o,'location',[(t0,loc+Vector((0,0,-max(1.2,o.dimensions.z+1.2)))),(t1,loc)])
 elif way=='drop':
  motion(o,'scale',[(t0,(.02,.02,.005)),(t1,s)])
  motion(o,'location',[(t0,(loc.x,loc.y,base+4)),(t1,loc)])
 else:
  motion(o,'scale',[(t0,(s.x,s.y,.0005)),(t1,s)])
  motion(o,'location',[(t0,(loc.x,loc.y,base-.035)),(t1,loc)])
for c in core.children:
 group=c.name.split('· ')[1].split(' ')[0]
 for o in list(c.objects):
  if o.type!='MESH' or o.hide_render:continue
  nm=o.name
  if group in ('01','21'):
   di=0 if '中门' in nm else (12 if '西门' in nm else 17)
   main=di==0
   if '方墩' in nm:stud(o,di,main)
   elif '翠瓦门楼' in nm:show(o,di+45);tiles(o,di,main,False)
   elif '釉瓦分垄' in nm:tiles(o,di,main,True)
   elif '挂穗' in nm:
    low=7.55 if main else 5.88
    bins=defaultdict(list)
    for ids,mn,mx in parts(o.data):bins[int(mx[2]>2.1)].extend(ids)
    ms(o,[('须弥座',bins[0],di+8,di+24,(0,0,-.08),(0,0,0),(.001,.001,0)),('穗与灯骨',bins[1],di+69,di+86,(0,0,.1),(0,0,low),(.001,.001,0))])
   elif '拟写' in nm:
    sets=defaultdict(list)
    for ids,mn,mx in parts(o.data):sets[min(5,max(0,int(((mn[0]+mx[0])*.5+2.85)/.94)))].extend(ids)
    ms(o,[('校名 · '+ch,sets[j],77+4*j,93+4*j,(0,.56,1.32),((j-2.5)*.94,0,0),(0,0,0)) for j,ch in enumerate('中山纪念中学')])
   elif '落款' in nm:
    show(o,102);motion(o,'scale',[(102,(.01,.01,.01)),(115,(1,1,1))])
   elif '连廊' in nm:
    if abs(o.location.x)<9:erect(o,56,78,3.13,'drop')
    else:erect(o,62,93,0)
   continue
  if o.parent:continue
  if group in ('02','03','04','05','06','07','08'):
   level={'02':0,'03':0,'04':3.64,'05':3.64,'06':8.76,'07':8.76,'08':8.76}[group]
   start={'02':93,'03':96,'04':86,'05':89,'06':74,'07':81,'08':83}[group]
   if '歇山' in nm or '蓝琉璃瓦' in nm:erect(o,start+21,start+41,level+10,'drop')
   elif '门廊' in nm:erect(o,start+23,start+39,level+9,'drop')
   elif '匾额' in nm:erect(o,start+26,start+37,level+6,'drop')
   else:erect(o,start,start+26,level)
  elif group in ['09','10','26','29','32','32a']:
   if group=='09' and not any(s in nm for s in ['庭树','花坛','花圃']):continue
   st=rng.randint(103,119)
   if '三门 ·' in nm:st=86
   if '吊灯' in nm:st=126
   if '花坛' in nm or '花簇' in nm:st=109
   if '簇生' in nm or '石钵' in nm:st=115
   if '吊灯' in nm or '三门 ·' in nm:
    show(o,st);motion(o,'scale',[(st,(.001,)*3),(st+10,o.scale.copy())])
   else:erect(o,st,min(144,st+22),max(-.1,o.location.z-.04))
for c in bpy.data.collections:
 if not c.name.startswith(('36a','36b','36c')):continue
 for light in c.objects:
  if light.type!='LIGHT':continue
  k=98 if c.name.startswith('36a') else 116
  if '砖墩' in light.name:k=97
  elif '石枋' in light.name:k=50
  elif '门脊' in light.name:k=68
  elif '朱灯' in light.name:k=86
  v=light.data.energy;motion(light.data,'energy',[(k,0),(k+13,v)])
exec((d/'tracing.py').read_text(encoding='utf-8-sig'))
