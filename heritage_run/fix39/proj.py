from pathlib import Path
import numpy as np,math,json
d=Path(__file__).parent
def projected(f):
 marks=json.loads((d/'coverage.json').read_text(encoding='utf8'))
 x,y,z,heading,pitch,roll,l=json.loads((d/'route.json').read_text(encoding='utf8'))[f]
 xy=np.array([m[1:] for m in marks])
 a,b,c=map(math.radians,[heading,pitch,roll])
 right=np.array([math.cos(a),-math.sin(a),0])
 forward=np.array([math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)])
 up=np.cross(right,forward)
 q=np.array([right*math.cos(c)+up*math.sin(c),up*math.cos(c)-right*math.sin(c),forward]).T
 raw=(xy-[x,y,z])@q;val=raw[:,:2]*l/raw[:,2:]/[18,10.125]
 return [[i,m[0],round(960*(1+p[0])),round(540*(1-p[1]))] for i,(m,p) in enumerate(zip(marks,val))]
if __name__=='__main__':
 for row in sorted(projected(1952),key=lambda r:r[2]):
  if row[0] in [0,1,3,4,6,8,14,20,24,25,27,33,39,42,44,50,53,54,56,59,62,66,67,68,69,70,71,72,73,74,79,80,83,84,85,86,87,88,89,90,91]:print(*row)

