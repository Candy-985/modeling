from pathlib import Path
d=Path(__file__).parent
def swap(f,a,b):
 p=d/f;t=p.read_text(encoding='utf-8-sig')
 if a in t:p.write_text(t.replace(a,b),encoding='utf8')
swap('courtside.py','(x,13.47*s,hoop.location.z)','(x,0,.002)')
swap('bower.py','(-61,26),(-68,14),(-70,-4)','(-57,26),(-71.5,19),(-70,-4)')
swap('bower.py','x,y,z=o.location','x,y,z=o.location\n  if -8<x<-3 and -44<y<-37:o.location.y-=6.4')
swap('bower.py','g.box(-55,5,.018,24,46,.091,floor)','g.box(-55,5,.018,24,46,.091,floor);g.box(-68,20.4,.013,6,15,.09,floor)')
swap('corner.py','[1153,-7.2,-38,5.7,-380,-4,-6,20],[1166,-27,-24.6,9.8,-415,-15,-9,17]','[1153,-6,-36.4,10.3,-386,-14,-7,20],[1166,-27,-27.5,13.8,-421,-18,-8,17]')
swap('corner.py','[1175,-43,-18.8,7,-430,-14,-5,19]','[1175,-43,-22.7,9.5,-423,-19,-5,19]')
swap('corner.py','-61.92,2,7.2,-239,-9','-61.92,2,10.1,-246,-14')
swap('corner.py','-48.5,-17,9.1,-262,-6','-48.5,-20,13,-270,-11')
swap('corner.py','-15.2,-30.1,6.45','-15.2,-30.1,7.45')
swap('scene.py',"(1331,'校训碑')","(1275,'银色雕塑'),(1331,'校训碑')")
swap('survey.py','-10.15,-32.13,1.81','-65.2,-10.8,1.81')
swap('survey.py','-28.3,-16.85,1.64','-50.15,11.2,1.64')
swap('survey.py','p=np.array(pts);np.save','p=np.array(pts[:1553]);np.save')
swap('survey.py','(np.arange(len(p))>=150)','(np.arange(len(p))>=150)')
swap('survey.py','np.arange(len(route))','np.arange(len(p))')

