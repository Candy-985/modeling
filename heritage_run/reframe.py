from pathlib import Path
d=Path(__file__).parent
def swap(f,a,b):
 p=d/f;t=p.read_text(encoding='utf-8-sig')
 if a in t:p.write_text(t.replace(a,b),encoding='utf8')
swap('monuments.py','(-10.15,-32.13,.129);b.rotation_euler.z=radians(131)','(-65.2,-10.8,.129);b.rotation_euler.z=radians(57)')
swap('scene.py','import bower;bower.build(sc)','import bower,courtside;bower.build(sc);courtside.build(sc)')
swap('bower.py','(-51.7,3.02)','(-48.9,1.4)')
p=d/'corner.py';t=p.read_text(encoding='utf-8-sig')
t=t[:t.index('[1210,')]+"""[1113,*old[1113]],[1125,*old[1125]],[1138,*old[1138]],
[1153,-7.2,-38,5.7,-380,-4,-6,20],[1166,-27,-24.6,9.8,-415,-15,-9,17],
[1175,-43,-18.8,7,-430,-14,-5,19],[1186,-56.8,-14.2,3.4,-428,-9,-1,24],
[1195,-59.9,-13.8,2.14,-419,-3,0,30],[1210,-61.12,-13.61,1.85,-415,0,0,32],
[1235,-60.66,-12.38,1.63,-429,1.65,1,31],
[1249,-59.77,-10.93,2.22,-445,2.1,3,24],[1263,-59.4,-7.24,4.21,-414,-5,9,18],
[1275,-60.31,-1.92,5.22,-372,-7,5,20],[1285,-60.59,3.35,3.91,-321,-10,-6,19],
"""+t[t.index('[1295,'):]
p.write_text(t.replace('arange(1236,','arange(1139,'),encoding='utf8')

