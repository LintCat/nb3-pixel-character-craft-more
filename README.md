# 🎨 Nano Banana 3 Pixel Character Craft (`nb3-pixel-character-craft`)

> **Pick a Studio-Grade Pixel Style Starter → Restyle into Your Character in Nano Banana 3 → Stamp onto 100% Clean-Room CC0 8-Dir / 4-Dir 2-Bone IK Mannequins → Extract & Auto-Assemble a Game-Ready Sprite Sheet.**  
> **不用从零硬画像素！挑一个精品风格母版 → Nano Banana 3 一句话改成你的角色 → 套进 100% 原创 CC0 8向/4向白模 → 一键无损提取并自动镜像合图，直接导入 Godot / Unity / Phaser。**

---

## 🖼️ Flagship Showcase: 4 Body Archetypes × 3 Studio-Grade Style Starters

Every starter below is bundled in `starters/` as both a **1:1 transparent pixel PNG** and a **ready-to-drop 512×512 `#FF00FF` NB3 card**, paired directly with its matching **CC0 V4 2-Bone IK 8-dir & 4-dir mannequins**:

![4 Archetypes x 3 Style Starters](./starters/showcase_style_starters_4x3.png)

---

## ⚡ Live Proof: Starter → 1-Prompt Cyberpunk Restyle → 8-Frame Live Walk (3 NB3 Calls!)

Watch how a cozy **Tokyo Schoolgirl starter** transforms into a **Cyberpunk Neon Hacker Girl** in one prompt (preserving 100% identical pixel craft), then locks onto our **CC0 V4 2-Bone IK mannequin** for a silky 8-frame isometric walk:

![Cyberpunk End-to-End Animated Demo](./samples/gifs/demo_restyle_cyberpunk_walk.gif)

![Cyberpunk End-to-End Story Breakdown](./samples/restyle_case_cyberpunk/showcase_cyberpunk_restyle_story.png)

---

## ⚡ 3-Step Ultra-Simple Workflow / 3 步极速上手

1. **Pick Your Tier & Style Starter (`starters/`)**: Choose `32×32` Chibi, `48×48` Cozy RPG, `64×64` Studio Craft *(Recommended)*, or `128×128` Heroic HD — across Japanese Urban, Eastern Xianxia, or Western Fantasy.
2. **Restyle in Nano Banana 3**: Drop `starters/<arch>/<style>_nb3_card.png` into NB3 (Agent built-in tool OR Gemini / Flow web!) and swap the hair, outfit, gender, and colors into your own character — **100% inheriting the exact pixel block density, jewel eyes, closed outlines, and 4-tone shading**.
3. **Stamp onto CC0 8-Dir / 4-Dir Mannequins & Assemble**: Pair your new character with `mannequins/<arch>/<iso8|topdown4>/cards/ref2_*.png`, then run `extract_nb3_strip.py` + `assemble_sheet.py` for zero-mixel, zero-wobble (`0.0px`), auto-mirrored engine sprite sheets!

### 💬 Copy-Paste Agent Prompts (Just Say This After Installing!)
- **试水体验（仅 3 次生图）**：*"用 `nb3-pixel-character-craft`，拿 `studio_64` 的东方仙侠母版改成一个白发红衣女剑客，先试跑 1 个方向的走路动画给我看看。 "*
- **俯视 4 向 RPG（6 次生图）**：*"Use `nb3-pixel-character-craft` to restyle the `cozy_48` `jp_urban` starter into a café barista and generate a complete `topdown4` 4-direction walk spritesheet for Godot 4."*
- **等距 8 向 + 日常动作**：*"用 `nb3-pixel-character-craft`，把我的角色图套上 `studio_64` 的 `iso8` 8向行走，再配一个坐桌喝茶和聊天通用动作。"*

### 📊 Generation Cost / Call Budget

| Target Output | Canonical Dirs Generated | Auto-Mirrored Dirs | Total NB3 Calls |
|---|---|---|---|
| **Pilot Check** (`ref1` restyle + 1 dir 8-frame walk) | `1` dir (`h0` + `h1`) | — | **3 calls** |
| **Complete `topdown4` Walk / Run / Idle** (4 dirs × 8 frames) | `S, E, N` (3 dirs) | `W ← E` | **6 calls** |
| **Complete `iso8` Walk / Run / Idle** (8 dirs × 8 frames) | `S, SE, E, NE, N` (5 dirs) | `NW←NE`, `W←E`, `SW←SE` | **10 calls** |
| **Universal Everyday NPC Action** (`studio_64`, 4 frames) | `SE` (2-dir) / `SE, NE` (4-dir) | `SW←SE`, `NW←NE` | **1–2 calls** |

---

## 🎮 More Verified Live Results / 更多实机验收样张

### 1. Complete Playable Top-Down 4-Direction Suite (`topdown4`)
Only `S / E / N` generated (6 NB3 calls total), `W` auto-mirrored from `E` — `0.00%–0.26%` mixel leak, `0.0px` horizontal head wobble:

![Top-Down 4-Direction Animated Demo](./samples/gifs/demo_topdown4_playable.gif)

![Top-Down 4-Direction Showcase](./samples/topdown4/showcase_topdown4_poster.png)

### 2. `studio_64` Production Benchmark & 14 Universal Everyday NPC Actions
Real production-grade Xianxia characters (`青云剑仙`, `红枫剑修`, `青云大师姐`) alongside our clean-room `studio_64` V4 IK walk cycle and multi-direction everyday NPC actions (`propScope: none | handheld` — zero furniture baked into sprites!):

![Universal Everyday NPC Actions Animated Demo](./samples/gifs/demo_universal_actions.gif)

![Studio 64 Xianxia Benchmark and Universal Actions](./samples/xianxia_showcase/showcase_xianxia_studio64_display.png)

### 3. True 1:1 Relative Pixel Scale Comparison (`32px` vs `48px` vs `64px` vs `128px`)
![Same Character Across 4 Archetypes](./samples/modern_boy/showcase_4_archetypes_true_scale.png)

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
# 1. Extract a crisp 4-frame transparent strip from a raw 16:9 NB3 output
uv run --with pillow --with numpy python3 tools/extract_nb3_strip.py \
  --input my_char/raw/hero_S_h0.jpg \
  --archetype studio_64 \
  --ref2 mannequins/studio_64/topdown4/cards/ref2_walk_S_h0.png \
  --output my_char/strips/hero_S_h0.png

# 2. One-click assemble + auto-mirror + automated zero-clip/zero-wobble QC
uv run --with pillow --with numpy python3 tools/assemble_sheet.py \
  --perspective topdown4 \
  --archetype studio_64 \
  --input-dir samples/topdown4 \
  --prefix cn_wuxia_studio_64 \
  --output my_char/out/cn_wuxia_walk_4dir.png \
  --emit-meta

# 3. Launch the 8-tab Interactive Viewer (Style Starter Gallery + WASD Playable Sandbox!)
python3 -m http.server 8899
# Open http://127.0.0.1:8899/viewer/
```

See [references/engine-import-guide.md](./references/engine-import-guide.md) for Godot 4, Unity, Phaser 3, and RPG Maker `foot_y` pivot & FPS cheat sheets.

---

## 📁 Repository Structure

```text
nb3-pixel-character-craft/
├── SKILL.md                       # Main Agent Skill instructions, onboarding & dual-channel guide
├── README.md                      # Bilingual overview & visual showcase
├── LICENSE                        # Dual License: CC0-1.0 (art/starters/mannequins) + MIT (code)
├── starters/                      # ⭐ 12 Studio-Grade Style Starters (4 archetypes × 3 styles)
│   ├── STARTER_CATALOG.json       # Machine-readable catalog + copyable restyle prompts
│   ├── showcase_style_starters_4x3.png
│   ├── chibi_32/                  # 32x32 starter sprites + 512x512 #FF00FF NB3 cards
│   ├── cozy_48/                   # 48x48 starter sprites + 512x512 #FF00FF NB3 cards
│   ├── studio_64/                 # 64x64 Flagship starters (+ Xianxia bonus starters)
│   └── heroic_128/                # 128x128 Heroic HD starters (+ Qingyun HD walk strip)
├── mannequins/                    # 🦴 100% Clean-Room CC0 V4 2-Bone IK Mannequins (1,152 frames)
│   ├── MANNEQUIN_CATALOG.json
│   ├── {chibi_32,cozy_48,studio_64,heroic_128}/{iso8,topdown4}/
│   └── actions/                   # 14 CC0 universal everyday NPC action skeletons & cards
├── references/
│   ├── prompt-templates.md        # Restyle, h0/h1 stamping, action & troubleshooting prompts
│   └── engine-import-guide.md     # Godot 4 / Unity / Phaser 3 / RPG Maker pivot & FPS guide
├── tools/
│   ├── build_mannequin_library.py # Procedural V4 2-Bone IK CC0 mannequin generator
│   ├── extract_nb3_strip.py       # Lossless virtual-grid extractor + head-core anti-wobble
│   └── assemble_sheet.py          # One-click sheet stitcher, auto-mirror & QC auditor
├── samples/                       # Verified showcase posters & playable strips
└── viewer/
    └── index.html                 # 8-tab integer-zoom live previewer + WASD playable sandbox
```

---

## 📜 License

- **All Style Starters, Mannequins, `ref2` Pose Cards, and Action Skeletons (`starters/`, `mannequins/`, `samples/`)**: **CC0 1.0 Universal (Public Domain)** — 100% clean-room original; free for commercial and indie games with no attribution required.
- **All Scripts, Viewer, and Documentation (`tools/`, `viewer/`, `*.md`)**: **MIT License**.
