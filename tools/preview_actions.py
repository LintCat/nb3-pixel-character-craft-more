"""Generate the six four-direction contact sheets and GIFs from catalog assets."""

import argparse
from functools import lru_cache
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from action_schema import CATALOG

ROOT = CATALOG.parents[2]
DIRS = ('SE','SW','NE','NW')
THEMES = {
    'combat': ('战斗', 'COMBAT', '#f9bc79', 16), 'hit': ('受击', 'REACTIONS', '#ff9b97', 16),
    'move': ('移动', 'MOVEMENT', '#83c6ff', 12), 'life': ('生活', 'DAILY LIFE', '#8cdeb6', 16),
    'social': ('互动', 'SOCIAL', '#d7b7ff', 12), 'mood': ('情绪', 'EMOTIONS', '#f5ce77', 8),
}


@lru_cache(maxsize=64)
def load(name):
    with Image.open(ROOT/name) as im:
        return im.convert('RGBA')


def sprite(action, row, f):
    rect = (64*f,64*row,64*f+64,64*row+64)
    if action.get('composite'):
        return load(action['composite']).crop(rect)
    tile = load(action['skeleton']).crop(rect)
    for prop in action.get('attachments',[]):
        tile.alpha_composite(load(prop['sheet']).crop(rect))
    pair = action.get('partner')
    if not pair:
        return tile
    direct = DIRS[row]
    other = load(pair['skeleton']).crop(rect)
    # Distinguish B in the review only. The shipped sheets are neutral.
    r,g,b,a = other.split()
    other = Image.merge('RGBA',(r.point(lambda n:n*.64), g.point(lambda n:n*.96),b.point(lambda n:n*1.12),a))
    dx,dy = pair['offsets'][direct][f]
    x,y = -round(dx/2), -round(dy/2)
    layers = [(tile,(x,y)),(other,(x+dx,y+dy))]
    out = Image.new('RGBA',(64,64))
    for layer,pos in layers[::-1] if pair['behind'][direct] else layers:
        out.alpha_composite(layer,pos)
    return out


def review(actions, path):
    image = Image.new('RGB',(12*64,4*256),'#111a26')
    d = ImageDraw.Draw(image)
    for j,act in enumerate(actions):
        for row in range(4):
            for i in range(act['frames']):
                pos = (64*i,256*j+64*row)
                x,y = pos
                d.rectangle((x,y,x+62,y+62),fill='#27384b' if row%2 else '#354559')
                tile = sprite(act,row,i)
                image.paste(tile,pos,tile)
    image.save(path)


def demo(category, actions, path, fontfile):
    label, english, accent, ticks = THEMES[category]
    num = list(THEMES).index(category)+1
    fps = actions[0]['fps']
    fonts = {sz:ImageFont.truetype(str(fontfile),sz) for sz in (15,17,19,20,27,38)}
    base = Image.new('RGB',(864,896),'#0f1824')
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((26,24,86,82),radius=12,fill=accent)
    d.text((56,51),f'{num:02}',font=fonts[27],fill='#121e2a',anchor='mm',stroke_width=1)
    d.text((106,49),label,font=fonts[38],fill='#f4f6fa',anchor='lm',stroke_width=1)
    d.text((208,56),english,font=fonts[19],fill=accent,anchor='lm')
    d.text((834,52),f'STUDIO 64    /    {fps} FPS',font=fonts[19],fill='#b7c7d8',anchor='rm')
    for col, direction in enumerate(DIRS):
        d.text((245+169*col,104),direction,font=fonts[17],fill='#a4bad2',anchor='mm')
    for j,act in enumerate(actions):
        top=124+185*j
        d.rounded_rectangle((22,top,842,top+176),radius=15,fill='#1b2a3b')
        d.text((42,top+53),act['label'],font=fonts[27],anchor='lm',fill='#f5f6fa',stroke_width=1)
        mode={'once':'单次','hold':'定格','loop':'循环'}[act['playback']]
        d.text((42,top+94),f"{act['frames']} 帧  ·  {mode}",font=fonts[17],anchor='lm',fill='#b9ccdf')
        d.line((157,top+23,157,top+153),fill='#344659')
        for col in range(4):
            x = 245+169*col
            d.ellipse((x-45,top+137,x+45,top+152),fill='#101d2b')
    footer = '蓝灰色为搭档 B' if category=='social' else ('鱼竿与喷壶为独立图层' if category=='life' else '每行一个动作，四列同步展示四个朝向')
    d.text((28,874),footer,font=fonts[15],fill='#a1b7cb',anchor='lm')
    d.text((834,874),'NB3    /    ACTION STUDIES',font=fonts[15],fill=accent,anchor='rm')
    frames=[]
    for tick in range(ticks):
        canvas = base.copy()
        d = ImageDraw.Draw(canvas)
        for j,act in enumerate(actions):
            top = 124+185*j
            n = act['frames']
            period = n if act['playback']=='loop' else (8 if ticks==16 and n<=6 else ticks)
            i = tick % period
            if i>=n:
                i = n-1 if act['playback']=='hold' else 0
            for k in range(n):
                x = 42+8*k
                d.rectangle((x,top+126,x+5,top+131),fill=accent if k==i else '#496079')
            for col in range(4):
                im = sprite(act,col,i).resize((192,192), Image.Resampling.NEAREST)
                canvas.paste(im,(245+169*col-96,top-6),im)
        frames.append(canvas)
    delays=[10*(round((i+1)*100/fps)-round(i*100/fps)) for i in range(ticks)]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=delays, loop=0, disposal=1, optimize=False)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--font',type=Path,default=Path('/system/fonts/NotoSansCJK-Regular.ttc'))
    ap.add_argument('--output',type=Path,default=ROOT/'scratch_qc'/'actions')
    ap.add_argument('--category',choices=THEMES)
    args = ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    catalog = json.loads(CATALOG.read_text(encoding='utf-8'))['actions']
    for key in ([args.category] if args.category else THEMES):
        actions = [a for a in catalog if a.get('category')==key]
        if len(actions)!=4:
            raise ValueError(f'Expected four actions in {key}')
        review(actions,args.output/f'{key}.png')
        demo(key,actions,args.output/f'{key}.gif',args.font)
        print('Rendered',key,flush=True)
