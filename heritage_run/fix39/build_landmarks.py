"""生成中山纪念中学翠亨校园地标图和地理定位表。运行方法及许可见同目录《地图库说明.md》。
需要 Python 3.10+ 与 Shapely 2.x。仅用本地 research/places.json 和 research/area.osm。
坐标及名称数据 © OpenStreetMap contributors, ODbL 1.0。
"""
import csv
from pathlib import Path
from xml.etree import ElementTree as ET
import json
import html
from shapely.geometry import Point, LineString, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import linemerge

base=Path(__file__).resolve().parent
data=base/'research'
src=json.loads((data/'places.json').read_text(encoding='utf-8-sig'))
osm=ET.parse(data/'area.osm').getroot()
polys={w.get('id'):w for w in osm.findall('way')}
nodes={o.get('id'):(float(o.get('lon')),float(o.get('lat'))) for o in osm.findall('node')}
bound=Polygon(src['中山纪念中学'][1])
assert bound.is_valid
groups=[
 ('校园范围','中山纪念中学'),
 ('纪念建筑与中山广场','中山广场 逸仙堂 皓东堂 寿屏堂 鹤龄堂 哲生堂 慕贞堂'),
 ('寿屏公园与山顶','寿屏公园 文昌阁'),
 ('逸仙湖与庆龄广场','逸仙湖 小兰溪 庆龄广场 体育馆（庆龄堂） 小球馆 图书馆 科学馆 物理楼 校友楼 校医室'),
 ('兰溪湖与运动区','兰溪湖 状元桥 蕭友梅艺术館 天象馆 书香园 香山书房 丹心亭'),
 ('哲生广场与生活区','哲生广场 艺术馆 高三理科 心境湖 学生第一餐厅 学生第二餐厅 一号食堂 女生宿舍一区 女生宿舍二区 女生宿舍三区 男生宿舍一区 男生宿舍二区 职工宿舍'),
 ('校道','中山纪念中学校道 中山路 兰溪路 庆龄路 哲生路 寿屏路 云顶路 皓东路 鹤龄路 慕贞路 半山路')]
alias={'蕭友梅艺术館':'萧友梅艺术馆','体育馆（庆龄堂）':'庆龄堂（体育馆）'}
categories={
 '边界':('FFFFFF',0,2.8,.0),'校道':('E6BB66',0,2,.0),'桥梁':('FFCA41',0,4.8,1),
 '纪念建筑':('F98051',150,2.5,.94),'教学与场馆':('53D4C2',142,2,.85),
 '广场':('F6CE80',100,1.8,.88),'水域':('59BBFF',123,2.5,.94),
 '园林':('91CA70',78,1.8,.86),'生活设施':('C8AEF6',116,1.6,.76)}
def cat(name,group):
 if group==0:return '边界'
 if group==6:return '校道'
 if name.endswith('广场'):return '广场'
 if name in {'文昌阁','丹心亭'} or group==1:return '纪念建筑'
 if name.endswith('桥'):return '桥梁'
 if name.endswith(('湖','溪')):return '水域'
 if name.endswith('园'):return '园林'
 if '宿舍' in name or name.endswith(('餐厅','食堂','医室')):return '生活设施'
 return '教学与场馆'
def pieces(geo,kind):
 if geo.is_empty:return []
 if geo.geom_type==kind:return [geo]
 return [q for g in getattr(geo,'geoms',()) for q in pieces(g,kind)]
def shapes(name):
 ident,coords=src[name]
 refs=[]; parts=[];notes=[]
 if len(coords)==1:
  p=Point(coords[0])
  assert bound.covers(p)
  return [p],p,['node/'+ident],'点标记','仅有点位，未绘制建筑外轮廓。'
 kind='Polygon' if coords[0]==coords[-1] else 'LineString'
 ids=[ident]
 for wid,w in polys.items():
  if wid!=ident and any(t.get('k')=='name' and t.get('v')==name for t in w.findall('tag')):ids.append(wid)
 for wid in ids:
  seq=[nodes[v.get('ref')] for v in polys[wid].findall('nd')]
  if wid==ident:assert seq==[tuple(x) for x in coords]
  g=Polygon(seq) if kind=='Polygon' else LineString(seq)
  assert g.is_valid
  if name=='中山纪念中学':
   clip=g;notes.append('按地图学校范围显示，边界未实测。')
  elif bound.covers(g):clip=g
  else:
   clip=g.intersection(bound)
   notes.append('仅保留地图校园范围内的部分。')
  items=pieces(clip,kind)
  if items:parts+=items;refs.append('way/'+wid)
 assert parts
 if name=='职工宿舍':notes.append('仅标注名称表中有独立轮廓的楼栋。')
 if name=='艺术馆':notes.append('保留地图原名，与兰溪湖旁萧友梅艺术馆分列。')
 if name=='高三理科':notes.append('保留地图原称，当前教学用途可能已有变化。')
 if name=='状元桥':
  p=parts[0].intersection(parts[1]);assert p.geom_type=='Point'
  notes.append('保留两条相交的桥面中心线。')
  method='桥面交点'
 elif kind=='Polygon':
  g=max(parts,key=lambda geom:geom.area)
  p=g.centroid if g.contains(g.centroid) else g.representative_point()
  method='面内代表点'
 else:
  if len(parts)>1:parts=pieces(linemerge(parts),kind)
  g=max(parts,key=lambda geom:geom.length)
  p=g.interpolate(.5,normalized=True);method='最长连续段中点'
 assert bound.buffer(1e-10).covers(p)
 return parts,p,refs,method,''.join(dict.fromkeys(notes))
ns='http://www.opengis.net/kml/2.2'
ET.register_namespace('',ns)
def child(parent,tag,content=None,**attrs):
 obj=ET.SubElement(parent,'{'+ns+'}'+tag,attrs)
 if content is not None:obj.text=str(content)
 return obj
def color(h,alpha=255):return f'{alpha:02x}'+h[4:]+h[2:4]+h[0:2]
def xy(seq):return ' '.join(f'{x:.8f},{y:.8f},0' for x,y in seq)
def emit(parent,g):
 obj=child(parent,g.geom_type)
 if g.geom_type=='Point':child(obj,'coordinates',xy(g.coords))
 elif g.geom_type=='LineString':
  child(obj,'tessellate',1);child(obj,'coordinates',xy(g.coords))
 else:
  child(obj,'tessellate',1)
  g=orient(g,sign=1)
  for tag,r in [('outerBoundaryIs',g.exterior)]+[('innerBoundaryIs',ring) for ring in g.interiors]:
   child(child(child(obj,tag),'LinearRing'),'coordinates',xy(r.coords))
root=ET.Element('{'+ns+'}kml')
doc=child(root,'Document')
credit='© OpenStreetMap contributors · ODbL 1.0'
footer='<a href="https://www.openstreetmap.org/copyright">'+credit+'</a>'
child(doc,'name','中山纪念中学 · 翠亨校本部')
child(doc,'open',1)
child(doc,'description','公开地图中的校园建筑、湖岸和校道。地名、校园边界及用途可能滞后，位置为地图估算。未核实坐标的两块石碑未标点。<br/>'+footer)
view=child(doc,'LookAt')
for key,val in [('longitude',bound.centroid.x),('latitude',bound.centroid.y),('altitude',0),('heading',0),('tilt',0),('range',1720),('altitudeMode','clampToGround')]:child(view,key,val)
styles={}
for i,(kind,(rgb,alpha,width,scale)) in enumerate(categories.items()):
 key='zone'+str(i);styles[kind]=key
 sty=child(doc,'Style',id=key)
 icon=child(sty,'IconStyle');child(icon,'color',color(rgb));child(icon,'scale',.39*min(scale,1))
 label=child(sty,'LabelStyle');child(label,'color',color('FFF8E6'));child(label,'scale',scale)
 line=child(sty,'LineStyle');child(line,'color',color(rgb));child(line,'width',width)
 poly=child(sty,'PolyStyle');child(poly,'color',color(rgb,alpha));child(poly,'fill',int(bool(alpha)));child(poly,'outline',1)
rows=[]
for idx,(region,labels) in enumerate(groups):
 folder=child(doc,'Folder');child(folder,'name',region);child(folder,'open',0)
 for orig in labels.split():
  name=alias.get(orig,orig)
  kind=cat(orig,idx)
  parts,p,ids,method,note=shapes(orig)
  pc=child(folder,'Placemark',id='poi'+str(len(rows)+1));child(pc,'name',name)
  url=['https://www.openstreetmap.org/'+n for n in ids]
  refs='、'.join(f'<a href="{u}">{r}</a>' for u,r in zip(url,ids))
  child(pc,'description',f'<b>{region} · {kind}</b><br/>{method}　{p.x:.7f}° E，{p.y:.7f}° N<br/>{html.escape(note)}<br/>原始要素　{refs}<br/>{footer}')
  child(pc,'styleUrl','#'+styles[kind])
  meta=child(pc,'ExtendedData')
  for key,val in [('片区',region),('类别',kind),('地图原名',orig),('定位方式',method),('来源',' | '.join(ids))]:
   child(child(meta,'Data',name=key),'value',val)
  group=child(pc,'MultiGeometry') if len(parts)>1 or (kind not in {'边界','校道'} and parts[0].geom_type!='Point') else pc
  if group is not pc and kind not in {'边界','校道'}:emit(group,p)
  for shape in parts:emit(group,shape)
  rows.append([len(rows)+1,region,name,kind,f'{p.x:.7f}',f'{p.y:.7f}',method,orig,note,' | '.join(url),credit])
kml=base/'纪中地标.kml'; table=base/'校园定位表.csv'
ET.indent(root,space='  ')
ET.ElementTree(root).write(kml,encoding='utf-8',xml_declaration=True)
with table.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['序号','片区','名称','类别','经度 WGS84','纬度 WGS84','定位方式','地图原名','说明','地图来源链接','数据许可']);w.writerows(rows)
check=ET.parse(kml)
items=check.findall('.//{*}Placemark')
assert len(items)==len(rows)==len(set(r[2] for r in rows))
assert [p.findtext('{*}name') for p in items]==[r[2] for r in rows]
assert all(p.findtext('{*}styleUrl')[1:] in styles.values() for p in items)
for ring in check.findall('.//{*}LinearRing'):
 seq=ring.findtext('{*}coordinates').split()
 assert len(seq)>=4 and seq[0]==seq[-1]
assert table.read_bytes().startswith(b'\xef\xbb\xbf')
with table.open(encoding='utf-8-sig',newline='') as f:
 allrows=list(csv.reader(f))
 assert len(allrows)==len(rows)+1 and all(len(r)==11 for r in allrows)
print('校验通过',len(rows),'个图件',len(groups),'组',len(check.findall('.//{*}Polygon')),'个面',len(check.findall('.//{*}LineString')),'条线')
print(' '.join(r[2] for r in rows))
