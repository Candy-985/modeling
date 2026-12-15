from pathlib import Path
d=Path(__file__).parent
def edit(f,repls):
 p=d/f;t=p.read_text(encoding='utf-8-sig')
 for a,b in repls:
  assert a in t,a[:30]
  t=t.replace(a,b)
 p.write_text(t,encoding='utf-8')
edit('post.py',[('opt.setFinestScale(1)',"""opt.setFinestScale(1)
u=x/w;v=y/h
light=np.exp(-((u-.1)**2*6.5+(v+.1)**2*4.2))
mist=(1-v)**4
air=cv.merge([29*light+9*mist,54*light+10*mist,79*light+12*mist])
shade=cv.merge([.49*mist+.11*light]*3)"""),(' a=cv.multiply(a,vig,dtype=cv.CV_8U)',""" a=cv.multiply(a,vig,dtype=cv.CV_8U)
 if f>1580:
  t=np.clip((f-1580)/245,0,1);t=float(t*t*(3-2*t))
  a=np.clip(a*(1-shade*t)+air*t+.5,0,255).astype('uint8')"""),("'comment=翠亨校本部 | 三维生长与飞越'", "'comment=翠亨校本部 | 三维生长与飞越 | 校训题字轮廓依杏林小草《中山纪念中学校训.png》校正与矢量化，CC BY-SA 3.0 https://creativecommons.org/licenses/by-sa/3.0/'")])
p=d/'final_checks.py';p.write_text((d/'survey.py').read_text(encoding='utf-8-sig').split("marks=read")[0],encoding='utf8')


