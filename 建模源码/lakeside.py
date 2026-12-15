# Shape embankments around the hard courts and buildings at the water line.
show(full,(-161,-182,0),(.277,1,-1.44),318)
for name in ['南区 · 水岸','逸仙湖']:
    ob=next(o for o in land.objects if o.name==name)
    tr=ob.matrix_world.copy()
    for v in ob.data.vertices:
        x,y,z=tr @ v.co
        if name.startswith('南区'):
            left=-186.7-19*max(0,min(1,(-y-281)/18))
            right=-157.95+9.9*max(0,min(1,(y+247)/20))
            if x>right-4:x=right-4+4*(1-exp(-(x-right+4)/9))
            if x<left+4:x=left+4-4*(1-exp(-(left+4-x)/8))
        else:
            if 47<y<89 and x>-223:
                x=x-min(1,(y-47)/9,(89-y)/11)*((x+223)-5.41*(1-exp(-(x+223)/6)))
        v.co=tr.inverted() @ Vector((x,y,z))
    ob.data.update()
M=Mesh()
M.slab(rr(-142.08,-261,30.54,34.55,1.05),-.079,.092,walk)
for s in [-1,1]:
    M.box(-142.08+s*14.316,-261,.136,.119,32.49,1.78,deep)
    for y in seq(-276.87,-245.14,8):M.col(-142.08+s*14.316,y,.121,.107,2.761,white,6)
M.put('南区 · 球场护栏与步道',sports)
M=Mesh()
for x,y,rx,ry in [(-151.81,-166,19.67,28.817)]:
    M.slab(oval(0,0,rx,ry,60),-.12,.51,stone)
    M.slab(oval(0,0,rx-.318,ry-.318,60),.382,.071,walk)
    for t in seq(-1.29,1.29,11):
        M.col(rx*cos(t)*.98,ry*sin(t)*.98,.411,.104,1.26,white,6)
    for h in [1.318,1.673]:
        M.tube([(rx*cos(t)*.98,ry*sin(t)*.98,h) for t in seq(-1.29,1.29,48)],.086,white,5)
    M.put('湖畔 · 临水平台',near,(x,y,0),radians(18))
M=Mesh()
M.slab(strip2d([(-333,86),(-323,95),(-311,95),(-306,95)],3.24),.031,.153,walk)
M.slab(strip2d([(-254,334),(-253,314),(-275,307)],3.13),.041,.146,walk)
M.slab(strip2d([(63,204),(78,200),(90,181),(67,154),(58,131),(46,121),(41,95)],3.24),.042,.146,walk)
M.slab(strip2d([(-119,-339),(-82,-349),(-50,-347)],3.61),.037,.188,walk)
M.put('校道 · 园路衔接',land)
for y in seq(-282,-126,14):plant(2.42,y,7.88,4)
for y in seq(-195,-125,7):plant(-132.8,y,5.29,1)
for y in seq(-271,-251,3):plant(-159.157,y,4.52,1)
# Frame both tips with a margin for future landscape additions.
wide.location+=Vector((12.15,-22.73,0))
wide.data.ortho_scale=1117
plan.data.ortho_scale=1393
