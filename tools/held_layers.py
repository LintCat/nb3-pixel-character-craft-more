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
    tips = ([(54,17),(46,11),(28,9),(59,8),(60,23),(55,40),(55,25),(54,17)] if north else
            [(48,22),(17,11),(12,10),(43,6),(60,30),(55,49),(55,39),(48,23)])
    tip = tips[f]
    shard(d,hand,tip)
    if f in (3,4,5):
        a,b = ((193,302),(219,380),(296,426))[f-3]
        if north: a,b=a-19,b-24
        arc(fx,32,29,28,24,a,b,6,'#5077e1','#6fe6ff')
        arc(fx,32,29,26,22,a+22,b-4,3,'#6be8ff','#eeffff')
        fx.sparkle(*[(21,8),(53,14),(56,36)][f-3],'#8dfbff')
    elif f in (2,6):
        for x,y in ((15,15),(22,9),(52,33)) if f==2 else ((57,40),(51,48),(54,28)):
            fx.sparkle(x,y,'#7afaff')
    return tip


def sweep(d,fx,f,north,hand):
    # A shallow ribbon on the isometric plane. Rear views reveal its far rim.
    tips = ([(54,17),(54,36),(59,33),(61,24),(48,18),(23,20),(51,22),(54,17)] if north else
            [(48,22),(10,27),(4,31),(18,40),(57,37),(60,30),(54,27),(48,22)])
    tip=tips[f]
    shard(d,hand,tip)
    if f in (3,4,5):
        start,end=((182,105),(174,9),(81,-22))[f-3]
        cy=32
        if north:
            start,end=start+180,end+180
            cy=28
        arc(fx,32,cy,29,9,start,end,4.2,'#3974dc','#4fe9ff')
        arc(fx,32,cy,27,7,start-8,end,2.6,'#63f4fd','#efffff')
        x,y=tip
        fx.sparkle(min(60,x),y+(-2 if north else 2),'#bdfaff')
    elif f==6:
        for x,y in ((13,23),(24,19),(31,20)) if north else ((46,37),(55,35),(58,30)):
            fx.sparkle(x,y,'#80ecff')
    return tip


# The two projected views are foreshortened differently. Coordinates are in
# virtual card pixels; ground/crop/stump contacts also drive the review scenery.
ENDS = {
    'hoe': (
        [(49,30),(44,20),(39,13),(51,25),(52,50),(48,51),(47,44),(49,34)],
        [(46,19),(45,16),(41,10),(48,17),(50,38),(47,40),(46,34),(46,23)]),
    'axe': (
        [(46,23),(42,19),(35,12),(48,17),(54,34),(53,36),(49,33),(47,25)],
        [(45,20),(44,15),(39,10),(47,13),(52,25),(52,26),(47,23),(45,20)]),
    'sickle': (
        [(40,32),(33,32),(34,39),(44,45),(50,47),(50,49),(46,44),(41,36)],
        [(48,27),(46,27),(51,31),(55,34),(55,37),(49,39),(49,35),(49,29)]),
}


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
        mark=farm(item,fx,kind,f,north,hands[0])
    elif kind=='pack':
        mark=backpack(item,fx,f,north,hands)
    elif kind=='map':
        mark=map_sheet(item,fx,f,north,hands)
    else:
        raise ValueError(kind)
    track['propPoint'] = [round(v) for v in mark]
    piece=item.tile()
    rear = (not north if kind=='pack' and f<2 else north)
    if kind=='aura' and f in (1,2): rear=not north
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
    if kind=='sweep' and north:
        # Cut the far rim out of the body silhouette. Keep FX independently switchable.
        effect.paste((0,0,0,0),mask=body.getchannel('A'))
    return {'back':piece if rear else empty,'sheet':empty if rear else piece,'effect':effect}
