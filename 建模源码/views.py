def show(sc,focus,dir,dist):
    win=bpy.context.window
    if win.scene!=sc:win.scene=sc
    for a in win.screen.areas:
        if a.type!='VIEW_3D':continue
        s=a.spaces.active
        s.shading.type='SOLID';s.shading.color_type='MATERIAL'
        s.shading.studio_light='paint.sl'
        s.shading.show_cavity=False
        s.shading.show_object_outline=False
        s.shading.show_shadows=True
        s.shading.shadow_intensity=.355
        s.overlay.show_overlays=False
        s.overlay.show_floor=False
        s.overlay.show_axis_x=False;s.overlay.show_axis_y=False
        s.overlay.show_extras=False
        s.clip_end=5500
        r=s.region_3d;r.view_perspective='ORTHO'
        r.view_location=Vector(focus);r.view_rotation=Vector(dir).to_track_quat('-Z','Y');r.view_distance=dist
        a.tag_redraw()
    bpy.context.view_layer.update()
def live_old():
    script("heritage");wings();yixian();script("campus")
    show(scene,(0,36.5,5.96),(.345,1,-.68),141)
    print("旧址",len(scene.objects))
def live_new():
    global wide,plan
    script("grounds")
    wide=cam(studio2,'05  |  翠亨 · 全校鸟瞰',(-854,-427,968),(-224,37,0),1128)
    plan=cam(studio2,'06  |  翠亨 · 正投影总平面',(-226,38,1220),(-226,38,0),953)
    full.camera=wide
    show(full,(-212,27,0),(.83,.41,-1.33),814)
    script("park")
    print("校园",len(full.objects))
def checkpoint():
    bpy.data.libraries.write(str(W/'checkpoint.blend'),{scene,full},fake_user=True,compress=True)
