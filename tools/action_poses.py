"""Authored key poses in character space. Distances are virtual pixels; angles are degrees."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Pose:
    # Hand goals: outward, up, forward relative to the centre of the shoulders.
    right: tuple = (7, -11, 2)
    left: tuple = (7, -11, 2)
    hip: float = 16
    lean: float = 0
    nod: float = 0
    twist: float = 0
    sway: float = 0
    forward: float = 0
    # Foot placements: forward, lift, half stance width, toe elevation.
    rf: tuple = (-1.4, 0, 3.5, 0)
    lf: tuple = (1.4, 0, 3.5, 0)
    rise: float = 0
    turn: float = 0        # whole-body pitch, grounded after rotation
    cheek: float = 0       # lateral head tilt
    eyes: str = 'open'
    prop: float = 0


@dataclass(frozen=True)
class Clip:
    category: str
    label: str
    english: str
    events: tuple          # one-based frame, event name
    poses: tuple
    playback: str = 'once'
    partner: tuple = ()
    prop: str = ''


P = Pose
REST = P()
DOWN, READY, BACK = (7,-11,2), (4,-3,7), (9,-6,-8)
REACH, SPREAD, HIGH = (6,0,11), (16,1,2), (9,10,1)
OVER, FACE, CENTRE = (6,7,7), (4,4,7), (1,-2,6)
TUCK = (5,-6,5)


def stride(hip, lean, nod, twist, shift, step, right=DOWN, left=DOWN):
    """One support foot, one travelling foot. The camera never follows the hips."""
    return P(right, left, hip, lean, nod, twist, forward=shift,
             rf=(-4,0,5,0), lf=(step[0],step[1],5,step[2]))


SET, AIR, WIDE, RETURN = (3,0,0), (5,1,-.8), (10,0,0), (6,1,-.8)
STAR_READY = stride(15,5,0,9,0,SET, (6,-6,7), (8,-8,-3))
TILL_READY = stride(15,9,10,0,0,SET)
CROP_READY = stride(15,7,8,8,0,SET, (6,-8,6), DOWN)
WOOD_READY = stride(15,5,3,0,0,SET)


CLIPS = {
    'uni_attack': Clip('combat', '普攻', 'Quick Strike', ((4,'strike'),), (
        REST, P(READY, READY, 15, 6), P(READY, (10,-3,-7), 13, -9, 8, 24),
        P(TUCK, (8,1,14), 14, 22, -6, -32, forward=2),
        P((10,-6,-3), (3,-3,9), 14, 16, -3, -21), P(DOWN, TUCK, 15, 5))),
    'uni_combo': Clip('combat', '连击', 'Three Beats', ((3,'beat_1'),(7,'beat_2'),(10,'beat_3')), (
        REST, P(BACK, READY, 13, -5, 7, -22), P(REACH, TUCK, 14, 15, 0, 28, forward=2),
        P((0,-2,8), SPREAD, 13, 10, 0, 19), P(READY, BACK, 12, 3, 7, 25),
        P((9,-7,-4), (5,-2,9), 14, 12, 0, -9), P(BACK, REACH, 14, 21, -3, -32, forward=2),
        P(SPREAD, CENTRE, 13, 14, 2, -18), P(HIGH, HIGH, 15, -13, -4),
        P((4,-3,10), (4,-3,10), 12, 30, 4, forward=2), P(READY, READY, 13, 16, 7), P(DOWN, TUCK, 15, 5))),
    'uni_cast': Clip('combat', '施法', 'Channel Magic', ((6,'release'),), (
        REST, P((13,-7,0), (13,-7,0), 14, 0, 10), P(SPREAD, SPREAD, 14, -8, -7),
        P(HIGH, HIGH, 15, -10, -12), P(OVER, OVER, 15, -4, -12),
        P((3,1,11), (7,2,11), 14, 16, -6, forward=1),
        P((9,-2,9), (10,-2,9), 14, 11), P(TUCK, TUCK, 15, 3))),
    'uni_guard': Clip('combat', '防御', 'Brace', ((4,'brace'),), (
        REST, P(READY, READY, 15, 3), P((2,2,7), (3,1,7), 14, 9, 8),
        P((-1,3,7), (0,2,7), 13, 13, 14, -9)), 'hold'),
    'uni_hurt': Clip('hit', '受伤', 'Flinch', ((2,'react'),), (
        REST, P((11,-3,5), (10,-4,5), 14, -24, -19, -18, eyes='closed'),
        P(CENTRE, TUCK, 13, 21, 25, 9, eyes='closed'), P(CENTRE, DOWN, 15, 6, 11))),
    'uni_knockback': Clip('hit', '击退', 'Recoil', ((3,'air'),(5,'land')), (
        REST, P(SPREAD, READY, 14, -16, -10, forward=-2),
        P((12,5,5), (14,3,4), 12, -34, -9, rf=(6,3,4,2), lf=(8,2,4,1), rise=6),
        P((15,-4,1), REACH, 11, -26, 6, rf=(2,1,4,1), lf=(7,2,4,2), rise=3),
        P(BACK, (14,-5,1), 9, 6, 25, forward=-4), P(READY, TUCK, 14, 10, 8))),
    'uni_knockdown': Clip('hit', '倒地', 'Fall to Knees', ((7,'support'),), (
        REST, P((11,-8,4), CENTRE, 14, 15, 7), P(READY, READY, 11, 29, 14, forward=-2),
        P(REACH, REACH, 8, 48, 24, forward=-3),
        P((6,-8,8), (7,-7,8), 6, 65, 8, forward=-4),
        P((7,-5.8,5), (7,-5.8,5), 6, 80, 0, forward=-4, eyes='closed'),
        P((7,-7.2,5.2), (7,-7.2,5.2), 6, 73, -16, forward=-4),
        P((7,-7.6,5.4), (7,-7.6,5.4), 6, 71, -25, forward=-4)), 'hold'),
    'uni_death': Clip('hit', '死亡', 'Collapse', ((10,'ground'),(12,'still')), (
        REST, P(CENTRE, TUCK, 15, 18, 12), P(FACE, CENTRE, 13, 24, 16, eyes='closed'),
        P(CENTRE, (10,-9,2), 10, 13, 22, eyes='closed'),
        P((4,-7,6), SPREAD, 8, -6, 19, forward=-3, eyes='closed'),
        P((11,-6,5), (14,-3,2), 10, -5, 15, turn=-17, eyes='closed'),
        P((14,-5,2), SPREAD, 12, -6, 8, turn=-36, eyes='closed'),
        P(SPREAD, (14,-6,2), 13, -6, 5, turn=-55, eyes='closed'),
        P((15,-4,0), (13,-7,1), 15, -4, 2, turn=-73, eyes='closed'),
        P((15,-5,-2), (12,-8,-2), 15, -2, 4, turn=-89, eyes='closed'),
        P((14,-6,-2), (11,-9,-2), 15, 0, 2, turn=-86, cheek=1, eyes='closed'),
        P((13,-7,-3), (10,-10,-3), 16, 0, 1, turn=-90, cheek=2, eyes='closed')), 'hold'),
    'uni_roll': Clip('move', '翻滚', 'Forward Roll', ((4,'inverted'),(7,'land')), (
        REST, P((5,-9,5), (5,-9,5), 9, 44, 16, forward=-3),
        P(FACE, FACE, 8, 31, 40, rf=(-2,1,4,-1), lf=(0,1,4,-1), turn=57),
        P(TUCK, TUCK, 8, 23, 47, rf=(-2,1,4,0), lf=(1,2,4,0), turn=150),
        P((5,-8,6), CENTRE, 8, 28, 36, rf=(-1,1,4,1), lf=(1,1,4,1), turn=223),
        P(REACH, REACH, 10, 31, 23, rf=(4,0,4,1), lf=(5,1,4,1), turn=291),
        P(REACH, (12,-2,6), 8, 28, 7, forward=-4), P(TUCK, TUCK, 13, 10))),
    'uni_dodge': Clip('move', '闪避', 'Side Step', ((4,'sidestep'),), (
        REST, P(READY, READY, 13, 6, 0, 16, sway=2),
        P(BACK, REACH, 11, 13, 1, -24, sway=-3, rf=(-3,3,7,0)),
        P((14,-5,-5), CENTRE, 10, 17, 2, -42, sway=-7, rf=(-3,0,10,0), cheek=-3),
        P(SPREAD, TUCK, 12, 8, 0, -19, sway=-4,rf=(-2,1,7,0)), P(TUCK, READY, 15, 3))),
    'uni_dash': Clip('move', '冲刺', 'Dash', ((2,'start'),(5,'brake')), (
        REST, P(READY, BACK, 11, 38, -12, 12, rf=(-5,0,3,0), lf=(5,0,3,0)),
        P(BACK, READY, 12, 48, -22, -22, forward=2, rf=(-8,4,3,-2), lf=(9,1,3,1), rise=2),
        P(READY, BACK, 13, 42, -25, 25, forward=2, rf=(10,1,3,2), lf=(-8,4,3,-2), rise=1),
        P(SPREAD, REACH, 11, -8, 13, rf=(7,0,3,1), lf=(-4,0,3,0)), P(TUCK, DOWN, 14, 4))),
    'uni_jump': Clip('move', '跳跃', 'Jump', ((3,'lift'),(5,'apex'),(7,'land')), (
        REST, P(BACK, BACK, 9, 34, -8, forward=-3),
        P(REACH, REACH, 15, 14, -7, rise=2),
        P(HIGH, SPREAD, 13, 9, -7, rf=(-6,3,4,-2), lf=(3,3,4,-2), rise=7),
        P(SPREAD, SPREAD, 12, 5, 5, rf=(-5,4,5,-2), lf=(5,4,5,-2), rise=10),
        P((15,-4,1), (14,-3,2), 14, 8, 12, rf=(-4,1,4,-1), lf=(3,1,4,0), rise=5),
        P((11,-8,4), (10,-9,3), 10, 30, 3, forward=-2), P(TUCK, TUCK, 14, 11))),
    'uni_fish': Clip('life', '钓鱼', 'Fishing', ((4,'cast_line'),(10,'reel_in')), (
        P((6,-7,6), DOWN, prop=38), P((7,-5,5), CENTRE, 15, -4, -3, prop=68),
        P((9,-1,1), READY, 14, -10, -8, -16, prop=112),
        P((4,-2,11), CENTRE, 14, 14, -1, 12, prop=22),
        P((4,-5,9), (1,-5,7), 14, 13, 10, prop=5),
        P((4,-6,9), (1,-5,7), 15, 8, 11, prop=10),
        P((4,-6,9), (1,-5,7), 16, 6, 11, prop=12),
        P((4,-6,9), (1,-6,7), 15, 8, 15, prop=7),
        P((4,-7,8), (1,-6,7), 14, 13, 18, prop=-8),
        P((5,-2,7), FACE, 14, -16, -2, 9, prop=56),
        P((6,-2,5), READY, 15, -6, 5, prop=73), P((6,-5,6), CENTRE, 16, 0, 7, prop=47)), prop='rod'),
    'uni_gather': Clip('life', '采集', 'Gather', ((4,'pluck'),), (
        REST, P(TUCK, READY, 15, 3, -5), P(CENTRE, (8,1,9), 15, 10, -13, -20),
        P((2,-4,8), (7,4,12), 15, 17, -20, -23, forward=1),
        P(CENTRE, FACE, 15, -4, 6, -8), P((2,-5,7), (2,-5,8), 16, 4, 14))),
    'uni_water': Clip('life', '浇水', 'Water Plants', tuple((i,'pour') for i in (4,5,6)), (
        P((7,-9,3), DOWN, prop=0), P((5,-6,7), CENTRE, 15, 5, 5, prop=0),
        P((4,-4,9), (1,-4,6), 15, 10, 13, 8, prop=-15),
        P((4,-4,10), (1,-5,8), 14, 16, 19, 10, prop=-36),
        P((3,-4,10), (1,-5,8), 13, 18, 20, 13, prop=-49),
        P((4,-4,10), (1,-4,7), 14, 16, 17, 9, prop=-40),
        P((5,-5,8), CENTRE, 15, 9, 11, prop=-14), P((7,-8,4), DOWN, 16, 3, 6, prop=0)), prop='can'),
    'uni_plant': Clip('life', '种植', 'Sow Seeds', ((4,'sow'),), (
        P(CENTRE, CENTRE, 16, 0, 8), P((1,-4,5), (1,-5,6), 12, 14, 22),
        P((5,-8,7), TUCK, 8, 38, 23, forward=-3),
        P((5,-10,5), (9,-8,2), 6.5, 59, 18, 14, forward=-4),
        P((10,-9,3), (10,-9,3), 8, 39, 16, forward=-3), P(TUCK, DOWN, 14, 11, 11))),
    'uni_hug': Clip('social', '拥抱', 'Embrace', tuple((i,'contact') for i in (4,5,6)), (
        P(DOWN, DOWN, 15, -10, -5, forward=-2), P((14,-7,4), (14,-7,4), 15, -8, -4, forward=-1),
        P((13,0,8), (13,0,8), 15, -3, -3, cheek=2),
        P((8,0,6), (8,-3,9), 15, 5, -9, cheek=4, eyes='closed'),
        P((8,1,6), (7,-2,10), 14, 5, -8, cheek=5, eyes='closed'),
        P((8,0,6), (8,-3,9), 15, 5, -8, cheek=4, eyes='closed'),
        P((12,-2,7), (12,-2,7), 15, -4, 2, cheek=2), P((10,-10,3), (10,-10,3), 15, -9, -5, forward=-2)),
        partner=(P(DOWN, DOWN, 15, -9, -5, forward=-2), P((11,-8,5), (11,-8,5), 15, -7, -3, forward=-1),
        P((12,-2,8), (12,-2,8), 15, -2, -3, cheek=2),
        P((8,-3,9), (8,0,6), 15, 5, -10, cheek=4, eyes='closed'),
        P((7,-2,10), (8,1,6), 14, 5, -8, cheek=5, eyes='closed'),
        P((8,-3,9), (8,0,6), 15, 5, -9, cheek=4, eyes='closed'),
        P((12,-3,7), (12,-3,7), 15, -4, 3, cheek=2), P(TUCK, TUCK, 15, -9, -4, forward=-2))),
    'uni_hold_hands': Clip('social', '牵手', 'Hold Hands', tuple((i,'contact') for i in (4,5,6)), (
        REST, P((6,-9,5), DOWN, 15, 4), P((4,-6,8), DOWN, 15, 6, 5),
        P((4,-4,10.5), DOWN, 15, 3, 7), P((4,-3,10.5), (8,-10,0), 15, 3, 3),
        P((4,-2,10.5), DOWN, 15, 3, 0)), 'hold', partner=(
        REST, P(DOWN, (7,-10,3), 15, 2), P(DOWN, (5,-8,7), 15, 4, 6),
        P(DOWN, (4,-4,10.5), 15, 3, 6), P((7,-10,-1), (4,-3,10.5), 15, 3, 4),
        P(DOWN, (4,-2,10.5), 15, 3, 1))),
    'uni_dance': Clip('social', '跳舞', 'Dance', ((3,'beat'),(9,'beat')), (
        P(READY, READY, 14, 7), P(SPREAD, CENTRE, 14, 0, 0, 16, 2, cheek=1),
        P(HIGH, TUCK, 16, -6, -5, 24, 3, rf=(5,6,5,-1), cheek=3),
        P(OVER, SPREAD, 15, -4, 0, 14, 2, rf=(3,4,6,-1), cheek=2),
        P(SPREAD, SPREAD, 14, 3, 5, 6, 1), P(TUCK, READY, 13, 6, 9),
        P(READY, READY, 14, 7), P(CENTRE, SPREAD, 14, 0, 0, -16, -2, cheek=-1),
        P(TUCK, HIGH, 16, -6, -5, -24, -3, lf=(5,6,5,-1), cheek=-3),
        P(SPREAD, OVER, 15, -4, 0, -14, -2, lf=(3,4,6,-1), cheek=-2),
        P(SPREAD, SPREAD, 14, 3, 5, -6, -1), P(READY, TUCK, 13, 6, 9)), 'loop'),
    'uni_sit': Clip('social', '坐下', 'Sit Down', ((5,'seated'),), (
        REST, P((9,-10,1), (9,-10,1), 15, 11, 10, forward=-1),
        P((7,-7,6), (7,-7,6), 13, 21, 8, forward=-3),
        P((5,-5,8), (5,-5,8), 11, 17, 0, forward=-5),
        P((4,-8,5), (4,-8,5), 9, 9, 3, forward=-6),
        P((4,-9,6), (4,-9,6), 9, 0, 3, forward=-6)), 'hold'),
    'uni_cry': Clip('mood', '哭泣', 'Sob', ((3,'sob'),(7,'sob')), (
        P(FACE, CENTRE, 15, 11, 13, cheek=1, eyes='closed'),
        P((5,5,8), READY, 14, 16, 18, cheek=1, eyes='closed'),
        P((3,4,9), FACE, 13, 24, 21, cheek=2, eyes='closed'),
        P(FACE, (3,3,9), 14, 19, 17, eyes='closed'),
        P(CENTRE, FACE, 15, 10, 12, cheek=-1, eyes='closed'),
        P(READY, (5,5,8), 14, 15, 18, cheek=-1, eyes='closed'),
        P(FACE, (3,4,9), 13, 22, 23, cheek=-2, eyes='closed'),
        P((3,3,9), FACE, 14, 16, 16, eyes='closed')), 'loop'),
    'uni_angry': Clip('mood', '生气', 'Stomp', ((4,'stomp'),), (
        REST, P((7,-6,1), (7,-6,1), 15, 7, 11),
        P((11,4,2), (10,-1,4), 16, -6, 9, -17, 2, rf=(6,6,4,0)),
        P((12,-8,-1), (12,-8,-1), 12, 21, 6, rf=(4,0,5,0)),
        P((6,-7,0), (6,-7,0), 15, 12, 0, rf=(3,0,5,0)), P(TUCK, TUCK, 15, 6, 6))),
    'uni_shy': Clip('mood', '害羞', 'Hide Face', ((4,'hide'),), (
        REST, P((2,-8,4), (2,-8,4), 15, 4, 10, cheek=-1),
        P(CENTRE, CENTRE, 15, 6, 10, -18, cheek=-2),
        P((2,5,9), (4,5,8), 14, 9, 14, -21, cheek=-3, eyes='closed'),
        P(FACE, CENTRE, 14, 7, 12, -16, cheek=-3), P(CENTRE, TUCK, 15, 4, 6, -10, cheek=-1))),
    'uni_laugh': Clip('mood', '大笑', 'Belly Laugh', ((2,'laugh'),(6,'laugh')), (
        P((1,-4,7), (3,-5,7), 14, 6, 4, eyes='closed'),
        P((2,-4,6), (12,4,3), 16, -19, -24, cheek=2, eyes='closed'),
        P((1,-5,6), (10,2,6), 15, -10, -15, cheek=1, eyes='closed'),
        P((1,-5,6), READY, 14, 13, 4, eyes='closed'),
        P((3,-5,7), (1,-4,7), 14, 6, 4, eyes='closed'),
        P((12,4,3), (2,-4,6), 16, -18, -22, cheek=-2, eyes='closed'),
        P((10,2,6), (1,-5,6), 15, -9, -13, cheek=-1, eyes='closed'),
        P(READY, (1,-5,6), 14, 13, 5, eyes='closed')), 'loop'),

    # The held collection uses clean body cards. All colour, opening states and
    # one-shot flourishes are authored separately in held_layers.py.
    'uni_star_arc': Clip('held', '挥剑攻击·星弧', 'Star Arc', ((4,'flare'),(5,'spark')), (
        STAR_READY,
        stride(14,-9,4,-19,-2,SET, (11,5,-1), (6,-3,11)),
        stride(15,-19,5,-30,-2,AIR, (10,10,-4), (7,1,13)),
        stride(13,9,-8,12,2,WIDE, (3,7,10), (10,-5,-9)),
        stride(11,34,-3,39,5,WIDE, (1,-5,13), (0,2,-15)),
        stride(10,39,1,43,5,WIDE, (0,-9,10), (0,4,-15)),
        stride(13,21,1,25,2,RETURN, (3,-8,9), BACK), STAR_READY),prop='aura'),
    'uni_hoe': Clip('held', '锄头翻土', 'Till Soil', ((5,'soil'),(6,'pull')), (
        TILL_READY, stride(14,-4,10,-9,-2,SET), stride(15,-16,8,-14,-2,AIR),
        stride(13,13,6,5,2,WIDE), stride(10,48,11,12,4,WIDE),
        stride(9,47,15,8,1,WIDE), stride(12,27,14,1,-1,RETURN), TILL_READY),prop='hoe'),
    'uni_harvest': Clip('held', '镰刀收割', 'Harvest', ((5,'harvest'),), (
        CROP_READY,
        stride(13,3,16,-22,-3,AIR, (15,-4,-4), (7,-2,12)),
        stride(10,23,13,-38,-1,WIDE, (13,-5,-10), (6,-3,15)),
        stride(8,45,10,0,3,WIDE, (7,-9,4), (6,-5,8)),
        stride(8,53,9,33,5,WIDE, (4,-10,10), (1,-1,-14)),
        stride(9,43,8,57,4,WIDE, (0,-7,12), (0,1,-15)),
        stride(12,24,9,33,2,RETURN, (-2,-7,8), BACK), CROP_READY),prop='sickle'),
    'uni_chop_tree': Clip('held', '斧头砍树', 'Chop Wood', ((5,'wood'),), (
        WOOD_READY, stride(14,-8,4,-24,-2,SET), stride(14,-20,8,-39,-3,AIR),
        stride(13,0,5,-12,2,WIDE), stride(12,23,2,25,4,WIDE),
        stride(11,27,4,29,4,WIDE), stride(13,14,4,14,1,RETURN), WOOD_READY),prop='axe'),
    'uni_open_pack': Clip('held', '打开背包', 'Open Backpack', ((4,'bring_forward'),(7,'open')), (
        REST, P((8,0,-5),TUCK,15,5,4,-18), P((11,-4,-3),READY,14,9,13,-15),
        P((7,-6,6),(3,-6,7),14,9,17,-8), P((5,-5,8),(5,-5,8),14,11,18),
        P((5,-2,8),(5,-5,8),14,10,19), P((5,1,8),(5,-5,8),14,8,19),
        P((5,-4,9),(5,-5,8),14,12,22)), 'hold', prop='pack'),
    'uni_open_map': Clip('held', '展开地图', 'Unfold Map', ((3,'unfold'),(7,'read')), (
        P((7,-9,3),DOWN,16,2,6), P((4,-7,6),TUCK,15,5,13),
        P((1,-5,7),(2,-5,7),15,6,12), P((4,-4,8),(4,-4,8),15,7,14),
        P((7,-3,8),(7,-3,8),15,6,14), P((10,-2,9),(10,-2,9),15,5,10),
        P((12,-3,9),(12,-3,9),16,5,16,cheek=1),
        P((12,-4,9),(12,-4,9),16,7,20,cheek=-1)), 'hold', prop='map'),
    'uni_star_sweep': Clip('held', '横扫普攻·星弧', 'Star Sweep', ((4,'sweep'),(5,'spark')), (
        STAR_READY,
        stride(13,-6,3,-23,-2,SET, (14,-4,2), (5,-3,10)),
        stride(13,-14,6,-52,-3,AIR, (12,0,-9), (5,0,15)),
        stride(10,7,0,-16,0,WIDE, (15,1,5), (6,-6,5)),
        stride(11,24,-3,37,5,WIDE, (2,2,15), (0,0,-15)),
        stride(11,25,-1,63,5,WIDE, (-7,0,9), (0,2,-15)),
        stride(13,16,1,36,2,RETURN, (-3,-5,10), BACK), STAR_READY),prop='sweep'),
}
