"""Build or verify one studio_64 action, a category, or the new collection."""

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

import build_mannequin_library as rig
from assemble_sheet import flip_strip_cells_h
from extract_nb3_strip import ACTION_GRID
from action_library import CLIPS, CATEGORIES, update

ROOT = Path(__file__).resolve().parents[1]
CELL = ACTION_GRID["cell"]
VIEWS = {"SE": (1, 45), "NE": (3, 135)}


@dataclass(frozen=True)
class Pose:
    hip_y: float       # height above ground, in action-grid pixels
    hip_z: float       # positive is forward; feet stay fixed in world space
    lean: float        # torso angle from vertical, degrees
    nod: float         # neck angle from vertical, degrees
    right: tuple       # upper arm from down, elbow flexion, inward reach (degrees)
    left: tuple


POSES = {
    # Ready → crouch → contact → rise. The item belongs to the scene.
    "uni_pickup": (
        Pose(16,  0,  0,  0, ( 5,  16,  0), ( -5, 16, 0)),
        Pose(12, -3, 29, 16, (10,  33, 15), (-39, 27, 0)),
        Pose(6.8, -5, 66, 21, (20, 28, 35), (-68, 24, 0)),
        Pose(13, -2, 19, 13, (15, 100, 18), (-19, 32, 0)),
    ),
}


def render(pose, view):
    """Use the original 44–48 px action proportions and the shared depth renderer."""
    direction, angle = VIEWS[view]
    yaw = math.radians(angle)
    cv = rig.PixelZCanvas(CELL, ACTION_GRID["foot_y"], rig.PERSPECTIVES["iso8"]["pitch_sin"])

    def offset(origin, length, deg):
        x, y, z = origin
        a = math.radians(deg)
        return x, y + length * math.cos(a), z + length * math.sin(a)

    pivot = (0, pose.hip_y, pose.hip_z)
    shoulders = offset(pivot, 12, pose.lean)
    head = offset(shoulders, 10, pose.nod)
    cv.draw_ellipsoid(offset(pivot, 4, pose.lean), 5.5, 3.7, 4.6, yaw, rig.PID_WAIST, rig.COL_MID)
    cv.draw_ellipsoid(offset(pivot, 10, pose.lean), 5.8, 5.3, 4.9, yaw, rig.PID_CHEST, rig.COL_RIGHT)
    cv.draw_ellipsoid(head, 7.1, 6.9, 6.8, yaw, rig.PID_HEAD, rig.COL_MID, z_bias=0.45)

    for sign, arm, leg, color, angles in (
        (-1, rig.PID_R_ARM, rig.PID_R_LEG, rig.COL_RIGHT, pose.right),
        ( 1, rig.PID_L_ARM, rig.PID_L_LEG, rig.COL_LEFT, pose.left),
    ):
        hip = (sign * 3.2, pose.hip_y, pose.hip_z)
        fixed = (sign * 3.5, 2.4, sign * 1.4)
        knee, ankle = rig.solve_2bone_ik_yz(hip, fixed, 7.3, 6.8)
        if ankle != fixed:
            raise ValueError(f"Unreachable foot target in {pose}")
        toe = (ankle[0], 2.1, ankle[2] + 2.5)
        cv.draw_capsule(hip, knee, 3.0, 2.6, yaw, leg, color)
        cv.draw_capsule(knee, ankle, 2.6, 2.1, yaw, leg, color)
        cv.draw_capsule(ankle, toe, 2.4, 2.1, yaw, leg, color)

        swing, bend, inward = angles
        shoulder = (sign * 6, shoulders[1], shoulders[2])
        elbow = offset(shoulder, 5.8, 180 - swing)
        hand = offset(elbow, 5.4, 180 - swing - bend)
        hand = rig.rot_y_local(*hand, *elbow, sign * inward)
        cv.draw_capsule(shoulder, elbow, 2.6, 2.1, yaw, arm, color, z_bias=0.18)
        cv.draw_capsule(elbow, hand, 2.1, 2.3, yaw, arm, color, z_bias=0.22)

    gaze = round(pose.nod / 12)
    face = dict(eye_rel={1: [(1, 2 + gaze), (5, 1 + gaze)]}, eye_w=1, eye_h=2, crease_dz=2.5)
    return cv.finalize_pixel_art(direction, head, yaw, face)


def build(action):
    name = action["id"]
    poses = POSES[name]
    if len(poses) != 4 or action["dirs"] not in (2, 4):
        raise ValueError("Expected four poses and two or four directions")
    sheet = Image.new("RGBA", (4 * CELL, action["dirs"] * CELL))
    images = {action["skeleton"]: sheet}
    half_slot = ACTION_GRID["grid"][0] // 8
    dy = ACTION_GRID["base_y"] - ACTION_GRID["foot_y"]
    for row, view in enumerate(("SE", "NE")[:action["dirs"] // 2]):
        strip = Image.new("RGBA", (4 * CELL, CELL))
        card = Image.new("RGB", ACTION_GRID["grid"], "#ff00ff")
        for i, pose in enumerate(poses):
            frame = render(pose, view)
            box = frame.getbbox()
            # Preserve a single planted pivot across all frames, even when bending.
            if not box or box[0] <= CELL//2 - half_slot or box[2] >= CELL//2 + half_slot or box[1] <= 0 or box[3] >= CELL:
                raise ValueError(f"{name} {view} F{i+1}: empty or outside safe slot: {box}")
            strip.paste(frame, (i * CELL, 0))
            card.paste(frame, (ACTION_GRID["centers"][i] - CELL // 2, dy), frame)
        sheet.paste(strip, (0, row * 2 * CELL))
        sheet.paste(flip_strip_cells_h(strip, CELL), (0, (row * 2 + 1) * CELL))
        images[action["ref2Card" + view]] = card.resize((2560, 1440), Image.Resampling.NEAREST)
    return images


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs='?', choices=sorted(POSES.keys() | CLIPS.keys()))
    parser.add_argument('--category', choices=CATEGORIES)
    parser.add_argument('--all-new', action='store_true', help='All extended actions, never legacy templates')
    parser.add_argument("--write", action="store_true", help="Write selected assets; default: verify existing PNGs")
    args = parser.parse_args()
    if sum(map(bool,(args.action,args.category,args.all_new))) != 1:
        parser.error('Choose one action ID, --category or --all-new')
    catalog = json.loads((ROOT / "mannequins/actions/ACTIONS_CATALOG.json").read_text(encoding="utf-8"))
    if args.action not in POSES:
        selected = [k for k,c in CLIPS.items() if args.all_new or k==args.action or c.category==args.category]
        if not selected:
            parser.error('No templates in category')
        for name in selected:
            update(catalog,name,args.write)
        return
    action, = (a for a in catalog["actions"] if a["id"] == args.action)
    for filename, image in build(action).items():
        path = ROOT / filename
        if args.write:
            image.save(path)
        else:
            with Image.open(path) as saved:
                if saved.mode != image.mode or saved.size != image.size or saved.tobytes() != image.tobytes():
                    raise SystemExit(f"Out of date: {filename}")
        print("Wrote" if args.write else "Verified", filename)


if __name__ == "__main__":
    main()
