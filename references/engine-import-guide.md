# Game Engine Import Cheat Sheet (Godot 4 · Unity · Phaser 3 · RPG Maker)

Every sprite sheet assembled by `tools/assemble_sheet.py` uses **strict uniform square cells**, **nearest-neighbor crisp pixels**, and a **consistent `foot_y` ground baseline** so Y-sorting and furniture occlusion line up pixel-for-pixel.

---

## 1. Ground Pivot (`foot_y`) & Recommended Playback FPS

| Archetype | Cell Size | `foot_y` (px from top) | Ground Pivot (`x, y`) | Bottom Margin (`cell - foot_y`) |
|---|---|---|---|---|
| **`chibi_32`** | `32×32` | `27` | `(16, 27)` | `5px` |
| **`cozy_48`** | `48×48` | `40` | `(24, 40)` | `8px` |
| **`studio_64`** | `64×64` | `58` | `(32, 58)` | `6px` |
| **`studio_64` actions (`uni_pickup` and D+)** | `64×64` | `50` | `(32, 50)` | `14px` |
| **`heroic_128`** | `128×128` | `110` | `(64, 110)` | `18px` |
| **`side_chibi_64`** *(V2 `side2`)* | `64×64` | `59` | `(32, 59)` | `5px` |

### Recommended Animation FPS

| Cycle | Frame Count | Recommended FPS | Loop |
|---|---|---|---|
| **Walk** | `8` | **`8–10 FPS`** (`9 FPS` sweet spot) | Yes |
| **Run** | `8` | **`11–13 FPS`** (`12 FPS` sweet spot) | Yes |
| **Idle** | `8` | **`5–7 FPS`** | Yes |
| **Universal Everyday Actions** | `4` | **`4–6 FPS`** | Yes, except one-shot interactions such as `uni_pickup` (collect on frame 3, then return to idle) |
| **D+ combat, hit, move** | `4/6/8/12` | `10 FPS` | Read `playback` per action |
| **D+ life, social, mood** | `6/8/12` | `6 FPS` | Read `playback` per action |
| **D+ held** | `8` | `10 FPS` or `6 FPS` | `once` for star effects and farming; `hold` for backpack and map |
| **`side2` 2D Side-Scroller Walk (`walk1`)** | `4` | **`5.55 FPS`** (`180ms/frame` sweet spot!) | Yes |
| **`side2` 2D Side-Scroller Run / Dash** | `4` | **`8–9 FPS`** (`115–125ms/frame`) | Yes |
| **`side2` 2D Side-Scroller Idle / Jump** | `4` | **`4–6 FPS`** (Jump: loop `No`) | Idle: Yes / Jump: No |

### Row Index Order (Matches `.meta.json`)
- **`topdown4`** (`4 rows × 8 cols`): Row `0 = S (Down)`, `1 = E (Right)`, `2 = N (Up)`, `3 = W (Left)`
- **`iso8`** (`8 rows × 8 cols`): Row `0 = S`, `1 = SE`, `2 = E`, `3 = NE`, `4 = N`, `5 = NW`, `6 = W`, `7 = SW`
- **`side2`** (`2 rows × 4 cols`, `256×128` for `side_chibi_64`): Row `0 = R (Right)`, `1 = L (Left, auto-mirrored)`
- **`action2`** (`2 rows × 4 cols`): Row `0 = SE`, `1 = SW`
- **`action4`** (`4 rows × frames cols`): Row `0 = SE`, `1 = SW`, `2 = NE`, `3 = NW`

### D+ 四向扩展动作导入

- `mannequins/actions/meta/<id>.json` 与目录中的资源路径均从仓库根目录解析。`frames` 为列数，帧号和 `events[].frame` 从 **1** 开始；数组索引 `i = frame - 1`，取图区域 `(64*i, 64*row, 64, 64)`。`tracks[dir][i]` 中的双手、脚踝、头、座面均为单格左上角起算的像素坐标；横翻坐标使用 `63-x`。
- `once` 播完切回待机；`hold` 停在末帧，直到游戏切换状态；`loop` 循环。移动动画原地制作，平面位移交给游戏控制。跳跃白模已经画出离地高度，别重复加跳高。动作基准是 `(32,50)`，与新版行走 `(32,58)` 不同；切换时按各自锚点落在同一个世界位置。动作沿用旧日常白模体型，不是 56–59px 的新版行走体型，正式角色需另做比例匹配。
- 双人：`partner.skeleton` 与主图取相同的行和列。A 固定不动，B 加 `partner.offsets[dir][i]`，`partner.behind[dir]` 为真时先画 B；不要再翻转 B。`partner.contacts` 记录要对齐的帧与手，`partnerTracks` 是 B 自身格内坐标。换装后复核手部相接。
- 鱼竿、喷壶从 `attachments[].sheet` 同格取出，原位覆盖角色即可；如自行换道具，则使用对应的手部挂点，不要再叠原图层。座椅按 `seat` 放置。场景家具、粒子、角色位移、判定及状态机不属于白模包。
- 新增的 [持物组](../HELD_ACTIONS.md) 可直接用 `composite` 或按 `back → skeleton → sheet → effect` 叠图，二选一。特效用透明逐帧图片，不依赖引擎粒子系统。`propPoint` 是每帧道具的显示参考点，非碰撞或移动坐标。

---

## 2. Godot 4 (10-Second Setup)

1. Project Settings → Rendering → Textures → Default Texture Filter: **`Nearest`** (disables blurry bilinear filtering).
2. Add a `Sprite2D` under your `CharacterBody2D` (with `Y Sort Enabled = true` on the parent tilemap/world):
   - **Texture**: drop `<char>_walk.png`
   - **Animation → Hframes**: `8` (`4` for universal actions)
   - **Animation → Vframes**: `4` (`topdown4`) or `8` (`iso8`)
   - **Offset → Centered**: `ON`, **Offset Y**: `-(foot_y - cell/2)` — e.g. for `studio_64`: `-(58 - 32) = -26px` so the node's `(0, 0)` origin sits directly between the character's feet!

---

## 3. Unity (2D URP / Built-In)

1. Select `<char>_walk.png` in Project Inspector:
   - **Texture Type**: `Sprite (2D and UI)`
   - **Sprite Mode**: `Multiple`
   - **Pixels Per Unit**: `32` (or `16`/`64` matching your tilemap)
   - **Filter Mode**: **`Point (no filter)`**
   - **Compression**: **`None`** (prevents pixel color banding!)
2. Open **Sprite Editor → Slice → Grid By Cell Size** (`32×32` / `48×48` / `64×64` / `128×128`), set **Pivot = Custom** with normalized Y = `(cell - foot_y) / cell` (e.g. `studio_64`: `X = 0.5, Y = 6/64 = 0.09375`), click **Slice → Apply**.

---

## 4. Phaser 3 / HTML5 Canvas

```js
// Preload (set pixelArt: true in Phaser.Game config!)
this.load.spritesheet('hero_walk', 'out/hero_walk_4dir.png', {
  frameWidth: 64,
  frameHeight: 64,
});

// Create animations (topdown4 row order: 0=S, 1=E, 2=N, 3=W)
['S', 'E', 'N', 'W'].forEach((dir, row) => {
  this.anims.create({
    key: `hero_walk_${dir}`,
    frames: this.anims.generateFrameNumbers('hero_walk', { start: row * 8, end: row * 8 + 7 }),
    frameRate: 9,
    repeat: -1,
  });
});

// Set foot anchor (studio_64: foot_y = 58 -> 58 / 64 = 0.90625)
hero.setOrigin(0.5, 58 / 64);
```

---

## 5. RPG Maker MZ / MV Notes
- RPG Maker's native `$char.png` uses `3 columns × 4 rows` (`Down, Left, Right, Up`). To adapt a `topdown4` sheet (`8 cols × 4 rows`), either install a standard 8-frame movement plugin (e.g., VisuStella / Galv Character Frames) or pick frames `[F1, F3, F5]` with row order `[0, 3, 1, 2]`.
