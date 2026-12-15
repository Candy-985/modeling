from pathlib import Path
import zipfile,json,re,csv,xml.etree.ElementTree as et,hashlib,time
d=Path(__file__).resolve().parent
name='中山纪念中学·翠亨记忆'
dest=d/(name+'_离线包.zip')
req=['建筑导览.html','校园地图.html','翠亨全景.html','纪中·翠亨记忆_1080p.mp4','纪中·翠亨晨钟_原创配乐版.mp4','翠亨校本部_可选解说字幕.srt','晨光全景.jpg','封面.jpg','翠亨校本部全景导览_4K.jpg','制作说明.md','纪中地标.kml','校园定位表.csv','地图库说明.md','build_landmarks.py','research/places.json','research/area.osm','motto.json','球场方位.jpg','场地修正对比.jpg','第39秒_修正片段.mp4']
def check():
 missing=[f for f in req if not (d/f).is_file() or (d/f).stat().st_size<300]
 assert not missing,missing
 for s in req[:3]:
  t=(d/s).read_text(encoding='utf8')
  assert not any(n in t for n in ['十字桥','旧校门','tests/f1952','stage/check1'])
  for l in re.findall(r'(?:href|src|poster)="(?:\./)?([^"#]+)',t):
   if l.startswith('http') or l=="'+url+'":continue
   assert l in req,(s,l)
 k=et.parse(d/'纪中地标.kml')
 assert len(k.findall('.//{*}Placemark'))==51
 assert len(list(csv.DictReader((d/'校园定位表.csv').open(encoding='utf-8-sig'))))==51
 rows=json.loads(re.search('const data=(.+);',(d/'建筑导览.html').read_text(encoding='utf8')).group(1))
 assert len(set(x[0] for x in rows))==len(rows)==100
 assert all(0<row[2]<1953 and 0<row[3]<100 and 0<row[4]<100 for row in rows)
 print('local links, location count and layers verified',flush=True)
def make():
 check()
 with zipfile.ZipFile(dest,'w') as z:
  for n in req:
   z.write(d/n,name+'/'+n,compress_type=zipfile.ZIP_STORED if n.endswith(('.jpg','.mp4')) else zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(dest) as z:
  assert z.testzip() is None
  assert len(z.namelist())==len(req)
 print(dest.name,dest.stat().st_size,'CRC OK')
 files=[dest,d/'中山纪念中学_翠亨记忆.blend',d/'纪中·翠亨记忆_4K.mp4']+[d/n for n in req if n.endswith('.mp4')]
 data=[]
 for f in files:
  with f.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
  data.append(digest+'  '+f.name)
 (d/'SHA256.txt').write_text('\n'.join(data),encoding='utf8')
if __name__=='__main__':make()

