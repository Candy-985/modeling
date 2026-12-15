if not LIVE:
    script("heritage")
    wings()
    yixian()
script("garden")
overview=cam(studio,'01  |  旧址 · 轴测',(-77,-190,153),(0,36.5,5.9),148)
center=cam(studio,'03  |  逸仙堂 · 中轴',(0,12.3,13.73),(0,67,15.882),f=39)
entry=cam(studio,'04  |  中山广场 · 正面',(0,-29.12,3.62),(0,0,4.15),f=23.8)
scene.camera=overview
if LIVE:
    pass
elif 'preview' in sys.argv:
    devices()
    snap(scene,overview,W/'core.png',1200,1080)
    snap(scene,gatecam,W/'gate2.png',1200,735)
    snap(scene,center,W/'hall.png',1200,741)
    snap(scene,entry,W/'entry.png',1200,661)
else:
    script('grounds')
    script('views')
    wide=cam(studio2,'05  |  翠亨 · 全校鸟瞰',(-854,-427,968),(-224,37,0),1128)
    plan=cam(studio2,'06  |  翠亨 · 正投影总平面',(-226,38,1220),(-226,38,0),953)
    full.camera=wide
    show(full,(-212,27,0),(.83,.41,-1.33),814)
    script('grove')
    scatter()
    script('finish')
    script('lakeside')
    show(scene,(0,36.5,5.65),(.341,1,-.656),141)
    import datetime
    out=ROOT/('翠亨_重建_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.blend')
    print([(s.name,len(s.objects)) for s in bpy.data.scenes])
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
