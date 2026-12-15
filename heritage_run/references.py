import urllib.request as rq,concurrent.futures,re,html
from urllib.parse import urljoin
from pathlib import Path
d=Path(__file__).resolve().parent/'research'
def fetch(kv):
 k,url=kv
 try:
  name=d/(k+'.html')
  if not name.exists():
   a=rq.Request(url,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/129.0 Safari/537.36'})
   with rq.urlopen(a,timeout=10) as f:name.write_bytes(f.read())
  s=name.read_text(encoding='utf8',errors='replace')
  links=[urljoin(url,html.unescape(a)) for a in re.findall('<img[^>]+?src=[\'"]([^\'"]+)',s)]
  (d/(k+'.txt')).write_text('\n'.join(links),encoding='utf8')
  print(k,len(s),len(links),re.findall('.{0,130}校训立于.{0,30}',s)[:1],links[:1])
 except Exception as e:print(k,str(e))
url={'article':'https://zsrbapp.zsnews.cn/home/content/newsContent/1/573794','con':'https://jsj.zs.gov.cn/ztzj/gab/zwdt/content/post_2545258.html','new':'https://zsrbapp.zsnews.cn/home/content/newsContent/93/683295','celebrate':'https://zsrbapp.zsnews.cn/home/content/newsContent/7/652321','campus':'https://zsjz.zsedu.cn/','stone':'https://www.zsnews.cn/zsplus/zt/news/topic_id/607293/news_id/627121.html'}
with concurrent.futures.ThreadPoolExecutor(6) as ex:list(ex.map(fetch,url.items()))

