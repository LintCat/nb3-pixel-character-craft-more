"""Shared studio_64 action card geometry and catalogue reader (no renderer)."""

import json
from pathlib import Path


CATALOG = Path(__file__).resolve().parents[1] / "mannequins/actions/ACTIONS_CATALOG.json"
CELL = 64

# Columns, rows, virtual width/height, integer export scale. Each row has
# (height // rows - CELL) // 2 padding above and below its 64 px cells.
_LAYOUTS = {
    4: (2, 2, 128, 128, 16),
    6: (3, 2, 192, 144, 12),
    8: (4, 2, 256, 144, 10),
    12: (4, 3, 256, 192, 10),
}


def action_layout(frames):
    """Return (columns, rows, grid width, grid height, scale) for a new card."""
    if type(frames) is not int or frames not in _LAYOUTS:
        raise ValueError(f"Expected 4, 6, 8 or 12 action frames, got {frames!r}")
    return _LAYOUTS[frames]


def load_action(action_id, role="A"):
    """Read one action; legacy 1×4 cards have neither layout nor per-action frames."""
    actions = json.loads(CATALOG.read_text(encoding="utf-8"))["actions"]
    matches = [a for a in actions if a["id"] == action_id]
    if len(matches) != 1:
        raise ValueError(f"Unknown or duplicate action ID: {action_id!r}")
    action = matches[0]
    if role not in ("A", "B") or (role == "B" and not action.get("partner")):
        raise ValueError(f"{action_id}: unavailable role {role!r}")
    if "layout" not in action and "frames" not in action:
        # Original Template D uses four narrow slots across a 128×72 grid.
        return dict(action, frames=4, fps=5, pivot=[32, 50], events=[],
                    playback="once" if action_id == "uni_pickup" else "loop")

    frames = action.get("frames")
    cols, rows, *_ = action_layout(frames)
    if action.get("layout") != f"{cols}x{rows}" or action.get("dirs") != 4:
        raise ValueError(f"{action_id}: expected {cols}x{rows} layout with 4 directions")
    if action.get("fps") not in (6, 10) or action.get("playback") not in ("once", "loop", "hold"):
        raise ValueError(f"{action_id}: invalid fps or playback")
    if action.get("pivot") != [32, 50]:
        raise ValueError(f"{action_id}: expected pivot [32, 50]")
    if not isinstance(action.get("events"), list):
        raise ValueError(f"{action_id}: expected a list of events")
    for event in action["events"]:
        if (not isinstance(event, dict) or type(event.get("frame")) is not int
                or not 1 <= event["frame"] <= frames or not isinstance(event.get("name"), str)
                or not event["name"].strip()):
            raise ValueError(f"{action_id}: invalid event {event!r} (frames are 1-based)")
    return action
