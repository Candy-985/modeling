"""Qingling Square planting and flag terrace. Coordinates follow the existing campus model."""
from math import sin,cos,tau,pi,atan2
from random import Random
import bpy
from mathutils import Vector

def build(scene):
    rng=Random(9634)
    coll=bpy.data.collections.new('翠亨 · 庆龄广场与场馆题名')
    scene.collection.children.link(coll)
    for ob in list(scene.objects):
        if ob.name.endswith('广场 · 旗杆'):
            ob.hide_render=True;ob.hide_viewport=True
    materials=[]
    def mat(label,s,glow=.0,metal=.0):
        color=tuple((int(s[i:i+2],16)/255)**2.2 for i in (0,2,4))
        m=bpy.data.materials.new('广场 · '+label)
        m.use_nodes=True
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=m.diffuse_color=(*color,1)
        bs.inputs['Metallic'].default_value=metal
        bs.inputs['Roughness'].default_value=.36 if metal else .65
        if glow:
            bs.inputs['Emission Color'].default_value=(*color,1)
            bs.inputs['Emission Strength'].default_value=glow
        materials.append(m)
        return len(materials)-1
    base=mat('礓石','857871')
    marble=mat('白花岗岩','DDDACF')
    tile=mat('踏步','B7ADA3')
    rust=mat('石榴红石材','883F37')
    steel=mat('不锈钢','DCE0E3',.11,.65)
    green=mat('庭草','6F994C',.06)
    colors=[[mat('金叶女贞'+str(i),s,.11) for i,s in enumerate(['B8D857','A7C85D','D5E980','85AA44'])],[mat('红花檵木'+str(i),s,.10) for i,s in enumerate(['952637','AC2C44','841833','BD3748'])]]
    signal=[mat('校园缎绿','0FAD58',.53),mat('五星红旗','EA1227',.59),mat('校园缎黄','F8D327',.59)]
    lamp=mat('暖光','FFDE9C',5)
    panel=mat('堂匾','12443C',.13)
    textmat=mat('鎏金','FCD884',1.16,.18)
    star=mat('星黄','FFE343',.85)
    O=Vector((-234.4,18,.10))
    V=[];F=[];M=[]
    def add(v,f,m):
        k=len(V);V.extend(v)
        F.extend([tuple(j+k for j in face) for face in f])
        M.extend([m]*len(f))
    def mesh(label,origin=O):
        me=bpy.data.meshes.new(label)
        me.from_pydata(V,[],F)
        for m in materials:me.materials.append(m)
        me.polygons.foreach_set('material_index',M);me.update()
        ob=bpy.data.objects.new(label,me);coll.objects.link(ob);ob.location=origin
        V.clear();F.clear();M.clear()
        return ob
    def cub(x,y,z,w,d,h,m,rise=0):
        v=[(x+i*w/2,y+j*d/2,z+k*h+(j+1)*rise/2) for k in [0,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        add(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def col(x,y,z,r,h,m,n=18):
        v=[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z+k*h) for k in [0,1] for i in range(n)]
        add(v,[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]+[list(range(n-1,-1,-1)),list(range(n,2*n))],m)
    # The terrace sits clear of the fountain at (-246,6).
    cub(0,-2.7,-.29,18.24,11.5,.546,base)
    cub(0,-7.56,.244,18.5,2.24,.078,tile)
    cub(0,-3.35,.241,11.14,6.7,.105,green,2.04)
    for i in range(20):
        cub(0,-6.5325+i*.335,.213,11.13,.337,.085+i*.102,base)
    cub(0,1.38,.189,18.26,2.79,2.188,tile)
    cub(0,-6.78,.2,11.28,.21,.184,marble)
    for s in (-1,1):
        for x in [5.655,9.07]:cub(x*s,-3.35,.328,.186,6.71,.127,marble,2.04)
        for i in range(17):
            y=-6.7+(i+.5)*6.7/17
            h=(i+1)*2.04/17
            cub(s*7.36,y,.229,3.28,.395,h+.095,tile)
            cub(s*7.36,y-.175,.303+h,3.28,.075,.026,marble)
        for x in [5.59,8.90]:
            for j in [1,5,9,13]:
                y=-6.7+(j+.5)*6.7/17
                cub(s*x,y-.14,.319+j*2.04/17,.19,.072,.074,lamp)
    for h,w,d,t,m in [(2.35,6.07,1.91,.138,marble),(2.48,5.9,1.73,.51,rust),(2.98,6.02,1.82,.105,rust)]:
        cub(0,.144,h,w,d,t,m)
    for x in (-2.7,-1.8,-.9,0,.9,1.8,2.7):cub(x,-.725,2.5,.011,.012,.483,base)
    mesh('庆龄广场 · 花岗岩双阶与升旗台')
    # Clipped foliage follows the slope of the central flowerbed.
    def bush(x,y,r,g,top=None):
        z=top if top is not None else .39+2.04*(y+6.7)/6.7
        v=[]
        for k in range(3):
            for j in range(7):
                a=(j+.31*k)*tau/7
                rr=r*[.78,1,.64][k]*rng.uniform(.87,1.08)
                v.append((x+rr*cos(a),y+rr*sin(a),z+r*([-.6,.51,1.02][k]+rng.uniform(-.19,.19))))
        v.append((x,y,z+1.26*r))
        f=[(k+j,k+(j+1)%7,k+7+(j+1)%7,k+7+j) for k in [0,7] for j in range(7)]
        f.extend((j+14,14+(j+1)%7,21) for j in range(7))
        add(v,f,rng.choice(colors[g]))
    def row(pts,g,w):
        for (x,y),(u,v) in zip(pts,pts[1:]):
            n=1+round(((u-x)**2+(v-y)**2)**.5/.10)
            for i in range(n):
                t=i/n
                bush(x+(u-x)*t+rng.uniform(-.082,.082),y+(v-y)*t+rng.uniform(-.073,.073),w*rng.uniform(.81,1.16),g)
    for x,y in [(0,-1.837),(-1.037,-3.50),(1.037,-3.50)]:
        row([(x,y+.956),(x+1.068,y),(x,y-.956),(x-1.068,y),(x,y+.956)],0,.213)
    for s in [-1,1]:
        row([(x*s,y) for x,y in [(0,-5.86),(1,-5.68),(2.19,-5.96),(3.59,-5.99),(4.71,-5.63),(4.14,-5.01),(3.48,-4.95),(3.73,-4.41),(4.72,-4.12),(4.17,-3.45),(4.74,-3.16)]],1,.238)
        for i in range(24):
            bush(s*(3.15+i*.242),2.63,.45,0,2.646)
    mesh('庆龄广场 · 三环花结、红花檵木与金叶女贞')
    for i,x in enumerate([-2.1,0,2.1]):
        h=13.38 if i==1 else 13.05
        col(x,.144,3.041,.16,.24,steel)
        col(x,.144,3.201,.069,h-3.22,steel)
        col(x,.144,h-.067,.087,.127,textmat)
        def surface(u,v):
            return (x-.061-u*(1.66-.15*v),.139+.148*sin(8*u+.95*v)*u-.085*u,h-.22-1.18*v-.29*u-.20*u*u+.06*sin(6*u)*u)
        for p in range(22):
            for q in range(10):
                add([surface((p+a)/22,(q+b)/10) for a,b in [(0,0),(1,0),(1,1),(0,1)]],[(0,1,2,3)],signal[i])
        if i==1:
            for u,v,r in [(.17,.25,.154),(.333,.10,.05),(.402,.201,.05),(.402,.35,.05),(.333,.45,.05)]:
                for sign in (-1,1):
                    pts=[]
                    a0=pi/2 if r>.1 else atan2(v-.25,(.17-u)*1.5)
                    for j in range(10):
                        a=a0+tau*j/10
                        rr=r if j%2==0 else r*.382
                        xp,yp,zp=surface(u+rr*.703*cos(a),v-rr*sin(a))
                        pts.append((xp,yp+sign*.017,zp))
                    pts.append(tuple(Vector(surface(u,v))+Vector((0,sign*.017,0))))
                    add(pts,[(j,(j+1)%10,10) for j in range(10)],star)
        for y in [-.63,.914]:
            col(x,y,3.064,.11,.11,panel)
            col(x,y,3.17,.095,.019,lamp)
    mesh('庆龄广场 · 三面旗与银色旗杆')
    for i,x in enumerate([-4,4]):
        col(x,-7.41,.325,.19,.063,panel)
        col(x,-7.41,.386,.136,.022,lamp)
        key=bpy.data.lights.new('庆龄广场 · 草坡洗光','AREA')
        key.energy=158;key.shape='DISK';key.size=3.76;key.color=(1,.815,.668)
        ob=bpy.data.objects.new(key.name,key);coll.objects.link(ob)
        ob.location=O+Vector((x,-7.80,3.15))
        ob.rotation_euler=Vector((-x*.58,4.42,-1.88)).to_track_quat('-Z','Y').to_euler()
    mesh('庆龄广场 · 铺地灯')
    # Both hall canopies face the model's -Y axis. Confirm positions before mounting plaques.
    face=bpy.data.fonts.load('C:/Windows/Fonts/STXINGKA.TTF',check_existing=True)
    for name,x,y,b in [('庆龄堂',-330,6,16),('小球馆',-330,-50,20)]:
        if not any(o.type=='MESH' and abs(o.location.x-x)<.15 and abs(o.location.y-y)<.15 and o.dimensions.z>11 and abs(o.dimensions.y-(b*2+2.382))<.3 for o in scene.objects):continue
        origin=(x,y-b-.263,11.598)
        cub(0,.08,-.673,8.02,.285,1.346,panel)
        for sign in [-1,1]:
            cub(0,-.07,sign*.598-.016,7.89,.039,.034,textmat)
            cub(sign*3.921,-.07,-.596,.031,.039,1.198,textmat)
        mesh(name+' · 门额',origin)
        for k,ch in enumerate(name):
            cv=bpy.data.curves.new(name+ch,'FONT');cv.body=ch;cv.font=face;cv.resolution_u=7;cv.extrude=.018
            tmp=bpy.data.objects.new('题字临稿',cv);coll.objects.link(tmp)
            me=tmp.to_mesh();v=[tuple(t.co) for t in me.vertices]
            f=[tuple(p.vertices) for p in me.polygons];tmp.to_mesh_clear()
            bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.curves.remove(cv)
            lo=list(map(min,zip(*v)));hi=list(map(max,zip(*v)))
            def xx(z,j):return (z-lo[j])/(hi[j]-lo[j])-.5
            add([((k-1)*1.725+xx(a,0)*1.157,-.107-xx(c,2)*.061,xx(b0,1)*.988) for a,b0,c in v],f,textmat)
        mesh(name+' · 堂名',origin)
    if not face.users:bpy.data.fonts.remove(face)
    return coll
