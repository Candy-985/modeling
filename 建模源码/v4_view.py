from pathlib import Path
exec(Path(__file__).with_name('v4_lanes.py').read_text(encoding='utf8'),globals())
def tune(f,pos,at,lens):
    camera=next(m.camera for m in sc.timeline_markers if m.frame==f)
    camera.location=pos;camera.rotation_euler=(Vector(at)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=lens
def build():
    tune(420,(-217.536,-260.8,2.462),(-219.8,-233.18,7.162),24.515)
    sc.render.resolution_x=2400;sc.render.resolution_y=1590
    sc.frame_end=482
    sc.render.filepath='//漫游版预览/全校'
    sc.view_settings.exposure=-.16
    views=bpy.data.collections['45  漫游 · 步行机位']
    shot(views,480,'翠亨 · 从东南看旧址与球场',(179,-343,201),(-67,-73,4),44,369)
    s=next(m.camera for m in sc.timeline_markers if m.frame==1)
    s.data.ortho_scale=1089
    s.data.shift_y=-.006
    s=next(m.camera for m in sc.timeline_markers if m.frame==210)
    s.data.ortho_scale=1341
    for o in sc.objects:
        if o.name.startswith('林荫车位 · ') and o.name.split(' · ')[1].startswith(('旅行','轿车')):
            for slot in o.material_slots:
                if slot.material and slot.material.name.startswith('汽车清漆'):
                    if round(o.location.x) in [-367,-354,-351,-326,-313,-307]:
                        slot.material=G('汽车清漆 · 2E4851') if o.location.x<-335 else G('汽车清漆 · AD3731')
    print('day',sc.name)
