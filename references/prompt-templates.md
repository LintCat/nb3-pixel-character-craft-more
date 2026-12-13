# Nano Banana 3 Prompt Templates & Troubleshooting Reference

Battle-tested prompt templates for `nb3-pixel-character-craft`. Replace bracketed `<PLACEHOLDERS>` with your character details.

---

## 1. Template A1 (Recommended!) — Restyle a Bundled Style Starter into Your Own Character

**Why use this instead of text-only?** Passing one of our 12 studio-grade starter cards (`starters/<arch>/<style>_nb3_card.png`) as **Image 1** locks exact pixel block density, closed 1px outlines, 4-tone shading, and jewel eyes automatically!

- **Input**: `Image 1 = <SKILL_DIR>/starters/<arch>/<style>_nb3_card.png`
- **Aspect Ratio / Resolution**: `1:1`, `1K`

```text
Redesign the pixel-art character in Image 1 into a brand-new original character while
preserving Image 1's EXACT pixel craftsmanship, exact virtual pixel block size, exact
head-to-body ratio, exact 1px closed dark colored outline, exact 4-tone shading style,
and exact eye rendering style.

NEW CHARACTER DESIGN:
- Role / Theme: <e.g., silver-haired cyber-alchemist girl / fiery red-robed spear warrior>.
- Hair & Accessories: <hairstyle, hair color, hairpin/hat/scarf>.
- Outfit & Palette (3-4 signature colors): <layered outfit details & boots>.
- Camera & Pose: Keep the exact same standing angle and compact silhouette as Image 1.

STRICT RULES:
- <COPY EXACT FACE BUDGET FROM TABLE BELOW>.
- 100% flat solid pure magenta (#FF00FF) background.
- ZERO ground shadow, ZERO anti-aliasing, ZERO blur, ZERO text or labels, crisp square pixel blocks.
```

---

## 2. Template A2 — Text-Only Character Design Reference (`ref1`, Without Starter)

```text
Pure 2D retro pixel-art game character sprite, crisp 1:1 hard-edged pixel blocks
on a 100% flat solid pure magenta (#FF00FF) background. ZERO anti-aliasing, ZERO blur,
ZERO gradients, ZERO drop shadow, ZERO background props or text.

Character: <CHARACTER DESCRIPTION — hair, outfit silhouette, 3-4 signature colors, accessories>.
Camera: <2:1 isometric 3/4 front-right (SE) | classic 3/4 top-down front (S)>.
Proportions: <ARCHETYPE PROPORTIONS — see table below>.
Face rule: <FACE BUDGET — see table below>.
Pixel craft: 1px closed dark colored outline (warm dark brown/charcoal/deep ink, never noisy dotted black),
3-4 flat shading tones per material, consistent top-left key light, instantly readable silhouette at native game scale.
```

### Archetype & Face Budget Insert Table

| Archetype | Proportions & Coarse Block Lock | Face Budget |
|---|---|---|
| **`chibi_32`** | `~1.8-head ultra-cute chibi (~23-26 virtual pixel blocks tall, head ~11 blocks wide on a 96x54 virtual grid)` | `Clean 1x2 vertical dark pixel eyes + tiny 1px cheek blush only. NO white sclera, NO eyebrows, NO mouth.` |
| **`cozy_48`** | `~2.2-head cozy indie RPG (~34-37 virtual pixel blocks tall, head ~13 blocks wide on a 128x72 virtual grid)` | `Clean 1x2 vertical dark pixel eyes (+ optional 1px blush). NO white sclera, NO thick eyebrows, NO cartoon mouth.` |
| **`studio_64`** | `~2.7-head lush studio RPG (~55-59 virtual pixel blocks tall, head ~17-19 blocks wide on a 160x90 virtual grid for 4-frame strips or exact 64x64 grid for single ref1)` | `Expressive jewel 2x3 colored anime pixel eyes (dark top lash + colored iris + crisp 1px white specular catchlight) framed by cheek side-locks, soft colored closed 1px outline; ZERO cartoon mouth line, ZERO heavy eyebrows, NEVER simplify to 1x2 dot eyes.` |
| **`heroic_128`** | `~3.7-head tall heroic HD tactical pixel (~86-90 virtual pixel blocks tall, head ~21 blocks wide on a 256x144 virtual grid)` | `Clean HD pixel anime eyes, delicate eyebrows, and subtle composed mouth; crisp armor/garment folds.` |

---

## 3. Template B — Canonical `h0` (Frames 1–4) Mannequin Stamping

- **Inputs**: `Image 1 = ref1` (your locked character), `Image 2 = mannequins/<arch>/<persp>/cards/ref2_<cycle>_<DIR>_h0.png`
- **Aspect Ratio / Resolution**: `16:9`, `2K`

```text
Dress the 4-frame greyscale pixel-art mannequin strip in Image 2 as the exact character
from Image 1, preserving EVERY pixel block position, limb angle, foot placement, and
body silhouette from Image 2.

STRICT GRID & STYLE LOCK:
- Output a 16:9 horizontal 4-frame sprite strip on a 100% flat solid #FF00FF magenta background.
- Match Image 2's EXACT coarse virtual pixel grid (<GW>x<GH> blocks: <ARCHETYPE BLOCK LOCK>).
  Each virtual pixel must be a crisp solid square block — ZERO sub-pixel fine lines, ZERO blur,
  ZERO anti-aliasing, ZERO magenta halo, ZERO ground shadow, ZERO text or labels.
- Keep all 4 frames strictly inside their horizontal slots with clean magenta gap between frames
  (no cape or ribbon touching an adjacent frame).
- Limb color guide in Image 2: Bright Silver = character's RIGHT arm/leg & torso;
  Deep Slate = character's LEFT arm/leg; Mid Grey = head & waist. Follow the exact left/right
  limb swap and stride pose of each of the 4 frames.
- Camera & Facing: <DIRECTION — e.g. "3/4 Top-Down facing South (towards camera)" or "2:1 Isometric facing Southeast">.
- RIGID HEAD & HAT LOCK: Keep the head, face, eyes, hair, and any hat/headgear PIXEL-FOR-PIXEL IDENTICAL in shape and width across all 4 frames — ONLY shift the entire head+hat rigidly up/down by 1-2px with the walk bob; animate ONLY the legs, arms, and lower hem!
- Face rule: <FACE BUDGET — OR FOR BACK VIEWS (N / NE / NW): "BACK VIEW ONLY: show back of hair, neck, and back of clothing. ZERO eyes, ZERO face visible!">.
```

---

## 4. Template C — Continuity `h1` (Frames 5–8) Stamping

- **Inputs**: `Image 1 = verified raw h0 (F1–F4) output`, `Image 2 = mannequins/<arch>/<persp>/cards/ref2_<cycle>_<DIR>_h1.png`
- **Aspect Ratio / Resolution**: `16:9`, `2K`

```text
Continue the exact pixel-art character sprite from Image 1 onto the 4 opposite-stride
greyscale mannequin poses (Frames 5 to 8) in Image 2.

STRICT CONTINUITY & GRID LOCK:
- Maintain 100% identical pixel block size (<GW>x<GH> virtual grid), exact color palette,
  hairstyle, outfit details, outline color, and face style from Image 1.
- Follow the exact opposite-leg / opposite-arm stride poses in Image 2 pixel-for-pixel
  (Bright Silver = RIGHT limb, Deep Slate = LEFT limb).
- 100% flat solid #FF00FF magenta background, zero blur, zero anti-aliasing, zero ground shadow,
  zero labels, clean magenta separation between all 4 frames.
- <FOR BACK VIEWS ONLY: Back of head/hair/outfit only, ZERO eyes or face!>
```

---

## 5. Template D — Universal Everyday Action Stamping (4-Frame Loop, `studio_64`)

- **Inputs**: `Image 1 = ref1`, `Image 2 = mannequins/actions/cards/ref2_<action_id>[_NE].png`
- **Aspect Ratio / Resolution**: `16:9`, `2K` (`128×72` virtual grid)

```text
Dress the 4-frame greyscale action mannequin strip in Image 2 as the exact character
from Image 1 performing "<ACTION LABEL>".

STRICT RULES:
- Match Image 2's exact 128x72 coarse virtual pixel grid (~44-48 blocks tall, head ~13-14 blocks wide),
  exact posture, torso tilt, seated/standing knee bend, and hand gesture per frame.
- 100% flat solid #FF00FF magenta background, zero blur, zero anti-aliasing, zero ground shadow.
- PROP SCOPE RULE:
  * If propScope == "none": Draw ONLY the character's body and clothing. STRICTLY ZERO chairs,
    benches, tables, beds, cushions, cups, or background furniture!
  * If propScope == "handheld": Draw the character plus ONLY the tiny handheld <cup/bowl/snack>
    in their hand. STRICTLY ZERO chairs, stools, tables, teapots, or room furniture!
- <IF _NE CARD: Back-right 3/4 view (NE): show back of hair and shoulders, ZERO eyes/front face!>
```

---

## 6. QC Metrics & Failure Recovery

| Symptom | Metric Signal | Root Cause | Fix |
|---|---|---|---|
| **Fine/mixel sub-pixels** | `var_score > 3.0` or `leak_pct > 2.5%` | NB3 copied high-res detail from `ref1` instead of `ref2` coarse grid | Add explicit block count (`head ~13 blocks wide, ~44 blocks tall`) & emphasize `coarse chunky virtual pixel blocks` |
| **Goofy / cartoonish face** | Visual check on `studio_64` / `cozy_48` | Too many facial features in a 10px face | Enforce Face Budget (`ZERO cartoon mouth, ZERO white sclera / thick brows`) |
| **Eyes appearing on back view (`N`/`NE`)** | Visual check | NB3 copied `ref1`'s front face | Add bold `BACK VIEW ONLY — back of hair/cape, ZERO eyes, ZERO face` and omit front-view adjectives |
| **Neighbor frame cape sliver** | Colored dot on cell edge | Wide cape crossed slot midpoint | Auto-pruned by `extract_nb3_strip.py` (`<12%` edge sliver filter); if still large, emphasize wider magenta gap |
| **Loop jump between F4 and F5** | Animation check | `h1` generated from `ref1` instead of `h0` | Pass verified `h0` strip as Image 1 for `h1` (if model echoes `h0`'s same leg stride instead of opposite stride, switch Image 1 back to single `ref1` and explicitly list the F5 opposite-leg swap) |
| **Neon/glow colors eating into `#FF00FF` key** | Missing pixels on sci-fi/cyberpunk outfits | Pink/magenta neon glows blend with `#FF00FF` chroma-key | Use **Electric Cyan (`#00F0FF`)**, **Neon Amber (`#FF8C24`)**, or **Acid Lime** accents instead of pure magenta neon on the character |
| **1px hat-tip / face "pixel boiling" wobble** | `hatTipWobblePx >= 1.0` or `headPixelBoilPct > 14%` | NB3 subtly redraws hats/eyes differently per frame (noticeable at 48×48 zoomed 6×) | Run `assemble_sheet.py --lock-head` (or `tools/stabilize_strip.py --lock-head`) to rigidly lock Frame 1's head+hat onto every frame's vertical walk bob — drops hat wobble to `0.0px` and boiling from ~28% to `< 3%`! |
