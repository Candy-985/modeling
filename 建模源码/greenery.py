"""Campus tree library for Blender. Units are set by the supplied tree height."""
import math
import random

import bpy
from mathutils import Vector

Z = Vector((0, 0, 1))
TAU = math.tau
PHI = math.pi * (3 - math.sqrt(5))

# sRGB art swatches, grouped from shade into light.
WOOD = ("594132", "7a5b45", "927558", "b0906e")
JADE = ("193f34", "245440", "346849", "497e4c", "629958", "84b262", "abc572")
LEAF = ("274d35", "376643", "4a7c43", "609047", "7da74f", "9db956", "b9ce6f")
FLOWER = ("a33822", "d44726", "f15a25", "ff792d", "ff9c3e")
NAMES = {"pine": "南洋杉", "palm": "蒲葵", "podocarpus": "罗汉松",
         "broad": "榕树", "flame": "凤凰木", "cypress": "圆柏"}


def _color(code):
    def to_linear(s):
        u = int(s, 16) / 255
        return ((u + 0.055) / 1.055) ** 2.4 if u > 0.04045 else u / 12.92
    return tuple(to_linear(code[i:i+2]) for i in (0, 2, 4)) + (1.0,)


def _material(code):
    group = "树皮" if code in WOOD else ("凤凰花" if code in FLOWER else "枝叶")
    key = f"绿植 · {group} · {code}"
    existing = bpy.data.materials.get(key)
    if existing:
        return existing
    mat = bpy.data.materials.new(key)
    mat.diffuse_color = _color(code)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs["Base Color"].default_value = mat.diffuse_color
    bsdf.inputs["Roughness"].default_value = 0.84
    bsdf.inputs["Specular IOR Level"].default_value = 0.20
    return mat


def _rad(a):
    return Vector((math.cos(a), math.sin(a), 0))


class _Tree:
    """Build a single local mesh, sharing material slots across all branches."""
    def __init__(self, seed):
        self.rnd = random.Random(seed)
        self.u = self.rnd.uniform
        self.v, self.f, self.colors = [], [], []
        self.phase = self.u(-math.pi, math.pi)

    def vtx(self, p):
        i = len(self.v)
        self.v.append(tuple(p))
        return i

    def face(self, col, *points):
        self.f.append(points)
        self.colors.append(col)

    def twig(self, points, radii, n=5, colors=WOOD[:3]):
        """Parallel transport the section through bends in the branch."""
        axis = (points[1]-points[0]).normalized()
        a = axis.orthogonal().normalized()
        tone = [self.rnd.choice(colors) for _ in range(n)]
        last = []
        for j, (center, radius) in enumerate(zip(points, radii)):
            axis = (points[min(j+1, len(points)-1)]-points[max(0, j-1)]).normalized()
            b = axis.cross(a).normalized()
            a = b.cross(axis).normalized()
            ring = [self.vtx(center+radius*(math.cos(i*TAU/n)*a+math.sin(i*TAU/n)*b))
                    for i in range(n)]
            if last:
                for i in range(n):
                    self.face(tone[i], last[i-1], last[i], ring[i], ring[i-1])
            else:
                self.face(colors[0], *reversed(ring))
            last = ring
        self.face(colors[-1], *last)

    def roots(self, radius, n=6):
        for i in range(n):
            h = _rad(i*TAU/n + self.u(-.3, .3))
            self.twig([Z*(radius*3.6), (h*1.2+Z*.48)*radius,
                       h*(radius*self.u(2.7, 4.3))],
                      [radius*.56, radius*.65, radius*.04], 6)

    def tuft(self, o, tip, side, col):
        # Paired creased leaf tips. The crease catches the sun on the crown.
        end = o+tip
        p = o + tip*.48
        a, b, c = self.vtx(o), self.vtx(end), self.vtx(p+side)
        self.face(col, a, b, c)
        self.face(col, a, self.vtx(p-side+Z*side.length*.65), b)

    def crown(self, p, w, d, h, shade, pal, count=80, axis=0,
              lean=0, thin=False):
        """Ragged, tilted foliage volume with sprays growing out of its surface."""
        u = self.u
        a, b = _rad(axis), _rad(axis+math.pi/2)
        def pos(t, z):
            c = math.sqrt(max(0, 1-z*z))
            return a*(w*math.cos(t)*c+lean*z) + b*(d*math.sin(t)*c) + Z*(h*z)
        def color(z):
            s = round(shade + z*1.28 + u(-.74, .74))
            return pal[max(0, min(len(pal)-1, s))]
        n = 9 if count > 60 else 6
        off = u(0, TAU)
        last = [self.vtx(p-Z*h-a*lean)]*n
        for k, z in enumerate((-.67, -.13, .44, .81, 1)):
            if k == 4:
                ring = [self.vtx(p+Z*h+a*lean)]*n
            else:
                ring = [self.vtx(p+pos((i+k*.37)*TAU/n+off, z+u(-.1, .1))*u(.8, 1.08))
                        for i in range(n)]
            for i in range(n):
                c = color(z-.32)
                if k == 0:
                    self.face(c, last[i], ring[i], ring[i-1])
                elif k == 4:
                    self.face(c, last[i-1], last[i], ring[i])
                else:
                    self.face(c, last[i-1], last[i], ring[i])
                    self.face(c, last[i-1], ring[i], ring[i-1])
            last = ring
        for i in range(count):
            az = i*PHI + off
            z = u(-.74, 1)
            normal = pos(az, z)
            radial = _rad(az+axis)
            size = math.sqrt(w*d)*u(.22, .42)
            start = p + normal*u(.74, .94)
            direction = (radial*(.79-z*.43)+Z*(z*.62+u(.14, .67))+a*u(-.51, .51))
            if h > w*1.48:
                direction += Z*1.28
                start += radial*size*.23
            side = _rad(az+axis+math.pi*.5+u(-.34, .34))*size
            basecol = color(z+u(-.15, .68))
            self.tuft(start, direction*size, side*(.23 if thin else .39), basecol)
            self.tuft(start, (direction*.8+Z*u(-.4, .5)+radial*.18)*size+side*.51,
                      side*(.18 if thin else .29), color(z))

    def broad(self, flame=False):
        u, phase = self.u, self.phase
        self.roots(.027)
        a = _rad(phase)
        trunk = [Z*0, Z*.09+a*.008, Z*.23-a*.015, Z*.32+a*.015, Z*.42+a*.05,
                 Z*.60+a*.03, Z*.83+a*.058]
        self.twig(trunk, [.041, .027, .024, .021, .017, .012, .004], 10)
        tint = u(-.36, .38)
        palette = LEAF if flame or self.rnd.random() < .6 else JADE
        for i in range(12):
            az = phase + i*PHI
            d, t = _rad(az), _rad(az+math.pi*.5)
            f = i/11
            radius = (.49 if flame else .396) * math.sqrt(1-f)*u(.85, 1.06)
            z = (.692 if flame else .50) + (.16 if flame else .35)*f + u(-.035, .035)
            base = trunk[2 + int(f*3)]
            end = Z*z + d*radius
            q = base.lerp(end, .31)+Z*.065+t*u(-.05, .05)
            r = base.lerp(end, .74)+Z*u(-.06, .02)-t*u(-.05, .05)
            self.twig([base, q, r, end], [.016, .013, .008, .003], 7)
            for j in range(4):
                angle = az + j*PHI
                pos = end + _rad(angle)*u(.038, .116)+Z*u(-.054, .066)
                if j == 3:
                    pos = r + t*u(-.08, .08) + Z*.09
                knee = r.lerp(pos, .58) + Z*u(-.04, .02)
                self.twig([r, knee, pos], [.006, .004, .0016], 5)
                shade = 1.3 + (pos.z-.4)*4.4 + tint + u(-.58, .58)
                self.crown(pos, u(.099, .15), u(.083, .127),
                           u(.06, .095) if flame else u(.087, .136),
                           shade, palette, 72, angle, .01)
                if flame and self.rnd.random() < .82:
                    for k in range(self.rnd.randint(2, 4)):
                        flowers = pos+_rad(angle+2.2*k)*u(.045, .09)+Z*u(.054, .083)
                        self.twig([pos, flowers], [.003, .002], 3, (LEAF[1], LEAF[2]))
                        for m in range(6):
                            out = _rad(m*PHI+angle)
                            mid = flowers + out*u(.01, .047)+Z*u(.002, .029)
                            self.tuft(flowers, mid-flowers, out.cross(Z)*.014,
                                      FLOWER[self.rnd.randint(0, 1)])
                            for j in range(5):
                                petal = _rad(j*TAU/5+angle+m*.7)
                                tip = mid + petal*u(.012, .025)+Z*u(.005, .018)
                                side = petal.cross(Z)*.012
                                self.tuft(mid, tip-mid, side, FLOWER[self.rnd.randint(1, 4)])

    def podocarpus(self):
        u, phase = self.u, self.phase
        a, b = _rad(phase), _rad(phase+1.57)
        self.roots(.031, 5)
        trunk = [Z*.107*i + a*math.sin(i*1.46)*min(.017*i, .04) +
                 b*math.sin(i*.85)*.026 for i in range(10)]
        self.twig(trunk, [.041, .029, .026, .022, .019, .017, .014, .011, .008, .004], 9)
        for i in range(15):
            f = i/14
            az = phase + i*PHI + u(-.21, .21)
            h, side = _rad(az), _rad(az+math.pi*.5)
            rad = .30*(1-f**1.8)*u(.81, 1.07)
            p = trunk[1+int(6.7*f)]
            end = h*rad+Z*(.23+f*.715+u(-.023, .023))
            knee = p.lerp(end, .48)+Z*u(-.056, .03)+side*u(-.04, .04)
            elbow = knee.lerp(end, .74)-Z*.045
            self.twig([p, knee, elbow, end], [.015-.006*f, .01-.003*f, .006, .003], 6)
            s = u(.92, 1.14)*(1-f*.20)
            for j in (-1, 0, 1):
                pos = end + side*(.066*s*j) + h*u(-.036, .044) - Z*(abs(j)*.018)
                self.twig([elbow, pos], [.005, .002], 4)
                self.crown(pos, .101*s, .081*s, .058*s, 1.45+f*1.4+u(-.37, .41),
                           JADE, 114, az, .006, True)

    def cypress(self):
        u, phase = self.u, self.phase
        def center(t):
            return Z*t + _rad(phase)*t*.03 + _rad(t*8+phase)*.012
        self.twig([center(i*.094) for i in range(11)],
                  [.022-.00195*i for i in range(11)], 7)
        tint = u(-.46, .46)
        for i in range(49):
            f, az = i/49, i*PHI+phase
            d = _rad(az)
            r = .11*max(.04, math.sin((.28+f*.72)*math.pi))**.71
            p = center(.16 + f*.765) + d*r*u(.75, 1.08)
            base = center(.056+f*.635)
            self.twig([base, p-Z*.055, p], [.006, .003, .001], 4)
            w = .056*(.55+.6*r/.11)
            self.crown(p, w*.84, w, w*u(1.65, 2.48), 1.5+f*1.34+tint+u(-.7, .7),
                       LEAF, 104, az, r*.31, True)

    def pine(self):
        u, phase = self.u, self.phase
        self.roots(.012)
        def center(t):
            return Z*t+(_rad(phase+t*4)*.004+_rad(phase)*.009)*t
        self.twig([center(i/20) for i in range(21)], [.011*(1-i/22) for i in range(21)],
                  8, WOOD[1:])
        for i in range(24):
            f = i/24
            z = .224+f*.77
            count = self.rnd.randint(6, 8)
            size = .111*(1-f**1.55)**.62*u(.90, 1.09)
            for j in range(count):
                az = phase + i*PHI + j*TAU/count + u(-.16, .16)
                a, b = _rad(az), _rad(az+math.pi*.5)
                tip = center(z)+a*(size*u(.86, 1.1))+Z*u(.008, .024)
                mid = center(z).lerp(tip, .58)-Z*u(.008, .016)
                self.twig([center(z), mid, tip], [.0039-f*.002, .0023-f*.001, .0008],
                          4, (WOOD[0], JADE[0]))
                shade = 1+f*2.1+u(-.5, .5)
                for k in range(13):
                    t, side = k/13, (1 if k%2 else -1)
                    start = center(z).lerp(tip, t)+Z*(mid.z-(z+tip.z)*.5)*math.sin(t*math.pi)
                    r = (.023-f*.011)*u(.78, 1.17)
                    vec = a*.81 + b*side*(1.21-t*.65) + Z*(.26+t*.42)
                    cross = a*(-side*.53)+b*.75
                    end = start + vec*r
                    hue = min(5, max(1, round(shade+u(-.6, 1.1))))
                    self.tuft(start, vec*r, cross*r*.42, JADE[hue-1])
                    for l in range(4):
                        q = start.lerp(end, .19*l+.19)
                        direction = vec*.26+cross*(-.41 if l%2 else .41)+Z*u(.27, .78)
                        self.tuft(q, direction*r, cross*r*.23, JADE[hue+(l==3)])

    def palm(self):
        u, phase = self.u, self.phase
        def center(t):
            return Z*t + _rad(phase)*(.034*math.sin(t*3.5))
        # Slender ringed trunk and the dry stubs near the crown.
        for i in range(44):
            z = i*.0186
            r = .016 + .006*math.exp(-i*.46) + .009*(i/44)**9
            self.twig([center(z), center(z+.015), center(z+.019)],
                      [r, .94*r, 1.07*r], 9, WOOD[1:] if i%3 else WOOD[:3])
        origin = center(.808)
        for i in range(31):
            az = phase+i*PHI
            a, b = _rad(az), _rad(az+math.pi*.5)
            p = origin-Z*(.039-i*.00096)+a*.016
            self.twig([p, p+a*.015+Z*.019], [.009, .005], 4, WOOD)
        for i in range(39):
            f = i/38
            az, elev = phase+i*PHI, -.94 + 2.52*f+u(-.12, .11)
            a, b = _rad(az), _rad(az+math.pi*.5)
            d = a*math.cos(elev)+Z*math.sin(elev)
            length = u(.093, .134)
            joint = origin + d*length - Z*.013
            self.twig([origin, joint], [.004, .0017], 5, (LEAF[3], LEAF[4], WOOD[3]))
            shade = round(1.38+f*3+u(-.57, .53))
            start = self.vtx(joint)
            outer, folds = [], []
            n = 33
            size = u(.098, .142)
            for j in range(n):
                t = (j/(n-1)-.5)*2.52
                ray = d*math.cos(t)+b*math.sin(t)
                factor = size*(.99-.24*abs(t))*u(.95, 1.05)
                fold = joint + ray*factor*(.62+.06*(j%2)) - Z*(.012+.007*(j%2))
                folds.append(self.vtx(fold))
                outer.append(fold+ray*(factor*.32)-Z*u(.023, .046))
                if j:
                    col = LEAF[shade + j%2]
                    self.face(col, start, folds[-2], folds[-1])
                    p = outer[-2].lerp(outer[-1], .5)
                    left, right = self.vtx(p.lerp(outer[-2], .78)), self.vtx(p.lerp(outer[-1], .78))
                    self.face(col, folds[-2], left, right, folds[-1])
                    tail = p + ray*u(.003, .023)-Z*u(.021, .081)
                    self.face(LEAF[shade], left, self.vtx(tail), right)

    def finish(self, collection, name, x, y, z, height):
        scale = height / max(v[2] for v in self.v)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(a*scale, b*scale, c*scale) for a, b, c in self.v], [], self.f)
        slots = {m: i for i, m in enumerate(sorted(set(self.colors)))}
        for m in slots:
            mesh.materials.append(_material(m))
        mesh.polygons.foreach_set("material_index", [slots[c] for c in self.colors])
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        obj.location = (x, y, z)
        collection.objects.link(obj)
        return obj


def make_tree(collection, kind, x, y, z, height, seed):
    """Return one editable, rooted mesh. Copy the object to instance the mesh."""
    tree = _Tree(seed)
    if kind == "flame":
        tree.broad(flame=True)
    elif kind in NAMES:
        getattr(tree, kind)()
    else:
        raise ValueError(f"Unknown species: {kind}. Expected one of {', '.join(NAMES)}")
    return tree.finish(collection, f"{NAMES[kind]} · {seed}", x, y, z, height)
