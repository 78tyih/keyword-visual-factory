# 具象小样 · 6 秒镜头提示词（3 条）

按 `editorial-comic-motion/references/motion-brief-template.md` 编写。
全局约束（每条 Prompt 不重复叠加）：

- 风格继承：纯白背景 (#FFFFFF)、灰调墨线、单一低饱和橙红强调色 (#D88060)、图内零文字。
- 镜头：单镜头、固定机位，无切镜、无旋转、无缩放、无音轨。
- 动作：主体完成一个明确、可读的动作，有始有终；结尾必须明显不同于开头。
- 禁止：呼吸、眨眼、亮度脉冲、纯平移缩放当作动作；新物件、新颜色、可读文字；
  warping、morphing、面部或肢体漂移；背景变色；橙红从单焦点扩散成色块。
- 固定结构：每条指定的静态部件必须在每一帧保持形状与空间关系不变。

---

## 01 · 窄桥交接

- 源图：`charts-v2/frames/窄桥交接.png`
- 画面实况：两名衬衫人物分立两座低平台，双手共同托住一台可见风扇与卡阵列的八卡服务器箱；下方一条带细栏杆的窄桥；机箱侧面一条橙红封条是唯一焦点。
- 固定结构：两座平台、窄桥与栏杆轮廓、两人的站位与腿部在每一帧保持不变。
- 允许移动部件：两人的手臂与八卡机箱。
- 期望动作：机箱从左人手中被平稳推向右侧，右人接住并把它落到右平台，结尾桥面上方空出。

`ID: 01 | Camera: locked static`

```
Locked static camera, single continuous shot, 6 seconds. Only the two figures' arms and the eight-GPU server box move: the left person steadily pushes the box horizontally across the gap, the right person receives it and sets it down on the right platform, ending with the space above the bridge empty. Both figures keep their feet fixed on their own platform. The two platforms, the narrow plank bridge and its slim handrail must keep exactly the same shape and position in every frame. Preserve pure white background, black ink line art, grey washes and the single muted orange-red seal stripe on the box; do not spread the accent color. No camera movement, zoom, pan or rotation, no warping or morphing of faces and limbs, no new objects, no readable letters, numbers or symbols, no glow or blur. The final frame must clearly differ from the opening frame.
```

## 06 · 机房推入

- 源图：`charts-v2/frames/机房推入.png`
- 画面实况：一名戴帽工程师蹲在打开的机柜前，双手把带圆形风扇与散热片的八卡服务器托盘沿导轨推入；另一人持空白记录板站在左侧；托盘前端橙红拉手是唯一焦点。
- 固定结构：机柜立柱、柜门、墙体与地面线、导轨、旁站者与空白记录板在每一帧保持不变。
- 允许移动部件：托盘、托盘上的圆形风扇、蹲姿工程师的小臂与手。
- 期望动作：托盘沿导轨完整滑入机柜并卡到位，随后托盘上的风扇开始转动；结尾与开头的托盘位置明显不同。

`ID: 06 | Camera: locked static`

```
Locked static camera, single continuous shot, 6 seconds. Only the eight-GPU server tray, its round fan grilles and the crouching engineer's forearms move: the tray slides straight along its rails into the rack until fully seated, then the visible round fans begin to spin. The standing person, the blank clipboard, the rack pillars, open door, wall and floor baseline and the rails must keep exactly the same shape and position in every frame. Preserve pure white background, black ink line art, grey washes and the single muted orange-red pull handle; do not spread the accent color. No camera movement, zoom, pan or rotation, no warping or morphing of faces and limbs, no new objects, no readable letters, numbers or symbols, no glow or blur. The final frame must clearly differ from the opening frame.
```

## 24 · 转盘定格

- 源图：`charts-v2/frames/转盘定格.png`
- 画面实况：一个带辐条与空白扇形分区的大实体转盘装在支架上，固定轮毂与顶部固定指针；左人伸手贴轮缘，右人抱臂旁观；指针尖端一小块橙红是唯一焦点。
- 固定结构：转盘外圈、支架、轮毂、顶部指针与两人身体在每一帧保持形状与空间关系不变。
- 允许移动部件：转盘内部的辐条与扇形分区（绕固定轮毂刚性旋转）、左人的手。
- 期望动作：内部辐条被拨动后连续转过一个明确角度，减速并停在指针下方某一分区；结尾角度明显不同于开头。

`ID: 24 | Camera: locked static`

```
Locked static camera, single continuous shot, 6 seconds. Only the wheel's internal spokes and blank radial segment divisions rotate rigidly around the fixed hub, after the left person's hand nudges the rim; they decelerate and stop at a clearly different angular position under the fixed pointer. The outer rim, stand, hub, top pointer and both figures' bodies must keep exactly the same shape and position in every frame; do not rotate the whole wheel housing or the image. Preserve pure white background, black ink line art, grey washes and the single muted orange-red pointer tip; do not spread the accent color. No camera movement, zoom, pan or rotation, no warping or morphing, no new objects, no readable letters, numbers or symbols on the segments, no glow or blur. The final frame must clearly differ from the opening frame.
```
