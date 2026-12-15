# 持物动作 · 7 套四向白模

[竖劈与横扫对比](./samples/action_reviews/star_compare.gif) · [首批六套情景演示](./samples/action_reviews/held.gif) · [七套四向对照](./samples/action_reviews/held_4dir.gif)

点击动作名打开带道具与特效的透明合成表。每张 512×256，单格 64×64，8 列为时间顺序，4 行依次为东南、西南、东北、西北。原点 `(32, 50)`，事件帧从 1 开始。预览 GIF 为便于比较会重复播放；游戏内按每项播放方式处理。

| 动作 | 动作数据 | 播放 | 关键画面 |
|---|---|---|---|
| [横扫普攻](./mannequins/actions/composites/uni_star_sweep.png) | [uni_star_sweep](./mannequins/actions/meta/uni_star_sweep.json) | 10 FPS 单次 | 第 4–5 帧横向弧光，第 8 帧回到首姿 |
| [竖劈普攻](./mannequins/actions/composites/uni_star_arc.png) | [uni_star_arc](./mannequins/actions/meta/uni_star_arc.json) | 10 FPS 单次 | 第 4–5 帧纵向弧光 |
| [锄头翻土](./mannequins/actions/composites/uni_hoe.png) | [uni_hoe](./mannequins/actions/meta/uni_hoe.json) | 10 FPS 单次 | 第 5–6 帧土屑 |
| [镰刀收割](./mannequins/actions/composites/uni_harvest.png) | [uni_harvest](./mannequins/actions/meta/uni_harvest.json) | 10 FPS 单次 | 第 5 帧收割反馈 |
| [斧头砍树](./mannequins/actions/composites/uni_chop_tree.png) | [uni_chop_tree](./mannequins/actions/meta/uni_chop_tree.json) | 10 FPS 单次 | 第 5 帧木屑 |
| [打开背包](./mannequins/actions/composites/uni_open_pack.png) | [uni_open_pack](./mannequins/actions/meta/uni_open_pack.json) | 6 FPS 末帧定格 | 第 4 帧移到身前，第 7 帧翻盖 |
| [展开地图](./mannequins/actions/composites/uni_open_map.png) | [uni_open_map](./mannequins/actions/meta/uni_open_map.json) | 6 FPS 末帧定格 | 第 3 帧开始展开，第 7 帧阅读 |

## 直接使用与换装

1. 直接播放：只用 `composite`，无须再叠道具。使用最近邻过滤，不要逐帧裁边居中。地块、麦穗、树木和地面阴影仅用于演示，不包含在透明角色表里。
2. 自行换装：每项数据中的 `ref2CardSE` / `ref2CardNE` 指向髋足固定基准的纯角色参考卡。沿用 4×2 多行卡提取，两个方向合成四向。原版姿势保存在 `skeleton`，不含道具。实际换装后请再检查手部、发饰和衣物遮挡。
3. 同一格按以下顺序叠放：`attachments[0].back`（后景）→ `skeleton` 或换装角色 → `attachments[0].sheet`（前景，已留手部空隙）→ `attachments[0].effect`（特效，可关闭）。有意留空的图层帧不是缺图。所有资源路径相对解压后的根目录。
4. `tracks[方向][帧索引]` 给出左右手、脚踝、头部及道具参考点 `propPoint`，索引从 0 起。`events` 是动画提示，不自带游戏交互、碰撞、位移或物品逻辑。

## 完整开发包

在完整包根目录执行 `python3 tools/build_action.py --category held` 只校验七套资源，追加 `--write` 会重建。`python3 tools/preview_held.py --font /path/to/CJK.ttf` 导出预览。运行 `python3 -m http.server 8899 --bind 127.0.0.1` 后打开 `http://127.0.0.1:8899/viewer/`，选择“通用动作 → 持物”，可切换朝向、道具和特效，或逐帧查看。
