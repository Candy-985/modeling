"""Layered, schematic wooded ridges for the dusk views. Distances in metres.

The old campus is left intact. The first slope begins outside its high terrace.
No external images, modifiers, sun, cameras or changes to the scene world.
"""

def build(c):
    import bpy
    from math import cos, sin, pi, floor, exp
    from random import Random

    def material(label, tint, haze, height, scale):
        m = bpy.data.materials.new('暮色 · ' + label)
        m.diffuse_color = tuple(min(1, .37 * a + b) for a,b in zip(tint, haze)) + (1,)
        m.use_nodes = True
        tree = m.node_tree
        def node(kind, x, y):
            n = tree.nodes.new('ShaderNode' + kind)
            n.location = x,y
            return n
        def wire(a, i, b, j):
            tree.links.new(a.outputs[i], b.inputs[j])
        surface = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
        surface.inputs['Roughness'].default_value = 1
        surface.inputs['Specular IOR Level'].default_value = .095
        surface.inputs['Emission Strength'].default_value = 1
        p = node('NewGeometry', -1000, 0)
        noise = node('TexNoise', -725, 350)
        wire(p,'Position', noise, 'Vector')
        noise.inputs['Scale'].default_value = scale
        noise.inputs['Detail'].default_value = 5.
        noise.inputs['Roughness'].default_value = .73
        leaves = node('ValToRGB', -425, 350)
        wire(noise, 'Fac', leaves, 0)
        for end, val, w in zip(leaves.color_ramp.elements, (.23,.77), (.38,1.62)):
            end.position = val
            end.color = tuple(v*w for v in tint) + (1,)
        wire(leaves, 0, surface, 'Base Color')
        coord = node('SeparateXYZ', -740, -85)
        wire(p,'Position',coord,0)
        fade = node('MapRange', -560, -85)
        wire(coord,'Z',fade,0)
        fade.inputs['From Max'].default_value = height
        mist = node('ValToRGB', -335, -85)
        for end, factor in zip(mist.color_ramp.elements,(1.76,.82)):
            end.color = tuple(v*factor for v in haze) + (1,)
        wire(fade, 0, mist, 0)
        wire(mist, 0, surface, 'Emission Color')
        return m

    # Centre the ridges north of the gate. A lower saddle frames the central hall.
    bands = [
        ('01 山脚常绿林',124, .098, .066, (.044,.112,.084),(.003,.009,.014), 198),
        ('02 青黛近山', 197, .131, .077, (.060,.121,.121),(.012,.029,.053), 241),
        ('03 雾蓝中岭', 349, .156, .096, (.084,.116,.153),(.033,.066,.122), 314),
        ('04 暮霞远山', 632, .183, .108, (.112,.135,.18),(.081,.122,.208), 420)]
    for i,(name,r,base,rise,col,mist,ntrees) in enumerate(bands):
        rng = Random(3113+i*83)
        seeds = [rng.uniform(-1,1) for _ in range(16384)]
        def noise(t):
            n=floor(t)
            f=t-n
            a,b = seeds[n%len(seeds)],seeds[(n+1)%len(seeds)]
            return a+(b-a)*f*f*(3-2*f)
        def ridge(t):
            ring = r*(1+.068*noise(5.2*t-31)+.025*noise(t*12.1-183))
            relief = 1-exp(-((t+.025*cos(2*i))/.285)**2)
            h = base + rise*relief
            rough = sum(noise(5.92*2.19**j*t+1673*j+17)*.53**j for j in range(8))
            h += (.017+.022*relief)*rough
            return ring,(ring+48)*h
        vs,fs=[],[]
        def point(t,d,z):
            vs.append((d*sin(t),29+d*cos(t),z))
        span=2.12
        count=820+i*185
        for j in range(count+1):
            t=span*(2*j/count-1)
            rad,h=ridge(t)
            for k in range(12):
                q=k*.1
                d=rad*(.82+.18*q) if k<11 else rad*1.049
                z=h*(1-(1-q)**1.37) if k<=10 else .72*h
                if k in range(1,10):
                    z+=h*q*(1-q)*(.25*noise(t*24+q)+.14*noise(t*49+q*2))
                if k==0:z=-8
                point(t,d,z)
                if j and k:
                    a=len(vs)-1
                    fs.append((a-13,a-1,a,a-12))
        # Individual crowns on the skyline and in scattered patches down the slope.
        # Closed, irregular lobes give the silhouettes depth from oblique viewpoints.
        def crown(x,y,z,w,h):
            a=len(vs)
            rot=rng.uniform(0,2*pi)
            vs.append((x,y,z-h*.83))
            for ring in range(2):
                for k in range(5):
                    u = rot+(k+.32*ring)*2*pi/5
                    rad=w*(1-.28*ring)*rng.uniform(.84,1.19)
                    vs.append((x+rad*cos(u),y+rad*sin(u),z+h*(.63*ring+rng.uniform(-.21,.05))))
            vs.append((x+w*.08,y,z+h*.84))
            for k in range(5):
                j=(k+1)%5
                fs.extend([(a,a+j+1,a+k+1),(a+k+1,a+j+1,a+j+6,a+k+6),
                           (a+k+6,a+j+6,a+11)])
        for j in range(ntrees):
            t=span*(2*(j+rng.random())/ntrees-1)
            rad,h=ridge(t)
            size=rad/ntrees*2.7*rng.uniform(.53,1.54)
            for tier in range(2 if i<2 else 1):
                q = rng.uniform(.9,1) if not tier else rng.uniform(.38,.85)
                d=rad*(.82+.18*q)
                x,y=d*sin(t),29+d*cos(t)
                z=h*(1-(1-q)**1.37)
                w=size*(1-.12*i)
                for k in range(4):
                    angle=1.65*k+rng.uniform(-.37,.37)
                    rr=w*rng.uniform(.22,.94)
                    a=w*rng.uniform(.56,1.09)
                    crown(x+rr*cos(angle),y+rr*sin(angle),z+w*rng.uniform(.0,.62),a,a*rng.uniform(.74,1.31))
        me=bpy.data.meshes.new(name)
        me.from_pydata(vs,[],fs)
        me.materials.append(material(name,col,mist,(r+48)*(base+rise),19/r))
        me.polygons.foreach_set('use_smooth',[True]*len(fs))
        me.update()
        ob=bpy.data.objects.new('远景 · '+name,me)
        c.objects.link(ob)
        ob['用途']='暮色远景，非实测山形'
    return c
