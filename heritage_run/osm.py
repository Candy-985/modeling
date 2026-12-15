import urllib.request as req, json,xml.etree.ElementTree as E
from pathlib import Path
d=Path(__file__).resolve().parent/'research'
name=d/'area.osm'
if not name.exists():
 r=req.Request('https://api.openstreetmap.org/api/0.6/map?bbox=113.5117,22.4419,113.5212,22.4522',headers={'User-Agent':'CampusArchitectureReference/1.0 local-visualization'})
 with req.urlopen(r,timeout=18) as u: name.write_bytes(u.read())
root=E.parse(name).getroot()
pts={i.get('id'):(float(i.get('lon')),float(i.get('lat'))) for i in root.findall('node')}
a={}
for node in root:
 tags={k.get('k'):k.get('v') for k in node.findall('tag')}
 if 'name' not in tags:continue
 if node.tag not in ['way','node']:continue
 loc=[pts[node.get('id')]] if node.tag=='node' else [pts[k.get('ref')] for k in node.findall('nd')]
 if not loc:continue
 a[tags['name']]=[node.get('id'),loc]
print(' '.join([x for x in a if any('\u4e00'<=i<='\u9fff' for i in x)]))
(d/'places.json').write_text(json.dumps(a,ensure_ascii=False),encoding='utf8')

