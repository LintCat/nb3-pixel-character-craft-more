# 四向动作模板扩充清单

**第二批：[7 套分层持物动作](./HELD_ACTIONS.md)**，含竖劈、横扫、锄头翻土、镰刀收割、斧头砍树、打开背包和展开地图。当前合计 46 套，以下保留第一批的记录。

基线：上游 14 套及工作区拾取 1 套，保留原图和命令。新增 24 套主角色（720 帧），双人搭档和道具另计。单格 64×64，行序东南、西南、东北、西北，帧号从 1 起。生成／测试／目检分开记录；仅三项都通过才算完成。

**四向动图**　[战斗](./samples/action_reviews/combat.gif) · [受击](./samples/action_reviews/hit.gif) · [移动](./samples/action_reviews/move.gif) · [生活](./samples/action_reviews/life.gif) · [互动](./samples/action_reviews/social.gif) · [情绪](./samples/action_reviews/mood.gif)

点击动作名查看主角白模，点击 ID 查看帧事件与挂点。[完整动作目录](./mannequins/actions/ACTIONS_CATALOG.json) 包含全部 46 套动作的参考卡路径。

| 类别 | 动作与白模 | ID | 帧数 × 方向 | FPS | 播放 | 关键帧 | 配套 | 生成 | 测试 | 目检 |
|---|---|---|---|---|---|---|---|---|---|---|
| 战斗 | [普攻](./mannequins/actions/uni_attack_skeleton.png) | [uni_attack](./mannequins/actions/meta/uni_attack.json) | 6×4 | 10 | 单次 | 发力 4 | — | ✓ | ✓ | ✓ |
| 战斗 | [连击](./mannequins/actions/uni_combo_skeleton.png) | [uni_combo](./mannequins/actions/meta/uni_combo.json) | 12×4 | 10 | 单次 | 三拍 3、7、10 | — | ✓ | ✓ | ✓ |
| 战斗 | [施法](./mannequins/actions/uni_cast_skeleton.png) | [uni_cast](./mannequins/actions/meta/uni_cast.json) | 8×4 | 10 | 单次 | 释放 6 | — | ✓ | ✓ | ✓ |
| 战斗 | [防御](./mannequins/actions/uni_guard_skeleton.png) | [uni_guard](./mannequins/actions/meta/uni_guard.json) | 4×4 | 10 | 定格 | 就位 4 | — | ✓ | ✓ | ✓ |
| 受击 | [受伤](./mannequins/actions/uni_hurt_skeleton.png) | [uni_hurt](./mannequins/actions/meta/uni_hurt.json) | 4×4 | 10 | 单次 | 反应 2 | — | ✓ | ✓ | ✓ |
| 受击 | [击退](./mannequins/actions/uni_knockback_skeleton.png) | [uni_knockback](./mannequins/actions/meta/uni_knockback.json) | 6×4 | 10 | 单次 | 腾空 3、着地 5 | — | ✓ | ✓ | ✓ |
| 受击 | [倒地](./mannequins/actions/uni_knockdown_skeleton.png) | [uni_knockdown](./mannequins/actions/meta/uni_knockdown.json) | 8×4 | 10 | 定格 | 支撑 7 | — | ✓ | ✓ | ✓ |
| 受击 | [死亡](./mannequins/actions/uni_death_skeleton.png) | [uni_death](./mannequins/actions/meta/uni_death.json) | 12×4 | 10 | 定格 | 落地 10、静止 12 | — | ✓ | ✓ | ✓ |
| 移动 | [翻滚](./mannequins/actions/uni_roll_skeleton.png) | [uni_roll](./mannequins/actions/meta/uni_roll.json) | 8×4 | 10 | 单次 | 倒转 4、落地 7 | — | ✓ | ✓ | ✓ |
| 移动 | [闪避](./mannequins/actions/uni_dodge_skeleton.png) | [uni_dodge](./mannequins/actions/meta/uni_dodge.json) | 6×4 | 10 | 单次 | 侧身 4 | — | ✓ | ✓ | ✓ |
| 移动 | [冲刺](./mannequins/actions/uni_dash_skeleton.png) | [uni_dash](./mannequins/actions/meta/uni_dash.json) | 6×4 | 10 | 单次 | 启动 2、制动 5 | — | ✓ | ✓ | ✓ |
| 移动 | [跳跃](./mannequins/actions/uni_jump_skeleton.png) | [uni_jump](./mannequins/actions/meta/uni_jump.json) | 8×4 | 10 | 单次 | 起跳 3、顶点 5、落地 7 | — | ✓ | ✓ | ✓ |
| 生活 | [钓鱼](./mannequins/actions/uni_fish_skeleton.png) | [uni_fish](./mannequins/actions/meta/uni_fish.json) | 12×4 | 6 | 单次 | 抛线 4、收竿 10 | [独立鱼竿](./mannequins/actions/layers/uni_fish_rod.png) | ✓ | ✓ | ✓ |
| 生活 | [采集](./mannequins/actions/uni_gather_skeleton.png) | [uni_gather](./mannequins/actions/meta/uni_gather.json) | 6×4 | 6 | 单次 | 摘取 4 | — | ✓ | ✓ | ✓ |
| 生活 | [浇水](./mannequins/actions/uni_water_skeleton.png) | [uni_water](./mannequins/actions/meta/uni_water.json) | 8×4 | 6 | 单次 | 倾倒 4–6 | [独立喷壶](./mannequins/actions/layers/uni_water_can.png) | ✓ | ✓ | ✓ |
| 生活 | [种植](./mannequins/actions/uni_plant_skeleton.png) | [uni_plant](./mannequins/actions/meta/uni_plant.json) | 6×4 | 6 | 单次 | 播种 4 | — | ✓ | ✓ | ✓ |
| 互动 | [拥抱](./mannequins/actions/uni_hug_skeleton.png) | [uni_hug](./mannequins/actions/meta/uni_hug.json) | 8×4 | 6 | 单次 | 接触 4–6 | [搭档 B](./mannequins/actions/uni_hug_B_skeleton.png) | ✓ | ✓ | ✓ |
| 互动 | [牵手](./mannequins/actions/uni_hold_hands_skeleton.png) | [uni_hold_hands](./mannequins/actions/meta/uni_hold_hands.json) | 6×4 | 6 | 定格 | 接触 4–6 | [搭档 B](./mannequins/actions/uni_hold_hands_B_skeleton.png) | ✓ | ✓ | ✓ |
| 互动 | [跳舞](./mannequins/actions/uni_dance_skeleton.png) | [uni_dance](./mannequins/actions/meta/uni_dance.json) | 12×4 | 6 | 循环 | 重拍 3、9 | — | ✓ | ✓ | ✓ |
| 互动 | [坐下](./mannequins/actions/uni_sit_skeleton.png) | [uni_sit](./mannequins/actions/meta/uni_sit.json) | 6×4 | 6 | 定格 | 入座 5 | 座面锚点 | ✓ | ✓ | ✓ |
| 情绪 | [哭泣](./mannequins/actions/uni_cry_skeleton.png) | [uni_cry](./mannequins/actions/meta/uni_cry.json) | 8×4 | 6 | 循环 | 抽泣 3、7 | — | ✓ | ✓ | ✓ |
| 情绪 | [生气](./mannequins/actions/uni_angry_skeleton.png) | [uni_angry](./mannequins/actions/meta/uni_angry.json) | 6×4 | 6 | 单次 | 跺脚 4 | — | ✓ | ✓ | ✓ |
| 情绪 | [害羞](./mannequins/actions/uni_shy_skeleton.png) | [uni_shy](./mannequins/actions/meta/uni_shy.json) | 6×4 | 6 | 单次 | 掩面 4 | — | ✓ | ✓ | ✓ |
| 情绪 | [大笑](./mannequins/actions/uni_laugh_skeleton.png) | [uni_laugh](./mannequins/actions/meta/uni_laugh.json) | 8×4 | 6 | 循环 | 笑拍 2、6 | — | ✓ | ✓ | ✓ |

## 验收

- [x] 原有 15 套动作、行走、横版回归。
- [x] 新动作和搭档的两张姿势卡提取、四向合图与透明白模完全一致。
- [x] 双人接触误差不超过 2 像素；挂点、循环、动作末帧和跳跃落点检查。
- [x] 分类预览、逐帧控制、动图解码和关联文件检查。

## 结果和边界

- 24 张主角表、2 张搭档表、52 张姿势卡、24 份动作数据、2 张可选道具表。主角 720 帧，另有搭档 56 帧。姿势卡从左到右、从上到下，格子排列按列×行标注。
- 26 张角色表经提取和镜像合图后完整 RGBA 一致。拥抱与牵手的第 4–6 帧（四向共 24 个接触点）最大挂点误差 0 像素。换成有服饰的角色后请重新检查。
- 12 项 Python 离线测试通过；Node 模拟预览器执行 960 次逐帧绘制。等距和俯视行走验证了旧图轮廓、帧序与裁切，不表示上游素材通过了全部步态指标。没有调用付费模型、没有用真实浏览器或游戏引擎验收。
- [脚本与命令](./README.md) · [角色换装提示](./references/prompt-templates.md) · [锚点与导入](./references/engine-import-guide.md)
