"""Camera choreography, in campus coordinates. All frames zero-based."""
from math import *
cuts=[0,31,76,113,151,201,226,251,276,326,376,426,476,501,551,626,676,753]
marks={'逸仙堂':(0,65,18),'天象馆':(-88,-61,13),'田径场':(-52,-198.5,.3),'艺术馆':(-152,-166,12),'十字桥':(-252.566,-152,1.4),'游泳池':(-348,64,1),'北区校舍':(-350,284,20)}
def mix(a,b,t):
 if isinstance(a,tuple):return tuple(mix(x,y,t) for x,y in zip(a,b))
 return a+(b-a)*t
def camera(f):
 i=next(k for k,v in enumerate(cuts[1:]) if f<v)
 u=(f-cuts[i])/(cuts[i+1]-cuts[i]-1)
 t=u*.74+.26*(1-cos(u*pi))*.5
 def m(a,b):return mix(a,b,t)
 def revolve(at,dist,angle,h):return (at[0]-cos(radians(angle))*dist,at[1]-sin(radians(angle))*dist,h)
 if i in (1,3,14):
  at=(-229,37,0)
  if i==14: return revolve(at,1000,m(34,18),980),at,0,0,m(1160,1110)
  if i==1:return revolve(at,1130,m(66,18),m(1200,705)),at,m(45,38),0,0
  return revolve(at,1110,m(-32,15),m(894,720)),at,m(29,39),0,0
 if i==0:
  return (m(-14,.6),m(23,32),m(11.8,14.4)),(0,65,m(15,18)),m(25,28),m(-7,0),0
 if i==2:
  return (m(7,-1),m(-39,30),m(30,13)),(0,65,m(13,16.6)),m(30,32),m(4,-2),0
 if i==4:
  return (m(-180,-107),m(-317,-291),m(75,44)),(m(-125,-85),-83,m(20,18)),m(22,26),m(-3,1.5),0
 if i==5:
  return (m(-184,-222),m(-188,-180),m(2.1,1.25)),(-153,-164,7.5),25,m(3,-1),0
 if i==6:
  return (m(-221,-196),m(-139,-132),m(1.55,3.4)),(-154,-166,8),26,m(-2,2),0
 if i==7:
  return (m(-2,1),m(-2,43),m(18.3,13.7)),(0,64,m(14.1,16.3)),m(28,24),m(-2,1),0
 if i==8:
  at=(-88,-61,m(9.6,12))
  return revolve(at,m(59,41),m(38,130),m(35,7)),at,m(25,22),5*sin(t*pi*2),0
 if i==9:
  return (m(-15,10),-19-6*sin(pi*t),m(10,3.2)),(0,0,m(5.7,5.3)),m(31,29),m(-4,4),0
 if i==10:
  at=(-238,-152,1)
  return revolve(at,m(37,63),m(125,50),m(13,55)),at,m(27,29),m(3,-3),0
 if i==11:
  return (m(-251,-184),-300-8*sin(t*pi),m(38,17)),(-219,-263,9),m(25,22),m(3,-2),0
 if i==12:
  return (-93.8,m(-148,-247),1.72+.29*cos(t*pi)),(-93.5,m(-194,-294),3.4),m(20,17),m(1,-3),0
 if i==13:
  at=(-52,-198,1)
  return revolve(at,110,m(-25,23),m(131,155)),at,m(26,28),0,0
 if i==15:
  return (4*(1-t)**2,m(-145,-30),2.65+6*(1-t)**3),(0,m(-87,2),m(3.2,4.2)),m(25,18),-4*sin(t*pi*2),0
 if i==16:
  s=(1-exp(-5*u))*.88+.12*t
  return (mix(-2,0,s),mix(-18,-32,s),mix(3.2,4.55,s)),(0,0,mix(6.6,8.3,s)),mix(24,25,s),mix(-2,0,s),0
