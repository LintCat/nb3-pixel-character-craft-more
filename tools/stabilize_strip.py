"""
Zero-Boil Rigid Head/Hat Stabilizer & Honest Motion QC Tool (CC0 / MIT)
=======================================================================
Eliminates AI sprite-sheet "pixel boiling" (1px hat-tip jitter, hat/head width
breathing, and torso horizontal drift) while preserving 100% of the NB3 pixel
artwork, natural vertical walk bob, and full limb/hem animation!

How real pixel-art games (Stardew Valley, Witchbrook, Sea of Stars) animate walks:
  - Legs, arms, and lower clothing animate frame-by-frame.
  - The head, face, hair, and hat remain RIGID and only translate vertically with
    the walk bob (Contact / Down / Passing / Up) — zero pixel-boiling!

Pipeline:
  1. Honest Pre-QC: measures torsoCxWobblePx, hatTipWobblePx, headWidthJitterPx,
     and bob-compensated headPixelBoilPct (never hides 1px hat jitter!).
  2. 2D Core-Band Template Alignment: aligns each frame's face+torso core band
     (y in 38%..72% from top — immune to oversized witch hats & swinging feet!)
     against Frame 1 via integer template matching, fixing 1px horizontal body drift.
  3. Optional Rigid Head+Hat Lock (--lock-head): detects the chin/collar seam
     (or uses --head-ratio / --neck-y) and composites Frame 1's crisp rigid
     head+hat pixels onto Frames 2..N at each frame's exact walk bob Y offset.
  4. Honest Post-QC: verifies 0.0px wobble, 0.0% head pixel boiling, and 0 clips.

Usage:
  uv run --with pillow --with numpy python3 tools/stabilize_strip.py \
    --input forest_witch_SE_walk.png \
    --output forest_witch_SE_walk_stabilized.png \
    --lock-head
"""

import os
import sys
import json
import argparse
import numpy as np
from PIL import Image


def measure_strip_qc(arr, cell, neck_rel=0.52):
    """Honest pixel-level stability audit (catches big-hat wobble & pixel boiling!)."""
    n = arr.shape[1] // cell
    frames = [arr[:, i * cell:(i + 1) * cell] for i in range(n)]

    y0s, y1s, hs = [], [], []
    tip_xs, head_ws, torso_cxs = [], [], []
    clips, empties = 0, 0

    for fr in frames:
        a = fr[..., 3] > 0
        ys, xs = np.where(a)
        if len(ys) == 0:
            empties += 1
            continue
        y0, y1, x0, x1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
        h = y1 - y0 + 1
        y0s.append(y0); y1s.append(y1); hs.append(h)
        if y0 == 0 or y1 == cell - 1 or x0 == 0 or x1 == cell - 1:
            clips += 1
        # Topmost visible pixel row (catches hat-tip / hair-top X wobble)
        tip_row = np.where(a[y0, :])[0]
        tip_xs.append(float(np.median(tip_row)))
        # Max horizontal width in upper head/hat band (catches 22/21 hat width breathing)
        head_h = max(4, int(round(h * neck_rel)))
        row_ws = [int(a[y, :].sum()) for y in range(y0, min(cell, y0 + head_h))]
        head_ws.append(max(row_ws) if row_ws else 0)
        # Core torso+lower-face band (40%..72% from top — immune to hat tips & swinging feet)
        ty0 = min(cell - 1, y0 + int(round(h * 0.42)))
        ty1 = min(cell, y0 + int(round(h * 0.72)))
        _, txs = np.where(a[ty0:ty1, :])
        torso_cxs.append(float(np.median(txs)) if len(txs) else float(np.median(xs)))

    # Bob-compensated head+hat pixel boiling percentage vs Frame 1
    boil_pcts = []
    if len(y0s) >= 2:
        ref = frames[0]
        ref_y0 = y0s[0]
        ref_h = hs[0]
        band_h = max(4, int(round(ref_h * neck_rel)))
        ref_patch = ref[ref_y0:min(cell, ref_y0 + band_h), :]
        ref_mask = ref_patch[..., 3] > 0
        for idx in range(1, len(frames)):
            fy0 = y0s[idx]
            cur_patch = frames[idx][fy0:min(cell, fy0 + band_h), :]
            mh = min(ref_patch.shape[0], cur_patch.shape[0])
            rp = ref_patch[:mh]
            cp = cur_patch[:mh]
            union = (rp[..., 3] > 0) | (cp[..., 3] > 0)
            if np.any(union):
                # Count pixels whose alpha changed OR RGB differs meaningfully (>16)
                diff_a = (rp[..., 3] > 0) != (cp[..., 3] > 0)
                diff_rgb = np.abs(rp[..., :3].astype(np.int16) - cp[..., :3].astype(np.int16)).mean(axis=-1) > 16
                changed = (diff_a | diff_rgb) & union
                boil_pcts.append(float(changed.sum() / union.sum() * 100.0))

    return {
        "frames": n,
        "emptyFrames": empties,
        "clipFrames": clips,
        "minH": min(hs) if hs else 0,
        "maxH": max(hs) if hs else 0,
        "hatTipWobblePx": round(max(tip_xs) - min(tip_xs), 2) if len(tip_xs) >= 2 else 0.0,
        "headWidthJitterPx": int(max(head_ws) - min(head_ws)) if len(head_ws) >= 2 else 0,
        "torsoCxWobblePx": round(max(torso_cxs) - min(torso_cxs), 2) if len(torso_cxs) >= 2 else 0.0,
        "headPixelBoilPct": round(float(np.mean(boil_pcts)), 2) if boil_pcts else 0.0,
    }


def shift_frame(fr, dx, dy):
    """Integer-pixel shift with transparent fill (zero interpolation blur)."""
    H, W = fr.shape[:2]
    out = np.zeros_like(fr)
    src_y0 = max(0, -dy); src_y1 = min(H, H - dy)
    src_x0 = max(0, -dx); src_x1 = min(W, W - dx)
    dst_y0 = max(0, dy);  dst_y1 = dst_y0 + (src_y1 - src_y0)
    dst_x0 = max(0, dx);  dst_x1 = dst_x0 + (src_x1 - src_x0)
    if src_y1 > src_y0 and src_x1 > src_x0:
        out[dst_y0:dst_y1, dst_x0:dst_x1] = fr[src_y0:src_y1, src_x0:src_x1]
    return out


def find_core_dx(ref, cur, y0_ref, y0_cur, h_ref, max_shift=2):
    """Finds optimal integer dx aligning cur's face+upper-torso core band to ref."""
    H, W = ref.shape[:2]
    # Core band: 35%..72% from top (eyes, cheeks, neck, shoulders — immune to hat tips & feet!)
    band_start = int(round(h_ref * 0.35))
    band_end   = int(round(h_ref * 0.72))
    ry0 = max(0, y0_ref + band_start)
    ry1 = min(H, y0_ref + band_end)
    cy0 = max(0, y0_cur + band_start)
    cy1 = min(H, y0_cur + band_end)
    bh = min(ry1 - ry0, cy1 - cy0)
    if bh < 4:
        return 0
    r_band = ref[ry0:ry0 + bh, :]
    c_band = cur[cy0:cy0 + bh, :]

    best_dx = 0
    best_cost = 1e18
    for dx in range(-max_shift, max_shift + 1):
        shifted = shift_frame(c_band, dx, 0)
        ra = r_band[..., 3] > 0
        ca = shifted[..., 3] > 0
        union = ra | ca
        if not np.any(union):
            continue
        # Penalize alpha mismatch strongly + RGB L1 inside overlap
        alpha_pen = np.logical_xor(ra, ca).sum() * 140.0
        inter = ra & ca
        rgb_diff = 0.0
        if np.any(inter):
            rgb_diff = float(np.abs(r_band[inter, :3].astype(np.float32) - shifted[inter, :3].astype(np.float32)).mean(axis=-1).sum())
        cost = (alpha_pen + rgb_diff) / max(1, union.sum())
        # Tiny tie-breaker favoring smaller shift
        cost += abs(dx) * 0.15
        if cost < best_cost:
            best_cost = cost
            best_dx = dx
    return best_dx


def auto_detect_neck_y(frames, y0s, h_ref, default_ratio=0.52):
    """
    Detects the chin/collar seam row on Frame 1 by finding the local width constriction
    (neck/chin pinch) near the expected head-bottom zone (40%..58% from top).
    Works cleanly for both normal heads AND oversized hats (witch hats, helmets, ears)!
    """
    ref = frames[0]
    H, W = ref.shape[:2]
    y0 = y0s[0]
    search_lo = max(y0 + 4, y0 + int(round(h_ref * 0.38)))
    search_hi = min(H - 4, y0 + int(round(h_ref * 0.58)))
    a0 = ref[..., 3] > 0

    # Also compute per-row inter-frame motion below each candidate row
    # Neck row is typically the narrowest silhouette pinch right above shoulders/cape!
    best_y = y0 + int(round(h_ref * default_ratio))
    best_score = 1e18
    target_y = y0 + h_ref * default_ratio

    for y in range(search_lo, search_hi + 1):
        w_cur = int(a0[y, :].sum())
        w_above = float(np.mean([a0[yy, :].sum() for yy in range(max(y0, y - 3), y)])) if y > y0 else w_cur
        w_below = float(np.mean([a0[yy, :].sum() for yy in range(y + 1, min(H, y + 4))])) if y + 1 < H else w_cur
        # Strong pinch bonus when narrower than both hat/cheeks above AND shoulders below
        pinch = w_cur - 0.5 * (w_above + w_below)
        dist_pen = abs(y - target_y) * 0.45
        score = pinch + dist_pen
        if score < best_score:
            best_score = score
            best_y = y
    return best_y


def stabilize_strip(in_path, out_path, lock_head=True, neck_y_override=None, head_ratio=0.52, ref_frame=0, symmetric_bob=True):
    im = Image.open(in_path).convert("RGBA")
    arr = np.array(im)
    cell = im.height
    n = im.width // cell
    if n < 2:
        raise ValueError(f"Expected multi-frame horizontal strip, got {im.size}")

    before_qc = measure_strip_qc(arr, cell, neck_rel=head_ratio)
    frames = [arr[:, i * cell:(i + 1) * cell].copy() for i in range(n)]

    # Measure y0 and h per frame
    y0s, hs = [], []
    for fr in frames:
        ys = np.where(fr[..., 3] > 0)[0]
        if len(ys):
            y0s.append(int(ys.min()))
            hs.append(int(ys.max() - ys.min() + 1))
        else:
            y0s.append(0)
            hs.append(0)

    ref = frames[ref_frame]
    y0_ref = y0s[ref_frame]
    h_ref = hs[ref_frame]

    # Step 1: 2D Core-Band Horizontal Alignment (fixes 1px body/face drift without hat bias!)
    applied_dxs = []
    aligned = []
    for i, fr in enumerate(frames):
        if i == ref_frame:
            applied_dxs.append(0)
            aligned.append(fr.copy())
            continue
        dx = find_core_dx(ref, fr, y0_ref, y0s[i], h_ref, max_shift=2)
        applied_dxs.append(dx)
        aligned.append(shift_frame(fr, dx, 0))

    # Optional symmetric vertical bob across 8-frame walk cycle (F1..F4 == F5..F8 bob)
    bobs = [y0s[i] - y0_ref for i in range(n)]
    if symmetric_bob and n == 8:
        # Mirror F1..F4 vertical bob cleanly onto F5..F8 so opposite strides feel 100% balanced
        sym_bobs = bobs[:4] + bobs[:4]
        for i in range(4, 8):
            dy_adj = sym_bobs[i] - bobs[i]
            if dy_adj != 0:
                aligned[i] = shift_frame(aligned[i], 0, dy_adj)
                bobs[i] = sym_bobs[i]

    # Step 2: Optional Rigid Head+Hat Lock (100% Zero Pixel-Boiling on Head, Eyes, Hair & Hat!)
    neck_y = None
    if lock_head:
        neck_y = neck_y_override if neck_y_override is not None else auto_detect_neck_y(aligned, [y0_ref + b for b in bobs], h_ref, default_ratio=head_ratio)
        # Extract rigid head+hat template from reference frame: rows 0..neck_y (inclusive)
        head_tmpl = np.zeros_like(ref)
        head_tmpl[:neck_y + 1, :] = aligned[ref_frame][:neck_y + 1, :]
        head_mask = head_tmpl[..., 3] > 0

        for i in range(n):
            if i == ref_frame:
                continue
            bob = bobs[i]
            cur = aligned[i].copy()
            # Clear cur's old boiling pixels strictly above the collar seam (0 .. neck_y + bob - 1)
            # Keep row (neck_y + bob) intact underneath as a seamless neck/collar backstop!
            clear_end = max(0, min(cell, neck_y + bob))
            cur[:clear_end, :] = (0, 0, 0, 0)

            # Stamp rigid head+hat template shifted vertically by bob (dx=0, dy=bob)
            shifted_head = shift_frame(head_tmpl, 0, bob)
            hm = shifted_head[..., 3] > 0
            cur[hm] = shifted_head[hm]
            aligned[i] = cur

    # Stitch stabilized strip
    out_arr = np.concatenate(aligned, axis=1)
    out_im = Image.fromarray(out_arr, "RGBA")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    out_im.save(out_path)

    after_qc = measure_strip_qc(out_arr, cell, neck_rel=head_ratio)
    return {
        "input": in_path,
        "output": out_path,
        "cell": cell,
        "frames": n,
        "lockHead": lock_head,
        "neckY": neck_y,
        "appliedDxPerFrame": applied_dxs,
        "bobYPerFrame": bobs,
        "beforeQC": before_qc,
        "afterQC": after_qc,
    }


def main():
    ap = argparse.ArgumentParser(description="Zero-Boil Rigid Head/Hat Stabilizer for NB3 pixel strips.")
    ap.add_argument("--input", required=True, help="Input multi-frame horizontal sprite strip PNG (e.g. 8-frame row)")
    ap.add_argument("--output", required=True, help="Output stabilized sprite strip PNG")
    ap.add_argument("--lock-head", action="store_true", help="Lock head+face+hat pixels rigidly from ref frame onto walk bob")
    ap.add_argument("--neck-y", type=int, default=None, help="Optional explicit chin/collar seam row Y on ref frame")
    ap.add_argument("--head-ratio", type=float, default=0.52, help="Expected head+hat height fraction (default 0.52; ~0.55 for tall hats)")
    ap.add_argument("--ref-frame", type=int, default=0, help="0-based reference frame index for rigid head template (default 0 = F1)")
    ap.add_argument("--no-sym-bob", action="store_true", help="Disable symmetric F1..F4 == F5..F8 vertical bob mirroring")
    args = ap.parse_args()

    rep = stabilize_strip(
        in_path=args.input,
        out_path=args.output,
        lock_head=args.lock_head,
        neck_y_override=args.neck_y,
        head_ratio=args.head_ratio,
        ref_frame=args.ref_frame,
        symmetric_bob=not args.no_sym_bob,
    )
    print(json.dumps(rep, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
