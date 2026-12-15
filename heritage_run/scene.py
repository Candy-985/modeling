import bpy,sys,json,random,time
from pathlib import Path
from mathutils import Vector,Quaternion
from math import *
d=Path(__file__).resolve().parent;sys.path.insert(0,str(d))
from sky import sky
args=sys.argv[sys.argv.index('--')+1:]
job=args[0]
test=job.startswith('test')
intro=job in ('testbegin','start','save')
sc=next(s for s in bpy.data.scenes if s.name.startswith('04'))
bpy.context.window.scene=sc
sc.timeline_markers.clear()
exec((d.parent/'建模源码'/'stage.py').read_text(encoding='utf8'))
devices()
def mix(a,b,t):return a+(b-a)*t
sc.camera=cam(sc.collection,'纪中 · 一镜到底',(0,-1,0),(0,0,0))
obj=sc.camera
obj.rotation_mode='QUATERNION';obj.data.clip_start=.06
r=sc.render;r.use_persistent_data=True;r.use_compositing=False;r.resolution_x=640 if test else 1920;r.resolution_y=r.resolution_x*9//16;r.resolution_percentage=100
r.image_settings.file_format='JPEG';r.image_settings.quality=96
out=d/('tests' if test else 'frames');out.mkdir(exist_ok=True)
r.use_overwrite=test;r.fps=30;r.filepath=str(out/'f')
cy=sc.cycles
cy.samples=2 if test else (int(args[3]) if len(args)>3 else 5)
cy.denoiser='OPTIX';cy.use_denoising=True;cy.max_bounces=2;cy.diffuse_bounces=1;cy.glossy_bounces=1;cy.device='GPU'
cy.use_adaptive_sampling=False;cy.seed=23
r.use_motion_blur=False
sc.view_settings.exposure=.21
sky(sc,'blue')
mode='gate'
exec((d/'environs.py').read_text(encoding='utf-8-sig'))
sc.frame_start=0;sc.frame_end=1952
route=json.loads((d/'route.json').read_text())
last=None
for f,(x,y,z,yaw,pitch,roll,lens) in enumerate(route):
 obj.location=(x,y,z)
 q=Quaternion((0,0,1),-radians(yaw))@Quaternion((1,0,0),radians(90+pitch))@Quaternion((0,0,1),radians(roll))
 if last and q.dot(last)<0:q.negate()
 last=q.copy()
 obj.rotation_quaternion=q
 obj.data.lens=lens
 for k in ['location','rotation_quaternion']:obj.keyframe_insert(data_path=k,frame=f)
 obj.data.keyframe_insert(data_path='lens',frame=f)
indices=[(0,'地基'),(25,'砖墩'),(50,'石枋'),(75,'飞檐'),(100,'题字'),(150,'校园牌坊'),(202,'逸仙堂'),(265,'文昌阁'),(314,'东侧楼群'),(382,'哲生广场'),(410,'心境湖'),(463,'学生公寓'),(505,'西北学堂'),(532,'逸仙湖与图书馆'),(551,'庆龄广场'),(573,'小球馆'),(610,'综合教学楼'),(657,'南区学堂'),(712,'状元桥'),(779,'萧友梅艺术馆'),(852,'田径场'),(980,'天象馆'),(1116,'南门'),(1210,'纪中人'),(1275,'银色雕塑'),(1331,'校训碑'),(1460,'中山广场'),(1565,'回望'),(1680,'拂晓'),(1830,'翠亨全景')]
for f,n in indices:sc.timeline_markers.new(n,frame=f)
import newhall,north,plaza,monuments
newgroup=newhall.build(sc);newgroup.location=(-435,-156,.035);newgroup.scale=(.89,.89,1)
north.build(sc)
plaza.build(sc)
inscriptions=monuments.build(sc)
if (d/'gardens.py').exists():
 import gardens;gardens.build(sc)
import bower,courtside;bower.build(sc);courtside.build(sc)
if (d/'silver.py').exists():
 import silver;silver.build(sc)
import dawnlight;dawnlight.build(sc)
if job=='rays':
 exec((d/'rays.py').read_text(encoding='utf-8-sig'))
 sys.exit(0)
if intro:
 exec((d/'assemble.py').read_text(encoding='utf-8-sig'))
if job=='save':
 for series in [bpy.data.objects,bpy.data.meshes,bpy.data.collections]:
  for item in series:
   if item.name.startswith('晚 · 体育馆'):item.name=item.name.replace('体育馆','小球馆')
   item.name=item.name.replace('心镜湖','心境湖').replace('校史馆与大礼堂','庆龄堂').replace('山顶 · 亭','寿屏公园 · 文昌阁')
 
 for library in [bpy.data.objects,bpy.data.meshes,bpy.data.collections,bpy.data.cameras]:
  for block in library:
   if '十字桥' in block.name or '旧校门' in block.name:
    block.name=block.name.replace('十字桥','状元桥').replace('旧校门','校园牌坊')
 for item in bpy.data.texts:
  if '关于模型' in item.name:
   st=item.as_string().replace('十字桥','状元桥').replace('旧校门','校园牌坊')
   item.clear();item.write(st)
 sc.name='00  |  纪中 · 翠亨记忆'
 sc.render.filepath='//新渲染/f';sc.render.use_overwrite=True;sc.frame_set(1210)
 sc['说明']='0–150 帧 三门依次生长，151–1552 帧 校园一镜到底，1553–1952 帧 从牌坊升空，夜色转为晨光。选择纪中 · 一镜到底相机查看飞行曲线。灯光、形态键和测绘线均可单独编辑。'
 for win in bpy.context.window_manager.windows:
  win.scene=sc
  for ar in win.screen.areas:
   if ar.type=='IMAGE_EDITOR' and ar.width>600:ar.type='VIEW_3D'
 
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
 bpy.ops.wm.save_as_mainfile(filepath=str(d/'中山纪念中学_翠亨记忆.blend'),compress=True,copy=True)
elif test:
 fs=list(map(int,args[1:])) or (list(range(0,151,6)) if intro else list(range(150,643,6)))
 for f in fs:
  sc.frame_set(f);r.filepath=str(out/('f%04d.jpg'%f))
  bpy.ops.render.render(write_still=True,scene=sc.name)
else:
 sc.frame_start=int(args[1]);sc.frame_end=int(args[2])
 bpy.ops.render.render(animation=True,scene=sc.name)

