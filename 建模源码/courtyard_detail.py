from pathlib import Path
exec(Path(__file__).with_name('planting_detail.py').read_text(encoding='utf8'),globals())
def garden_pass():
    c=group('29  中轴 · 台阶花境与绿篱',old())
    # Low evergreen clumps are shared, with varied orientations and height.
    clones=[]
    for k in range(3):
        T=tr['_Tree'](91+k)
        Z=tr['Z'];rad=tr['_rad'];u=T.u
        colors=tr['JADE'] if k==1 else tr['LEAF']
        for j in range(14):
            angle=j*2.4;t=j/13
            pt=rad(angle)*sqrt(1-t)*.978+Z*(.33+.44*t)
            T.crown(pt,.452,.41,.281,2.38+t+k*.261,colors,43,angle,.062)
        clones.append(T.finish(c,'岭南 · 修剪灌丛 '+str(k),0,0,0,1.048))
    R=random.Random(97)
    n=0
    for s in (-1,1):
        for i,x in enumerate([10,14,17]):
            for j in range(3):
                y=19.481+j*3.41
                z=(y-18.62)*3.64/8.94
                ob=clones[n] if n<3 else clone(clones[(i+j)%3],'台阶 · 黄杨球',c,(s*x,y,z))
                ob.location=(s*x,y,z-.07);ob.rotation_euler.z=R.random()*6.28
                ob.rotation_euler.x=.142*cos(ob.rotation_euler.z)
                ob.rotation_euler.y=.142*sin(ob.rotation_euler.z)
                ob.scale=(1.091,1.092,1.237)
                n+=1
        for x,y,z in [(13.177,4.25,.035),(15.56,4.32,.035),(12.44,17,0),(9,43.619,3.63),(12,47,3.64),(15,47,3.64),(18,46.787,3.64),(14,31.857,3.64)]:
            clone(clones[R.randrange(3)],'台边 · 修剪灌丛',c,(x*s,y,z),R.random()*6.28,R.uniform(.625,1.043))
    m=Mesh()
    for _ in range(94):
        u=R.uniform(-.367,.367);t=R.uniform(-.835,.835)
        z=R.uniform(.495,.654)
        for n in range(6):
            a=2*pi*n/6
            A=Vector((u,t,z-.123))
            end=Vector((.115*cos(a),.115*sin(a),R.uniform(.054,.226)))
            T=.052*Vector((sin(a),-cos(a),0))
            m.part([A,A+end*.59+T,A+end,A+end*.59-T,A+end*.57+Vector((0,0,.049))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],R.choice([G('绿篱 · 冬青'),G('叶尖 · 黄绿'),G('绿植 · 枝叶 · 609047')]))
    h=m.put('轴线 · 冬青新梢',c,(7.317,5.779,0))
    for s in [-1,1]:
        for y,z,l in [(11,0,13.243),(38.63,3.64,21.064)]:
            for u in [-1,1]:
                for t in seq(-.199*l+.777,.199*l-.777,round(.199*l)):
                    clone(h,'轴线 · 冬青新梢',c,(7.317*s,y+l*.287*u+t,z),pi*R.randint(0,1))
    # Row of little stone planters with scarlet flowers beside the memorial, keeping the axial path clear.
    m=Mesh()
    for sign in [-1,1]:
        m.slab(rr(sign*2.376,35.52,1.621,1.754,.31),3.672,.262,stone)
        m.slab(rr(sign*2.376,35.52,1.735,1.833,.32),3.924,.094,ivory)
        m.slab(rr(sign*2.376,35.52,1.57,1.713,.29),4.018,.134,G('花丛 · 叶片'))
        for i in range(107):
            x=sign*2.376+R.uniform(-.658,.658);y=35.52+R.uniform(-.682,.682)
            z=4.155+R.random()*.11
            m.orb(x,y,z,.138,.117,.103,G('绿篱 · 冬青'),5,3)
            m.orb(x,y,z+.106,.093,.084,.076,G('杜鹃 · '+R.choice(['0','1','2'])),6,3)
    m.put('纪念浮雕 · 石砌花池',c)
    print('courtyard',len(c.objects))
def tune():
    for i,pos,aim,lens in [(8,(-6.596,48.22,14.44),(0,63,16.13),37),(9,(13.82,10.41,3.808),(22.481,11.1,4.675),19.5),(16,(-5,-66,40.337),(0,28,9.8),40.1)]:
        o=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith(f'{i:02}  |'))
        o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
    p=next(o for o in bpy.data.objects if o.name.startswith('05  |'))
    p.location=(-949.051025,-322.99185,970.21893)
    # Restrict the oblique campus camera to the area of the diorama.
    o=next(o for o in bpy.data.objects if o.name.startswith('16  |'))
    o.data.clip_end=191
    orig=next(s for s in bpy.data.scenes if s.name.startswith('01  '))
    orig.frame_set(90)
    bpy.context.window.scene=orig
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':
            vs=a.spaces.active
            r=vs.region_3d
            r.view_rotation=Vector((.35,1,-.20)).to_track_quat('-Z','Y')
            r.view_location=Vector((0,65,15.7));r.view_distance=23
            vs.camera=orig.camera
            r.view_perspective=next(i.identifier for i in r.bl_rna.properties['view_perspective'].enum_items if i.identifier.startswith("CAM"))
            r.view_camera_zoom=16
def main():
    garden_pass()
    tune()
