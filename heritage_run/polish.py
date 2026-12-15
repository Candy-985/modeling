from pathlib import Path
d=Path(__file__).parent
def edit(f,repls):
 p=d/f;t=p.read_text(encoding='utf-8-sig')
 for a,b in repls:
  assert a in t,a[:30]
  t=t.replace(a,b)
 p.write_text(t,encoding='utf-8')
edit('ending.py',[('424,-425,-33.5','424,-426.2,-32.7'),('471,-434,-34.5','471,-437,-33.1'),('502,-441,-34.8','502,-445,-33.2'),('510,-446,-34','510,-450.3,-32.7')])
edit('titles.py',[("    elif idx == 'end':", """    elif idx == 'spirit':
        im = _new(680, 150)
        d = ImageDraw.Draw(im)
        _txt(d, 53, 55, '天下为公', BRUSH, 61, IVORY, bold=.48,fit=260)
        _txt(d, 367, 55, '敢为人先', BRUSH, 61, IVORY, bold=.48,fit=260)
        _dot(d, 340, 55, 3.4, GOLD)
        d.line((112*S, 114*S, 175*S, 114*S), GOLD, width=3)
        d.line((505*S, 114*S, 568*S, 114*S), GOLD, width=3)
        _txt(d, 193, 114, SCHOOL, MING, 19, PAPER, fit=145)
        _dot(d,357,114,1.5,GOLD)
        _txt(d, 374, 114, 'SINCE 1934', SERIF, 16, GOLD, fit=113)
        dest = (300, 10)
    elif idx == 'end':"""),("    if 1474<=f<=1580:", """    if 1780<=f<=1952:
        idx,t='spirit',_ease((f-1780)/27)
    elif 1474<=f<=1580:""")])
edit('post.py',[('opt.setFinestScale(1)',"""opt.setFinestScale(1)
u=x/w;v=y/h
light=np.exp(-((u-.1)**2*6.5+(v+.1)**2*4.2))
mist=(1-v)**4
air=cv.merge([29*light+9*mist,54*light+10*mist,79*light+12*mist])
shade=cv.merge([.49*mist+.11*light]*3)"""),(' a=cv.multiply(a,vig,dtype=cv.CV_8U)',""" a=cv.multiply(a,vig,dtype=cv.CV_8U)
 if f>1580:
  t=np.clip((f-1580)/245,0,1);t=float(t*t*(3-2*t))
  a=np.clip(a*(1-shade*t)+air*t+.5,0,255).astype('uint8')"""),("'翠亨校本部 | 三维生长与飞越'", "'翠亨校本部 | 三维生长与飞越 | 校训题字轮廓依杏林小草《中山纪念中学校训.png》校正与矢量化，CC BY-SA 3.0 https://creativecommons.org/licenses/by-sa/3.0/'")])
p=d/'final_checks.py';p.write_text((d/'survey.py').read_text(encoding='utf-8-sig').split("marks=read")[0],encoding='utf8')

