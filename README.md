# 🎨 Nano Banana 3 Pixel Character Craft (`nb3-pixel-character-craft`)

> **Pick a Studio-Grade Pixel Style Starter → Restyle into Your Character in Nano Banana 3 → Stamp onto 100% Clean-Room CC0 8-Dir / 4-Dir 2-Bone IK Mannequins → Extract & Auto-Assemble a Game-Ready Sprite Sheet.**  
> **不用从零硬画像素！挑一个精品风格母版 → Nano Banana 3 一句话改成你的角色 → 套进 100% 原创 CC0 8向/4向 2-Bone IK 白模 → 一键无损提取并自动镜像合图，直接导入 Godot 4 / Unity / Phaser / RPG Maker。**

---

## 📦 What's Included in This Skill? / 你安装后会拿到什么？

Everything below is **100% clean-room original**, bundled right inside this ~11 MB repository (procedural CC0 mannequins, zero 3D-to-pixel blur, ready for commercial indie games):

| Module | What You Get | License |
|---|---|---|
| **⭐ `starters/`** | **12 Studio-Grade Style Starters** (`4 body archetypes × 3 art styles` + 2 bonus Xianxia `64×64` starters), each with a 1:1 transparent pixel PNG, a ready-to-drop `512×512 #FF00FF` NB3 card, and a copyable restyle prompt | **CC0-1.0** |
| **🦴 `mannequins/`** | **24 Procedural V5.2 Soft-Spine + Natural-Arm 2-Bone IK Mannequin Sheets (1,152 frames total, zero clipping)** covering **Isometric 8-Dir (`iso8`)** + **Top-Down 4-Dir (`topdown4`)** × **`idle / walk / run`** × **`32 / 48 / 64 / 128px`**, plus **72 Single-Shot `4:3 2×4` NB3 cards** (all 8 frames in 1 call!) and legacy `16:9` `h0/h1` cards | **CC0-1.0** |
| **🎭 `mannequins/actions/`** | **14 Universal Everyday NPC Action Skeletons** (`studio_64`, 2-dir & 4-dir, 4-frame loops — sleeping, tea-toasting, eating, chatting, arguing, bowing, clapping, waving, stretching, etc.) with strict `propScope` rules (zero furniture baked in!) | **CC0-1.0** |
| **🛠️ `tools/`** | **4 Zero-Setup Python CLI Scripts** (`uv run --with pillow --with numpy`): V5 2-Bone IK generator (`build_mannequin_library.py`), per-slot lossless `2×4` / `1×4` extractor (`extract_nb3_strip.py`), ground-safe stabilizer & gait physics QC (`stabilize_strip.py`), and one-click auto-mirroring sheet assembler (`assemble_sheet.py`) | **MIT** |
| **📖 `SKILL.md` & `references/`** | **Full Agent Runbook** (4-question onboarding, Pilot Gate anti-waste brake, Mode A Auto + Mode B Zero-API Web Relay), battle-tested NB3 prompt cookbook (`prompt-templates.md`), and Godot 4 / Unity / Phaser 3 / RPG Maker import cheat sheet (`engine-import-guide.md`) | **MIT** |
| **🖥️ `viewer/index.html`** | **8-Tab Interactive Local Browser Viewer** with strict integer pixel scaling, 12-starter prompt copier, 8-dir compass inspector, and a **live WASD playable Top-Down 4-dir courtyard sandbox** | **MIT** |

---

## 🦴 1. CC0 Original 8-Direction Isometric 2-Bone IK Mannequins (Walk + Run + Idle)

All 8 isometric directions (`S, SE, E, NE, N, NW, W, SW`) built with an analytic **V5.2 2-Bone IK gait engine** (Richard Williams Contact / Down / Passing / Up curves, heel-strike/toe-off, gentle 2px bob, relaxed curved-elbow arm swing with a continuous far-side arm, 4-tone left/right limb coding so Nano Banana 3 never confuses left vs. right limbs).  
**Only 5 canonical directions (Gold) need NB3 generation — the 3 mirrored directions (Mint) are generated automatically by `assemble_sheet.py`, saving 37.5% generation cost!**

![Isometric 8-Direction CC0 Mannequin Walk and Run Compass](./samples/gifs/demo_iso8_compass_walk.gif)

---

## 📊 2. All 4 Iconic Game Body Archetypes Live in Motion (`32 / 48 / 64 / 128px`)

Never blindly upscale or downscale one skeleton! Each resolution tier has its own anatomically tailored proportions, virtual grid density (`>= 10.6×` real pixels per virtual pixel at NB3 2K), and resolution-aware facial detail budget:

![4 Body Archetypes Live CC0 Mannequin and NB3 Stamped Walk](./samples/gifs/demo_4_archetypes_ik_walk.gif)

| Archetype | Cell | Char Height | Proportions | Reference Games | Single-Shot `2×4` Grid (4:3, 2K) | Split `1×4` Grid (16:9, 2K) |
|---|---|---|---|---|---|---|
| **`chibi_32`** | `32×32` | `22–28px` | `~1.8` heads | Pokémon GBA/DS, Zelda: Minish Cap | **`104×78`** (`22.2×`) ⭐ | `96×54` (`26.7×`) |
| **`cozy_48`** | `48×48` | `33–39px` | `~2.2` heads | Stardew Valley, Eastward, Moonlighter | **`140×105`** (`16.5×`) ⭐ | `128×72` (`20.0×`) |
| **`studio_64`** ⭐ | `64×64` | `54–59px` | `~2.7` heads | Witchbrook, Sea of Stars, Chrono Trigger | **`180×135`** (`12.8×`) ⭐ | `160×90` (`17.0×`) |
| **`heroic_128`** | `128×128` | `85–91px` | `~3.7` heads | Fire Emblem, Octopath HD, Castlevania | *(use `1×4` `h0+h1`)* | **`256×144`** (`10.6×`) ⭐ |

---

## ⭐ 3. 12 Studio-Grade Style Starters (`4 Archetypes × 3 Art Styles`)

Stop fighting pure text prompts to get clean pixel craft. Pick any bundled starter card (`starters/<arch>/<style>_nb3_card.png`), drop it into Nano Banana 3 to redesign hair/outfit/palette into your own character, and keep 100% identical studio pixel quality:

![4 Archetypes x 3 Style Starters](./starters/showcase_style_starters_4x3.png)

---

## ⚡ 4. End-to-End Proof: Starter → 1-Prompt Cyberpunk Restyle → 8-Frame Live Walk (Only 3 NB3 Calls!)

Watch how our cozy **Tokyo Schoolgirl starter** transforms into a **Cyberpunk Neon Hacker Girl** in a single prompt (`0.10%` leak), then locks onto our **CC0 V4 2-Bone IK mannequin** (`0.04%` leak) for a zero-wobble 8-frame isometric walk:

![Cyberpunk End-to-End Animated Demo](./samples/gifs/demo_restyle_cyberpunk_walk.gif)

![Cyberpunk End-to-End Story Breakdown](./samples/restyle_case_cyberpunk/showcase_cyberpunk_restyle_story.png)

---

## 🎮 5. Complete Playable Top-Down 4-Direction Suite (`topdown4`)

Need a classic 4-direction RPG (`S / E / N / W`) instead of 8-dir isometric? Generate **only 3 canonical directions (`S / E / N` = 6 NB3 calls)** — `W` is auto-mirrored from `E` cleanly (`0.00%–0.26%` leak, `0.0px` horizontal head wobble):

![Top-Down 4-Direction Animated Demo](./samples/gifs/demo_topdown4_playable.gif)

![Top-Down 4-Direction Showcase](./samples/topdown4/showcase_topdown4_poster.png)

---

## 🎭 6. 14 Universal Everyday NPC Action Skeletons (`mannequins/actions/`, CC0)

Make towns, teahouses, taverns, and classrooms feel genuinely alive without drawing bespoke animations per NPC. Every template strictly separates character pixels from scene furniture (`propScope: none` or `handheld`-only) so NPCs slot right behind Y-sorted tables and chairs:

![Universal Everyday NPC Actions Animated Demo](./samples/gifs/demo_universal_actions.gif)

| Action ID | Label | Directions | `propScope` | NB3 Calls |
|---|---|---|---|---|
| `uni_sleep_bed` | 🛏️ Sleep in Bed (Breathing) | 2-dir (`SE/SW`) | `none` | 1 |
| `uni_nap_desk` | 💤 Nap on Desk | 4-dir (`SE/SW/NE/NW`) | `none` | 2 |
| `uni_chat` | 💬 Casual Conversation | 4-dir (`SE/SW/NE/NW`) | `none` | 2 |
| `uni_argue` | 💢 Heated Argument | 4-dir (`SE/SW/NE/NW`) | `none` | 2 |
| `uni_happy` | 🎉 Happy Cheer / Jump | 2-dir (`SE/SW`) | `none` | 1 |
| `uni_toast_tea` | 🍵 Seated Tea Toast | 4-dir (`SE/SW/NE/NW`) | `handheld` | 2 |
| `uni_eat_bowl` | 🍚 Seated Eating Bowl | 4-dir (`SE/SW/NE/NW`) | `handheld` | 2 |
| `uni_snack` | 🍡 Standing Snack | 2-dir (`SE/SW`) | `handheld` | 1 |
| `uni_surprised` | ❗ Surprised Startle | 2-dir (`SE/SW`) | `none` | 1 |
| `uni_sad_sigh` | 😔 Sad Sigh | 2-dir (`SE/SW`) | `none` | 1 |
| `uni_bow_greet` | 🙏 Respectful Bow / Salute | 2-dir (`SE/SW`) | `none` | 1 |
| `uni_wave_beckon` | 👋 Wave & Beckon | 2-dir (`SE/SW`) | `none` | 1 |
| `uni_stretch_yawn` | 🥱 Stretch & Yawn | 2-dir (`SE/SW`) | `none` | 1 |
| `uni_clap_cheer` | 👏 Clap & Applaud | 4-dir (`SE/SW/NE/NW`) | `none` | 2 |

![Studio 64 Xianxia Benchmark and Universal Actions](./samples/xianxia_showcase/showcase_xianxia_studio64_display.png)

---

## ⚡ 3-Step Ultra-Simple Workflow & Generation Budget

### 💬 Copy-Paste Agent Prompts (Just Say This After Installing!)
- **试水体验（仅 3 次生图）**：*"用 `nb3-pixel-character-craft`，拿 `studio_64` 的东方仙侠母版改成一个白发红衣女剑客，先试跑 1 个方向的走路动画给我看看。"*
- **俯视 4 向咖啡师（6 次生图，56–59px 顶配档）**：*"Use `nb3-pixel-character-craft` to restyle the `studio_64` `jp_urban` starter (keep full 56–59px height & 2×3 jewel eyes!) into a café barista and generate a complete `topdown4` 4-direction walk spritesheet for Godot 4."*
- **等距 8 向 + 日常动作**：*"用 `nb3-pixel-character-craft`，把我的角色图套上 `studio_64` 的 `iso8` 8向行走，再配一个坐桌喝茶和聊天通用动作。"*

| Target Output | Canonical Dirs Generated | Auto-Mirrored Dirs | Total NB3 Calls (`2×4` V5 ⭐) | Legacy `h0+h1` |
|---|---|---|---|---|
| **Pilot Check** (`ref1` restyle + 1 dir 8-frame walk) | `1` dir (`2×4` card) | — | **2 calls** | 3 calls |
| **Complete `topdown4` Walk / Run / Idle** (4 dirs × 8 frames) | `S, E, N` (3 dirs) | `W ← E` | **3 calls** | 6 calls |
| **Complete `iso8` Walk / Run / Idle** (8 dirs × 8 frames) | `S, SE, E, NE, N` (5 dirs) | `NW←NE`, `W←E`, `SW←SE` | **5 calls** | 10 calls |
| **Universal Everyday NPC Action** (`studio_64`, 4 frames) | `SE` (2-dir) / `SE, NE` (4-dir) | `SW←SE`, `NW←NE` | **1–2 calls** | 1–2 calls |

> Works in **both Mode A** (Agent built-in image tool / API) and **Mode B** (Zero-API Web Relay with Gemini / Flow / AI Studio — your agent prepares exact `ref1`/`ref2` paths + prompts, and runs extraction & assembly as soon as you drop the downloaded images into `raw/`).

---

## 🚀 Installation / 安装为 Agent Skill

Works with **Antigravity**, **Claude Code**, **Cursor**, **Codex**, or standalone CLI + Gemini/Flow web!

```bash
# Antigravity (global — one-line install)
git clone https://github.com/cayden970207/nb3-pixel-character-craft.git ~/.gemini/config/skills/nb3-pixel-character-craft

# Or project-local (.agents/skills/ — works across Antigravity / Claude Code / Cursor / Codex)
git clone https://github.com/cayden970207/nb3-pixel-character-craft.git ./.agents/skills/nb3-pixel-character-craft
```

---

## 🛠️ CLI Quickstart & Interactive Viewer

All Python tools run zero-setup with [`uv`](https://docs.astral.sh/uv/) (requires only `pillow` + `numpy`):

```bash
# 1. Extract all 8 frames directly from a single-shot 4:3 2x4 NB3 output (--layout auto also supports 16:9 1x4!)
uv run --with pillow --with numpy python3 tools/extract_nb3_strip.py \
  --input my_char/raw/hero_SE_2x4.jpg \
  --archetype studio_64 \
  --output my_char/strips/hero_SE_2x4.png

# 2. One-click assemble + auto-mirror + honest Gait Physics QC (foot planting, bob span, neck shear!)
uv run --with pillow --with numpy python3 tools/assemble_sheet.py \
  --perspective topdown4 \
  --archetype studio_64 \
  --input-dir samples/topdown4 \
  --prefix cn_wuxia_studio_64 \
  --output my_char/out/cn_wuxia_walk_4dir.png \
  --emit-meta

# (Optional — 32x32 / 48x48 oversized hats only) Rigid head+hat stabilizer
uv run --with pillow --with numpy python3 tools/stabilize_strip.py \
  --input my_char/out/witch_SE_walk.png \
  --output my_char/out/witch_SE_walk_zero_boil.png \
  --lock-head

# 3. Launch the 8-tab Interactive Viewer (Style Starter Gallery + 8-Dir Compass + WASD Sandbox!)
python3 -m http.server 8899
# Open http://127.0.0.1:8899/viewer/
```

See [references/engine-import-guide.md](./references/engine-import-guide.md) for Godot 4, Unity, Phaser 3, and RPG Maker `foot_y` pivot & FPS cheat sheets.

---

## 📁 Repository Structure

```text
nb3-pixel-character-craft/
├── SKILL.md                       # Main Agent Skill instructions, onboarding & dual-channel guide
├── README.md                      # Bilingual visual tour & quickstart
├── LICENSE                        # Dual License: CC0-1.0 (art/starters/mannequins) + MIT (code)
├── starters/                      # ⭐ 12 Studio-Grade Style Starters (4 archetypes × 3 styles)
│   ├── STARTER_CATALOG.json       # Machine-readable catalog + copyable restyle prompts
│   ├── showcase_style_starters_4x3.png
│   └── {chibi_32,cozy_48,studio_64,heroic_128}/
├── mannequins/                    # 🦴 100% Clean-Room CC0 V5.2 2-Bone IK Mannequins (1,152 frames)
│   ├── MANNEQUIN_CATALOG.json
│   ├── {chibi_32,cozy_48,studio_64,heroic_128}/{iso8,topdown4}/
│   └── actions/                   # 14 CC0 universal everyday NPC action skeletons & cards
├── references/
│   ├── prompt-templates.md        # Restyle, h0/h1 stamping, action & troubleshooting prompts
│   └── engine-import-guide.md     # Godot 4 / Unity / Phaser 3 / RPG Maker pivot & FPS guide
├── tools/
│   ├── build_mannequin_library.py # Procedural V5.2 2-Bone IK CC0 mannequin generator
│   ├── extract_nb3_strip.py       # Lossless virtual-grid extractor + head-core anti-wobble
│   └── assemble_sheet.py          # One-click sheet stitcher, auto-mirror & QC auditor
├── samples/                       # Verified showcase posters, 5 animated GIFs & playable strips
└── viewer/
    └── index.html                 # 8-tab integer-zoom live previewer + WASD playable sandbox
```

---

## 📜 License

- **All Style Starters, Mannequins, `ref2` Pose Cards, and Action Skeletons (`starters/`, `mannequins/`, `samples/`)**: **CC0 1.0 Universal (Public Domain)** — 100% clean-room original; free for commercial and indie games with no attribution required.
- **All Scripts, Viewer, and Documentation (`tools/`, `viewer/`, `*.md`)**: **MIT License**.
