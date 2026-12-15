import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector,Quaternion
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d))
from flight import *
from sky import sky
exec((d.parent/'建模源码'/'stage.py').read_text(encoding='utf8'))
devices()
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0]
test='test' in args
out=d/('tests' if test else 'frames');out.mkdir(exist_ok=True)
idx={'plan':2,'rise':1,'map':4,'gold':4,'sport':4,'last':3,'gate':4,'hall':3}[mode]
sc=next(s for s in bpy.data.scenes if s.name.startswith('%02d'%idx))
bpy.context.window.scene=sc
sc.timeline_markers.clear()
sc.camera=cam(sc.collection,'纪中 FPV',(0,-1,0),(0,0,0))
obj=sc.camera
obj.rotation_mode='QUATERNION'
r=sc.render
r.use_persistent_data=True;r.use_compositing=False;r.resolution_x=768 if test else 1920;r.resolution_y=r.resolution_x*9//16;r.resolution_percentage=100
r.image_settings.file_format='JPEG';r.image_settings.quality=95
r.use_overwrite=test;r.fps=30;r.filepath=str(out/'f')
cy=sc.cycles
cy.samples=2 if test else (5 if mode in ('plan','rise') else (7 if mode in ('hall','last','map') else 5))
cy.denoiser='OPTIX';cy.use_denoising=True;cy.max_bounces=2;cy.diffuse_bounces=1;cy.glossy_bounces=1;cy.device='GPU'
cy.use_adaptive_sampling=False;cy.seed=23
r.use_motion_blur=not test and mode not in ('map','rise','plan')
r.motion_blur_shutter=.32
sc.view_settings.exposure=.25
if mode in ('plan','rise','map'):
 r.film_transparent=True
 for o in sc.objects:
  if '背景 ·' in o.name:o.hide_render=True
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.compression=6
else:
 sky(sc,'blue' if mode in ('last','gate','sport') else 'sunset')
sc.frame_start=0;sc.frame_end=752
pos={}
def key(f):
 p,a,l,b,s=camera(f)
 obj.location=p
 obj.rotation_quaternion=(Vector(a)-Vector(p)).to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(b))
 if s:
  obj.data.type='ORTHO';obj.data.ortho_scale=s
 else:obj.data.lens=l
 for k in ['location','rotation_quaternion']:obj.keyframe_insert(data_path=k,frame=f)
 obj.data.keyframe_insert(data_path='ortho_scale' if s else 'lens',frame=f)
 def project(v):
  x,y,z=obj.rotation_quaternion.inverted()@(Vector(v)-Vector(p))
  scale=1920/s if s else -1920*l/(36*z)
  return (960+x*scale,540-y*scale)
 if mode=='map':pos[f]={k:project(v) for k,v in marks.items()}
 if mode in ('plan','rise'):
  pos[f]={'p':list(p),'q':list(obj.rotation_quaternion),'l':l}
ranges={'map':[(551,625)],'plan':[(31,75),(76,112),(113,150)],'rise':[(0,30)],'gold':[(151,200),(201,225),(226,250),(276,325),(376,425),(426,475)],'hall':[(251,275),(326,375)],'sport':[(476,500),(501,550)],'gate':[(626,675)],'last':[(676,752)]}
ext='png' if r.image_settings.file_format=='PNG' else 'jpg'
if (d/(mode+'_setup.py')).exists():exec((d/(mode+'_setup.py')).read_text(encoding='utf-8-sig'))
for start,end in ranges[mode]:
 if len(args)>1 and args[-1].isdigit() and start!=int(args[-1]):continue
 obj.animation_data_clear();obj.data.animation_data_clear()
 for f in range(start,end+1):key(f)
 if pos:(d/(mode+'.json')).write_text(json.dumps(pos,ensure_ascii=False),encoding='utf8')
 sc.frame_start=start;sc.frame_end=end
 if test:
  for f in sorted({start,round(mix(start,end,.25)),(start+end)//2,round(mix(start,end,.75)),end}):
   sc.frame_set(f);r.filepath=str(out/('f%04d.%s'%(f,ext)))
   bpy.ops.render.render(write_still=True,scene=sc.name)
 else:
  bpy.ops.render.render(animation=True,scene=sc.name)



