"""Court-level details. Original proxy meshes retained for editing."""
from pathlib import Path
exec(Path(__file__).with_name('ornaments.py').read_text(encoding='utf8'),globals())
exec(Path(__file__).with_name('stage.py').read_text(encoding='utf8'),globals())
def build():
    sc=next(s for s in bpy.data.scenes if s.name.startswith('02') and '全校' in s.name)
    title='42  球场细部'
    if title in sc.collection.children:return
    c=group(title,sc.collection)
    white=G('运动区 · 球场白线')
    steel=G('运动区 · 铝灰')
    base=G('运动区 · 深青钢构')
    enamel=new('场地 · 翠绿烤漆','126552',.34,.37)
    padmat=new('场地 · 青蓝防撞垫','0A5366',.473)
    edge=new('场地 · 包边','052D41',.386)
    rope=new('场地 · 棉绳','FFFCED',.73)
    red=new('场地 · 篮圈橘红','FF4713',.37,.22)
    orange=new('场地 · 橡胶球皮','C14C14',.698)
    whiteboard=new('场地 · 丝印','FAFDFF',.395)
    panel=new('场地 · 篮板','82C5C7',.104,.244)
    nt=panel.node_tree
    b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    trans=nt.nodes.new('ShaderNodeBsdfTransparent');trans.location=(-10,310)
    mix=nt.nodes.new('ShaderNodeMixShader');mix.location=(373,232);out.location=(583,211)
    mix.inputs[0].default_value=.315
    nt.links.new(trans.outputs[0],mix.inputs[1]);nt.links.new(b.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs[0])
    court=new('场地 · 海松绿硅胶','2F867D',.746)
    key=new('场地 · 赤陶红硅胶','B6523B',.749)
    def patina(mat,scale,grain,strength):
        nt=mat.node_tree
        b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        if b.inputs['Base Color'].is_linked:return
        uv=nt.nodes.new('ShaderNodeNewGeometry');uv.location=(-1040,154)
        n=nt.nodes.new('ShaderNodeTexNoise');n.location=(-790,260)
        n.inputs['Scale'].default_value=scale;n.inputs['Roughness'].default_value=.693;n.inputs['Detail'].default_value=5
        nt.links.new(uv.outputs['Position'],n.inputs[0])
        ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.location=(-530,277)
        for i,v in enumerate((.68,1.23)):
            e=ramp.color_ramp.elements[i];e.position=(.21,.8)[i];e.color=tuple(q*v for q in mat.diffuse_color[:3])+(1,)
        nt.links.new(n.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],b.inputs['Base Color'])
        n=nt.nodes.new('ShaderNodeTexNoise');n.location=(-741,-130)
        n.inputs['Scale'].default_value=grain;n.inputs['Detail'].default_value=2.2
        nt.links.new(uv.outputs['Position'],n.inputs[0])
        bump=nt.nodes.new('ShaderNodeBump');bump.location=(-456,-109)
        bump.inputs['Strength'].default_value=.335;bump.inputs['Distance'].default_value=strength
        nt.links.new(n.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],b.inputs['Normal'])
    for m in [court,key,G('运动区 · 红土跑道'),G('运动区 · 豆青球场'),G('运动区 · 枣红缓冲带')]:
        patina(m,1.17,95,.004)
    for m in ['足球场草皮','草皮修剪纹']:patina(G('运动区 · '+m),.45,23,.042)
    patina(orange,9,191,.003)
    # Basketball court. Marks follow the existing 15 x 27.6 m footprint.
    m=Mesh()
    m.box(0,0,.118,15,27.6,.026,court)
    def arc(x,y,r,a=0,b=tau,z=.148,w=.057):
        ang=seq(a,b,max(9,round(112*abs(b-a)/tau)))
        v=[(*polar(x,y,r+u,t),z) for t in ang for u in [-w/2,w/2]]
        m.part(v,[(k,k+1,k+3,k+2) for k in range(0,len(v)-2,2)],white)
    m.col(0,0,.144,1.799,.0015,key,86)
    arc(0,0,1.8)
    m.box(0,0,.1461,15,.057,.003,white)
    for s in [-1,1]:
        m.box(0,10.9*s,.144,4.9,5.8,.0015,key)
        m.box(0,13.8*s,.146,15,.058,.003,white)
        m.box(7.5*s,0,.1461,.058,27.6,.003,white)
        m.box(0,8*s,.146,4.955,.058,.003,white)
        t=-s*pi/2
        arc(0,8*s,1.8,t-pi/2,t+pi/2)
        for j in range(9):
            a=t+pi*.5+pi*j/9
            arc(0,8*s,1.8,a,a+pi*.058)
        arc(0,12.21*s,1.25,t-pi/2,t+pi/2)
        off=acos(6.6/6.75)
        arc(0,12.21*s,6.75,t-pi/2+off,t+pi/2-off)
        for u in [-1,1]:
            m.box(2.45*u,10.9*s,.1462,.058,5.8,.003,white)
            m.box(1.25*u,12.399*s,.1462,.058,.382,.003,white)
            for k in (9.03,9.84,10.65,11.49,12.27):m.box(2.53*u,k*s,.1462,.16,.059,.003,white)
            d=1.59+6.75*sin(off)
            m.box(6.6*u,(13.8-d/2)*s,.146,.058,d,.003,white)
    floor=m.put('篮球场 · 弧线、罚球区与油漆区',c,(-53.5,-78,0))
    # Braced supports, safety padding, tensioned net and clear framed glass.
    m=Mesh()
    m.slab(rr(0,14.622,.747,.726,.056,4),.119,.042,steel)
    m.slab(rr(0,14.622,.438,.478,.061,4),.148,3.31,enamel)
    m.slab(rr(0,14.598,.525,.561,.092,5),.165,2.062,padmat)
    for z in [.175,.217,2.142,2.201]:
        m.slab(rr(0,14.598,.546,.585,.099,5),z,.028,edge if z<2.2 else white)
    m.box(0,14.307,1.965,.378,.024,.063,white)
    m.box(0,14.305,1.888,.378,.026,.035,red)
    for s in (-1,1):
        for t in [-1,1]:
            m.col(.309*s,14.622+t*.288,.159,.032,.049,base,6)
        m.bar((s*.132,14.443,2.417),(s*.132,13.374,3.394),.114,.129,enamel)
        m.tube([(s*.16,14.396,3.396),(s*.651,12.738,3.908)],.041,enamel)
        m.tube([(s*.16,14.397,3.297),(s*.651,12.738,3.313)],.041,enamel)
        m.box(s*.651,12.716,3.195,.054,.064,.771,enamel)
        m.box(0,12.727,3.528+.302*s,1.489,.067,.061,base)
        for h in [3.257,3.909]:
            m.box(s*.65,12.678,h-.054,.121,.04,.112,steel)
            m.orb(s*.65,12.592,h,.022,.011,.022,base,12,6)
    m.bar((0,14.829,3.315),(0,12.694,3.315),.302,.217,enamel)
    m.box(0,12.633,3.055,1.8,.049,1.05,panel)
    for s in [-1,1]:
        m.box(.904*s,12.632,3.035,.039,.067,1.086,enamel)
        m.box(.858*s,12.601,3.07,.042,.013,1.018,whiteboard)
        m.box(.281*s,12.595,3.19,.042,.012,.452,whiteboard)
    for z in [3.066,4.049]:m.box(0,12.601,z,1.746,.012,.04,whiteboard)
    for z in [3.183,3.61]:m.box(0,12.595,z,.592,.012,.039,whiteboard)
    m.box(0,12.623,3.015,1.846,.12,.081,padmat)
    m.box(0,12.55,3.087,.185,.073,.172,red)
    m.box(0,12.467,3.166,.184,.132,.032,red)
    m.tube([(*polar(0,12.21,.234,t),3.194) for t in seq(0,tau,52)],.0129,red,10)
    for s in [-1,1]:
        m.tube([(.061*s,12.558,3.106),(.129*s,12.398,3.186)],.012,red)
        for n in range(12):
            p=[]
            for j in range(10):
                a=tau*n/12+s*pi*j/12
                r=.228-.112*sin(j*pi/15)
                p.append((*polar(0,12.21,r,a),3.195-.048*j))
            m.tube(p,.0045,rope,5)
    for i in range(12):
        m.orb(*polar(0,12.21,.226,tau*i/12),3.174,.009,.009,.012,rope,6,3)
    rack=m.put('篮球架 · 钢化玻璃、球网与包垫',c,(-53.5,-78,0))
    for i in range(3):
        src=sc.objects['篮球场 · '+str(i+1)]
        if i:
            clone(floor,floor.name,c,src.location)
            clone(rack,rack.name,c,src.location)
        clone(rack,rack.name,c,src.location,pi)
        src.hide_viewport=True;src.hide_render=True
    # A loose ball at the free-throw line supplies scale for eye-level views.
    ball=Mesh();ball.orb(0,0,0,.121,.121,.121,orange,36,24)
    seam=new('场地 · 球纹','35241E',.519)
    for path in [
        lambda a: (cos(a),sin(a),0),
        lambda a: (0,cos(a),sin(a)),
        lambda a: (cos(a),.414*sin(a)**2,sin(a)),
        lambda a: (-cos(a),-.414*sin(a)**2,sin(a))
    ]:
        ball.tube([Vector(path(a)).normalized()*.12066 for a in seq(0,tau,68)],.00245,seam,5)
    obj=ball.put('篮球 · 皮面与压纹',c,(-36.349,-69.72,.267))
    obj.rotation_euler=(.459,.769,.123)
    obj.data.polygons.foreach_set('use_smooth',[True]*len(obj.data.polygons))
    # Side fence, one linked three-metre diagonal grille per bay.
    p=Mesh()
    for s in [-1,1]:
        for k in range(-21,21):
            a=max(0,-k*.15)
            b=min(3,3.148-k*.15)
            if b-a<.04:continue
            p.tube([(s*.006,-1.5+t,.18+k*.15+t if s==1 else 3.32-k*.15-t) for t in (a,b)],.004,base,4)
    p.tube([(0,-1.5,.177),(0,1.5,.177)],.03,enamel,6)
    p.col(0,-1.5,3.329,.077,.092,enamel,10)
    p.col(0,-1.5,.12,.135,.194,enamel,10)
    fence=None
    for x in [-61.5,-13.5]:
        for y in seq(-91.5,-34.5,19):
            if fence is None:fence=p.put('球场 · 菱形围网',c,(x,y,0))
            else:clone(fence,fence.name,c,(x,y,0))
    # Sleeve pads, antenna stripes and top tapes for the four volleyball nets.
    p=Mesh()
    p.box(0,0,2.516,9.754,.088,.074,white)
    p.box(0,0,1.52,9.752,.078,.056,white)
    for s in (-1,1):
        p.col(s*5.04,0,.141,.134,2.072,padmat,16)
        for h in (.174,2.091,2.166):p.col(s*5.04,0,h,.142,.045,white,16)
        p.box(s*4.544,0,1.521,.057,.058,1.042,white)
        for j in range(9):p.col(s*4.544,0,2.59+j*.095,.017,.095,red if j%2==0 else white,7)
    p=p.put('排球场 · 标志杆与护套',c,(-55.5,-47.3,0))
    for i in range(1,4):clone(p,p.name,c,(-55.5+i*12,-47.3,0))
    # Athletics field. Replace the proxy frames by a full side and back net.
    p=Mesh()
    for s in (-1,1):
        p.tube([(s*3.66,0,.176),(s*3.66,0,2.62)],.061,white,12)
        p.tube([(s*3.66,0,2.62),(s*3.66,.912,2.62),(s*3.66,1.845,.183),(s*3.66,0,.183)],.041,steel,8)
        for i in range(1,17):
            t=i/17
            p.tube([(s*3.66,0,2.62-2.437*t),(s*3.66,.912+.933*t,2.62-2.437*t)],.0055,white,4)
        for i in range(1,14):
            y=i*1.845/14
            p.tube([(s*3.66,y,.183),(s*3.66,y,min(2.62,2.62-(y-.912)*2.437/.933))],.0055,white,4)
    p.tube([(-3.711,0,2.62),(3.711,0,2.62)],.061,white,12)
    p.tube([(-3.66,1.845,.183),(3.66,1.845,.183)],.036,steel,8)
    for x in seq(-3.66,3.66,50)[1:-1]:
        p.tube([(x,0,2.62),(x,.912,2.62),(x,1.845,.183)],.0055,white,4)
    for i in range(1,25):
        t=max(0,(i-7)/18)
        y=.912*min(1,i/7)+.933*t
        p.tube([(-3.66,y,2.62-2.437*t),(3.66,y,2.62-2.437*t)],.0055,white,4)
    for s,label in [(1,'北'),(-1,'南')]:
        og=sc.objects['田径场 · '+label+'球门']
        p.put(label+'球门 · 白铝与兜网',c,(-52,-198.5+s*52.5,0),0 if s==1 else pi)
        og.hide_viewport=True;og.hide_render=True
    p=Mesh()
    for sx in (-1,1):
        for sy in (-1,1):
            x,y=33*sx,52.5*sy
            p.col(x,y,.173,.019,1.634,white,8)
            p.orb(x,y,1.82,.029,.029,.034,red,8,4)
            p.face([(x,y,1.8),(x+.239,y+.086,1.76),(x+.479,y+.092,1.608),(x+.239,y+.086,1.423),(x,y,1.426)],red)
    for i in range(8):
        x=-37.11-1.22*i
        for y in [-41.066,52.86]:
            digits=['bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg']
            for seg in digits[i]:
                u,v,w,d={'a':(0,.484,.488,.097),'b':(.217,.245,.095,.494),'c':(.217,-.24,.095,.495),
                    'd':(0,-.484,.488,.097),'e':(-.217,-.24,.095,.492),'f':(-.217,.244,.095,.49),'g':(0,0,.479,.097)}[seg]
                p.box(x+u,y+v,.132,w,d,.006,white)
        for z0 in (-32,-20,4,30):
            p.face([(x-.276,z0,.135),(x+.276,z0,.135),(x,z0+.616,.135)],new('运动区 · 径赛黄','F0BD41'))
            p.box(x,z0-1.74,.132,.54,.1,.003,new('运动区 · 径赛蓝','4B9FB2'))
    p.put('径赛 · 分道号码、接力区及四角旗',c,(-52,-198.5,0))
    # Low courtside camera facing the observatory.
    camera=cam(c,'42  |  篮架与天象馆',(-30,-73.14,1.635),(-40,-68.35,2.91),0,29)
    t=sc.timeline_markers.new('篮架与天象馆',frame=300);t.camera=camera
    print('运动场',len(c.objects),sum(len(m.polygons) for m in set(o.data for o in c.objects if o.type=='MESH')),flush=True)
    return c
