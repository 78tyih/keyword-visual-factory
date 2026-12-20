• ## Q0 定义

  **结论：所谓“运转”，是多个既有语义部件按照现实依赖关系完成一次有始有终、状态持续累积的过程；不是帧差变大，也不是给线稿统一加位移。**  
  “只有一个小方块在动”的机器定义是：除一个孤立运动对象外，没有源、控制、传输、目标等部件的状态变化，也没有可验证的上下游依赖。所有指标必须直接从**解码后的 GIF**测量，不能读取生成器自报的进度值代替验收。

  建议至少采用以下六项：

  1. **拍级动作完成度 \(p_k(t)\)**
     - 每拍按实际渲染结果计算：拍首 `≤0.10`，拍末 `≥0.90`，每拍有效动作时长 `≥0.60s`。
     - 前面拍已经建立的状态，后续拍保持率 `≥0.90`；最后目标提交状态必须达到 `1.0`。
     - 液位用 mask 内填充高度测，阀门用开合角测，轮盘用角度注册测，传导用各段实际通电比例测。
     - **区分理由**：小方块可以走完路径，却无法让源、控制器、目标分别完成状态转移。

  2. **分离语义部件组参与数**
     - 至少 `3` 个不重叠部件组发生各自的状态变化，且必须覆盖“源/控制或过程/目标”三种角色。
     - 每组完成度变化 `≥0.60`；仅同一波前经过不同网格不算多个部件。
     - **区分理由**：单一方块、纯背景闪烁、整条线统一变色都不能满足三个角色的独立终态。

  3. **语义动作匹配率**
     - 轮盘：主体角位移建议 `360°–540°`，固定轮毂漂移 `≤1px/720px 宽`，禁止用角向波前冒充旋转。
     - 机房：至少一个既有风扇真实旋转，且供电、母线、机架三组状态依次成立。
     - 运输：通路必须按连通顺序完成，目标只能在通路成立后提交；不得出现跨越未通电区段的“瞬间到达”。
     - **区分理由**：直接检查动作是否符合该物件的现实自由度，而非只检查“有东西变了”。

  4. **语义区域参与度**
     - 实际参与的语义部件数 / 分镜声明部件数 `≥0.80`。
     - 活跃部件联合包围盒建议覆盖画面宽 `≥0.55`、高 `≥0.35`，并同时包含主体与至少两个次级区域。
     - 不建议把“全画面变化像素占比”设为统一主阈值：白底高达 80%–96%，它会错误惩罚正确的稀疏线稿动画。全画面变化率只保留作诊断。

  5. **依赖消融**
     - 禁用第 `k` 拍后，依赖它的下游完成度应下降 `≥0.80`，且最终目标提交必须为 `0`。
     - 同时检查后续画面不能仅靠预定时间自行到达同一终态。
     - 当前次级分区完成度保留 `0.998`，按此标准应直接失败。
     - **区分理由**：它测的是因果关系，而不是多个事件是否恰好按时间先后播放。

  6. **孤立即兴运动与终态检查**
     - 未声明的 marker、漂移部件数量为 `0`。
     - 删除最大运动部件后，其余声明部件仍须有可测状态变化；否则按“ lone mover ”失败。
     - 最后 `≥0.60s` 解码帧逐帧差为 `0`，且首尾至少在三个语义部件组上有显著状态差。
     - **区分理由**：轮盘本身可以是最大运动体，但不能全片只有轮盘转、没有任何选择或提交结果。

  ## Q1 动作族

  ### (a) 运输通道：蓝色增强 / 通路传导

  **结论：严格“黑灰线稿不动”可以完成通电型运输，但不能完成实体闸门开启。**

  具体动作族：

  - `source_charge`：既有源端节点由淡蓝变实，源机架或源容器建立待传输状态。
  - `section_open`：既有闸门、阀门或挡板局部打开；这是唯一需要线稿运动的动作。
  - `section_conduct`：沿真实连通路径逐段加深蓝色，前一段完成后下一段才开始。
  - `ordered_distribution`：多支路按连接关系依次通电，不是全画面统一扫过。
  - `terminal_commit`：接收端既有节点或既有短条变实，通路和接收状态保持到结束。

  首态是源端未建立、通路未导通、目标未接收；终态是源端已建立、通路保持深蓝、目标完成接收。  
  可用 `01价差` 的左右机架、中央双门、横向通路和端点实施，不需要增加货车、粒子或新箭头。

  **严格约束下可行**：源端和目标端改色、既有蓝线逐段增强、接收提交。  
  **必须放宽①才可行**：中央双门实际打开。若不许放宽，只能把门当作静态轮廓，用蓝色状态表示“已允许导通”，不能声称它完成了机械开启。

  ### (b) 轮盘：转动

  **结论：真实轮盘转动在黑灰线稿不动下做不到，不能用角向变色替代。**

  具体动作族：

  - `drive_release`：左侧既有天平或驱动部件从倾斜进入释放位置。
  - `rotor_spin`：中央环形组件及卫星符号围绕固定轮毂刚性旋转，外框、背景和轮毂不动。
  - `brake_to_selection`：轮盘减速，总转角约 `450°`，最后停在非初始方向。
  - `selector_commit`：与停留符号对应的右侧既有序列条或节点变实。

  首态为未释放、轮盘角度 `0°`、未选择；终态为轮盘角度 `450°`、一个结果已提交，其他结果保持原状。  
  `24赔率` 已有中央环、卫星符号、固定轮毂、左侧天平和右侧选择面板，足够实施，不需要画新轮盘。

  **必须放宽①**：环形组件、卫星符号和天平运动。  
  **建议同时放宽②**：右侧面板既有条目内部及被选中节点的实心蓝填充；若不放宽，只能使用既有蓝像素，结果反馈会偏弱。

  ### (c) 机房：运转

  **结论：严格约束只能表现“供电流程”，不能完整表现用户所说的机房运转；至少需要风扇等既有运动部件局部旋转。**

  具体动作族：

  - `utility_establish`：电塔到变压器的既有供电线逐段增强。
  - `bus_energize`：变压器端点建立状态，主母线按真实路径通电。
  - `rack_boot`：各竖向支路依次给机架供电，机架内既有短条或节点逐步变实。
  - `cooling_run`：既有风扇符号、机架风扇盘旋转。
  - `steady_commit`：所有目标机架进入带载状态，最后冻结。

  首态为未供电、机架未启动；终态为市电、变压器、母线、支路、机架和冷却系统全部达到运行状态。  
  `06AI吞电` 已有电塔、变压器、主母线、竖向支路、机架及风扇符号，可表现一次“启动—带载—稳定”过程。

  **严格约束下可行**：供电线、母线、支路和机架节点通电。  
  **必须放宽①才可行**：风扇旋转。  
  **必须放宽②才有清晰反馈**：机架内原本白色的小状态条或封闭指示区填充；只能修改既有蓝像素时，反馈可能仍过弱。

  ## Q2 约束裁决

  ### ① 局部线稿运动：**必须放宽**

  **理由**：轮盘、风扇、天平、阀门的语义就是角度或位置变化；只允许改色，在数学上就不可能验收“旋转”。继续严格执行只会再次得到角向波前和伪运转。

  最小改动应写成：

  > 背景、机位、边框及未声明线稿保持静止；仅分镜预先声明的既有运动部件，允许在其语义 mask 内局部旋转、开合或短距离平移。不得整幅平移缩放，不得新增运动物件。

  **代价**：需要把运动部件从栅格原图中分离，清除原位置残影并恢复白底；还要处理抗锯齿和遮挡。720px 下小机架风扇可能仍不可读，因此应优先使用画面里较大的既有风扇或轮盘，而不是硬转动几个像素的小圆点。

  ### ② 语义 mask 内蓝色填充：**必须放宽，但只能作为按图启用的能力**

  **理由**：运输仅加深既有蓝线可以不放宽；但机架液位、选择结果、封闭节点等需要从白色内部建立可见终态。若一概禁止新增蓝像素，就等于禁止这些动作族。

  最小改动应写成：

  > 仅允许在既有封闭部件的预声明语义 mask 内，以 `#4F8CFF` 或通电深蓝实心填充；mask 外新增蓝像素为零。不得填背景、整块机架或大色块。

  建议增加面积护栏：单块新增实心蓝区域不超过全画面 `1%`，全部新增实心蓝不超过 `3%`；这只是上限，不是要求填到该数值。

  **代价**：标注量增加，且可能重新走向“大蓝块”。必须同时保留面积上限、mask 外零新增和逐图视觉验收。

  “黑灰线稿不动 ↔ 风车应转动”的最小必要改动就是上述①，不需要放宽固定机位，也不需要允许全图运动。

  ## Q3 路线

  **推荐路线：代码语义状态机，生成式只作少量失败样例的兜底，不做 50 张全量图生视频。**

  | 路线 | 代价与上限 | 对 8 种构图的泛化 | 判断 |
  |---|---|---|---|
  | **A. 代码语义状态机** | 需要逐图标注部件 mask、层级、状态变量和依赖图。栅格旋转会有残影、锯齿；复杂流体、自然形变和遮挡不是其强项 | 三段链→源/门/目标；中心辐射→驱动/轮毂/卫星；上下镜像→双源/比较/汇合；等距剖面→供电/母线/机架；七层堆叠→逐层处理；三卡外环→候选/环/提交；漏斗→输入/约束/出口；散点弧→源/弧/接收 | **推荐**。确定性、可消融、可批量复验，最符合本轮目标 |
  | **B. 代码为主、生成式兜底** | 对代码无法自然完成的少量复杂局部使用图生视频，再与原静态背景合成。仍有结构漂移、文字幻觉、风格偏移风险 | 代码仍负责统一分镜、验收和 8 类构图；生成式只替换声明的局部主体 | 可作为 A 的降级补充，不宜反过来 |
  | **C. 50 张全量图生视频** | 每张都要控制固定机位、部件身份、线稿稳定、无文字、终态冻结；失败重试和人工筛选成本高，且难以稳定复现 | 看似不限构图，实际每张提示词和修复都独立，无法形成可靠泛化 | **不推荐** |

  实施应复用：

  - `storyboard.json` / `beat-specs.json`：扩展为 `part_id、mask、state_var、depends_on、relaxation`。
  - `compose_storyboard_beats.py`：保留 ROI、事件和 layer 合成，新增刚性旋转、局部开合、mask 填充算子。
  - `verify_storyboard.py`：改为从解码帧测状态，不再只验事件表。
  - `video_to_gif.py`：复用归一化和导出，但统一锁定为不超过 `6.0s`、无 loop。
  - `editorial-comic-motion` 的“主体完成一个可读动作、小样硬门槛”原则。

  **生成式预算**：先在 8 张代码小样完成后，只对仍失败的最多 `3` 张测试，每张最多 `4` 个候选，总计 `12` 次，不做无限重试。若最终确需扩大，整个项目生成式兜底上限设为 `10` 张、`40` 个候选；50 张全量生成不值得。

  代码完全能做出用户举的轮盘和机房：轮盘用局部刚性旋转与角度注册，机房用真实通路状态机加既有风扇旋转。上限主要在原图没有分层、细小部件不可读和复杂遮挡，不在动作算法本身。

  ## Q4 动画分镜表

  以下 ROI 均为 `[x0,y0,x1,y1]` 归一化坐标，实施时应再转成精确部件 mask，不能把矩形内所有线稿一起运动。所有例子的 `5.4–6.0s` 都为终态冻结。

  ### 例一：运输通道——`01价差`，三段横向链

  | ID | 时间窗（t0–t1) | 参与区域（归一化 ROI) | 部件动作 | layer（主体/电力/次级/静止） | Camera | Prompt (<110 words) |
  |---|---|---|---|---|---|---|
  | 01-B1 | 0.0–0.9 | `[0.13,0.35,0.34,0.76]`；`[0.66,0.35,0.88,0.76]` | 左右机架既有淡蓝端点依次变实，建立双向待交换状态；机架线稿不动 | 次级：左右机架；电力：源端点；静止：中央门、边框 | Fixed, no pan/zoom | From the existing illustration, activate the pale-blue terminals on the left and right racks in a bottom-to-top order. Keep every rack outline and the central gate unchanged. Establish two persistent source states through color only. White background, flat line art, single blue accent, no text, no new objects, no glow. |
  | 01-B2 | 0.9–2.0 | `[0.39,0.33,0.61,0.68]` | 中央两扇既有门局部打开并保持；**需放宽①** | 主体：中央双门；次级：已建立源端；静止：机架、外框 | Fixed | Open only the two existing central gate leaves around their declared hinges. Preserve the activated source terminals. Restore clean white pixels behind the moved line art and keep the rest of the frame pixel-static. No camera movement, no added parts, no glow or trails. |
  | 01-B3 | 2.0–4.5 | `[0.09,0.43,0.91,0.59]`；`[0.39,0.33,0.61,0.68]` | 既有横向蓝路由左右两端按连通顺序向中央传导，经过已开启的门；无移动标记 | 电力：横向通路；主体：门保持开启；静止：非通路细节 | Fixed | Conduct the existing blue horizontal route from both outer sides toward the center, section by section, only through connected segments. The opened gate and source terminals remain established. Do not draw a traveling square, particle, glow, or new arrow. Preserve all unrelated black-gray linework. |
  | 01-B4 | 4.5–6.0 | `[0.13,0.35,0.88,0.76]` | 左右接收端既有节点完成提交；门、通路、源态全部保持，5.4 秒冻结 | 次级：接收机架；电力：通路保持；静止：其余全部 | Fixed | Commit the corresponding existing receiver terminals on both racks to solid deep blue. Keep the gate open and the complete route energized. Change nothing after 5.4 seconds. The final frame must clearly differ from the initial frame at sources, gate, route, and receivers. No text or new objects. |

  ### 例二：轮盘——`24赔率`，中心辐射

  | ID | 时间窗（t0–t1) | 参与区域（归一化 ROI) | 部件动作 | layer（主体/电力/次级/静止） | Camera | Prompt (<110 words) |
  |---|---|---|---|---|---|---|
  | 24-B1 | 0.0–1.0 | `[0.08,0.30,0.34,0.73]` | 左侧既有天平的横梁与托盘进入释放位置；**需放宽①** | 主体：天平；次级：中央轮盘待动；静止：轮毂、右侧面板 | Fixed | Move only the existing balance beam and suspended pans into a clear release position. Keep the central rotor, fixed hub, right panel, border, and background unchanged. Preserve the original thin line-art style and restore the vacated pixels cleanly. No camera motion, text, new objects, blur, or glow. |
  | 24-B2 | 1.0–2.6 | `[0.34,0.20,0.68,0.79]` | 中央环形组件及卫星符号绕固定轮毂从 `0°` 转到 `180°`；**需放宽①** | 主体：转子；次级：天平保持；静止：轮毂、外环、面板 | Fixed | Rotate the existing annular rotor and its attached satellite symbols rigidly around the fixed central hub, accelerating to 180 degrees. Do not rotate the hub, outer construction lines, balance, panel, or full image. Preserve all symbol identities and flat strokes without glow or motion trails. |
  | 24-B3 | 2.6–4.7 | `[0.34,0.20,0.68,0.79]` | 同一转子减速，从 `180°` 到累计 `450°`，一个既有符号停在右侧选择方向；**需放宽①** | 主体：转子；静止：轮毂、外框、背景 | Fixed | Decelerate the same rotor smoothly from 180 to a cumulative 450 degrees, ending with one existing satellite symbol aligned toward the right-side selector. Keep the hub fixed and preserve the released balance. The stopped angle must not equal the initial angle. No substitution with angular recoloring. |
  | 24-B4 | 4.7–6.0 | `[0.73,0.28,0.91,0.80]`；`[0.34,0.20,0.68,0.79]` | 右侧对应当选条内部与当选节点变实；**需放宽②**；5.4 秒全部冻结 | 次级：选择面板；主体：轮盘保持；静止：未选项 | Fixed | Fill only the existing selected panel row and its corresponding rotor node inside their declared masks. Keep all unselected rows unchanged and the rotor stopped at 450 degrees. Hold every accumulated state, then freeze the complete frame at 5.4 seconds. No large blue areas, text, glow, or new symbols. |

  ### 例三：机房——`06AI吞电`，等距剖面

  | ID | 时间窗（t0–t1) | 参与区域（归一化 ROI) | 部件动作 | layer（主体/电力/次级/静止） | Camera | Prompt (<110 words) |
  |---|---|---|---|---|---|---|
  | 06-B1 | 0.0–1.1 | `[0.09,0.27,0.34,0.74]` | 电塔出口至变压器入口的既有蓝线逐段加深，建立上游供电 | 电力：进线；主体：电塔、变压器静止；静止：机房内部 | Fixed | Energize only the existing incoming blue route from the transmission tower toward the transformer in connected sections. Keep all equipment geometry, racks, walls, and camera fixed. Establish a persistent powered upstream state without particles, moving markers, new cables, text, blur, or glow. |
  | 06-B2 | 1.1–2.3 | `[0.32,0.40,0.57,0.75]`；`[0.31,0.25,0.83,0.60]` | 变压器既有端点建立状态，主母线沿既有折线路径通电；进线保持 | 主体：变压器；电力：主母线；静止：墙体、机架 | Fixed | Commit the existing transformer terminals, then energize the main blue bus along its actual bent route. Preserve the incoming power state. Do not energize disconnected segments early. Keep transformer and room outlines stationary, with flat color only and no added lighting effects. |
  | 06-B3 | 2.3–4.7 | `[0.55,0.38,0.84,0.76]`；`[0.53,0.06,0.62,0.20]` | 竖向支路依次供电，机架既有状态条填充【②】，既有风扇符号旋转【①】 | 主体：机架、风扇；电力：支路；次级：已通电母线 | Fixed | Energize the existing vertical feeds in rack order. Fill only small existing rack status marks and rotate the existing fan symbol around its center. Keep the bus and transformer powered. Do not move racks, walls, camera, or unrelated icons. No invented fans, particles, text, glow, or trails. |
  | 06-B4 | 4.7–6.0 | `[0.09,0.06,0.91,0.82]` | 机架全部达到带载终态，风扇保持运转至 5.4 秒，随后整幅冻结；涉及①②的部件继续遵守其 mask | 主体：机架与风扇；电力：全链路保持；静止：建筑及装饰 | Fixed | Finish the remaining rack startup states while preserving every upstream state. Keep the declared fans moving until the common freeze time, then hold the exact final frame from 5.4 to 6.0 seconds. The result reads as one completed power-on cycle, not a looping pulse. No new blue blocks or camera movement. |

  ## Q5 验收与逻辑分镜图

  **结论：现有 coverage/off-blue/terminal_hold 不能删除，但必须从“主通过指标”调整为“风格与完整性护栏”；放行改由语义状态、真实动作和依赖消融决定。**

  指标关系如下：

  - `coverage_growth`：**降级为诊断**。高覆盖只能证明蓝像素被改了，不能证明发生动作。
  - `off-blue`：**保留并重写定义**。允许区域变为声明的 fill mask；mask 外新增蓝像素编码前必须为 `0`，GIF 解码后建议 `≤0.0001` 且不得形成连通色块。新增实心蓝面积继续受 Q2 上限约束。
  - `terminal_hold`：**保留并加强**。最后 `0.60s` 所有解码帧逐像素一致，不能只要求平均帧差很小。
  - `动作签名唯一`：**保留但重写**。签名应包含动作族、部件依赖图、运动部件、方向、目标部件和终态；`axis/phase/marker_size` 不同不再算语义不同。允许同族复用，但不能 50 张只换参数。
  - 固定机位、尺寸、时长、无 loop、无文字、调色板：**继续作为硬门槛**。

  新增硬指标：

  1. Q0 的拍级完成度、三个语义角色、状态保持率和依赖消融全部通过。
  2. 每拍终态相对上一拍必须在其目标 ROI 内产生预期变化；非目标 ROI 不得复位。
  3. 旋转类以图像注册输出 `angle(t)`：角度累计达到分镜值，轮毂漂移 `≤1px`，禁止以角向蓝波替代。
  4. 局部运动类检查 mask 外静态区：编码前逐帧差为 `0`；旋转后不得残留原位置线稿。
  5. 四拍依赖图必须连通到最终提交节点；删掉任一必需上游，最终提交失败。
  6. 50 张语义签名无完全重复；同一依赖图加同一轨迹的仅参数差异，判为重复。

  **逻辑分镜验收图：保留“左主 GIF + 右四拍终态 + 时间轨/播放头 + 当前拍细蓝框”的主语法，但必须扩大并增加 50 张总览，不能沿用当前过小的四拍缩略图。**

  建议一张双层零文字画布：

  - 上部左侧为当前图主 GIF，至少 `1280×720`。
  - 上部右侧为真正的四个**拍末帧**，按从左到右、从上到下排列，每格至少 `320×180`；采样点分别为该拍完成时刻，不是四个都接近最终态的帧。
  - 时间轨保留，四拍边界用短蓝刻度表示；当前拍细蓝框保留，已完成拍用实心蓝下划线表示，不使用数字或文字。
  - 下部为 `5列×10行` 的 50 张矩阵，固定阅读顺序对应 `01–50`。每卡放同一图的四拍末态缩略图和同一时间轨，能横向比较动作族、参与区域及终态差异。
  - 所有缩略图使用同一源图裁切、同一缩放和同一采样规则；不得为了“看起来有变化”单独放大运动部件。
  - 验收图由成片解码帧自动生成，禁止从分镜计划图或生成前状态渲染，否则又会掩盖实际没有状态累积的问题。

  ## Q6 不做清单与放行门槛

  **结论：先做 8 张，每种构图语法各一张，必须包含 `01价差 / 24赔率 / 06AI吞电`；8 张全部通过并获用户确认后才放行 50 张。推荐四拍。**

  这次不该做：

  - 不再调波前宽度、速度、marker 尺寸或 ROI 数量来冒充解决方案。
  - 不恢复高斯亮点、glow、blur、trails、particles，也不把粒子改名成“信标”。
  - 不按 8 种构图机械套同一扫色方向；构图只决定候选语义拓扑，不决定统一模板。
  - 不给没有轮盘的图新增轮盘，不给机房新增风扇、仪表或可读文字。
  - 不让整幅线稿漂移，不做 Ken Burns，不用全画面变化率强迫背景运动。
  - 不把 50 个参数组合唯一当成 50 个动作唯一，也不为了唯一性强加不符合语义的动作。
  - 不先做 50 张生成式视频再筛选，不用肉眼“更有动感”替代脚本指标。
  - 在用户批准两处放宽和 8 张小样之前，不修改正式 50 张资产。

  **全量放行硬门槛：**

  1. 两处约束放宽已明确批准，且每张图的 mask、运动部件和依赖图已审定。
  2. 8 张小样全部满足 Q0、Q5，`8/8` 通过；任何一张依赖消融、终态冻结或静态区检查失败，都不放行。
  3. 三个用户点名语义在不看标题时能直接辨认：运输是通路建立，轮盘是真旋转并停选，机房是供电后设备启动。
  4. 四拍末态能清楚看到累积，不得出现后拍把前拍成果复位。
  5. 8 张覆盖全部构图后，再生成 50 张；最终必须 `50/50` 机器通过，50 张逻辑分镜总览无语义重复。
  6. 任一动作族后续修改，至少重跑该族全部样例和最初 8 张，不能只修单张后放行。

  **四拍最合适。**  
  三拍通常只能表达“源—过程—目标”，会挤掉控制、制动或测量等关键因果环节；五拍在 6 秒内还要保留每拍 `≥0.60s` 和末尾冻结，容易把动作切得过碎。四拍能稳定表达：

  > 源状态建立 → 控制/机械过程完成 → 传输或分配 → 目标提交并冻结。

  推荐时间配比约 `0.9s / 1.1s / 2.5s / 1.5s`，其中最后 `0.6s` 冻结；既有一个主动作，又能证明它不是孤立方块运动。

  ## 其他人可能漏掉的重叠点和风险

  - **终态冻结与“机房持续运转”存在表面冲突**：应定义为一次完整启动周期后定格，而不是风扇减速停机，也不是做无限循环。
  - **旋转整圈会产生首尾同态**：轮盘应停在不等于初始角度的位置，并提交选择结果；具有旋转对称性的环还要利用既有不同符号做角度注册，避免角度测量多解。
  - **栅格原图没有分层**：局部旋转最大的工程风险不是旋转算法，而是原位置残影、白底恢复、遮挡和锯齿。mask 外零变化与 mask 内无残影要分别验收。
  - **指标可能自我证明**：读取生成器的 `p(t)`、角度或事件状态不算成片验收，必须重新从 GIF 像素测量；否则计划写对就能假通过。
  - **硬编码依赖也可能假通过消融**：依赖图之外仍需检查动作是否符合现实连通顺序，防止“脚本故意不让下一拍播放”却没有视觉上的真实因果。
  - **放宽蓝色填充容易成为大色块后门**：必须同时限制 mask、单块面积和总面积，不能只用“路径外新增蓝下降”证明风格安全。
  - **GIF 调色与抖动会污染静态区指标**：应固定调色板，分别检查编码前和解码后；不能把量化噪声误判为运动，也不能用过宽容差放过真实漂移。
  - **“整幅运转”不等于所有像素都动**：正确目标是主体、过程、目标三个以上语义区域按因果参与；若强求全画面帧差，会再次诱导无意义的全局扫色。
  - **50 张唯一性与语义真实性有冲突**：应允许同族动作复用，只要求部件关系、目标和轨迹形成真实差异；强行 50 种不同动作会制造不合现实逻辑的视觉。

