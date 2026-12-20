## Q0

**结论：**“画面在运转”必须同时满足“多个语义部件发生有因果关系的状态变化”和“变化具有可读的空间/形态运动”；只有一个小方块沿蓝线移动，则判定为失败。

**理由：**当前方案主要是改色，变化像素中 86.3% 为 `recolor_only`，没有证明部件完成了动作。单独扩大变化面积也不够，必须验证部件状态、动作拓扑和因果依赖。

**具体做法：**

1. **有效参与面积**

   定义每帧相对首帧的变化像素占比 `p(t)`，但排除单独的波前标记。

   - 拍末 `p(t_end) ≥ 0.12`
   - 至少 3 个空间分离的语义部件组参与
   - 每组面积占画面的 `≥0.015`，或占自身 ROI 的 `≥0.20`

   这能排除只移动 7–11px 小方块的情况。当前中位变化占比约 0.023，但主要是改色，因此该指标必须与下面指标组合使用。

2. **部件状态变化比例**

   对每个 ROI 计算形状、填充、长度、角度、连通性或部件位置的变化，区分 `recolor_only` 与 `shape/topology/rigid_motion`。

   - 非纯改色变化占全部有效变化的 `≥40%`
   - 至少 2 个部件组出现非纯改色变化
   - 仅颜色变化不得占有效变化 `>60%`

   小方块移动通常只影响一个窄 ROI，且没有多个部件的状态变化。

3. **因果依赖消融**

   删除主体拍或首个源状态，重新渲染后检查后续拍。

   - 禁用前置拍后，后续目标状态完成度应下降 `≥25%`
   - 后续拍不能在前置拍被删除时仍保持 `≥90%` 完成

   这能区分真实因果链和“多个 ROI 只按时间改色”。当前次级分区完成度保留 0.998，说明现有方案不合格。

4. **动作签名**

   为每张图记录部件组的状态向量：

   `fill_level / span / angle / position / connectivity / active_group`

   - 至少 3 个部件组发生状态变化
   - 至少 2 个状态维度发生变化
   - 相邻拍状态差异 `≥0.10`
   - 末拍与上一拍状态差异 `<0.02`，并连续保持至少 `0.5s`

   只有一个波前标记会表现为单一位置维度变化，无法通过该判据。

---

## Q1

**结论：**三类语义必须使用不同动作族；运输通道可在严格约束下完成，轮盘的真实转动必须放宽局部线稿约束，机房可先用模块级状态运转，若源图已有风扇/转子，再放宽局部旋转。

### (a) 运输通道：`ordered_distribution + span_close + terminal_commit`

**参与部件：**既有主通路线、分叉线、节点、终端模块或末端 ROI。

**动作顺序：**

1. 源端已有蓝线从淡蓝变为深蓝，表示启动；
2. 主通路的连续段按空间顺序完成填充；
3. 分叉通路按因果顺序依次激活；
4. 末端节点或终端模块完成填充并冻结。

**首态与终态：**

- 首态：路径大部分为黑灰线稿，已有蓝色仅作为静态强调。
- 终态：主通路、分叉通路和目标节点形成连续的深蓝状态链。
- 差异：至少三组分离 ROI 的连续通路状态改变，而非单一波前标记移动。

**严格约束下可行：**

- 既有蓝线的分段通电；
- 既有节点的实心填充；
- 既有通路内部的填充长度增加；
- 既有终端的状态切换。

**需要放宽：**

- 若原图只有细线，没有可填充的通路面积，则必须允许语义 mask 内实心蓝填充。
- 不需要移动黑灰线稿。

### (b) 轮盘：`arc_close + indexed_rotation`

**参与部件：**源图中已有圆环、轮盘、辐条、刻度状重复结构或中心轴线。

**动作顺序：**

1. 中心轴或圆环先进入激活状态；
2. 轮盘上的既有辐条/分区按固定角度旋转；
3. 外环或相邻分区跟随完成同角速度或分段角速度；
4. 停在一个明确的新角度并冻结。

**首态与终态：**

- 首态：轮盘处于原始角度，内部结构未旋转。
- 终态：同一轮盘内部结构完成约 `30°–90°` 的局部旋转，中心和外部构图不变。
- 差异：部件几何位置改变，而不是仅改变颜色。

**严格约束下可行：**

- 只能做环形区域的分段填充、弧段闭合或状态指示。
- 这不等于真正的“轮盘转动”。

**必须放宽：**

- 允许预先声明的轮盘局部线稿旋转；
- 允许轮盘内部既有线条随局部 mask 旋转；
- 背景、机位、轮盘外部线稿保持不动。

如果源图没有真实轮盘、辐条或可旋转结构，则不能新增；只能把该图归入“环形状态闭合”而不能声称是转动。

### (c) 机房：`module_startup + ordered_distribution + terminal_commit`

**参与部件：**既有机房模块、重复设备框、连接线、节点、机柜内部的线条或区块。

**动作顺序：**

1. 一个源模块启动；
2. 相邻模块按空间或连接关系依次进入工作态；
3. 连接线与多个设备模块形成连续运行链；
4. 全部已声明模块进入稳定工作态并冻结。

**首态与终态：**

- 首态：设备模块均为黑灰线稿，少量蓝色状态存在。
- 终态：多个设备模块内部填充、连接状态和节点状态已经累积完成。
- 差异：至少三个设备 ROI 和两条连接关系发生变化。

**严格约束下可行：**

- 模块内部既有区域的蓝色填充；
- 节点激活；
- 既有连接线分段通电；
- 设备组按顺序启动。

**需要放宽：**

- 如果用户明确要求“风扇转动”或“转子运行”，必须允许该部件的局部旋转。
- 如果只有抽象机柜而没有风扇、叶片等结构，不得凭空添加旋转物，只做模块级运转。

---

## Q2

### ① 局部线稿运动

**结论：必须放宽，但只对预先声明的运动部件局部放宽。**

**理由：**轮盘、风车、叶片、转子等动作的本质是几何位置变化。若所有黑灰线稿都锁死，只能做改色或填充，无法验收为“转动”。

**具体做法：**

- 允许局部 ROI 内的既有线稿做旋转、轻微形变或局部位移；
- 不允许背景、机位、整体线稿、非运动部件变化；
- 每个运动部件声明 `mask / pivot / angle / duration / easing`；
- 旋转角度建议 `30°–90°`，角度变化必须可由轮廓匹配检测；
- 旋转区域外的新增变化占比保持 `<0.001`。

**代价：**

- 原有“黑灰线稿完全不动”验收规则需要拆成背景锁定和局部运动白名单；
- 抗锯齿可能产生少量新灰度像素，需要单独设置边缘容差；
- 需要增加几何运动检测。

### ② 语义 mask 内蓝色填充

**结论：必须放宽，但只对语义 mask 内的实心填充放宽。**

**理由：**运输通道和机房设备若只有细蓝线，无法表现通路容量、模块启动和终端成立。扩大波前标记已经证明会造成 off-blue 和视觉污染，应该把新增蓝色限制在语义部件内部。

**具体做法：**

- 预先声明 `transport_path / node / module / target` 等 mask；
- 只允许 mask 内使用 `#4F8CFF` 或已批准的深蓝态；
- mask 外新增蓝色像素保持 `<0.0005`；
- 单个 mask 的填充面积增长不超过其原始面积或语义边界；
- 仍禁止 glow、blur、trail、粒子和高斯光斑。

**最小必要改动：**

将约束从“黑灰线稿不动、蓝色不新增”改成：

> “背景、机位和非运动线稿不动；仅允许预先声明的运动部件局部旋转/形变，以及预先声明的语义 mask 内实心蓝填充。”

这足以解决冲突，不需要放宽全画面颜色或整体构图。

---

## Q3

### 路线 A：代码语义状态机，推荐

**结论：推荐路线 A。**

**做法：**

复用 `storyboard.json`、`beat-specs.json`、`compose_storyboard_beats.py`、现有 ROI/events/`subject_roi`/`planned_roi_participation` 设施，增加：

- `fill_level`
- `span_close`
- `arc_close`
- `ordered_distribution`
- `local_rotation`
- `terminal_commit`

每张图先标注语义部件和依赖关系，再生成四拍状态帧。8 种构图分别映射到不同动作：

- 三段横向链：源端→中继→目标端；
- 中心辐射：中心控制→辐射分配→外围节点；
- 上下镜像：上层输入→中段转换→下层输出；
- 等距剖面：剖面层逐层启动；
- 七层堆叠：底层源→中层传导→顶层结果；
- 三卡外环：中心控制→三卡依次激活；
- 漏斗：入口→收束→出口；
- 散点弧：弧线分布→节点归并→终态聚合。

**代价：**

- 需要逐图建立语义 mask 和动作 spec；
- 轮盘类需要局部旋转白名单；
- 对原图结构依赖较强，不能完全自动化。

**上限：**

- 能做可靠的填充、分段通电、状态累积和局部几何运动；
- 不能生成原图不存在的复杂机械结构或自然物理细节。

### 路线 B：代码状态机 + 局部生成式真运动

**做法：**

代码负责静态构图、mask、时间轴、四拍因果和终态；只对轮盘、叶片、复杂机房局部 ROI 使用图生视频或局部运动生成，再通过 mask 合成回主画面。

**代价：**

- 需要处理线稿漂移、幻觉、新增蓝块和边缘污染；
- 生成结果难以稳定量化；
- 逐图修复成本较高。

**上限：**

- 可以获得更自然的局部转动和机械运动；
- 难以保证 50 张之间的风格、几何和终态一致。

**建议：**

只把生成式运动作为 3–5 张困难样本的备选，不做 50 张全量。固定预算应为：

- 第一轮：3 张代表性样本；
- 第二轮：最多 5 张困难样本；
- 单张最多 2 次生成与 1 次人工/代码合成修复；
- 若仍无法通过 mask、漂移和终态指标，回退代码方案。

### 路线 C：纯代码局部刚体运动

**做法：**

在原图局部 mask 内做刚体旋转、分段填充、模块切换和路径闭合，不使用生成式模型。

**代价：**

- 轮盘可以做得清楚，但不一定自然；
- 机房只能模拟“设备组启动”，不能凭空产生真实机械细节；
- 需要处理旋转边界和抗锯齿。

**上限：**

- 对线稿 flat design 最稳定、最容易验收；
- 复杂机构的非刚性运动表现有限。

**推荐路线：**A 为主，C 为局部运动实现，B 只作为困难样本的受控实验。

---

## Q4

以下 ROI 均为归一化坐标 `[x0, y0, x1, y1]`，只引用源图已有线条、节点、环、模块和连接关系；实际执行前由逐图 mask 标注确认。

### 运输通道：三段横向链

| ID | 时间窗 | 参与区域 | 部件动作 | layer | Camera | Prompt |
|---|---|---|---|---|---|---|
| T1 | 0.0–1.2s | `[0.08,0.32,0.30,0.68]` | 源端既有蓝线加深，源节点内部填充从 0 到 1 | 主体 | Static locked camera | Use the existing three-section horizontal chain only. Start the source-side node and its connected blue line, increasing fill from the original state to a solid approved blue state. Keep all black-gray geometry, background, and camera fixed. No moving square marker, glow, blur, particles, or new objects. The source state must remain accumulated after this beat. |
| T2 | 1.2–2.7s | `[0.28,0.32,0.60,0.68]` | 中段通路按连续方向填充，连接关系逐步成立 | 电力 | Static locked camera | Continue the same existing horizontal chain. Extend the blue fill through the middle transport segment in causal order, preserving the completed source segment. Activate existing junctions only when the connected path reaches them. Use solid mask-contained blue, with no off-path pixels, glow, trail, or invented equipment. All previous states remain visible. |
| T3 | 2.7–4.3s | `[0.56,0.32,0.88,0.68]` | 末段通路和既有目标节点依次激活 | 次级 | Static locked camera | Activate the existing destination-side segment and its endpoint after the middle path is complete. The endpoint fill should close only after the connected line reaches it. Preserve source and middle states. Do not animate a lone marker. Use only existing line, node, and terminal masks from the source image. Keep the white background and all unrelated linework unchanged. |
| T4 | 4.3–6.0s | `[0.08,0.32,0.88,0.68]` | 三段通路形成连续终态，冻结 | 主体 | Static locked camera | Hold the completed three-section transport chain as one continuous causal state. Do not introduce further motion, camera movement, zoom, glow, blur, or particles. The final frame must show the accumulated source, middle, destination, junction, and endpoint states simultaneously. Freeze the result for the final hold. Any added solid blue must remain strictly inside declared transport and node masks. |

### 轮盘：中心辐射或已有环形构图

| ID | 时间窗 | 参与区域 | 部件动作 | layer | Camera | Prompt |
|---|---|---|---|---|---|---|
| R1 | 0.0–1.1s | `[0.34,0.22,0.66,0.78]` | 既有中心环/轴状态激活 | 主体 | Static locked camera | Use only the existing circular or radial structure. Activate the existing center ring or hub with a contained solid-blue state while keeping the original black-gray contours. No new hub, spoke, tick, or object may be invented. Keep the camera locked and preserve all non-wheel geometry. This beat establishes the rotation source before any local linework moves. |
| R2 | 1.1–2.8s | `[0.34,0.22,0.66,0.78]` | 既有轮盘内部线条局部旋转约 30° | 主体 | Static locked camera | Rotate only the predeclared existing wheel interior around its source-defined pivot by approximately 30 degrees. The outer composition, background, and unrelated linework remain fixed. Use rigid local rotation with no blur, glow, trail, particles, or new blue regions. This beat requires the Q2 local-linework relaxation. Preserve the activated center state from the previous beat. |
| R3 | 2.8–4.5s | `[0.30,0.18,0.70,0.82]` | 轮盘继续旋转至约 60°，既有环/节点同步完成 | 次级 | Static locked camera | Continue the same predeclared local wheel rotation to a total angle of about 60 degrees. Existing ring segments or radial nodes may activate in their declared masks after their geometric position changes. Do not rotate the entire image or any unrelated lines. Keep all previous states accumulated. This beat requires local rotation permission and mask-contained blue fill only. |
| R4 | 4.5–6.0s | `[0.30,0.18,0.70,0.82]` | 轮盘停在新角度并冻结 | 主体 | Static locked camera | Stop the existing wheel at its final declared angle, approximately 60–90 degrees from the initial state. Hold the new local geometry and any completed contained blue states without further motion. The background, camera, and non-wheel linework remain unchanged. No square marker, glow, blur, trail, or invented mechanical detail. Freeze the final frame for the terminal hold. |

### 机房：七层堆叠或等距剖面中的设备组

| ID | 时间窗 | 参与区域 | 部件动作 | layer | Camera | Prompt |
|---|---|---|---|---|---|---|
| M1 | 0.0–1.3s | `[0.12,0.20,0.38,0.43]` | 第一组既有设备/模块内部填充并启动连接节点 | 主体 | Static locked camera | Use the existing stacked or sectional machine-room modules only. Start the first declared equipment group by filling its existing internal mask and connected node. Keep the source linework, white background, and camera fixed. Do not add fans, screens, labels, or machinery. The activated group remains active for all later beats. |
| M2 | 1.3–2.8s | `[0.36,0.28,0.62,0.55]` | 中间模块按连接关系启动，既有连接线分段通电 | 电力 | Static locked camera | Activate the next existing equipment group only after the first group is complete. Fill its internal declared mask and progressively close the existing connection between the two groups. Preserve the first group and avoid any isolated moving marker. Use solid approved blue only inside module and connection masks. No glow, blur, particles, camera motion, or new components. |
| M3 | 2.8–4.5s | `[0.58,0.48,0.86,0.78]` | 下游/末端模块依次进入稳定工作态 | 次级 | Static locked camera | Continue the existing machine-room causal chain into the downstream or terminal equipment group. Activate existing nodes, internal regions, and connecting lines in order, preserving all prior states. If the source contains a real rotor or fan-like structure, its local motion may be used only under the Q2 whitelist; otherwise use module activation, not invented rotation. Keep all unrelated linework static. |
| M4 | 4.5–6.0s | `[0.12,0.20,0.86,0.78]` | 多设备组和连接关系全部成立，冻结 | 主体 | Static locked camera | Hold the completed machine-room operating state: all declared equipment groups, connections, and terminal nodes remain visibly accumulated. Do not add any new object or continue a generic pulse. Freeze the final frame with the same locked camera, white background, fine black-gray linework, and mask-contained solid blue states. The final hold must last at least 0.5 seconds. |

---

## Q5

**结论：**上一轮“左主 GIF + 右四拍终态缩略 + 时间轨/播放头 + 当前拍细蓝边框”的语法应保留，但必须改成真正的状态累积验收图，而不是装饰性展示图。

**理由：**该布局同时检查时间连续性、四拍状态差异和逐图对比，问题不在语法，而在右侧缩略图没有保存每拍终态。

### 机器指标

1. **拍级完成度 `p_b`**

   每拍计算该拍声明 ROI 的状态完成度：

   - 拍首 `p_b ≤0.10`
   - 拍末 `p_b ≥0.90`
   - 每拍至少 `0.60s`
   - 后拍不得降低前拍已完成 ROI 的完成度超过 `0.05`

   用于验证每拍确实有独立动作，并且状态不复位。

2. **部件参与数**

   - 每图至少 3 个分离部件组；
   - 至少 2 个部件组产生非纯改色变化；
   - 每个部件组 ROI 内变化比例 `≥0.20`；
   - 相邻部件组在时间上有因果先后。

3. **动作类别比例**

   对变化像素分类：

   - `recolor_only ≤60%`
   - `shape/topology/rigid_motion ≥40%`
   - 轮盘类若启用局部旋转，轮廓角度误差 `<5°`
   - 运输/机房类至少一个填充、闭合或连接拓扑变化通过检测

4. **因果消融**

   删除 T1/M1/R1 后重新生成：

   - 后续目标完成度下降 `≥25%`
   - 目标状态不得独立保持 `≥90%`
   - 若消融后后拍仍完全成立，判定为时间编排而非因果编排

5. **动作签名唯一性**

   保留现有 `动作签名全唯一`，但从 spec 参数唯一升级为结果唯一：

   - 50 张动作签名两两不能完全相同；
   - 签名至少包含部件数量、ROI 顺序、动作类型、拓扑变化、局部运动角度；
   - 仅改变 axis、direction、phase、marker_lane 不算不同签名。

### 现有指标的处理

- `coverage`：保留，但降为辅助指标，不能证明动作成立。
- `off-blue`：保留，作为颜色安全门槛；mask 放宽后改为“mask 外 off-blue”。
- `terminal_hold`：保留，末拍至少冻结 `0.5s`，逐帧差异接近 0。
- `动作签名`：保留并增强为语义结果签名。
- 新增：拍级完成度、部件参与数、非纯改色比例、形状/拓扑/角度变化、因果消融。

### 零文字逻辑分镜验收图

规格建议：

- 画布：`1200×520`；
- 左侧：主 GIF 或当前帧，占约 70%；
- 右侧：四张等尺寸终态缩略图，每张只显示对应拍结束时的真实状态；
- 右侧缩略图不放文字、数字或标签；
- 用固定色彩边框表示当前拍：
  - 蓝边框：当前拍；
  - 灰边框：非当前拍；
- 底部：无文字的 4 段时间轨，每段长度对应真实时长；
- 当前拍用蓝色播放头；
- 每张缩略图下方保留空白，不显示可读文字；
- 另生成机器侧 JSON，记录拍号、ROI、完成度和状态签名，不将数据写入画面。

重点是四张缩略图必须从不同时间点导出，不能都从终态或当前层导出。验收时应同时查看：

1. 单图四拍是否逐步累积；
2. 拍间是否有明显状态差异；
3. 50 张缩略图是否形成不同动作签名；
4. 主画面变化是否来自多个语义部件。

---

## Q6

**结论：**本轮不应继续调波前标记，而应先做语义 mask、四拍状态机和 3 张代表性小样；通过硬门槛后再扩展到 8 种构图，最后才考虑 50 张全量。

### 不该做

- 不再增大 7–11px 波前标记；
- 不再用蓝色光斑、Gaussian highlight、glow、blur、trail、particles；
- 不再把改色比例当作“运转”；
- 不再使用只有一个小方块移动的动画；
- 不再把多个互不依赖的 ROI 仅按时间错开；
- 不再为轮盘、机房凭空新增风扇、叶片、屏幕或设备；
- 不再把整幅线稿旋转、平移或做 Ken Burns；
- 不在正式 50 张资产上直接试错；
- 不用文字、箭头或标签解释动画逻辑；
- 不把生成式真运动直接扩展到 50 张全量。

### 先做几张

先做 3 张：

1. 一张三段横向链运输通道；
2. 一张已有环形/中心辐射结构的轮盘；
3. 一张七层堆叠或等距剖面的机房。

每张都做完整 4 拍、≤6 秒、末拍冻结，并制作新的零文字验收图。

### 全量放行门槛

三张样本必须同时满足：

- 四拍状态单调累积，无复位；
- 每张至少 3 个分离部件组参与；
- 非纯改色变化 `≥40%`；
- 至少 2 个部件组发生形状、填充、拓扑或局部刚体运动；
- 因果消融后续完成度下降 `≥25%`；
- 拍首完成度 `≤0.10`，拍末 `≥0.90`；
- 末拍冻结至少 `0.5s`；
- mask 外新增蓝色低于 `0.0005`；
- 轮盘局部旋转角度检测误差 `<5°`；
- 三张动作签名互不相同；
- 人工观看时不存在“唯一小方块承担全部动感”的情况。

三张通过后，再从其余 8 种构图各抽取至少 1 张做第二轮泛化测试；第二轮通过，才放行 50 张。

### 拍数选择

**推荐 4 拍。**

- 3 拍难以同时容纳源状态、传导/控制和目标成立；
- 4 拍可以表达“源状态建立 → 中间过程 → 目标状态成立 → 终态冻结”；
- 5 拍会压缩每拍有效时长，增加碎片化和过度编排风险；
- 4 拍在 6 秒内可分配为约 `1.0–1.7s / 拍`，仍能满足每拍至少 `0.60s`。

---

## 其他人可能漏掉的重叠点和风险

1. **“蓝色增强”与“新增蓝色禁止”并非二选一。**真正需要的是“mask 内允许填充、mask 外严格禁止”，否则运输通道只能继续改细线。

2. **局部旋转会改变像素边界。**即使没有新增物件，抗锯齿也可能产生新灰度或蓝色像素，必须采用运动区域白名单和边缘容差。

3. **轮盘动作的语义前提是源图确实存在可旋转结构。**圆环本身不等于轮盘，不能因为构图看起来像环就强行旋转。

4. **机房“运转”不一定等于风扇转动。**如果源图没有机械部件，模块级启动、连接传导和终端稳定是更可靠的语义替代。

5. **唯一 spec 不等于唯一动画。**必须比较渲染结果的动作签名、ROI 顺序和拓扑变化，不能只比较参数组合。

6. **终态冻结不能掩盖前面没有动作。**应同时验收拍级变化和末拍 hold，不能只看最后一帧。

7. **四拍缩略图必须记录拍末状态。**如果缩略图来自同一终态或当前帧，会再次制造“状态没有累积”的假象。

8. **生成式视频的最大风险不是风格，而是因果和几何漂移。**它可能让轮盘“看起来在动”，却破坏固定线稿、mask、终态和机器验收，因此只能作为局部受控实验。
