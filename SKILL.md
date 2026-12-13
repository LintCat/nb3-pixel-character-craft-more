---
name: nb3-pixel-character-craft
description: >-
  Use this skill when creating, restyling, animating, or extracting true-pixel 2D game
  character sprite sheets (Isometric 8-direction or Top-Down 4-direction idle/walk/run
  cycles and universal everyday NPC actions) with Nano Banana 3 (NB3). Bundles 12
  studio-grade Style Starter character templates (4 body archetypes: 32x32 Chibi,
  48x48 Cozy RPG, 64x64 Studio Iso/RPG, 128x128 Heroic HD × 3 art styles) paired with
  100% clean-room CC0 2-Bone IK greyscale mannequins, lossless virtual-grid extraction,
  auto-mirroring sprite sheet assembly, and game-engine import parameters.
---

# Nano Banana 3 Pixel Character Craft (`nb3-pixel-character-craft`)

**Pick a Studio Style Starter → Restyle it into your character in Nano Banana 3 → Stamp onto CC0 8-Dir / 4-Dir 2-Bone IK Mannequins → Extract & Auto-Assemble a game-ready sprite sheet.**

- **Why Style Starters + Mannequins?** Generating a crisp, studio-grade pixel character from pure text is hard; **restyling an already-perfected Style Starter (`starters/`) in NB3** inherits exact pixel block density, jewel eyes, closed outlines, and 4-tone shading in one shot — then stamping onto our **CC0 V4 2-Bone IK mannequins (`mannequins/`)** locks smooth, zero-wobble animation across all directions.
- **2 camera perspectives**: `iso8` (2:1 Isometric 8-dir) & `topdown4` (3/4 Top-Down 4-dir).
- **4 iconic body archetypes**: `chibi_32` · `cozy_48` · `studio_64` *(Flagship)* · `heroic_128`.
- **12 bundled Style Starters** (`4 archetypes × 3 styles`: Japanese Urban, Eastern Xianxia, Western Fantasy) + **2 bonus Xianxia `studio_64` starters** in [STARTER_CATALOG.json](./starters/STARTER_CATALOG.json).
- **14 universal everyday NPC action skeletons** (`studio_64`, `propScope: none | handheld`) in [ACTIONS_CATALOG.json](./mannequins/actions/ACTIONS_CATALOG.json).

---

## 0. Mandatory Agent Protocol (Read Before Generating Anything!)

1. **Interactive 4-Question Onboarding** — If the user gives a broad request (e.g., *"make a pixel RPG character"*), NEVER guess blindly or burn image credits immediately. Ask/confirm these 4 choices first:
   - **Perspective**: `iso8` (Isometric 8-dir, 10 NB3 calls/cycle) or `topdown4` (Top-Down 4-dir, 6 NB3 calls/cycle)?
   - **Body Archetype**: `chibi_32` (`32×32`), `cozy_48` (`48×48`), `studio_64` (`64×64`, Recommended), or `heroic_128` (`128×128`)?
   - **Starting Point**: Restyle one of our 12 bundled **Style Starters** (`jp_urban` / `cn_xianxia` / `west_fantasy` — fastest & highest quality!) OR use the user's own existing character sprite (`ref1`)?
   - **Animation Scope**: Single-direction **Pilot Test** (2–3 calls), full **Walk** cycle, **Walk + Run + Idle**, or **Universal Everyday NPC Actions** (`studio_64`, 1–2 calls each)?
2. **Strict Workspace Isolation** — **NEVER write user character files into the installed Skill directory!** Create a clean output folder inside the user's current project workspace (e.g., `./pixel_chars/<char_id>/{raw,strips,out}`) and only **read** `starters/`, `mannequins/`, and `tools/` from `<SKILL_DIR>`.
3. **Mandatory Pilot Gate (Anti-Waste Brake)** — Always verify **Step 1 (`ref1` character design)** AND **1 canonical direction (`SE` for `iso8`, or `S` for `topdown4`)** with the user BEFORE batch-generating the remaining directions!
4. **Dual-Channel NB3 Execution (Works Everywhere!)**:
   - **Mode A (Automatic — Agent has image generation tool / API)**: Agent invokes Nano Banana 3 directly (`16:9`, `2K` for strips; `1:1`, `1K` for `ref1`), then runs extraction & assembly automatically.
   - **Mode B (Zero-API Web Relay — Claude Code / Cursor / Gemini / Flow web)**: Agent outputs the exact local file paths for **Image 1** (`starters/...` or `ref1`) and **Image 2** (`mannequins/.../ref2_*.png`) plus the ready-to-copy prompt, tells the user where to save each downloaded image inside `./pixel_chars/<char_id>/raw/`, and once saved runs `extract_nb3_strip.py` + `assemble_sheet.py` automatically!

---

## 1. Choose Archetype, Style Starter & Budget

Inspect [STARTER_CATALOG.json](./starters/STARTER_CATALOG.json) and [MANNEQUIN_CATALOG.json](./mannequins/MANNEQUIN_CATALOG.json).

### 4 Iconic Game Body Archetypes (Paired with Bundled Style Starters)

| Archetype | Cell | Char Height | Proportions | Iconic Benchmarks | NB3 Virtual Grid | Bundled Style Starters (`starters/<arch>/`) |
|---|---|---|---|---|---|---|
| **`chibi_32`** | `32×32` | `22–26px` | `~1.8` heads | Pokémon GBA/DS, Zelda: Minish Cap | `96×54` (`26.7×`) | `jp_urban` · `cn_xianxia` · `west_fantasy` |
| **`cozy_48`** | `48×48` | `33–39px` | `~2.2` heads | Stardew Valley, Eastward, Moonlighter | `128×72` (`20×`) | `jp_urban` · `cn_xianxia` · `west_fantasy` |
| **`studio_64`** *(Flagship)* | `64×64` | `54–59px` | `~2.7` heads | Witchbrook, Sea of Stars, Chrono Trigger | `160×90` (`17.0×`) | `jp_urban` · `cn_xianxia` *(+sister/maple)* · `west_fantasy` |
| **`heroic_128`** | `128×128` | `85–91px` | `~3.7` heads | Fire Emblem, Octopath HD, Castlevania | `256×144` (`10.6×`) | `jp_urban` · `cn_xianxia` · `west_fantasy` |

### Generation Cost / NB3 Call Budget

| Deliverable | Canonical Dirs Generated | Auto-Mirrored Dirs | Total NB3 Calls |
|---|---|---|---|
| **Pilot Validation** (`ref1` restyle + 1 dir 8-frame walk) | `1` dir (`h0` + `h1`) | — | **3 calls** |
| **Full `topdown4` Walk / Run / Idle** (4 dirs × 8 frames) | `S, E, N` (3 dirs) | `W ← E` | **6 calls** |
| **Full `iso8` Walk / Run / Idle** (8 dirs × 8 frames) | `S, SE, E, NE, N` (5 dirs) | `NW←NE`, `W←E`, `SW←SE` | **10 calls** |
| **1 Universal Everyday Action** (`studio_64`, 4 frames) | `SE` (2-dir) or `SE, NE` (4-dir) | `SW←SE`, `NW←NE` | **1–2 calls** |

---

## 2. The 4 Iron Laws of Nano Banana 3 Pixel Sprites

1. **Virtual-Pixel Block Law (`>= 10×` real px per virtual block)**: Always stamp onto our bundled 16:9 `#FF00FF` `ref2` cards (`mannequins/<arch>/<persp>/cards/ref2_<cycle>_<DIR>_<h0|h1>.png`) at `2K`. Never generate small sprites directly at 1×/2×.
2. **Resolution-Aware Pixel Face Budget** *(prevents goofy faces)*:
   - `chibi_32` & `cozy_48`: clean `1×2` dark vertical eyes (+ optional `1px` blush). **NO white sclera, NO eyebrows, NO mouth.**
   - `studio_64`: **56–59px lush studio craft** — expressive **jewel `2×3` colored anime eyes with a crisp `1px` white specular catchlight** framed by cheek side-locks, soft colored closed outlines, silky layered hair highlights. **ZERO cartoon mouth line, ZERO heavy eyebrows, NEVER shrink to 43px dot-eyes.**
   - `heroic_128`: full HD anime pixel eyes, delicate eyebrows, and subtle expression.
3. **Coarse Grid Lock + `h0 -> h1` Continuity + Back-View Zero-Eyes**:
   - Explicitly specify the target virtual block height & head width from [prompt-templates.md](./references/prompt-templates.md) so `var_score < 2.2` and `leak_pct < 0.5%`.
   - Always generate `h0` (F1–F4) first, verify it, then pass the **verified `h0` output as Image 1** for `h1` (F5–F8) to guarantee 100% seamless loops.
   - For back views (`N`, `NE`, `NW`), strictly command: `BACK VIEW ONLY — back of hair & clothing, ZERO eyes or face`.
4. **Core-Band Anti-Wobble Extraction & Zero-Boil Rigid Head/Hat Lock**:
   - Extract every raw 16:9 strip with [extract_nb3_strip.py](./tools/extract_nb3_strip.py) (10×10 full-period phase align, 3×3 core median, `#FF00FF` flood-fill + defringe, seam-sliver prune, and **core face+torso band [38%–70%] X lock** — immune to oversized witch hats!).
   - Stitch & mirror with [assemble_sheet.py](./tools/assemble_sheet.py) — pass **`--lock-head`** (especially recommended for `32×32` / `48×48` or characters with big hats/headgear!) to run [stabilize_strip.py](./tools/stabilize_strip.py)'s **Zero-Boil Rigid Head+Hat Lock**, eliminating 1px AI pixel-boiling on hats/eyes while preserving full limb animation and vertical walk bob!

---

## 3. End-to-End 4-Step Workflow

### Step 1 — Restyle a Style Starter into Your `ref1` (or Use Your Own Sprite)
- Pick the closest starter card: `<SKILL_DIR>/starters/<arch>/<style>_nb3_card.png` (512×512 `#FF00FF`).
- Pass it as **Image 1** to Nano Banana 3 (`1:1`, `1K`) using **Template A (Starter Restyle)** in [prompt-templates.md](./references/prompt-templates.md) to swap hair, outfit, gender, accessories, and palette while keeping 100% identical studio-grade pixel craft.
- Visually inspect `ref1` with the user and lock it before animating!

### Step 2 — Pilot Gate: Stamp 1 Canonical Direction (`h0` → `h1`)
- Pick `<DIR> = SE` (`iso8`) or `S` (`topdown4`).
- **Generate `h0` (F1–F4)**: `Image 1 = ref1`, `Image 2 = <SKILL_DIR>/mannequins/<arch>/<persp>/cards/ref2_<cycle>_<DIR>_h0.png` (`16:9`, `2K`, **Template B**).
- Extract & inspect:
```bash
uv run --with pillow --with numpy python3 <SKILL_DIR>/tools/extract_nb3_strip.py \
  --input pixel_chars/<char>/raw/<char>_<DIR>_h0.jpg \
  --archetype <arch> \
  --ref2 <SKILL_DIR>/mannequins/<arch>/<persp>/cards/ref2_<cycle>_<DIR>_h0.png \
  --output pixel_chars/<char>/strips/<char>_<DIR>_h0.png
```
- **Generate `h1` (F5–F8)**: `Image 1 = verified raw h0`, `Image 2 = .../ref2_<cycle>_<DIR>_h1.png` (`16:9`, `2K`, **Template C**), then extract to `strips/<char>_<DIR>_h1.png`.
- Confirm `leak_pct < 1.5` and visually inspect (`read_file`) with the user before batching remaining directions!

### Step 3 — Batch Remaining Canonical Directions
- Repeat Step 2 for the remaining canonical directions (`S, E, NE, N` for `iso8`; `E, N` for `topdown4`).
- Remember the **Back-View Zero-Eyes Rule** for `N` and `NE`!

### Step 4 — One-Click Assemble, Zero-Boil Stabilize, Auto-Mirror & Honest QC
```bash
uv run --with pillow --with numpy python3 <SKILL_DIR>/tools/assemble_sheet.py \
  --perspective <topdown4|iso8> \
  --archetype <arch> \
  --input-dir pixel_chars/<char>/strips \
  --prefix <char> \
  --output pixel_chars/<char>/out/<char>_walk.png \
  --lock-head \
  --emit-meta
```
- `--lock-head` (or standalone `tools/stabilize_strip.py --lock-head` for a single strip) eliminates 1px AI pixel-boiling on hats, faces, and hair while keeping natural vertical walk bob and limb motion!
- Check the honest QC report (`totalClipFrames`, `maxHatTipWobblePx`, `maxHeadPixelBoilPct`, `maxHeadCxWobblePx`). Visually inspect the assembled sheet (`read_file`) and hand the user the exact FPS & `foot_y` pivot settings from [engine-import-guide.md](./references/engine-import-guide.md).

---

## 4. Universal Everyday NPC Actions (`studio_64` · 14 Templates)

Use `<SKILL_DIR>/mannequins/actions/cards/ref2_uni_*.png` (4-frame loops, see [ACTIONS_CATALOG.json](./mannequins/actions/ACTIONS_CATALOG.json)) with **Template D**:
- **`propScope: none`** (`uni_chat`, `uni_argue`, `uni_happy`, `uni_surprised`, `uni_sad_sigh`, `uni_bow_greet`, `uni_wave_beckon`, `uni_stretch_yawn`, `uni_clap_cheer`, `uni_sleep_bed`, `uni_nap_desk`): **STRICTLY ZERO furniture/chairs/tables/props** so sprites blend seamlessly with your scene's Y-sorted furniture.
- **`propScope: handheld`** (`uni_toast_tea`, `uni_eat_bowl`, `uni_snack`): draw **ONLY the tiny handheld cup/bowl/skewer**; strictly zero tables or stools.
- Assemble 2-dir (`SE → SE, SW`) or 4-dir (`SE, NE → SE, SW, NE, NW`) with `--perspective action2` or `--perspective action4`.

---

## 5. Interactive Local Viewer & Custom Mannequins

- Preview all 12 Style Starters (with one-click prompt copy), all 24 CC0 mannequins, and the playable WASD Top-Down 4-dir sandbox:
```bash
cd <SKILL_DIR> && python3 -m http.server 8899
# Open http://127.0.0.1:8899/viewer/
```
- Regenerate or customize all 24 V4 2-Bone IK mannequins procedurally via `<SKILL_DIR>/tools/build_mannequin_library.py`.
