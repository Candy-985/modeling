from pathlib import Path
import bpy,json,itertools,sys
d=Path(__file__).resolve().parent
exec((d/'draw.py').read_text(encoding='utf-8-sig').split('def render(f):')[0])
sc.frame_set(1170)
cnt=0
for arr in [sc.objects,bpy.data.shape_keys]:
 for ob in arr:
  a=ob.animation_data
  if not a or not a.action or len(a.drivers) or len(a.nla_tracks) or a.action.frame_range[1]>=460:continue
  ob.animation_data_clear()
  cnt+=1
print('Held final values of',cnt,'completed growth actions',flush=True)
out=d/'patches';out.mkdir(exist_ok=True)
r.filepath=str(out/'f');r.use_overwrite=False
work=sorted(k for k in map(int,zones) if int(args[0])<=k<=int(args[1]))
pieces=[list(v) for _,v in itertools.groupby(work,key=lambda k:zones[str(k)])]
for group in sorted(pieces,key=lambda g: (0 if 1110<=g[0]<=1143 else 1,-g[0])):
 if all((out/f'f{k:04d}.jpg').exists() for k in group):continue
 if len(group)<int(args[2]) or group[-1]-group[0]+1!=len(group):continue
 x,y,u,v=zones[str(group[0])]
 r.border_max_x=1;r.border_max_y=1
 r.border_min_x=(x+.0625)/1920;r.border_min_y=(1080-v+.0625)/1080
 r.border_max_x=min(1,(u+.0625)/1920);r.border_max_y=min(1,(1080-y+.0625)/1080)
 sc.frame_start=group[0];sc.frame_end=group[-1]
 bpy.ops.render.render(animation=True,scene=sc.name)


