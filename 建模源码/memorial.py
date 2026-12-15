"""中山纪念中学 · 中轴纪念浮雕。仅生成静态雕塑，坐标和尺寸单位为米。

参考《中山+》2024 年 11 月 12 日校庆实拍。面部为参数化意雕，
轮廓、体量及字形据照片估计。调用 build(collection, x, y, z)。
"""
from math import cos, sin, pi, exp, sqrt
from random import Random

import bpy


def _stone(name, srgb, rough=.7, metal=0.0):
    mat = bpy.data.materials.new("纪中浮雕 · " + name)
    mat.diffuse_color = tuple(((c / 255 + .055) / 1.055) ** 2.4 for c in srgb) + (1.,)
    mat.use_nodes = True
    shader = next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    return mat


def _arch(t):
    return exp(-t * t) if abs(t) < 3.5 else 0.


# 下颌起逐层定义截面 (高度、半宽、面部出挑、后脑收分)。
_PROFILE = [
    (0.00, .06, .48, .13), (.025, .17, .54, .16),
    (.070, .32, .62, .17), (.147, .481, .692, .18),
    (.240, .548, .694, .165), (.335, .581, .662, .127),
    (.440, .608, .675, .100), (.590, .614, .683, .078),
    (.760, .637, .652, .057), (.930, .663, .666, .042),
    (1.075, .660, .655, .033), (1.212, .670, .682, .020),
    (1.340, .668, .673, .017), (1.468, .628, .607, .021),
    (1.580, .545, .516, .042), (1.680, .428, .404, .081),
    (1.756, .255, .275, .125), (1.803, .053, .188, .162)
]


def _section(h):
    for i, (p, q) in enumerate(zip(_PROFILE, _PROFILE[1:])):
        if h <= q[0]:
            a = _PROFILE[max(0, i - 1)]
            b = _PROFILE[min(len(_PROFILE) - 1, i + 2)]
            d = q[0] - p[0]
            t = (h - p[0]) / d
            vals = []
            for k in (1, 2, 3):
                m = (q[k] - a[k]) / (q[0] - a[0])
                n = (b[k] - p[k]) / (b[0] - p[0])
                vals.append(p[k] + (q[k]-p[k])*t*t*(3 - 2*t)
                            + d*t*(1-t)*((1-t)*m - n*t))
            return vals
    return _PROFILE[-1][1:]


def _features(x, z):
    """额、眉、眼睑、鼻梁与胡须的连续刻面，正值朝向观者。"""
    a = abs(x)
    f = lambda u, v, w, h: _arch((a-u)/w) * _arch((z-v)/h)
    eye = (a - .285) / .175
    ridge = 1.218 - .052 * eye**2 - .014 * eye
    depth = .074 * f(.288, ridge, .24, .062)
    depth -= .027 * f(.279, ridge - .062, .232, .031)
    depth -= .060 * f(.294, 1.085, .224, .107)
    depth += .056 * f(.295, 1.067, .138, .064)
    lid = 1.106 - .054 * eye**2 - .012 * eye
    depth += .027 * f(.29, lid + .012, .148, .021)
    depth -= .029 * f(.29, lid - .012, .153, .013)
    depth -= .029 * f(.29, 1.023 + .030*eye**2, .145, .017)
    depth += .026 * f(.315, .986, .149, .046)
    depth += .046 * f(.414, .894, .165, .131)
    depth -= .061 * f(.484, .613, .136, .22)
    # 鼻部和人中
    depth += .088 * f(0, 1.027, .094, .225)
    depth += .095 * f(0, .885, .117, .169)
    depth += .114 * f(0, .816, .103, .067)
    depth += .074 * f(.124, .782, .056, .057)
    depth -= .062 * f(.092, .747, .055, .021)
    depth -= .026 * f(.000, .659, .037, .060)
    depth += .027 * f(.055, .668, .028, .057)
    depth -= .026 * f(.172 + (.78-z)*.53, .665, .048, .168)
    # 屈曲向上的双弧胡须和薄唇
    q = min(a/.374, 1.)
    beard = .580 - .080*sin(q*2.98) + .010*q
    depth += .090 * f(.195, beard, .191, .059)
    depth += .038 * f(.201, beard + .054, .143, .055)
    depth -= .043 * f(.193, beard - .047, .175, .024)
    depth += .036 * f(.095, .479, .128, .036)
    depth -= .037 * f(.091, .438 - .009*q, .157, .014)
    depth += .024 * f(.000, .401, .149, .038)
    depth += .024 * f(.000, .213, .24, .085)
    return depth


def build(collection, x, y, z):
    """在指定集合内创建单一可编辑网格，石座底部居中，朝向 -Y。"""
    points, faces, styles = [], [], []
    rng = Random(314159)

    def add(u, protrusion, h):
        points.append((u, -protrusion, h))
        return len(points)-1

    def face(indices, mat=0, smooth=False):
        faces.append(tuple(indices))
        styles.append((mat, smooth))

    def join(row, nxt, mat=0, smooth=False):
        for i in range(len(row)):
            face((row[i-1], row[i], nxt[i], nxt[i-1]), mat, smooth)

    # 灰粉花岗石座。轮廓的折线构成细倒角。
    def block(w, d, bottom, top, bevel, mat):
        levels = [(w-bevel, d-bevel, bottom), (w,d,bottom+bevel),
                  (w,d,top-bevel), (w-bevel,d-bevel,top)]
        for k, (a, b, h) in enumerate(levels):
            cut = .013
            ring = [add(xx, yy, h) for xx, yy in [
                (-a+cut, b), (a-cut, b), (a, b-cut), (a, -b+cut),
                (a-cut, -b), (-a+cut, -b), (-a, -b+cut), (-a, b-cut)]]
            if k == 0:
                face(reversed(ring), mat)
            else:
                join(prev, ring, mat)
            prev = ring
        face(ring, mat)

    block(1.40, .78, 0, .098, .016, 2)
    block(1.365, .740, .098, 1.164, .012, 2)

    # 金色数字，以封闭的笔划截面刻在基座正面。
    def stroke(path, off, closed=False):
        if closed:
            path = path[:-1]
        pairs = []
        for i, pt in enumerate(path):
            before = path[i-1] if i or closed else pt
            after = path[(i+1) % len(path)] if i+1 < len(path) or closed else pt
            u, v = after[0]-before[0], after[1]-before[1]
            k = .012 / sqrt(u*u + v*v)
            px, py = pt[0]+off, pt[1]+.491
            ring = [add(px - side*v*k, d, py + side*u*k)
                    for side, d in [(-1, .738), (1, .738), (1, .756), (-1, .756)]]
            if pairs:
                join(pairs[-1], ring, 3)
            pairs.append(ring)
        if closed:
            join(pairs[-1], pairs[0], 3)
        else:
            face(reversed(pairs[0]), 3)
            face(pairs[-1], 3)

    def loop(h, off):
        stroke([(.047*cos(j*pi/7), h+.077*sin(j*pi/7))
                for j in range(15)], off, True)

    for digit, off in zip('18661925', [-.77,-.608,-.446,-.284,.284,.446,.608,.77]):
        if digit == '1':
            stroke([(-.029,.294),(0,.321),(0,0)],off)
        if digit == '8':
            loop(.086, off)
            loop(.236, off)
        if digit in '69':
            loop(.086 if digit=='6' else .236,off)
            stem = [(-.047,.078),(-.047,.267),(-.035,.303),
                    (0,.315),(.035,.303),(.047,.262)]
            stroke(stem if digit=='6' else [(-u,.322-v) for u,v in stem],off)
        if digit == '2':
            stroke([(-.047,.259),(-.034,.301),(0,.314),(.034,.301),
                    (.047,.266),(.047,.211),(-.045,.073),(-.045,.010),(.050,.010)],off)
        if digit == '5':
            stroke([(.050,.313),(-.040,.313),(-.046,.166),(-.008,.183),
                    (.026,.174),(.047,.148),(.047,.056),(.036,.020),(0,.008),
                    (-.037,.020),(-.046,.060)],off)
    stroke([(-.19,.159),(.19,.159)], 0.)

    # 以带粗糙边缘的毛面汉白玉石块作背衬。
    nx, nz = 50, 42
    grid = []
    for j in range(nz+1):
        t = j/nz
        row = []
        for i in range(nx+1):
            s = 2*i/nx - 1
            rough = rng.uniform(-.017,.017)
            edge = max(abs(s), t)**12
            u = 1.36*s + .093*t + .029*sin(t*8)*s + rough
            h = 1.16 + t*(2.313 + .058*s + .025*cos(7*s) + edge*rough)
            d = .735 - .135*t + (.75 + 1.05*edge)*rough
            d += .014*sin(25*t + s*3.7)*cos(27*s+4*t)
            d -= .078*(abs(s)**31 + t**30)
            row.append(add(u,d,h))
            if i and j:
                quad = (grid[j-1][i-1], grid[j-1][i], row[i], row[i-1])
                face(quad, 1, True)
        grid.append(row)
    edge = (grid[0] + [r[-1] for r in grid[1:]] + grid[-1][-2::-1]
            + [r[0] for r in grid[-2:0:-1]])
    back = [add(points[i][0], -.68, points[i][2]) for i in edge]
    join(back, edge, 1)
    center = add(0, -.68, 2.35)
    for k in range(len(back)):
        face((back[k],back[k-1],center), 1)

    # 头部略向画面右侧转动。前面高密度采样以保留眉弓、眼睑及嘴角。
    def portrait(u, d, h):
        return add(-.109 + .964*u + .266*d, .673 + .91*d - .251*u, 1.795+h)

    angles = [i*pi/124 for i in range(-62,63)] + [pi/2+i*pi/27 for i in range(1,27)]
    for j in range(133):
        h = j*1.803/132
        width, front, rear = _section(h)
        row = []
        for a in angles:
            u = width * sin(a)
            c = cos(a)
            if c > 0:
                d = rear + (front-rear)*c**.73 + _features(u,h)*min(1.,3*c)
            else:
                d = rear + .515*c
            # 鬓角
            sideburn = _arch((abs(sin(a))-.969)/.068) * _arch((h-1.155)/.267)
            u *= 1 + .052*sideburn
            hair = _arch((abs(a)-1.18)/.36) * _arch((h-1.314)/.227)
            d += hair * (.033 + .009*sin(58*h + 24*abs(a)))
            row.append(portrait(u,d,h))
        if j:
            join(prev, row, 0, True)
        else:
            face(reversed(row), 0, True)
        prev = row
    face(row, 0, True)

    for side in (-1,1):
        # 耳廓的外圈和耳甲腔。
        for j in range(15):
            r = 1 - .066*j
            row = []
            for k in range(36):
                angle = 2*pi*k/36
                u = r*cos(angle)
                v = r*sin(angle)
                d = .185 + .088*_arch((r-.78)/.19) + .048*_arch((r-.37)/.126)
                d += .079*_arch((v+.73)/.25)-.031*v
                row.append(portrait(side*(.677 + .152*u + .027*v), d, .745+.274*v))
            if side == -1:
                row.reverse()
            if j:
                join(prev, row, 0, True)
            else:
                ear_back = portrait(side*.615, -.047, .745)
                for k in range(len(row)):
                    face((row[k],row[k-1],ear_back),0,True)
            prev = row
        face(row, 0, True)

    mesh = bpy.data.meshes.new('汉白玉高浮雕与花岗石基座')
    mesh.from_pydata(points, [], faces)
    for mat in (_stone('白玉', (249,248,242), .49), _stone('毛面', (239,238,231), .83),
                _stone('石座', (171,149,143)), _stone('鎏金', (234,197,117), .34,.45)):
        mesh.materials.append(mat)
    for poly, (idx, smooth) in zip(mesh.polygons, styles):
        poly.material_index, poly.use_smooth = idx, smooth
    mesh.update()
    obj = bpy.data.objects.new('孙中山先生纪念浮雕 · 1866—1925',mesh)
    obj.location = (x, y, z)
    collection.objects.link(obj)
    return obj
