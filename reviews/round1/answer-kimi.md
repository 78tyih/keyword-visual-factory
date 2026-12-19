• ## Q0 诊断：指标通过，但“物体没有完成动作”

  ### 1. 动效层的根因：改变的是像素状态，不是部件状态

  当前算法里，真正发生位置变化的只有方形波前标记；其余变化是：

  - 既有浅蓝像素变为深蓝；
  - 既有节点从淡蓝变为实心蓝；
  - 同一波前算子作用于不同 ROI。

  因此观众看到的是“一个方块跑过，线条随后变色”，而不是“储液罐排空、阀门开启、卡钳完成测量、同心环闭合”。**覆盖率接近 1，也不等于任何一个部件完成了可读动作。**

  可证伪方法：

  1. 对黑灰线稿逐帧做精确差分，并检查蓝色部件的轮廓、质心、面积、连通关系。
  2. 将变化分成三类：
     - `recolor_only`：颜色变、占据形状不变；
     - `shape_state_change`：实心截面积、液位、封闭弧长、连通关系改变；
     - `rigid_motion`：部件位置或角度改变。
  3. 若除标记外几乎全部是 `recolor_only`，则“只有粒子在动”成立；若存在显著的部件轮廓位移、液位变化或通断关系变化，则被证伪。

  这里还有一个必须直说的约束冲突：**如果“黑灰精细线稿不动”按字面执行，那么黑色风车不可能转动、黑色卡钳不可能闭合、黑色阀门手柄不可能旋转。** 固定机位不妨碍局部运动，但“全部线稿不动”会妨碍。若仍要求风车式真运动，必须把约束改成：

  > 背景、机位和非运动线稿不动；仅允许预先声明的运动部件发生局部形变或旋转。

  否则只能做“部件状态变化”，不能承诺真正的部件运动。

  ### 2. 多 ROI 目前主要是时间编排，不是因果编排

  以 01 为例：

  - main：0.15–2.65s；
  - sub0：1.35–2.70s；
  - sub1：1.97–3.32s。

  三段使用同一波前语言且大幅重叠，感知上更容易合并成“一次持续扫描”，而不是三个有先后条件的动作。`nodes hold` 也只是最后一轮状态切换。

  可证伪方法：

  - 在合成器中禁用 main 的最终状态，只保留其时间占位；
  - 如果 sub0/sub1 仍照常完成，说明它们只是按钟表触发，不依赖上游结果；
  - 真正的因果分镜应满足：上游未达到规定状态，下游就不能进入最终态。

  ### 3. 50 个 spec 唯一，不等于 50 个动作唯一

  `axis / direction / layout / phase / span / lane` 的组合唯一，只证明参数不重复。它不能保证：

  - 动作类型不同；
  - 参与部件不同；
  - 因果拓扑不同；
  - 在实际展示尺寸下看起来不同。

  1225 对热力图中有 16 对相关性 ≥0.90，反而是“部分动效时空结构高度相似”的直接证据。继续增加轴、相位和标记车道，只会增加参数排列，不会增加语义动作。

  ### 4. 现有指标分别测了什么、漏掉了什么

  - **通电覆盖率 0.8159–0.9932**：测目标蓝像素中有多少被转成深蓝。漏掉部件是否变形、是否完成动作、其他部件是否参与、实际展示尺寸下是否可见。
  - **路径外新增蓝 ≤0.001**：测是否越界污染画面，是合规指标，不是动感指标。
  - **终态差 0**：测最后是否冻结，不证明前面有动作。
  - **spec 唯一**：测配置唯一，不测视觉或语义唯一。
  - **ROI participation**：若只判断 ROI 内“发生过变化”，一个微弱节点变色也能通过；必须升级为“该 ROI 完成了指定状态迁移”。
  - **热力图相关性**：能发现时空模板相似，但不能单独证明语义相似或不同。

  所以这些指标不是无效，而是**全部偏向“执行正确、没有越界”，没有测“动作是否成立”**。

  ### 5. 验收图另有一层独立问题

  5×10 同步网格把 50 个相同时间基准的波前同时放在屏幕上：

  - 单格缩小后，细线的深蓝变化容易低于可见尺度；
  - 高对比方块成为最显眼的运动对象；
  - 同步开始、同步冻结强化了“统一程序演示”；
  - 没有展示每张图的 beat 终态、ROI 顺序和因果依赖；
  - 单次播放使观众无法逐一检查 50 个同时发生的过程。

  可用同一 GIF 做对照测试：分别以 720×405、288×162 和实际网格单元尺寸降采样，再计算每拍变化量。如果单张可测、网格中低于阈值，是呈现问题；如果单张也只有标记产生显著运动，则仍是动效设计问题。**呈现方式会放大问题，但不是根本解法。**

  ---

  ## Q1 定义：整幅画面的逻辑分镜应当是什么

  ### (a) 单张 GIF 内部的 beat 逻辑

  每张图只讲一个完整动作，但分成四个有依赖关系的阶段：

  > 源状态建立 → 控制/测量完成 → 传输或分配 → 目标状态成立并冻结

  可视化语法应当是：

  - **面积**：实心截面从无到有、液位从高到低；
  - **拓扑**：断路变连续、两段闭合、环从开口变闭环；
  - **顺序**：上游达到 80%–90% 后，下游才启动；
  - **分配**：竖管、辐条、出口依次完成，而非全图一起变色；
  - **保持**：已完成状态不复位，最后一拍汇成明确终态。

  “整幅画面动起来”不是全图同时动，也不是所有白底都动，而是**主要语义部件都参与同一条因果链**。

  ### (b) 静态逻辑分镜图

  单图采用 2×2 四格：

  1. 每格放对应 beat 完成时的真实帧；
  2. 四格使用同一机位、同一裁切；
  3. 格子之间用图外箭头表示顺序；
  4. 每格下方放一条无文字的六秒时间轨，用蓝色段长度表示该 beat 的时间窗；
  5. 状态必须累积，例如第二格保留第一格已经完成的实心截面。

  它表达的是“状态如何一步步变成终态”，不是四张不同效果图，也不是首帧、中间帧、末帧的随机抽样。

  ### (c) 动态逻辑分镜图

  单图动态验收应由两部分组成：

  - 左侧：720×405 主 GIF；
  - 右侧：四个 beat 终态缩略帧；
  - 下方：无文字六秒时间轨和蓝色播放头；
  - 播放到某拍时，仅对应缩略帧外侧出现蓝色细边框，不用光晕。

  这样既能看连续过程，也能随时比较“上一拍完成了什么、下一拍新增了什么”。

  当前 5×10 同步网格只是**50 个成片的并行播放联系表**。它没有显式呈现单图内部的状态迁移，也无法比较各图不同的因果顺序，所以不算逻辑分镜图。

  ---

  ## Q2 路线：推荐代码语义状态机，生成式只在约束变更后小样验证

  ### 路线 A：语义部件状态机 + 确定性代码合成

  先把每图标注成少数语义部件及其前后状态，再调用不同动作算子：

  - `fill_level`：液位或柱高；
  - `span_close`：测量跨距闭合；
  - `section_open`：管路从断开到连续；
  - `arc_close`：圆弧闭合；
  - `ordered_distribution`：竖管、辐条、出口按依赖顺序完成；
  - `terminal_commit`：目标节点或出口逐个进入最终态。

  直接迁移：

  - `storyboard.json` 的结构和 `verify_storyboard.py`；
  - `compose_storyboard_beats.py` 的 ROI、events、ring、line_stagger、subject_roi；
  - 终态冻结、路径外检查和 GIF 导出流程。

  不能只做现有 `front_trend` 的更多排列；必须增加**动作类型、初始状态、最终状态和依赖条件**。

  泛化到 8 种构图：

  - 三段横向链：源 → 测量/控制 → 传导 → 目标；
  - 中心辐射：中心 → 环闭合 → 辐条 → 外圈节点；
  - 上下镜像：上源建立 → 中部交换 → 下部对应状态 → 两侧平衡；
  - 等距剖面：储液 → 阀门 → 竖管 → 歧管；
  - 七层堆叠：底层输入 → 中间层依次处理 → 顶层输出 → 全层终态；
  - 三卡外环：首卡 → 外环 → 其余两卡 → 环闭合；
  - 漏斗：输入区 → 喉部 → 输出区 → 收集端；
  - 散点弧：起点 → 弧段连接 → 节点依次加入 → 终点。

  代价是每张图需要真实语义 ROI 和状态标注，不能零人工批量。严格保持黑灰线稿不动时，它仍不是刚体真运动，但可以做到比波前更明确的部件状态变化。

  ### 路线 B：50 张直接图生视频

  **不建议当前直接全量上。**

  优点是能产生真正旋转、开合、形变；缺点是同时带来：

  - 黑灰线稿漂移；
  - 新文字或伪文字；
  - 蓝色越界、glow、粒子回潮；
  - 部件数量改变；
  - 同图多次抽样的筛选成本；
  - 50 张各自修提示词和重抽的成本。

  更关键的是：**若黑灰线稿完全不能动，生成式真运动与硬约束直接冲突。** 只有允许“声明部件局部运动”后才值得测试。

  小样应固定预算：01、21、50 各最多 3 次生成，共最多 9 条；不能无限抽seed。3/3 同时通过动作指标和像素约束，才扩展到 8 种构图；任一代表图三次后仍失败，就停止这条路线，不用“再多抽一些”掩盖失败。

  ### 路线 C：生成运动部件，原图确定性合成

  原图作为固定背景，只对声明部件生成或程序生成局部运动，再按 mask 合成。`video_to_gif.py` 可复用归一化流程，但要统一为 90 帧、6.0 秒，不能原样带入 91 帧、6.07 秒。

  它比整幅图生视频更容易守住白底、调色板和固定机位，但分割、遮挡关系和跨帧 mask 漂移成本较高。若运动部件本身是黑灰线稿，仍需放宽局部线稿运动约束。

  ### 推荐路线与理由

  **推荐路线 A：代码语义状态机；01、21、50 先行，之后覆盖 8 种构图，再决定全量。**

  理由：

  1. 能直接复用现有分镜、ROI 合成和验收设施；
  2. 可以把“因果动作”写成可测试状态，而不是继续调波前参数；
  3. 不会重新引入已否决的光斑、光晕和粒子；
  4. 成本和失败位置都可控。

  但必须接受其上限：**不放宽局部线稿运动，就不能把路线 A 称为风车式真运动。** 若真运动是最终硬需求，则改走路线 C 小样，而不是偷偷让整幅线稿漂移。

  ---

  ## Q3 分镜表

  以下 ROI 是 `(x0,y0,x1,y1)` 的初始语义框，实施时必须按真实部件 mask 校正；若某部件在源图中没有可用蓝色状态区，应判该分镜不适用于当前约束，而不是新增虚构部件。

  严格按“黑灰线稿不动”编写：卡钳本体、阀门手柄和账本柱轮廓均不移动，动作体现为蓝色实心截面、液位、连通关系和封闭弧长变化。每张图只有一个总动作，四拍是其因果阶段。

  | ID | 时间窗 | 参与区域（归一化 ROI） | 部件动作 | layer | Camera | Prompt |
  |---|---|---|---|---|---|---|
  | 01-B1 | 0.00–1.00s | 低塔及左导管 `(0.06,0.18,0.38,0.84)` | 低塔侧的既有蓝色导管从空心/浅蓝参考态变为连续实心源段，实心截面从塔边生长到卡钳左端；塔和卡钳线稿静止。 | 主体：低塔源段；静止：塔、卡钳 | 固定机位，无推拉摇移 | Fixed camera on two order-book towers and the measuring caliper. Keep all black and gray lines perfectly still. Within the existing blue duct only, grow a solid cross-section from the lower left tower to the left caliper jaw, changing an unfilled guide into one continuous source segment. Do not activate the central measuring span yet. Add no objects, particles, glow, or text. End with the source segment complete and held. |
  | 01-B2 | 1.00–2.20s | 卡钳及中段 `(0.30,0.24,0.70,0.76)` | 测量跨距从左右两端向中间延伸并闭合成一个连续实心区，表示价差已被完整量取。 | 次级：测量跨距；静止：卡钳轮廓 | 同上 | Keep the completed source segment unchanged. Extend the existing blue measuring span from both caliper jaws until the two solid ends join and close the measured interval. The caliper outline remains stationary; only its blue measurement state changes. Start with a separated interval and end with one closed, continuous span. No scanning marker, particles, glow, camera movement, or new graphic elements. |
  | 01-B3 | 2.20–4.30s | 中右导管及高塔入口 `(0.38,0.30,0.94,0.70)` | 已闭合的测量段作为前提，连续实心截面沿导管扩展到高塔入口；不是移动光点，而是占据长度持续增长。 | 电力：导管；主体：高塔入口 | 同上 | After the measuring span has closed, extend its solid blue cross-section through the horizontal duct toward the higher right tower. The filled length must grow continuously rather than move as a dot or pulse. Preserve the source and measurement states behind it. Stop when the high-tower inlet is reached. Keep both towers, the caliper, and every black or gray line fixed. |
  | 01-B4 | 4.30–6.00s | 高塔及完整导管 `(0.08,0.18,0.94,0.84)` | 高塔入口最后一个未闭合区间变为实心，低塔—测量段—高塔首次形成完整连续通路；5.35s 后全部冻结。 | 主体：高塔终态；静止：其余线稿 | 同上 | Close the final unfilled interval at the high-tower inlet so the source, measured span, duct, and destination become one continuous solid path. This is the terminal state change, not another sweep. Hold every completed segment without flicker or reset, then freeze the entire composition from 5.35 to 6.00 seconds. No text, marker, glow, or camera motion. |
  | 21-B1 | 0.00–1.10s | 储液罐 `(0.06,0.16,0.34,0.74)` | 罐内既有蓝色液位从高位下降到明确低位，同时出口源段保持连续；阀门侧尚未开放。 | 主体：储液罐；电力：出口源段 | 固定等距机位 | Fixed isometric camera. Keep the machine-room drawing stationary. Lower the existing blue liquid level inside the reservoir from a high start level to a clearly lower final level while the reservoir outlet becomes a continuous solid source section. Do not open the downstream valve passages yet. No new liquid objects, splashes, particles, glow, text, or camera movement. End with the lower level stable. |
  | 21-B2 | 1.10–2.25s | 阀门组 `(0.32,0.34,0.58,0.66)` | 各阀门的蓝色流通截面依次由中断变连续；黑色阀体与手柄不转，顺序由罐侧向歧管侧。 | 次级：阀门；电力：阀内通道 | 同上 | With the reservoir at its lower level, open the valve passages in order from the reservoir side toward the manifold. Each existing blue channel changes from an interrupted section to a continuous solid section before the next begins. Keep valve housings and handles still. The reservoir state must persist. Finish only when every planned valve passage is continuous. |
  | 21-B3 | 2.25–4.35s | 竖管及连接管 `(0.40,0.10,0.80,0.86)` | 多根竖向蓝管按与阀门的连接顺序逐根形成连续实心液柱，前一根到达下端后下一根开始。 | 电力：竖管；次级：连接管 | 同上 | After the valve passages are continuous, fill the vertical blue pipes one at a time in their connection order. Each pipe grows as a continuous solid column from its inlet to its lower junction; the next pipe starts only after the previous column reaches its endpoint. Keep all room geometry fixed and preserve earlier flow states. No pulses, particles, glow, or extra pipes. |
  | 21-B4 | 4.35–6.00s | 出口歧管 `(0.68,0.32,0.95,0.72)` | 歧管主干贯通后，各出口依次达到实心终态；所有出口完成后保持，5.35s 起冻结。 | 主体：出口歧管；静止：机房线稿 | 同上 | Complete the manifold trunk first, then commit each existing outlet to its solid final state in sequence. The action ends only when every planned outlet is filled and all reservoir, valve, and vertical-pipe states remain unchanged. Hold the completed distribution system and freeze from 5.35 to 6.00 seconds. No camera motion, text, particles, or glow. |
  | 50-B1 | 0.00–1.00s | 账本柱及基块 `(0.38,0.36,0.62,0.94)` | 既有蓝色柱内实心区从基块向上生长到中心枢纽，形成唯一的源柱；环和辐条暂不启动。 | 主体：账本柱、基块；电力：中心源柱 | 固定中心机位 | Fixed centered camera. Keep the ledger column, base, rings, and node outlines stationary. Grow the existing solid blue interior of the ledger column upward from the base until it reaches the central hub, creating one continuous source column. Do not activate rings or spokes yet. No translation of the column, particles, glow, text, or additional geometry. End with the source column complete. |
  | 50-B2 | 1.00–2.35s | 同心环 `(0.18,0.12,0.82,0.88)` | 同心环由内向外逐圈闭弧：每圈从开口参考态变为完整实心闭环后，下一圈才开始。 | 次级：同心环；电力：环内通路 | 同上 | With the source column held complete, close the concentric rings from inner to outer. Each existing blue ring grows along its circumference until its arc joins into a closed loop; only then does the next ring begin. Preserve every completed ring. Do not rotate the drawing or move the camera. No pulses, glow, particles, new rings, or text. |
  | 50-B3 | 2.35–4.35s | 辐条区域 `(0.10,0.08,0.90,0.90)` | 辐条只在对应环闭合后，由中心向外逐根形成连续实心连接；外圈节点仍保持未提交态。 | 电力：辐条；次级：枢纽连接 | 同上 | After their corresponding rings have closed, extend the spokes from the central hub toward the outer nodes in a deterministic angular order. Each spoke becomes one continuous solid connection before the next starts. Keep completed rings and spokes unchanged, and leave the outer nodes uncommitted until the final beat. No rotating camera, moving dots, glow, or new spokes. |
  | 50-B4 | 4.35–6.00s | 外圈节点 `(0.06,0.04,0.94,0.94)` | 小节点沿外圈逐个由浅蓝参考态变为实心终态，每个节点必须已有对应辐条连接；最后全图保持并冻结。 | 主体：外圈节点；静止：柱、环、辐条线稿 | 同上 | Commit the outer nodes one by one around the ring, only after each node has a completed spoke connection. Each node changes from its unfilled reference state to a solid final state while all earlier nodes persist. Finish with the column, closed rings, spokes, and all nodes in one stable terminal composition. Freeze from 5.35 to 6.00 seconds. No text, particles, glow, or camera motion. |

  ---

  ## Q4 验收：从“有变化”升级为“指定动作按依赖完成”

  ### 1. 每拍必须有动作专用的前后态判定

  每个事件在 `beat-specs.json` 中增加：

  - `action_type`；
  - `roi/mask`；
  - `initial_state`；
  - `final_state`；
  - `depends_on`；
  - `progress_direction`。

  通用进度定义为 `p(t)=0→1`，但提取方式必须随动作变化：

  - 液位：蓝色区域上边缘的纵坐标；
  - 导管：连续实心截面的长度；
  - 闭弧：已闭合弧长占总弧长比例；
  - 阀门：连续通路是否穿过整个阀区；
  - 节点：已完成节点数；
  - 局部旋转若将来放行：部件主轴角度。

  通过条件：

  - 拍首 `p≤0.10`，拍末 `p≥0.90`；
  - 允许 GIF 量化造成单帧小抖动，但不允许连续两帧反向超过 5%；
  - 每拍有效动作时长至少 0.60s，即至少 9 帧，避免一闪而过；
  - 4/4 拍全部完成，不能只检查“ROI 内有像素变过”。

  10%/90% 是给压缩噪点留余量；0.60s 是保证动作在 15fps 下有足够的可观察帧数。

  ### 2. 因果顺序必须同时检查数据和合成逻辑

  设 `t10` 为进度首次到 10% 的时间，`t80` 为首次到 80% 的时间：

  - 下游 `t10 ≥ 上游 t80 − 1/15s`；
  - `order_violations = 0`；
  - 下游不得在其依赖事件未完成时进入最终态；
  - 已完成状态在后续帧的保持率或 mask IoU ≥0.98，禁止下一拍开始就把上一拍复位。

  允许一帧重叠是为了避免硬切，但仍要求上游主体结果基本形成后下游才响应。

  代码路线另做**依赖消融测试**：在合成器里强制上游失败，下游必须停在未完成态。生成视频无法方便地做这种内部消融，只能检查成片时序，因果保证 weaker。

  ### 3. “整幅参与”按语义部件测，不按白底面积测

  每张图的 manifest 先列出必要部件，然后要求：

  - 至少 3 个空间分离的语义部件组参与；
  - 必要部件完成率 100%；
  - 每个 beat 在实际验收尺寸降采样后，变化量仍达到：
    - 本 ROI 动作 mask 的至少 15%，且
    - 至少 16 个有效变化像素；
  - 不能只靠波前标记贡献变化，标记最好取消；若保留，必须单独扣除后重算。

  15% 防止一个极小节点闪一下就代表整拍完成；16 像素是最低连通可见量门槛，仍需结合动作专用终态判断。

  ### 4. 合规指标继续保留，但改为更贴近动作 mask

  可直接复用：

  - 终态逐帧差为 0；
  - 90 帧、15fps、6.0s、无 NETSCAPE loop；
  - 白底、调色板、零新增可读文字检查；
  - `off_path_growth_new_blue` 的实现思路；
  - `planned_roi_participation` 的框架；
  - prompt 长度、机位、跨图 Jaccard 检查。

  必须修改或新写：

  - `coverage_growth` 降级为单动作进度指标，不再作为“动感”总指标；
  - participation 从“发生过变化”升级为 `p≥0.90` 的动作完成；
  - off-path 从全图汇总改成每个动作 mask 分别检查；
  - 黑灰线稿在允许动作区外的逐帧差必须为 0；
  - 新增依赖顺序、状态保持、实际展示尺寸可见性、动作专用终态；
  - 新增动作签名：`(构图, 部件序列, 动作类型序列, 依赖拓扑, 时间窗)`。

  50 张动作签名必须全唯一；时空热力图建议把 `<0.90` 作为全量放行门槛，而不是继续把 ≥0.90 仅列为已知局限。Jaccard 只能检查提示词文本差异，不能替代这个门槛。

  ### 5. 一张包含 50 张逻辑的静态验收图规格

  制作一张高分辨率竖向 PNG：

  - 50 行，每行对应一张图，顺序由图外 manifest 固定；
  - 4 列，每列为该图对应 beat 的完成帧；
  - 每格 384×216，格间用图外细箭头连接；
  - 每行下方一条无文字六秒时间轨，四个蓝色段的长度对应各拍时长；
  - 每 5 行增加稍大的白色分组间距，不添加编号或主题名；
  - 总体约 1664×11200，可放大检查；
  - 图内无文字；ID、ROI、指标和失败原因放在配套 JSON/HTML，不烧进图片。

  它能同时检查：

  - 横向：单图四拍的状态是否累积、是否有因果顺序；
  - 纵向：50 张的参与部件、动作语法和终态是否不同；
  - 时间轨：各图是否只是套用了同一时间模板。

  ---

  ## Q5 不做清单与全量放行门槛

  ### 这次不该做

  1. **不再放大方形标记，也不增加更多标记。** 已证明会同时恶化 off-blue 和同质化。
  2. **不恢复旧引擎的高斯点、光晕、lane particles、trails。** 换名称或降低透明度也不算新方案。
  3. **不继续用轴、方向、phase、span 的排列组合冒充逐图独立。**
  4. **不把波前速度加快、帧率提高或 GIF 放大当作根因修复。**
  5. **不直接生成 50 张图生视频。** 未过小样前，全量只会放大筛选和返工成本。
  6. **不无限抽 seed。** 每张最多 3 次，小样失败后停止该路线。
  7. **不把 5×10 同步播放继续当作逻辑验收主图。** 它最多保留为总览。
  8. **不为了通过率下调 off-blue、相关性或动作完成阈值。**
  9. **不暗中移动全部黑灰线稿。** 若需要局部真运动，先明确修改约束。
  10. **不新增部件来补故事。** 源图没有可读动作所需的语义区域时，应记录该构图在严格约束下不适用，而不是虚构储液区、节点或机械结构。

  ### 硬放行门槛

  **第一阶段：只做 01、21、50。**

  每张交付单张 GIF、2×2 静态分镜、动态分镜验收和指标 JSON。3/3 必须同时满足：

  - 4/4 动作完成，首尾态达到 10%/90% 门槛；
  - 因果顺序违规为 0，依赖消融测试通过；
  - 至少 3 个语义部件组参与；
  - 降采样后每拍仍达到可见性门槛；
  - 黑灰线稿无越界变化，off-blue 合格；
  - 5.35s 或 5.4s 后逐帧差为 0；
  - 三张动作签名不同，热力图相关性均低于 0.90；
  - 无文字、无 loop、无光斑和粒子。

  **第二阶段：补齐其余 5 种构图，共 8 张。**

  8/8 通过同一套指标后，才放行 50 张。若 01/21/50 尚未通过，不做第二阶段；若 8 种构图未全部通过，不做全量。

  若选择生成式路线，则另加固定预算：第一阶段最多 9 条候选，3/3 通过才进入第二阶段；否则停止生成式，不把失败成本扩展到 50 张。

