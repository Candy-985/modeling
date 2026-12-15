"""纪中 · 翠亨校本部。30 fps, full-frame straight-alpha RGBA, PIL.

Map point coordinates are supplied in output pixels each frame. The script
uses local Windows fonts, no network calls or installation on the render host.
"""
from functools import lru_cache
from math import ceil, floor, hypot
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 4
IVORY = '#fff9dc'
GOLD = '#f8d58a'
PAPER = '#fffcec'
INK = '#070e20'
BRUSH = 'STXINGKA.TTF'
SERIF = 'times.ttf'
MING = 'STZHONGS.TTF'
SCHOOL = '中山纪念中学'
ENGLISH = 'SUN YAT-SEN MEMORIAL SECONDARY SCHOOL'
SCENES = (
 (108,161,'校园牌坊','CAMPUS ARCHWAY'),
 (176,231,'逸仙堂','YIXIAN HALL'),
 (244,294,'文昌阁','WENCHANG PAVILION'),
 (299,335,'东区','EAST CAMPUS'),
 (348,396,'哲生广场','ZHESHENG SQUARE'),
 (401,435,'心境湖','XINJING LAKE'),
 (439,492,'学生公寓','RESIDENCE HALLS'),
 (495,532,'逸仙湖','YIXIAN LAKE'),
 (534,581,'庆龄广场','QINGLING SQUARE'),
 (588,640,'综合教学楼','ACADEMIC COMPLEX'),
 (652,687,'南区学堂','SOUTH CAMPUS'),
 (690,752,'状元桥','ZHUANGYUAN BRIDGE'),
 (758,819,'萧友梅艺术馆','XIAO YOUMEI ARTS CENTER'),
 (842,947,'田径场','ATHLETICS FIELD'),
 (954,1041,'天象馆','PLANETARIUM'),
 (1082,1137,'南门','SOUTH GATE'),
 (1174,1253,'纪中人','JIZHONG COMMUNITY'),
 (1283,1392,'校训碑','SCHOOL MOTTO'),
 (1416,1465,'中山广场','ZHONGSHAN SQUARE'),
)
@lru_cache(None)
def _font(face, px):
    return ImageFont.truetype(face, int(round(px*S)))


def _new(w, h):
    return Image.new('RGBA', (round(S*w), round(S*h)))


def _txt(d, x, y, name, face, px, color, track=0, bold=0, fit=0):
    """Vertically center each line on its ink, not on the nominal em."""
    f = _font(face, px)
    bbs = [f.getbbox(c) for c in name]
    asc = min(b[1] for b in bbs)
    desc = max(b[3] for b in bbs)
    pos = x*S - bbs[0][0]
    top = y*S - (asc+desc)/2
    if fit and len(name)>1:
        extent = sum(f.getlength(c) for c in name[:-1]) + bbs[-1][2] - bbs[0][0]
        track = (fit - extent/S)/(len(name)-1)
    for c in name:
        d.text((round(pos), round(top)), c, color, font=f, stroke_width=round(bold*S))
        pos += f.getlength(c) + track*S
    return pos/S-track


def _gold_rule(d, x, y, length):
    d.line((x*S, y*S, (x+length)*S, y*S), GOLD, width=S)
    _dot(d, x+length, y, 1.5, GOLD)


def _dot(d, x, y, r, color):
    d.ellipse(tuple(round(k*S) for k in (x-r, y-r, x+r, y+r)), fill=color)


def _shadow(im):
    a = im.getchannel('A')
    canvas = Image.new('RGBA', im.size)
    for blur, drop, opacity in ((5, 2, .88), (1.25, 1.5, .86)):
        layer = Image.new('RGBA', im.size, '#010514')
        layer.putalpha(a.filter(ImageFilter.GaussianBlur(blur*S)).point(
            lambda v: v*opacity))
        canvas.alpha_composite(layer, (0, round(drop*S)))
    canvas.alpha_composite(im)
    return canvas


def _scaled(im, scale):
    target = tuple(round(i*scale/S) for i in im.size)
    return im.resize(target, Image.Resampling.LANCZOS)


@lru_cache(40)
def _title(idx, scale):
    if idx == 'open':
        im = _new(470, 154)
        d = ImageDraw.Draw(im)
        _txt(d, 18, 48, SCHOOL, BRUSH, 67, IVORY, 0, .4)
        _gold_rule(d, 18, 114, 52)
        _txt(d, 86, 114, '翠亨校本部', MING, 18, GOLD, 3)
        _txt(d, 218, 114, 'CUIHENG CAMPUS', SERIF, 13, PAPER, 1.7, .1)
        dest = (51, 499)
    elif idx == 'map':
        im = _new(355, 133)
        d = ImageDraw.Draw(im)
        _txt(d, 18, 50, '翠亨校本部', BRUSH, 51, IVORY, 3.5, .4)
        _gold_rule(d, 18, 99, 36)
        _txt(d, 67, 99, 'CUIHENG CAMPUS', SERIF, 13, GOLD, 2)
        dest = (50, 26)
    elif idx == 'spirit':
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
    elif idx == 'end':
        im = _new(560, 157)
        d = ImageDraw.Draw(im)
        _txt(d, 18, 54, SCHOOL, BRUSH, 77, IVORY, bold=.45, fit=475)
        d.rounded_rectangle((506*S, 24*S, 537*S, 83*S), radius=2*S,
                            fill='#9f241a', outline='#f3b26c', width=2)
        d.rounded_rectangle((508*S, 26*S, 535*S, 81*S), radius=S,
                            outline='#f0aa6a', width=2)
        _txt(d, 512.5, 42, '纪', BRUSH, 21, IVORY, bold=.6)
        _txt(d, 513.5, 65, '中', BRUSH, 21, IVORY, bold=.6)
        d.line((19*S, 107*S, 537*S, 107*S), '#e2c283aa', width=2)
        _txt(d, 21, 127, ENGLISH, SERIF, 15, PAPER, fit=514)
        dest = (360, 26)
    else:
        _, _, name, english = SCENES[idx-1]
        im = _new(490, 144)
        d = ImageDraw.Draw(im)
        _txt(d, 18, 26, f'{idx:02}', SERIF, 16.5, GOLD, 1, .2)
        _gold_rule(d, 42, 26, 35)
        _txt(d, 89, 26, english, SERIF, 13, PAPER, 1.8, .15)
        _txt(d, 18, 76, name, BRUSH, 54, IVORY, 2, .4)
        dest = (49, 531)
        if name=='校训碑':
            _txt(d,205,63,'祖国高于一切',MING,20,GOLD,2)
            _txt(d,205,93,'才华贡献人类',MING,20,PAPER,2)
    return _scaled(_shadow(im), scale), tuple(round(k*scale) for k in dest)


def _place(out, sprite, pos, alpha, y_offset=0):
    if alpha <= 0:
        return
    if alpha < 1:
        sprite = sprite.copy()
        sprite.putalpha(sprite.getchannel('A').point(lambda v: v*alpha))
    out.alpha_composite(sprite, (pos[0], pos[1]+round(y_offset)))


def _ease(x):
    t = max(0, min(1, x))
    return t*t*(3-2*t)


def overlay(f: int, w: int, h: int, points=None):
    """Return a PIL RGBA layer. Pass per-frame projected points in px for the map."""
    im = Image.new('RGBA', (w,h))
    s = w/1280
    if 1780<=f<=1952:
        idx,t='spirit',_ease((f-1780)/27)
    elif 1474<=f<=1580:
        idx,t='end',_ease((f-1473)/16)*_ease((1580-f)/23)
    else:
        for idx, (start, end, _, _) in enumerate(SCENES, 1):
            if start <= f < end:
                t = _ease((f-start+1)/5)*_ease((end-f)/4)
                break
        else:
            return im
    sprite, pos = _title(idx,s)
    _place(im, sprite, pos, t, (1-t)*s*(8 if idx!='end' else -6))
    return im
