"""The silver sculpture beside the school motto. Approximate reconstruction."""
from math import pi, tau, sin, cos, radians
import random
from monuments import Geo, collection, obj, mat, light


def build(sc):
    C = collection(sc, '63  |  皓东堂外 · 银色雕塑与环形台阶')
    P = obj(C, '托球雕塑 · 圆形小广场', None, None, (-64, 21.5, .09))
    P.rotation_euler.z = -pi/2
    P['说明'] = '参照校训碑与雕塑同框的广角照片估算位置及尺度。'
    silver = mat('雕塑 · 抛光不锈钢', 'E0E7E9', .205, 0, .049, .82)
    steel = mat('雕塑 · 缎面钢', 'B7C5CD', .32, 0, .035, .74)
    joint = mat('台阶 · 深灰缝', '777267')
    stone = mat('台阶 · 暖灰花岗石', 'D5CCB6', .64, 61)
    cap = mat('台阶 · 米黄面板', 'E4DAC2', .64, 83)
    loam = mat('花坛 · 盆土', '533D2B')
    pot = mat('花坛 · 釉陶', 'B67852', .4)
    g = Geo()
    # Three concentric treads with radial tile joints.
    for j in range(3):
        z = .15*j
        r = 4.8 - .32*j
        g.disk(0,0,z-.035,r-.018,r-.018,.169,joint,128)
        for i in range(80):
            a = tau*i/80
            b = tau*(i+1)/80-.0016
            g.loft([[(q*cos(t),q*sin(t),v) for q,t in
                     [(r-.34,a),(r,a),(r,b),(r-.34,b)]]
                    for v in (z+.007,z+.15)], cap if (i+2*j)%5 else stone)
    g.disk(0,0,.425,3.86,3.86,.024,stone,128)
    g.disk(0,0,.445,3.16,3.16,.128,cap,112)
    g.disk(0,0,.572,2.93,2.93,.03,loam,96)
    g.disk(0,0,.59,1.87,1.87,.094,stone,96)
    for i in range(12):
        a = i*tau/12
        g.disk(3.09*cos(a),3.09*sin(a),.49,.23,.23,.49,cap,16)
        g.disk(3.09*cos(a),3.09*sin(a),.98,.251,.251,.045,stone,16)
    g.emit(C, '托球雕塑 · 三叠阶与花台', P, .004)

    def ring(x,y,z,r,n):
        return [(x+r*cos(i*tau/n), y+r*sin(i*tau/n),z) for i in range(n)]
    s = Geo()
    for x,y,z,r in [(.24,.028,5.87,.433),(-.27,-.11,5.71,.219)]:
        s.loft([ring(x,y,z-r*cos(j*pi/28),max(.001,r*sin(j*pi/28)),44)
                for j in range(29)],silver)
    balls = s.emit(C,'托球雕塑 · 银球',P)
    for poly in balls.data.polygons:
        poly.use_smooth=True

    g = Geo()
    def ribbon(controls,metal=silver):
        # Catmull-Rom splines controlling the bend, taper and twist of each blade.
        data=[controls[0],*controls,controls[-1]]
        loops=[]
        for j in range(len(controls)-1):
            for step in range(7+int(j==len(controls)-2)):
                t=step/7
                x,y,z,w,h,ang=[b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
                               for a,b,c,d in zip(*data[j:j+4])]
                co,si=cos(radians(ang)),sin(radians(ang))
                loops.append([(x+w*u*co-h*v*si,y+w*u*si+h*v*co,z)
                              for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
        g.loft(loops,metal)

    # Interlaced diagonal supports and the central, forked upsweep.
    ribbon([(1.44,-.11,.68,.32,.32,-5),(1.12,-.2,1.42,.23,.3,-9),
            (.45,-.28,2.36,.34,.38,-19),(-.16,-.26,3.18,.47,.44,-22),
            (-.39,-.19,4.05,.46,.4,-33),(-.5,-.19,4.94,.31,.31,-36),
            (-.68,-.16,5.38,.04,.067,-41)])
    ribbon([(-1.48,.13,.68,.32,.34,0),(-1.12,.19,1.65,.27,.33,7),
            (-.62,.26,2.42,.4,.44,17),(.06,.18,3.17,.48,.51,18),
            (.18,.12,4.05,.52,.47,30),(.23,-.01,4.83,.35,.36,34),
            (.27,-.36,5.64,.19,.23,5),(.31,-.41,6.43,.184,.21,-5),
            (.25,-.28,6.82,.37,.32,-33),(.33,-.2,7.18,.16,.18,-11),
            (.31,-.17,7.51,.015,.015,0)])
    ribbon([(-.04,.22,3.44,.25,.34,0),(.31,.18,4.07,.48,.42,11),
            (.77,.16,4.38,.45,.42,28),(.86,.14,4.77,.19,.23,12),
            (.85,.08,5.42,.14,.17,-6),(.79,.05,5.94,.3,.34,-21),
            (.47,.058,6.12,.23,.2,-7),(.23,.068,6.26,.05,.09,0)],steel)
    ribbon([(-1.42,.17,4.31,.06,.18,-15),(-.88,.15,4.4,1.24,.41,-3),
            (-.53,.14,4.61,.52,.37,-13),(-.56,.1,4.96,.29,.29,-19),
            (-.61,.035,5.41,.19,.21,-21),(-.52,.02,5.93,.08,.11,-12)])
    ribbon([(.34,.07,1.47,.1,.17,7),(.57,.06,1.66,.7,.32,7),
            (.28,.09,1.83,.31,.24,12),(.09,.14,2.33,.2,.29,14),
            (-.39,.16,2.61,.49,.28,20)],steel)
    ribbon([(-.36,-.08,4.69,.16,.19,0),(-.024,-.12,5,.51,.25,-11),
            (.07,-.18,5.38,.17,.21,-15),(-.09,-.26,5.88,.08,.13,-24),
            (.22,-.27,6.29,.065,.062,-10)])
    g.emit(C,'托球雕塑 · 交叠钢带',P,.017)
    g=Geo()
    for x,y in ((-1.48,.13),(1.44,-.11)):
        g.box(x,y,.7,.51,.49,.05,steel)
    g.emit(C,'托球雕塑 · 钢底座',P,.012)

    # Spikes of carmine and pink flowers in the stone ring and glazed pots.
    rng=random.Random(419)
    leaves=[mat('环花台 · 叶'+str(i),c) for i,c in enumerate(['42602D','254C2B','547636'])]
    flowers=[mat('环花台 · 花'+str(i),c,.54,0,.085)
             for i,c in enumerate(['D42132','F07076','FFADAE','D54F72','F43842'])]
    g=Geo()
    def bloom(x,y,z,h,n):
        for k in range(n):
            a=tau*k/n+rng.uniform(-.18,.18)
            u,v=cos(a)*h,sin(a)*h
            p,q=x+.4*u,y+.4*v
            g.part([(x,y,z),(p-v*.18,q+u*.18,z+.3*h),(x+.81*u,y+.81*v,z+.52*h),
                    (p+v*.18,q-u*.18,z+.32*h)],[(0,1,2),(0,2,3)],rng.choice(leaves))
            top=z+h*rng.uniform(.68,1.03)
            g.loft([ring(x,y,z,.007,3),ring(p,q,top,.008,3)],leaves[0])
            g.loft([ring(p,q,top-h*.12,h*.06,5),ring(p,q,top,h*.164,5),
                    ring(p,q,top+h*.09,h*.126,5)],rng.choice(flowers))
    for i in range(12):
        a=i*tau/12;x=3.09*cos(a);y=3.09*sin(a)
        g.loft([ring(x,y,z,r,19) for z,r in [(1.02,.122),(1.205,.18),(1.218,.197),(1.24,.197)]],
               pot if i%2 else cap)
        g.disk(x,y,1.239,.17,.17,.009,loam,19)
        bloom(x,y,1.245,.47,11)
    for j in range(4):
        for i in range(62):
            a=(i+j*.39)*tau/62
            r=2+j*.244+rng.uniform(-.072,.072)
            bloom(r*cos(a),r*sin(a),.595,rng.uniform(.21,.37),6)
    g.emit(C,'托球雕塑 · 环花台',P)
    light(C,P,'银球 · 暖光',(-2.3,-3.01,1.8),(0,0,4.36),210,2.7,(1,.78,.52))
    light(C,P,'银球 · 轮廓光',(2.12,1.72,6.68),(0,0,4.62),255,2.4,(.52,.77,1))
    return P
