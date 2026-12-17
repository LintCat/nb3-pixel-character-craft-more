"""Studio action rig. Y up, Z forward. Project once, with one immutable scene pivot."""

import math

import numpy as np
from PIL import Image, ImageDraw

import build_mannequin_library as rig


PIVOT = (32, 50)
ANGLES = {'SE': 45, 'NE': 135}
PITCH = rig.PERSPECTIVES['iso8']['pitch_sin']


def unit(v):
    return v / max(1.e-8, np.linalg.norm(v))


def limb(origin, goal, pole, a, b, *, fixed=False):
    """Two-link IK in the plane defined by the pole. Feet must reach their targets."""
    delta = goal - origin
    distance = np.linalg.norm(delta)
    d = min(a+b-0.001, max(abs(a-b)+0.001, distance))
    if fixed and abs(d-distance) > 0.01:
        raise ValueError(f'unreachable foot: {distance:.2f} not in ({abs(a-b):.2f}, {a+b:.2f})')
    axis = unit(delta)
    along = (a*a-b*b+d*d) / (2*d)
    normal = unit(pole - axis * np.dot(pole, axis))
    joint = origin + along * axis + math.sqrt(max(0, a*a-along*along)) * normal
    return joint, origin + d*axis


def upright(angle, length):
    a = math.radians(angle)
    return np.array([0., length * math.cos(a), length * math.sin(a)])


def projected_goal(shoulder, pixel, yaw):
    """Lift a drawing-space grip into the arm's reach, keeping exact pixel registration."""
    s,c = math.sin(yaw),math.cos(yaw)
    q = math.sqrt(1-PITCH**2)
    right = np.array([c,0,s])
    down = np.array([-s*PITCH,-q,c*PITCH])
    depth = np.array([-s*q,PITCH,c*q])
    x,y = pixel
    dx = x+.5-PIVOT[0]-right@shoulder
    dy = y+.5-PIVOT[1]-down@shoulder
    room = 11.398**2-dx*dx-dy*dy
    if room < 0:
        raise ValueError(f'grip {pixel} out of reach: {math.hypot(dx,dy):.2f}')
    return shoulder + dx*right + dy*down + math.copysign(min(5,math.sqrt(room)),c)*depth


def joints(p, grips=None, yaw=0):
    hip = np.array([p.sway, p.hip, p.forward], dtype=float)
    chest = hip + upright(p.lean, 10)
    top = hip + upright(p.lean, 12)
    head = top + upright(p.nod + 0.55*p.lean, math.sqrt(100 - p.cheek**2))
    head[0] += p.cheek
    parts = dict(hip=hip, waist=hip+upright(p.lean, 4), chest=chest, top=top, head=head)
    twist = math.radians(p.twist)
    for side, s, foot, arm in [('r', -1, p.rf, p.right), ('l', 1, p.lf, p.left)]:
        z, lift, x, pitch = foot
        thigh = hip + (s * 3.2, 0, 0)
        ankle = np.array([x*s, 2.4+lift, z])
        knee, ankle = limb(thigh, ankle, np.array([0.24*s,0,1]), 7.3,6.8, fixed=True)
        toe = ankle + (0, pitch-0.3, math.sqrt(max(0, 2.5**2-pitch**2)))
        shoulder = top + (s*5.8*math.cos(twist),0,-s*5.8*math.sin(twist))
        goal = top + (arm[0]*s, arm[1], arm[2])
        if grips:
            goal = projected_goal(shoulder,grips[side],yaw)
        elbow, hand = limb(shoulder, goal, np.array([s*0.65,-1,-0.85]), 5.8,5.6)
        parts.update({side+k: v for k,v in zip(
            ('hip','knee','ankle','toe','shoulder','elbow','hand'),
            (thigh,knee,ankle,toe,shoulder,elbow,hand))})

    if p.turn:
        # Pitch the entire articulated pose, not a raster. Re-ground the lowest
        # body volume and rotate about the compact body's centre of mass.
        for key, pt in parts.items():
            parts[key] = np.array(rig.rot_x_local(*pt, *hip, p.turn))
        radii = dict(hip=3, waist=4.5, chest=5.5, head=6.9, knee=2.6, toe=2.1,
                     ankle=2.4, hand=2.3, shoulder=2.6, elbow=2.1)
        low = min(pt[1]-radii.get(k if k in radii else k[1:], 0) for k,pt in parts.items())
        centre = (parts['head'][2]+parts['lankle'][2]*.5+parts['rankle'][2]*.5)*.5
        for pt in parts.values():
            pt += (0, -low, -centre)
    for pt in parts.values():
        pt[1] += p.rise
    return parts


def render(p, view, partner=False, *, grips=None):
    angle = (ANGLES[view] + (180 if partner else 0)) % 360
    yaw = math.radians(angle)
    cv = rig.PixelZCanvas(64, PIVOT[1], PITCH)
    pts = joints(p,grips,yaw)

    def project(pt):
        x, y, _ = cv.project(*rig.local_to_world(*pt, yaw))
        return [int(round(x-.5)), int(round(y-.5))]

    def bone(start, end, a, b, pid, color, bias=0):
        cv.draw_capsule(pts[start], pts[end], a, b, yaw, pid, color, z_bias=bias, steps=8)

    cv.draw_ellipsoid(pts['chest'], 5.8,5.3,4.9,yaw,rig.PID_CHEST,rig.COL_RIGHT)
    cv.draw_ellipsoid(pts['waist'], 5.5,3.7,4.6,yaw,rig.PID_WAIST,rig.COL_MID)
    bone('chest','top',4,3,rig.PID_CHEST,rig.COL_RIGHT)
    bone('top','head',2.7,2.2,rig.PID_NECK,rig.COL_RIGHT)
    cv.draw_ellipsoid(pts['head'], 7.1,6.9,6.8,yaw,rig.PID_HEAD,rig.COL_MID,z_bias=.45)
    for s, arm, leg, color in [('r',rig.PID_R_ARM,rig.PID_R_LEG,rig.COL_RIGHT),
                               ('l',rig.PID_L_ARM,rig.PID_L_LEG,rig.COL_LEFT)]:
        bone(s+'hip',s+'knee',3,2.6,leg,color)
        bone(s+'knee',s+'ankle',2.6,2.1,leg,color)
        bone(s+'ankle',s+'toe',2.4,2.1,leg,color)
        bone(s+'shoulder',s+'elbow',2.6,2.1,arm,color,.18)
        bone(s+'elbow',s+'hand',2.1,2.3,arm,color,.22)

    # Only draw eye marks on visible front head pixels. Roll occludes the face.
    gaze = max(-2, min(2, round((p.nod+.4*p.lean)/14)))
    closed = p.eyes == 'closed'
    eyes = {1: [(1,2+gaze),(5,1+gaze)],7: [(-2,2+gaze),(-6,1+gaze)]}
    if abs(p.turn) > 45:
        eyes = {}
    cfg = dict(eye_rel=eyes, eye_w=2 if closed else 1, eye_h=1 if closed else 2, crease_dz=2.5)
    frame = cv.finalize_pixel_art(angle//45, pts['head'], yaw, cfg)
    box = frame.getbbox()
    if not box or min(box[0], box[1], 64-box[2], 64-box[3]) < 1:
        raise ValueError(f'empty or clipped 64px frame: {box}')
    anchors = {'right':project(pts['rhand']), 'left':project(pts['lhand']),
               'ankles':[project(pts[k+'ankle']) for k in ('r','l')], 'head':project(pts['head'])}
    return frame, anchors


def prop_frame(kind, angle, hand, view):
    """Draw a separate removable layer at the projected right-hand grip."""
    layer = Image.new('RGBA', (64,64))
    d = ImageDraw.Draw(layer)
    a = math.radians(angle)
    def local(x, y):
        return (round(hand[0]+x*math.cos(a)+y*math.sin(a)),
                round(hand[1]+y*math.cos(a)-x*math.sin(a)))
    def poly(points, fill):
        d.polygon([local(*point) for point in points], fill=fill, outline='#121216')
    if kind == 'rod':
        tip = local(19, 0)
        line = 8 if view == 'SE' else 6
        d.line([tip,(tip[0],tip[1]+line)], fill='#a5e0e5')
        d.line([local(-2,0),tip], fill='#121216',width=3)
        d.line([local(-2,0),tip], fill='#ecbb72')
        d.line([local(2,0),local(4,0)],fill='#a46137',width=2)
        d.point((tip[0],tip[1]+line),fill='#ff9168')
    elif kind == 'can':
        poly([(1,4),(5,4),(11,0),(13,2),(7,6),(4,8)],'#69afab')
        poly([(-3,0),(2,0),(4,3),(4,8),(-4,8),(-4,3)],'#88c9c1')
        d.line([local(-2,4),local(2,4)], fill='#dcf4df')
        d.line([local(-2,6),local(2,6)], fill='#46838a')
        d.line([local(10,-1),local(13,2)], fill='#d3b879',width=2)
    else:
        raise ValueError(f'unknown attachment {kind}')
    d.point(tuple(hand), fill='#ecbb72' if kind=='rod' else '#d8faf5')
    box = layer.getbbox()
    if not box or min(box[0],box[1],64-box[2],64-box[3]) < 1:
        raise ValueError(f'clipped {kind} at {hand}, angle {angle}: {box}')
    return layer
