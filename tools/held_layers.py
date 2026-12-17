"""Pixel props in screen space. Slots are 64×64; work on a padded canvas to catch overflow."""

import math

from PIL import Image, ImageDraw, ImageChops

LABELS = dict(aura='星光刃', sweep='星光刃', hoe='锄头', sickle='镰刀', axe='伐木斧', pack='背包', map='地图')
INK = '#171824'
GOLD = '#ffd276'
PAD = 32


class Pixels:
    def __init__(self):
        self.im = Image.new('RGBA',(128,128))
        self.d = ImageDraw.Draw(self.im)

    def pts(self,points):
        return [(PAD+round(x),PAD+round(y)) for x,y in points]

    def line(self,points,c,w=1):
        self.d.line(self.pts(points),fill=c,width=w,joint='curve')

    def poly(self,points,c,edge=INK):
        self.d.polygon(self.pts(points),fill=c,outline=edge)

    def box(self,x,y,w,h,c,edge=None):
        self.d.rectangle(self.pts([(x,y),(x+w-1,y+h-1)]),fill=c,outline=edge)

    def sparkle(self,x,y,c):
        self.line([(x-1,y),(x+1,y)],c)
        self.line([(x,y-1),(x,y+1)],c)
        self.box(x,y,1,1,'#ffffef')

    def tile(self):
        b = self.im.getbbox()
        if b and (min(b[:2])<=PAD or max(b[2:])>=PAD+64):
            raise ValueError(f'layer touches tile boundary: {tuple(v-PAD for v in b)}')
        return self.im.crop((PAD,PAD,PAD+64,PAD+64))


def basis(start,end):
    x,y = end
    length = math.dist(start,end)
    dx,dy = (x-start[0])/length,(y-start[1])/length
    return lambda u,v:(x+dx*u-dy*v,y+dy*u+dx*v)


def arc(d,cx,cy,rx,ry,start,end,width,outer,inner):
    """Tapered graphic crescent, deliberately not a motion trace of a rigid object."""
    rim,inside = [],[]
    for i in range(27):
        t=i/26
        a=math.radians(start+(end-start)*t)
        w=width*math.sin(math.pi*t)**.8
        rim.append((cx+rx*math.cos(a),cy+ry*math.sin(a)))
        inside.append((cx+(rx-w)*math.cos(a),cy+(ry-w)*math.sin(a)))
    d.poly(rim+inside[::-1],outer,None)
    d.line(rim[2:-2],inner,2)


def shard(d,hand,tip):
    # Share the crystal silhouette and star seal across both magical effects.
    at = basis(hand,tip)
    size = math.dist(hand,tip)
    d.poly([hand,at(-size+3,-3),at(-6,-2),tip,at(-5,2),at(-size+4,3)],'#3dc0e7','#263865')
    d.line([at(-size+2,0),at(-8,1),tip],'#cfffff',2)
    d.line([at(-size+4,-2),at(-6,-1)],'#48ffff')
    x,y=at(-size+4,0)
    d.poly([(x-4,y),(x-1,y-1),(x,y-4),(x+1,y-1),(x+4,y),(x+1,y+1),(x,y+4),(x-1,y+1)],GOLD,'#8c5a78')
    d.sparkle(x,y,'#fff7a1')


def starlight(d,fx,f,north,hand):
    tips = ([(56,17),(43,9),(34,4),(56,5),(61,36),(52,49),(58,33),(56,17)] if north else
            [(48,21),(15,5),(3,5),(48,5),(61,49),(53,61),(57,44),(48,21)])
    tip = tips[f]
    shard(d,hand,tip)
    if f in (3,4,5):
        a,b = ((202,309),(249,397),(343,420))[f-3]
        cy,ry=(27,24) if north else (32,29)
        arc(fx,33,cy,28,ry,a,b,6,'#5077e1','#6fe6ff')
        arc(fx,33,cy,26,ry-2,a+15,b-4,3,'#6be8ff','#eeffff')
        fx.sparkle(*[(21,7),(56,14),(58,cy+12)][f-3],'#8dfbff')
    elif f in (2,6):
        fades = ((54,44),(49,49)) if north else ((57,53),(50,59))
        peaks = ((30,7),(39,12)) if north else ((8,15),(17,6))
        for x,y in peaks if f==2 else fades:
            fx.sparkle(x,y,'#7afaff')
    return tip


def sweep(d,fx,f,north,hand):
    # A shallow ribbon on the isometric plane. Rear views reveal its far rim.
    tips = ([(56,17),(57,34),(46,46),(61,27),(55,11),(23,16),(53,17),(56,17)] if north else
            [(48,21),(5,28),(3,16),(10,42),(61,38),(61,22),(58,27),(48,21)])
    tip=tips[f]
    shard(d,hand,tip)
    if f in (3,4,5):
        start,end=((182,105),(174,9),(81,-22))[f-3]
        cy=33
        if north:
            start,end=start+180,end+180
            cy=22
        arc(fx,32,cy,29,9,start,end,4.2,'#3974dc','#4fe9ff')
        arc(fx,32,cy,27,7,start-8,end,2.6,'#63f4fd','#efffff')
        x,y=tip
        fx.sparkle(min(60,x),y+(-2 if north else 2),'#bdfaff')
    elif f==6:
        for x,y in ((13,23),(24,19),(31,20)) if north else ((46,37),(55,35),(58,30)):
            fx.sparkle(x,y,'#80ecff')
    return tip


# Projected key poses: the two grips and the drawing share one axis, even
# during foreshortening. North reverses which arm is nearest the camera.
BASES = {
    'hoe': (
        [(31,35),(32,29),(33,23),(39,27),(41,42),(37,41),(31,37),(31,35)],
        [(33,30),(31,28),(30,26),(37,26),(40,34),(37,34),(34,32),(33,30)]),
    'axe': (
        [(31,34),(32,26),(28,26),(37,25),(42,34),(42,35),(34,34),(31,34)],
        [(33,29),(30,27),(28,28),(34,26),(41,27),(41,28),(35,30),(33,29)]),
}
ENDS = {
    'hoe': (
        [(52,30),(45,12),(36,5),(56,15),(56,52),(49,52),(50,45),(52,30)],
        [(51,20),(42,11),(36,7),(54,14),(56,38),(50,39),(49,32),(51,20)]),
    'axe': (
        [(49,26),(41,10),(11,13),(49,10),(55,33),(55,33),(50,32),(49,26)],
        [(50,20),(38,10),(13,14),(46,10),(54,23),(54,23),(50,25),(50,20)]),
    'sickle': (
        [(42,34),(8,35),(11,43),(43,57),(55,53),(57,45),(52,35),(42,34)],
        [(50,30),(45,41),(44,46),(55,40),(56,36),(57,30),(50,26),(50,30)]),
}


def farm_grips(kind,f,view):
    if kind not in BASES:
        return None
    north = view=='NE'
    base,tip = BASES[kind][north][f], ENDS[kind][north][f]
    along = 6/math.dist(base,tip)
    second = tuple(round(a+(b-a)*along) for a,b in zip(base,tip))
    return {'l':base,'r':second} if north else {'r':base,'l':second}


def farm(d,fx,kind,f,north,hand):
    tip=ENDS[kind][north][f]
    at=basis(hand,tip)
    grip=at(-math.dist(hand,tip)-3,0)
    d.line([grip,tip],INK,4)
    d.line([grip,tip],'#945336',2)
    d.line([grip,tip],'#edb46d')
    d.line([at(-3,0),tip],'#85c6ce',2)
    def shape(uv,c,edge=INK):
        d.poly([at(*p) for p in uv],c,edge)
    if kind=='hoe':
        shape([(-2,-2),(2,-2),(3,5),(-3,6)],'#7992ad')
        d.line([at(-2,5),at(2,4)],'#d7f2fa',2)
        d.line([at(-1,-1),at(1,-1)],GOLD)
    elif kind=='axe':
        shape([(-3,-3),(2,-3),(3,0),(6,4),(4,7),(-4,6),(-2,1)],'#6c819f')
        shape([(1,1),(5,4),(4,6),(-3,5)],'#b3dbea',None)
        d.line([at(-3,5),at(3,6),at(5,4)],'#eef7ff')
        d.line([at(-2,-1),at(1,-1)],GOLD,2)
    else:
        # Curved silver crescent with a hollow centre and a wrapped gold grip.
        shape([(-2,1),(2,0),(5,-3),(5,-7),(2,-10),(-4,-10),(0,-8),(2,-6),(1,-3),(-2,-1)],'#b9d9da')
        d.line([at(2,-1),at(4,-4),at(4,-7),at(2,-9),at(-1,-9)],'#f2ffff')
        d.line([at(-2,0),at(-1,0)],GOLD,2)
    # A short, tapered smear bridges only the widely spaced drawings. Keep it
    # on the optional layer, so neither the shaft nor the hand is duplicated.
    if f in (3,4):
        if kind=='sickle':
            angles = ((115,54),(70,16)) if north else ((156,77),(103,35))
            arc(fx,35,35 if north else 47,24,10,*angles[f-3],1.5,'#b69545','#ffe6a3')
        else:
            angles = ((213,305),(311,363)) if kind=='axe' else ((272,322),(336,409))
            arc(fx,32,26 if north else 31,25 if kind=='axe' else 29,23 if north else 27,
                *angles[f-3],1.5,'#82a6b0','#daeff3')
    if f in (4,5,6):
        k=f-4
        x,y=ENDS[kind][north][4]
        if kind=='hoe':
            y+=4
        for j,(dx,dy) in enumerate(((-4,-5),(1,-9),(4,-6),(5,-2),(-6,-2))):
            px,py=x+dx*(k+1)*.42,y+dy+(k-1)**2*3
            if kind=='sickle':
                fx.line([(px-2,py+1),(px,py-1)],'#f4c447' if j%2 else '#96d956',2)
            else:
                fx.box(px-1,py,2,2,('#c78143','#875134','#ffcb85')[j%3])
                fx.box(px-1,py,1,1,'#ffec94')
        if kind=='axe' and f==4: fx.sparkle(x+1,y-1,'#ffea95')
    return tip


def backpack(d,fx,f,north,hands):
    # Start on the back, swing around the shoulder, then lift the lid in place.
    x,y=([(26,27),(28,28),(36,35),(40,33),(41,32),(41,32),(41,32),(41,32)] if north else
         [(25,26),(22,28),(22,35),(36,38),(40,37),(40,37),(40,37),(40,37)])[f]
    def box(u,v,w,h,color,edge=None):d.box(x+u,y+v,w,h,color,edge)
    def poly(points,color):d.poly([(x+u,y+v) for u,v in points],color)
    box(-3,-9,7,5,'#ba713e',INK);box(-1,-7,3,2,'#282335')
    box(-8,-1,17,8,'#914a38',INK)
    poly([(-6,-6),(5,-6),(7,-3),(7,6),(5,8),(-5,8),(-7,6),(-7,-3)],'#934a31')
    box(-5,-3,11,10,'#c97844');box(-5,4,11,2,'#a05a35')
    box(-4,2,9,5,'#ffb358',INK);box(-3,4,7,2,'#d5883c');box(-1,3,2,1,'#fff0b5')
    if f<5:
        poly([(-7,-4),(-5,-7),(5,-7),(7,-4),(5,0),(-5,0)],'#f8ad50')
        box(-5,-5,9,1,'#ffda81');box(-1,-3,3,6,'#794331',INK);box(-1,-1,3,2,GOLD)
    else:
        top=(-9,-13,-12)[f-5]
        poly([(-6,-5),(-6,top+1),(-4,top),(5,top),(7,top+2),(6,-5)],'#d48543')
        box(-4,top+2,9,2,'#ffbd66');box(-6,-6,13,6,'#522e3c',INK)
        box(-5,-1,11,1,'#ffc96d')
        if f>=6:
            box(-4,-6,4,5,'#48b4a8',INK);box(-3,-7,2,2,'#ffe899')
            box(1,-5,4,4,'#e5846a',INK);box(2,-6,2,2,'#fff1ba')
            fx.sparkle(x+6,y+top-1 if f==6 else y-9,'#ffdd69')
    return (x,y)


def map_sheet(d,fx,f,north,hands):
    a,b=hands
    if f<3:
        x,y=a
        d.box(x-2,y-5,5,12,'#dfaf63',INK)
        d.box(x-1,y-4,2,10,'#fff1ac');d.box(x-2,y-1,5,3,'#d35243',INK)
        return a
    start,end=sorted(hands)
    x0,y0=start; x1,y1=end
    width=x1-x0+3
    def pt(u,v):
        return (x0-1+u,y0+(y1-y0)*u/width+v)
    half=4 if f==3 else 6
    for j,color in enumerate(('#edb96a','#fff0a9','#e9b875','#ffdc8c')):
        u=width*j/4;v=width*(j+1)/4; dy=j%2
        d.poly([pt(u,-half+dy),pt(v,-half+1-dy),pt(v,half+1-dy),pt(u,half+dy)],color,'#764639')
    if f>=4:
        d.line([pt(width*.25,-4),pt(width*.36,-1),pt(width*.21,2),pt(width*.34,5)],'#499ea9',2)
        d.line([pt(width*.41,3),pt(width*.55,1),pt(width*.7,2)],'#a76d46')
        d.line([pt(width*.65,-3),pt(width*.85,0)],'#b7383d',2)
        d.line([pt(width*.85,-3),pt(width*.65,0)],'#b7383d',2)
        if f==6: fx.sparkle(*pt(width*.78,-6),'#fff496')
    return pt(width/2,0)


def draw_layers(kind,f,view,track,body):
    north=view=='NE'
    item,fx=Pixels(),Pixels()
    hands=(track['right'],track['left'])
    if kind=='aura':
        mark=starlight(item,fx,f,north,hands[0])
    elif kind=='sweep':
        mark=sweep(item,fx,f,north,hands[0])
    elif kind in ENDS:
        mark=farm(item,fx,kind,f,north,hands[1 if north and kind in BASES else 0])
    elif kind=='pack':
        mark=backpack(item,fx,f,north,hands)
    elif kind=='map':
        mark=map_sheet(item,fx,f,north,hands)
    else:
        raise ValueError(kind)
    track['propPoint'] = [round(v) for v in mark]
    piece=item.tile()
    rear = (not north if kind=='pack' and f<2 else north)
    if kind=='aura' and f in (1,2): rear=True
    if north and kind in ('sweep','sickle') and f in (1,2): rear=False
    if kind=='pack' and f==2: rear=False
    # Let the underlying character's original hand pixels show through. No
    # fixed-colour painted fingers: the same layers work after restyling.
    if not rear:
        mask=Image.new('L',piece.size)
        pen=ImageDraw.Draw(mask)
        for x,y in hands[:1 if kind in ('aura','sweep','sickle') else 2]:
            pen.ellipse((x-1,y-1,x+1,y+1),fill=255)
        piece.paste((0,0,0,0),mask=ImageChops.multiply(mask,body.getchannel('A')))
    empty=Image.new('RGBA',piece.size)
    effect=fx.tile()
    if kind in ('sweep','aura','hoe','axe','sickle') and north:
        # Cut the far rim out of the body silhouette. Keep FX independently switchable.
        effect.paste((0,0,0,0),mask=body.getchannel('A'))
    return {'back':piece if rear else empty,'sheet':empty if rear else piece,'effect':effect}
