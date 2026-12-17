"""Build and validate indexed multi-frame actions without rewriting legacy assets."""

import json
import math
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps

from action_poses import CLIPS
from action_rig import PIVOT, prop_frame, render
from action_schema import CATALOG, CELL, action_layout
from held_layers import LABELS, draw_layers, farm_grips

ROOT = CATALOG.parents[2]
BASE = 'mannequins/actions'
ROWS = ('SE', 'SW', 'NE', 'NW')
CATEGORIES = ('combat', 'hit', 'move', 'life', 'social', 'mood', 'held')


def resources(name):
    return {'skeleton': f'{BASE}/{name}_skeleton.png',
            'ref2CardSE': f'{BASE}/cards/ref2_{name}.png',
            'ref2CardNE': f'{BASE}/cards/ref2_{name}_NE.png'}


def describe(name, clip):
    n = len(clip.poses)
    cols, rows, *_ = action_layout(n)
    if clip.category not in CATEGORIES or any(not 1 <= f <= n for f, _ in clip.events):
        raise ValueError(f'{name}: invalid category or event')
    mode = {'uni_sit':'sit','uni_death':'lie','uni_knockdown':'lie'}.get(name,'stand')
    entry = dict(id=name, label=clip.label, enLabel=clip.english, cat=clip.category,
                 category=clip.category, heightMode=mode, dirs=4, propScope='none',
                 frames=n, fps=10 if clip.category in CATEGORIES[:3] else 6,
                 playback=clip.playback, layout=f'{cols}x{rows}', pivot=list(PIVOT),
                 events=[dict(frame=f,name=e) for f,e in clip.events], **resources(name),
                 meta=f'{BASE}/meta/{name}.json')
    if clip.category == 'held':
        entry['fps'] = 6 if clip.prop in ('pack','map') else 10
        entry['composite'] = f'{BASE}/composites/{name}.png'
        prefix = f'{BASE}/layers/{name}'
        entry['attachments'] = [dict(kind=clip.prop, label=LABELS[clip.prop],
            hand='right' if clip.prop in ('aura','sweep','sickle') else 'both',
            back=prefix+'_back.png', sheet=prefix+'_front.png', effect=prefix+'_fx.png')]
    elif clip.prop:
        entry['attachments'] = [dict(kind=clip.prop, hand='right', sheet=f'{BASE}/layers/{name}_{clip.prop}.png')]
    if clip.partner:
        if len(clip.partner) != n:
            raise ValueError(f'{name}: unequal partner track lengths')
        contacts = [dict(frame=f,a='right',b='left') for f,event in clip.events if event=='contact']
        entry['partner'] = dict(**resources(name+'_B'), contacts=contacts, offsets={}, behind={})
    return entry


def mirror(track):
    def flip(xy):
        return [CELL-1-xy[0],xy[1]]
    return {k: [flip(q) for q in v] if k=='ankles' else flip(v) for k,v in track.items()}


def build_role(entry, poses, assets, out, partner=False):
    n = len(poses)
    cols, rows, gw, gh, scale = action_layout(n)
    row_h = gh // rows
    sheet = Image.new('RGBA', (CELL*n, CELL*4))
    tracks = {v:[] for v in ROWS}
    layer = None
    held = entry['category']=='held'
    if held:
        prop = entry['attachments'][0]
        layers = {k:Image.new('RGBA',sheet.size) for k in ('back','sheet','effect')}
        out.update({prop[k]:v for k,v in layers.items()})
    elif 'attachments' in entry and not partner:
        prop = entry['attachments'][0]
        layer = Image.new('RGBA', sheet.size)
        out[prop['sheet']] = layer
    out[assets['skeleton']] = sheet
    for row in (0,2):
        view, other = ROWS[row:row+2]
        card = Image.new('RGB', (gw,gh), '#ff00ff')
        for i,pose in enumerate(poses):
            try:
                # Lean cheek to cheek on the camera's open side, so one face
                # never disappears behind the other in the front projection.
                if entry['id']=='uni_hug' and view=='SE':
                    pose = replace(pose, cheek=-pose.cheek)
                if held and view=='NE' and prop['kind']=='map':
                    # Hold the scroll to the visible side rather than directly
                    # behind the head in the two rear projections.
                    r,l=pose.right,pose.left
                    pose=replace(pose, twist=24, cheek=1,
                                 right=(r[0]+3,r[1]-1,r[2]+3),
                                 left=(l[0]-4,l[1]-1,l[2]+2))
                grips = None
                if held and prop['kind'] not in ('pack','map'):
                    if view=='NE':
                        # Stage the advancing foot on the open side in both views.
                        pose = replace(pose, rf=pose.lf, lf=pose.rf)
                    grips = farm_grips(prop['kind'], i, view)
                image, track = render(pose,view,partner,grips=grips)
                if entry['id']=='uni_sit':
                    # Static seat plane under the final pelvis, never follows the actor.
                    track['seat'] = [27,41] if view=='SE' else [27,45]
                if held:
                    tiles = draw_layers(prop['kind'],i,view,track,image)
                    for key,tile in tiles.items():
                        layers[key].paste(tile,(i*CELL,row*CELL))
                        layers[key].paste(ImageOps.mirror(tile),(i*CELL,(row+1)*CELL))
                elif layer is not None:
                    item = prop_frame(prop['kind'],pose.prop,track[prop['hand']],view)
                    layer.paste(item, (i*CELL,row*CELL))
                    layer.paste(ImageOps.mirror(item), (i*CELL,(row+1)*CELL))
            except ValueError as exc:
                raise ValueError(f"{entry['id']} {'B' if partner else 'A'} {view} F{i+1}: {exc}") from exc
            tracks[view].append(track)
            tracks[other].append(mirror(track))
            sheet.paste(image, (i*CELL,row*CELL))
            sheet.paste(ImageOps.mirror(image), (i*CELL,(row+1)*CELL))
            card.paste(image, (i%cols*CELL, i//cols*row_h + (row_h-CELL)//2), image)
        out[assets['ref2Card'+view]] = card.resize((gw*scale,gh*scale),Image.Resampling.NEAREST)
    if held:
        composite = layers['back'].copy()
        for im in (sheet, layers['sheet'], layers['effect']):
            composite.alpha_composite(im)
        out[entry['composite']] = composite
    return tracks


def build_clip(name):
    clip = CLIPS[name]
    entry = describe(name,clip)
    out = {}
    tracks = build_role(entry,clip.poses,entry,out)
    meta = dict(entry, tracks=tracks, cell=CELL, rowOrder=ROWS, frameBase=1)
    if clip.partner:
        info = entry['partner']
        second = build_role(entry,clip.partner,info,out,partner=True)
        meta['partnerTracks'] = second
        for view in ROWS:
            north = view.startswith('N')
            info['behind'][view] = north
            # One common world-space separation for both actors. Do not align
            # the sprites to their moving hands, which would slide their feet.
            dx, dy = (16,7) if name=='uni_hold_hands' else (10,4)
            off = [-dx if view.endswith('W') else dx, -dy if north else dy]
            info['offsets'][view] = [off]*len(clip.poses)
            for event in info['contacts']:
                f = event['frame']-1
                a = tracks[view][f][event['a']]
                b = second[view][f][event['b']]
                error = math.dist(a, (b[0]+off[0], b[1]+off[1]))
                if error > 2:
                    raise ValueError(f'{name} {view} F{f+1}: hands {error:.1f}px apart')
    out[entry['meta']] = meta
    return entry,out


def encoded(data):
    return (json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode()


def paths(action):
    for obj in (action, action.get('partner',{})):
        for key in ('skeleton','ref2CardSE','ref2CardNE','meta','composite'):
            if key in obj:
                yield obj[key]
    for item in action.get('attachments',[]):
        for key in ('back','sheet','effect'):
            if key in item:
                yield item[key]


def update(catalog, name, write):
    action, assets = build_clip(name)
    old = catalog['actions']
    ids = [a['id'] for a in old]
    if len(ids)!=len(set(ids)):
        raise ValueError('Duplicate action ID in catalogue')
    reserved = {p for a in old if a['id']!=name for p in paths(a)}
    if len(list(paths(action))) != len(assets) or reserved.intersection(assets):
        raise ValueError(f'{name}: conflicting paths')
    current = old[ids.index(name)] if name in ids else None
    if not write and current != action:
        raise ValueError(f'{name}: stale or missing catalogue entry')
    with TemporaryDirectory() as tmp:
        # Validate every file before publishing any part of this action.
        staged = {}
        for key, value in assets.items():
            dest = (ROOT/key).resolve()
            if not dest.is_relative_to(CATALOG.parent.resolve()):
                raise ValueError(f'Unexpected destination: {dest}')
            path = Path(tmp)/Path(key).name
            if isinstance(value, Image.Image):
                value.save(path,compress_level=3)
                with Image.open(path if write else dest) as check:
                    if (value.size,value.mode,value.tobytes()) != (check.size,check.mode,check.tobytes()):
                        raise ValueError(f'{key}: stale or damaged PNG')
            else:
                path.write_bytes(encoded(value))
                if not write and dest.read_bytes()!=path.read_bytes():
                    raise ValueError(f'{key}: metadata changed')
            staged[dest] = path
        if write:
            for dest, path in staged.items():
                dest.parent.mkdir(exist_ok=True, parents=True)
                dest.write_bytes(path.read_bytes())
            if current:
                old[ids.index(name)] = action
            else:
                old.append(action)
            # Keep the original library in order, even after a partial pilot build.
            order = {key:i for i,key in enumerate(CLIPS)}
            old.sort(key=lambda a: order.get(a['id'], -1))
            CATALOG.write_bytes(encoded(catalog))
    print('Wrote' if write else 'Verified', name, action['frames'], 'frames × 4',flush=True)
