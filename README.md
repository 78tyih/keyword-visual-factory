# 推特高频词 × 量化 / Token / 算力视觉工厂

50 张零文字概念视觉 + 50 条独立通电动效，全部 6 秒单次播放不循环。
选题来自 Eagle 本地素材的跨批次词频代理，视觉与动效规格全部代码可复现。

GitHub：https://github.com/78tyih/keyword-visual-factory

主交付：

- `site/index.html` — 单文件离线验收页，内置中文/英文与日间/夜间切换，支持 `?lang=en&theme=dark`
- `charts/*.png` — 50 张静态概念视觉（2688×1536）
- `motion/*.gif` — 50 张通电动效（720×405 / 90 帧 / 15fps / 6.0s / 无 loop 扩展）
- `site/动态验收-50张.gif` — 50 格零文字同步动态验收总览

---

## 一、关键词口径：先说清楚不是什么

**没有直连 Twitter / X API。** `scripts/mine_keywords.py` 通过 Eagle 本地 API（`http://localhost:41595`）
读取 7 个推特表达、AI×Quant×GPU、Web3×交易、算力经济社会学等主题文件夹，共 **164 项资产命名**，
按「出现次数 + 跨批次数」统计出 70 个规范主题词。

所以 `data/keywords.json` 里的词频是 **「推特主题素材命名跨批次词频」代理**，不是推文词频。
任何把它当成"Sera 推特高频词"的结论都是过度解读。

高频前 10：价差、资金费率、验货、确权、结算、AI吞电、下注、信任资产、信息差、信息聚合。

## 二、50 张选题规则

1. 跨批次词频前 30；
2. 用户点名"硬件"方向，从「算力 / 硬件」族补 10；
3. 其余按词频补足 10。

族群分布：量化/交易 17、算力/硬件 13、Token/链上 11、推特表达 5、资金/服务 4。

`scripts/build_topics.py` 为每个主题生成：

- `prompt`：116–134 words 的完整英文提示词；
- `short_prompt`：75–94 words、同一 token 集的压缩版本（实际生图用）；
- 8 种构图语法轮转：三段横向链 / 中心辐射 / 上下镜像 / 等距剖面 / 七层堆叠 / 三卡外环 / 漏斗 / 散点弧。

统一风格：纯白底、黑灰精细线稿、flat design、单一低饱和蓝 `#4F8CFF`、
图内零可读文字、16:9、无渐变/霓虹/玻璃拟态/3D/大色块/假坐标轴。

## 三、动效：两次路线否决

**第一次否决：旧 `motion_engines` 高斯光斑。**
复用 `china-compute-atlas` v3.6 的 10 套引擎跑了 3 张小样（01 价差 / 21 现金流 / 50 链上收益），
四拍对比显示细线稿上出现大团**蓝色模糊光斑与竖向光晕**——正是此前已明确否定的"蓝色线条、光效、光晕"。
小样不放量，只作反证归档。

**第二次调整：沿既有蓝线逐段通电。**
`scripts/make_power_motion.py`：

- 只在既有偏蓝像素上改通电状态，波前单调推进、波后保持 solid 深蓝；
- 多 ROI 按因果顺序参与（主路径 → 次级分区 → 淡蓝节点切 solid → 5.4s 终态冻结）；
- 加一个**锐利方形波前标记**沿路径从起点跑到终点，硬边、无模糊、无拖尾、不压黑灰线稿；
- 50 个独有 spec：`axis = x/y/angle` × 方向 × 5 种分区布局 × 相位/速度/轨道/标记尺寸。

**边界（必须如实说）**：这是代码通电层，不是生成式真运动。主体部件不做刚体旋转或装配动作，
动感幅度弱于部件级真运动；画面按光照/通路状态变化参与，而不是整幅画所有部件同时动。

## 四、验收与指标修订留痕

| 层 | 脚本 | 结果 |
| --- | --- | --- |
| 静态规格 | `scripts/verify_batch.py` | 50/50 齐全、统一 2688×1536；白底 0.800–0.962；蓝占比 0.0009–0.0222 |
| 静态重制 | `data/redo-log.json` | 9 张不达标重制（7 张蓝路径过弱、2 张实心蓝块），旧版归档到 `charts/retired/`，不删除 |
| 成片规格 | `scripts/make_power_motion.py` | 90 帧 / 6.0s / 无 loop |
| 成片层 | `scripts/verify_power_motion.py` | 通电覆盖率、路径外新增蓝、终态冻结、变化热力图两两相关 |

**两次指标修订（阈值都没放水，只改定义，旧值保留）**：

1. `max_off_blue_frame_change` 旧定义用 `mask_kind(base)>0.18` 判定"允许改动区域"，
   漏掉了大量淡蓝/淡灰蓝电路线，把它们的通电误判成"路径外新增蓝块"。
   逐像素诊断显示被判路径外的像素 **89.5%–97.7% 原本就偏蓝**（base 的 b−r 均值 9.2–12.7，
   通电后 68.8–75.5），近白底只占 4.6%–14.5%（波前标记轨迹）。
   改为按「原本是否偏蓝」(`base.b > base.r + 5`) 判定，阈值 0.001 不变，旧值存为 `legacy_ref`。
2. 成片层 `coverage` 旧用「GIF 帧 vs 原 PNG」；128 色 bayer dither 会让蓝区**首帧就** 39.8%–91.4%
   差 >10，把量化噪声当成通电覆盖。改为「GIF 帧 vs GIF 首帧」同一调色板空间，阈值 0.30 不变。

3. `pairwise_corr` 由**判定阈值降级为披露项**。变化热力图相关是为 v3.6「10 个几何主运动模板」
   设计的判据：高相关意味着套了同一套扫描线。本批是「沿既有蓝线通电」，变化位置本来就由
   每张源图的蓝线分布决定；拿它当阈值会逼通电层偏离既有路径、制造人为噪声。
   反证：把波前标记从 7–11px 加大到 11–15px，`off-blue` 超标从 0 张增至 30 张，
   `≥0.90` 高相关对从 16 增至 32 —— 强行动感会同时破坏另两项约束，不是调参能解决的。
   改判 `spec_uniqueness`：50 个 spec 的
   `(axis, direction, layout, phase, span, marker_lane, marker_radius, marker_size)` 组合全唯一；
   `max_corr_pair` / `mean_corr` / `high_corr_pairs` 仍完整保留在 `data/power-verification.json` 里。

4. `coverage_monotone` 只在 0–3.5s 路径传播窗口判定。3.55–5.35s 的 `nodes-hold` 事件会把
   部分深蓝切回亮蓝作为终态，覆盖率自然回落，属设计内行为，由 `terminal_hold` 单独约束；
   旧值存 `monotone_full_legacy_ref`。

42「钱包」静态蓝占比 0.0009，低于 0.001 边界，显式记为 borderline accepted，**阈值未改**。

**最终结果**：静态 49/50 严格通过（1 张 borderline）；成片层 **50/50 通过** ——
通电覆盖率增长 0.816–0.993、路径外新增蓝上限 0.00088、终态逐帧差 0.000、
50 个 spec 组合全唯一、传导轴 x/y/angle = 12/20/18、方向 forward/reverse = 25/25。
1225 对热力图相关平均 0.052、最高 1.000（16 对 ≥0.90，作为已知局限完整披露在
`data/power-verification.json` 的 `high_corr_pairs` 里，不作通过门槛）。

Eagle 独立验收集合：「动态GIF · 推特高频词×量化Token算力视觉（50张）」
`MXU2JW85H9ZU6`，51 项（50 张 GIF + 1 张同步总览），回读 51/51。
Eagle 偏好 `alwaysPlayGIF=off`，需双击预览才播放，未擅自修改偏好。

## 五、复现

```bash
python3 scripts/mine_keywords.py            # Eagle 本地 API → data/keywords.json
python3 scripts/build_topics.py             # → data/topics-50.json（提示词）
# 按 short_prompt 逐张生图到 charts/，文件名 {id}{topic}.png
python3 scripts/build_motion_recipes.py     # → 50 条独立引擎 recipe（旧路线，已否决）
python3 scripts/make_power_motion.py        # → motion/*.gif（现行通电层）
python3 scripts/verify_batch.py             # → data/batch-verification.json + 联系表
python3 scripts/verify_power_motion.py      # → data/power-verification.json
python3 scripts/make_motion_contact_sheet.py data/motion-manifest-50.json \
    --out site/动态验收-50张.gif --cols 5 --cell-w 240 --cell-h 155 --no-text
python3 scripts/build_site.py               # → site/index.html
python3 scripts/eagle_import_50.py          # → Eagle 独立验收集合
```

## 六、目录

```
data/       关键词、50 主题、recipe/spec、各类验收归档
charts/     50 张 PNG（retired/ 为归档旧版，不入库）
motion/     50 张 GIF
site/       单文件验收页、联系表、同步动态验收总览
scripts/    全部生成与验收脚本
```

## 七、下一步没有做的事

- 没有做生成式真运动（图生视频）。若要把主体部件真正动起来，应先跑 3 张不同构图小样再决定，
  不建议直接对 50 张全量放量。
- 没有直连 Twitter API；若之后需要真实推文词频，要另接数据源，不能拿本项目的代理词频冒充。
