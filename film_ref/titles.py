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
    (201, 251, '萧友梅艺术馆', 'XIAO YOUMEI ARTS CENTER'),
    (251, 276, '逸仙堂', 'YIXIAN HALL'),
    (276, 326, '天象馆', 'PLANETARIUM'),
    (326, 376, '旧校门', 'HISTORIC GATE'),
    (376, 426, '十字桥', 'CROSS BRIDGE'),
    (426, 476, '教学区', 'ACADEMIC QUARTER'),
    (501, 551, '田径场', 'ATHLETICS FIELD'),
    (626, 676, '南门', 'SOUTH GATE'),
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
        im = _new(404, 125)
        d = ImageDraw.Draw(im)
        _txt(d, 18, 26, f'{idx:02}', SERIF, 16.5, GOLD, 1, .2)
        _gold_rule(d, 42, 26, 35)
        _txt(d, 89, 26, english, SERIF, 13, PAPER, 1.8, .15)
        _txt(d, 18, 76, name, BRUSH, 54, IVORY, 2, .4)
        dest = (49, 531)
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


# Annotation serial numbers follow the order of the landmark shots.
# Each anchor gives the edge of the text card nearest its landmark.
PINS = {
    '艺术馆': (1, 1022, 506, 'R'),
    '逸仙堂': (2, 535, 94, 'L'),
    '天象馆': (3, 878, 90, 'R'),
    '游泳池': (9, 384, 647, 'L'),
    '十字桥': (5, 924, 600, 'R'),
    '北区校舍': (10, 268, 202, 'L'),
    '田径场': (7, 1034, 181, 'R'),
}


@lru_cache(28)
def _card(name, scale):
    idx = PINS[name][0]
    im = _new(186+max(len(name)-3,0)*28, 67)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10*S, 11*S, im.width-10*S, 56*S), 5*S, fill='#050c1af8',
                        outline='#ad915f', width=2)
    _txt(d, 24, 33.5, f'{idx:02}', SERIF, 14, GOLD, 1)
    d.line((53*S, 26*S, 53*S, 41*S), GOLD, width=2)
    _txt(d, 65, 33.5, name, MING, 25, PAPER, 3.5, .3)
    return _scaled(_shadow(im), scale)


def _leader(im, scale, start, target, alpha, progress):
    x, y = start
    tx, ty = target
    dx = max(-abs(tx-x)*.7, min(abs(tx-x)*.7, (1 if tx>x else -1)*abs(ty-y)*1.16))
    corner = x + dx
    length1 = hypot(dx, ty-y)
    length2 = abs(tx - corner)
    travel = progress*(length1 + length2)
    if travel <= length1 and length1:
        path = [(x,y), (x+dx*travel/length1, y+(ty-y)*travel/length1)]
    else:
        path = [(x,y), (corner,ty), (corner+(travel-length1)*(1 if tx>corner else -1),ty)]
    # Snap the render tile to whole output pixels, not the moving point.
    # The title-card end then stays still while the other end follows the model.
    x0 = floor((min(x,tx)-14)*scale)
    y0 = floor((min(y,ty)-14)*scale)
    w = ceil((max(x,tx)+14)*scale)-x0
    h = ceil((max(y,ty)+14)*scale)-y0
    xx = x0/scale
    yy = y0/scale
    tmp = _new(w/scale, h/scale)
    d = ImageDraw.Draw(tmp)
    pp = [(round((a-xx)*S), round((b-yy)*S)) for a,b in path]
    d.line(pp, INK, width=13, joint='curve')
    d.line(pp, GOLD, width=6, joint='curve')
    for size, color in ((10.5,INK),(9.5,GOLD),(8,INK),(4.25,IVORY)):
        _dot(d, x-xx, y-yy, size, color)
    _place(im, _scaled(tmp, scale), (x0,y0), alpha)


def _map(im, f, scale, points):
    cards = []
    for name, (serial, x, y, side) in PINS.items():
        if name not in points:
            continue
        pt = tuple(float(v)/scale for v in points[name][:2])
        age = f - 551 - (serial-1)
        if age <= 0:
            continue
        _leader(im, scale, pt, (x,y), _ease(age/3), _ease(age/8))
        left = x-176-max(len(name)-3,0)*28 if side=='L' else x-10
        cards.append((name, (round(left*scale),round((y-33.5)*scale)), _ease((age-4)/6)))
    for name, pos, alpha in cards:
        _place(im, _card(name, scale), pos, alpha)


def overlay(f: int, w: int, h: int, points=None):
    """Return a PIL RGBA layer. Pass per-frame projected points in px for the map."""
    im = Image.new('RGBA', (w,h))
    s = w/1280
    if 31 <= f < 86:
        idx, t = 'open', _ease((f-30)/7) * _ease((86-f)/6)
    elif 551 <= f < 626:
        idx, t = 'map', _ease((f-550)/6)
        if points:
            _map(im, f, s, points)
    elif 676 <= f <= 752:
        idx, t = 'end', _ease((f-675)/11)
    else:
        for idx, (start, end, _, _) in enumerate(SCENES, 1):
            if start <= f < end:
                t = _ease((f-start+1)/5)*_ease((end-f)/3)
                break
        else:
            return im
    sprite, pos = _title(idx,s)
    _place(im, sprite, pos, t, (1-t)*s*(8 if idx!='end' else -6))
    return im
