#!/usr/bin/env python3
"""生成 Round 2 三通道评审收敛报告（单文件 HTML）。

数据源：reviews/round2/convergence.md 的结构化结论 + 三份 answer-*.clean.md。
产物：site/review-round2.html，离线可开，中文优先，内置 ZH/EN 与日/夜切换 + ?lang=&theme=。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "review-round2.html"

# ---------------------------------------------------------------- 数据层
CHANNELS = [
    {"key": "gpt", "zh": "GPT 位", "en": "GPT seat", "model": "gpt-6-astra",
     "sec": 156.6, "chars": 10531, "role_zh": "主审", "role_en": "primary"},
    {"key": "kimi", "zh": "Kimi 位", "en": "Kimi seat", "model": "kimi-code/k3.1-pro",
     "sec": 573.4, "chars": 13491, "role_zh": "主审", "role_en": "primary"},
    {"key": "codex", "zh": "Codex 位", "en": "Codex seat", "model": "codex-auto-review",
     "sec": 132.7, "chars": 13604, "role_zh": "第三通道 · 裁决", "role_en": "third · tiebreak"},
]

MATRIX = [
    {"q": "Q0", "t": {"zh": "什么是「运转」", "en": "What counts as operation"},
     "cells": {"gpt": ["agree", {"zh": "部件功能状态变化 + 可验证依赖", "en": "Functional state change + verifiable dependencies"}],
               "kimi": ["agree", {"zh": "多部件按现实依赖完成有始有终、状态累积", "en": "Multiple parts complete a cumulative causal process"}],
               "codex": ["agree", {"zh": "因果状态变化 + 可读空间/形态运动", "en": "Causal state change + readable geometric motion"}]}},
    {"q": "Q1", "t": {"zh": "三类动作族", "en": "Three action families"},
     "cells": {"gpt": ["agree", {"zh": "通道 / 轮盘 / 机房分族；缺结构不补造", "en": "Separate families; no invented parts"}],
               "kimi": ["agree", {"zh": "液位 / 开合 / 旋转 / 有序分配 / 终态提交", "en": "Fill, open, rotate, distribute, commit"}],
               "codex": ["agree", {"zh": "填充 / 闭合 / 模块启动 / 局部旋转", "en": "Fill, close, startup, local rotation"}]}},
    {"q": "Q2①", "t": {"zh": "局部线稿运动", "en": "Local linework motion"},
     "cells": {"gpt": ["agree", {"zh": "必须放宽 · 仅刚体", "en": "Relax · rigid only"}],
               "kimi": ["agree", {"zh": "必须放宽 · 声明 mask", "en": "Relax · declared mask"}],
               "codex": ["agree", {"zh": "必须放宽 · 声明 pivot", "en": "Relax · declared pivot"}]}},
    {"q": "Q2②", "t": {"zh": "mask 内蓝色填充", "en": "Blue fill inside mask"},
     "cells": {"gpt": ["split", {"zh": "不必放宽", "en": "No relaxation"}],
               "kimi": ["split", {"zh": "必须放宽 · 按图启用", "en": "Relax · per-asset"}],
               "codex": ["split", {"zh": "必须放宽 · mask 内", "en": "Relax · mask-contained"}]}},
    {"q": "Q3", "t": {"zh": "路线选择", "en": "Route"},
     "cells": {"gpt": ["agree", {"zh": "语义分层 + 代码状态机", "en": "Semantic layers + code state machine"}],
               "kimi": ["agree", {"zh": "代码语义状态机", "en": "Code semantic state machine"}],
               "codex": ["agree", {"zh": "代码状态机 + 局部刚体", "en": "Code state machine + local rigid"}]}},
    {"q": "Q4", "t": {"zh": "分镜拍数", "en": "Beat count"},
     "cells": {"gpt": ["agree", {"zh": "4 拍 · 三动作 + 定格", "en": "4 beats · 3 actions + hold"}],
               "kimi": ["agree", {"zh": "4 拍 · 末拍冻结", "en": "4 beats · terminal freeze"}],
               "codex": ["agree", {"zh": "4 拍 · 1.0–1.7s/拍", "en": "4 beats · 1.0–1.7s each"}]}},
    {"q": "Q5", "t": {"zh": "验收指标方向", "en": "Metric direction"},
     "cells": {"gpt": ["agree", {"zh": "coverage 降级 · off-blue 重写", "en": "Demote coverage · rewrite off-blue"}],
               "kimi": ["agree", {"zh": "全部从解码 GIF 测量", "en": "Measure decoded GIF frames only"}],
               "codex": ["agree", {"zh": "新增拍级完成度 / 结果签名", "en": "Add beat completion / result signature"}]}},
    {"q": "Q6", "t": {"zh": "放行门槛", "en": "Release gate"},
     "cells": {"gpt": ["agree", {"zh": "3 张 → 8 种构图 → 50 张", "en": "3 samples → 8 layouts → 50"}],
               "kimi": ["agree", {"zh": "8 张全通过 + 用户确认", "en": "8/8 pass + user confirmation"}],
               "codex": ["agree", {"zh": "3 张 → 8 构图 → 全量", "en": "3 samples → 8 layouts → all"}]}},
]

# 三例真实资产 × 四拍分镜（Kimi 版资产绑定 + GPT 依赖图 + Codex mask 护栏）
STORYBOARD = [
    {"id": "01", "kind": "chain",
     "asset": {"zh": "01 价差", "en": "01 Spread"},
     "cls": {"zh": "运输通道 · 三段横向链", "en": "Transport · three-section chain"},
     "roi": [[0.13, 0.35, 0.34, 0.76], [0.39, 0.33, 0.61, 0.68],
             [0.09, 0.43, 0.91, 0.59], [0.13, 0.35, 0.88, 0.76]],
     "beats": [
         {"t0": 0.0, "t1": 0.9, "layer": "power",
          "zh": "左右机架既有淡蓝端点依次变实，建立双向源态", "en": "Pale-blue terminals on both racks activate, establishing two persistent source states",
          "relax": []},
         {"t0": 0.9, "t1": 2.0, "layer": "main",
          "zh": "中央两扇既有门局部打开并保持", "en": "The two existing central gate leaves open around declared hinges and stay open",
          "relax": ["1"]},
         {"t0": 2.0, "t1": 4.5, "layer": "power",
          "zh": "既有横向蓝路由两端按连通顺序向中央传导，无移动标记", "en": "Existing horizontal blue route conducts inward section by section, no traveling marker",
          "relax": []},
         {"t0": 4.5, "t1": 6.0, "layer": "sub",
          "zh": "接收端节点提交深蓝；门/通路/源态全保持，5.4s 冻结", "en": "Receiver terminals commit to deep blue; all prior states hold, freeze at 5.4s",
          "relax": []}]},
    {"id": "24", "kind": "radial",
     "asset": {"zh": "24 赔率", "en": "24 Odds"},
     "cls": {"zh": "轮盘 · 中心辐射", "en": "Wheel · central radial"},
     "roi": [[0.08, 0.30, 0.34, 0.73], [0.34, 0.20, 0.68, 0.79],
             [0.34, 0.20, 0.68, 0.79], [0.73, 0.28, 0.91, 0.80]],
     "beats": [
         {"t0": 0.0, "t1": 1.0, "layer": "main",
          "zh": "左侧既有天平横梁与托盘进入释放位置", "en": "Existing balance beam and pans move into a release position",
          "relax": ["1"]},
         {"t0": 1.0, "t1": 2.6, "layer": "main",
          "zh": "中央环形转子绕固定轮毂 0°→180°", "en": "Annular rotor rotates rigidly around fixed hub, 0° to 180°",
          "relax": ["1"]},
         {"t0": 2.6, "t1": 4.7, "layer": "main",
          "zh": "同一转子减速到累计 450°，一个既有符号停在右侧选择方向", "en": "Same rotor decelerates to cumulative 450°, one existing symbol stops at the selector",
          "relax": ["1"]},
         {"t0": 4.7, "t1": 6.0, "layer": "sub",
          "zh": "当选面板行与对应节点填实，5.4s 冻结", "en": "Selected panel row and corresponding node fill inside declared masks, freeze at 5.4s",
          "relax": ["2"]}]},
    {"id": "06", "kind": "section",
     "asset": {"zh": "06 AI 吞电", "en": "06 AI Power Draw"},
     "cls": {"zh": "机房 · 等距剖面", "en": "Machine hall · isometric cutaway"},
     "roi": [[0.09, 0.27, 0.34, 0.74], [0.31, 0.25, 0.83, 0.60],
             [0.55, 0.38, 0.84, 0.76], [0.09, 0.06, 0.91, 0.82]],
     "beats": [
         {"t0": 0.0, "t1": 1.1, "layer": "power",
          "zh": "电塔→变压器既有蓝线逐段通电，建立上游供电", "en": "Existing incoming blue route energizes section by section, establishing upstream power",
          "relax": []},
         {"t0": 1.1, "t1": 2.3, "layer": "main",
          "zh": "变压器端点提交，主母线沿既有折线通电", "en": "Transformer terminals commit; main bus energizes along its actual bent route",
          "relax": []},
         {"t0": 2.3, "t1": 4.7, "layer": "main",
          "zh": "竖向支路依次供电，机架状态条填充 + 既有风扇符号旋转", "en": "Vertical feeds energize in rack order, status marks fill, existing fan symbol rotates",
          "relax": ["1", "2"]},
         {"t0": 4.7, "t1": 6.0, "layer": "main",
          "zh": "机架全部带载终态，5.4s 整幅冻结", "en": "All racks reach loaded terminal state, full frame freezes at 5.4s",
          "relax": []}]},
]

THRESHOLDS = [
    {"k": "noncolor", "name": {"zh": "非纯改色 / 非标记动作占比", "en": "Non-recolor / non-marker action share"},
     "unit": "%", "max": 100, "points": {"gpt": [80, 80], "kimi": [None, None], "codex": [40, 40]},
     "note": {"zh": "口径不同：GPT 是「非标记动作」，Codex 是「非纯改色像素」，不可直接比",
              "en": "Different denominators: GPT counts non-marker actions, Codex counts non-recolor pixels"}},
    {"k": "ablation", "name": {"zh": "依赖消融后下游完成度下降", "en": "Downstream completion drop after ablation"},
     "unit": "%", "max": 100, "points": {"gpt": [90, 90], "kimi": [80, 80], "codex": [25, 25]},
     "note": {"zh": "GPT 口径为「下游 ≤正常值 10%」，折算成下降 ≥90%", "en": "GPT states downstream ≤10% of normal, i.e. ≥90% drop"}},
    {"k": "rotation", "name": {"zh": "轮盘净转角", "en": "Net wheel rotation"},
     "unit": "°", "max": 540, "points": {"gpt": [45, 45], "kimi": [360, 540], "codex": [30, 90]},
     "note": {"zh": "数量级分歧；共同前提是去色后仍可检测、不得用角向波前冒充旋转",
              "en": "Order-of-magnitude split; all require detectability after desaturation, no angular wavefront substitute"}},
    {"k": "hold", "name": {"zh": "末拍冻结时长", "en": "Terminal hold"},
     "unit": "s", "max": 0.8, "points": {"gpt": [0.6, 0.7], "kimi": [0.6, 0.7], "codex": [0.5, 0.6]},
     "note": {"zh": "基本一致；解码帧逐帧差为 0", "en": "Broadly aligned; decoded frame deltas must be exactly 0"}},
]

METRIC_DECISIONS = [
    {"n": "coverage", "s": "demote", "zh": "覆盖率增长", "en": "Coverage growth"},
    {"n": "off-blue", "s": "rewrite", "zh": "路径外新增蓝", "en": "Off-path blue"},
    {"n": "terminal_hold", "s": "keep", "zh": "终态冻结", "en": "Terminal hold"},
    {"n": "action_sig", "s": "rewrite", "zh": "动作签名", "en": "Action signature"},
    {"n": "beat_completion", "s": "new", "zh": "拍级完成度", "en": "Beat completion"},
    {"n": "state_retention", "s": "new", "zh": "状态保持率", "en": "State retention"},
    {"n": "ablation", "s": "new", "zh": "因果依赖消融", "en": "Causal ablation"},
    {"n": "shape_motion", "s": "new", "zh": "形状 / 拓扑 / 角度变化", "en": "Shape / topology / angle"},
    {"n": "static_region", "s": "new", "zh": "静止区稳定", "en": "Static region stability"},
    {"n": "result_sig", "s": "new", "zh": "结果层跨图差异", "en": "Result-level cross-image difference"},
]

BRANCHES = [
    {"key": "A", "side": "gpt", "vote": "1 / 3",
     "title": {"zh": "只放宽①", "en": "Relax ① only"},
     "sub": {"zh": "GPT 位", "en": "GPT seat"},
     "can": {"zh": "轮盘局部刚体旋转 · 既有蓝线通电 · 门/阀门开合 · 既有状态单元",
             "en": "Local rigid wheel rotation · existing blue line conduction · gate/valve opening · existing state cells"},
     "cannot": {"zh": "机架状态条、当选行、封闭节点从白色内部建立可见终态；01-B4 / 24-B4 / 06-B3 要降级",
                "en": "No visible terminal state built inside white interiors; 01-B4 / 24-B4 / 06-B3 must be downgraded"},
     "cost": {"zh": "3 拍改写；验收压力集中在角度注册与残影修复",
              "en": "3 beats rewritten; verification pressure shifts to angle registration and ghost removal"},
     "good": {"zh": "颜色安全门槛几乎不用动，off-blue 现有口径可延续",
              "en": "Color safety gate barely changes; current off-blue definition carries over"}},
    {"key": "B", "side": "kimi+codex", "vote": "2 / 3",
     "title": {"zh": "放宽① + ②受限", "en": "Relax ① + bounded ②"},
     "sub": {"zh": "Kimi + Codex 位 · 我倾向", "en": "Kimi + Codex · our lean"},
     "can": {"zh": "分支 A 全部 + 语义 mask 内实心填充，完整保留三例分镜的当选 / 带载 / 提交终态",
             "en": "Everything in A + mask-contained solid fill; keeps the elected / loaded / committed terminal states"},
     "cannot": {"zh": "不允许 mask 外新增蓝、不允许大色块、不允许 glow / blur / trail",
                "en": "No blue outside masks, no large color blocks, no glow / blur / trail"},
     "cost": {"zh": "逐图声明 transport_path / node / module / target mask；面积护栏单块 ≤1%、全部 ≤3%、mask 外 <0.0005；off-blue 需重写；要跑无填充对照",
              "en": "Per-asset declared masks; ≤1% per block, ≤3% total, <0.0005 outside mask; rewrite off-blue; run no-fill control"},
     "good": {"zh": "用户原话「运输通道就增强蓝色」要求蓝色变强，不只是已有蓝线改色",
              "en": "Matches the brief: transport channels should strengthen blue, not merely recolor existing lines"}},
]

DONT = [
    {"zh": "放大波前小方块", "en": "Enlarge the square marker"},
    {"zh": "光晕 / blur / 高斯亮点", "en": "Glow / blur / Gaussian highlight"},
    {"zh": "粒子 / 拖尾", "en": "Particles / trails"},
    {"zh": "凭空补造风扇、闸门、仪表", "en": "Invented fans, gates, gauges"},
    {"zh": "把时间错开当因果", "en": "Time offsets as causality"},
    {"zh": "改正式 50 张资产试错", "en": "Trial-and-error on the 50 assets"},
    {"zh": "整幅平移 / 缩放 / Ken Burns", "en": "Full-frame pan / zoom / Ken Burns"},
    {"zh": "用文字标注解释逻辑", "en": "Text labels explaining logic"},
    {"zh": "50 张全量图生视频", "en": "Full 50-asset image-to-video"},
]

I18N = {
    "title": {"zh": "动画分镜评审 · 三通道收敛", "en": "Motion Storyboard Review · Three-Channel Convergence"},
    "lead": {"zh": "GPT + Kimi 双通道评审 + 第三通道裁决 · 6 秒内四拍分镜 · 拍板前不动正式资产",
             "en": "GPT + Kimi dual review + third-channel tiebreak · four beats within 6s · no production assets touched"},
    "k1": {"zh": "通道回答", "en": "Channels answered"},
    "k2": {"zh": "项共识", "en": "Consensus items"},
    "k3": {"zh": "处实质分歧", "en": "Substantive disagreement"},
    "k4": {"zh": "拍 × 6 秒", "en": "beats × 6s"},
    "s1": {"zh": "结论先行", "en": "Bottom line"},
    "s1h": {"zh": "共识是路线，分歧是口径", "en": "Route is settled, thresholds are not"},
    "s2": {"zh": "通道实况", "en": "Channel facts"},
    "s2h": {"zh": "用 manifest 与 CLI 日志核实的实际模型；第三通道未回落", "en": "Actual models verified from manifests and CLI logs; third channel did not fall back"},
    "s3": {"zh": "Q0–Q6 收敛矩阵", "en": "Q0–Q6 convergence matrix"},
    "s3h": {"zh": "蓝 = 方向一致；橙 = 实质分歧。悬停看逐通道结论", "en": "Blue = aligned; orange = substantive split. Hover for per-channel findings"},
    "s4": {"zh": "拍板项：Q2② mask 内蓝色填充", "en": "Decision: Q2② blue fill inside masks"},
    "s4h": {"zh": "2:1 倾向受限放宽；GPT 的反对理由已并入护栏，没有丢弃", "en": "2:1 leans toward bounded relaxation; GPT's objections are kept as guardrails"},
    "s5": {"zh": "6 秒动画分镜 · 3 类构图 × 4 拍", "en": "6-second storyboards · 3 layout classes × 4 beats"},
    "s5h": {"zh": "按真实资产绑定；宽度 = 真实时长；① 局部线稿运动 ② mask 内填充",
            "en": "Bound to real assets; width = real duration; ① local linework motion ② mask-contained fill"},
    "s6": {"zh": "阈值分歧刻度", "en": "Threshold divergence"},
    "s6h": {"zh": "方向一致，数值打架。口径不应由我替你统一", "en": "Same direction, different numbers. We will not pick the caliber for you"},
    "s7": {"zh": "验收指标处理", "en": "Metric disposition"},
    "s7h": {"zh": "保留 / 降级 / 重写 / 新增，四态", "en": "Keep / demote / rewrite / new"},
    "s8": {"zh": "放行漏斗", "en": "Release funnel"},
    "s8h": {"zh": "三通道一致：先小样，再泛化，最后才谈全量", "en": "All three agree: samples, then generalization, then full batch"},
    "s9": {"zh": "不做清单", "en": "Do-not list"},
    "s9h": {"zh": "三通道共识，也是前两次路线被否决的原因", "en": "Shared by all three; also why the last two routes were rejected"},
    "s10": {"zh": "跨模型汇报三件事", "en": "Three things to report"},
    "s10h": {"zh": "问了什么 / 答了什么 / 照做了什么", "en": "What was asked / what came back / what we did"},
    "s11": {"zh": "边界", "en": "Boundaries"},
    "ask1": {"zh": "问了什么", "en": "What was asked"},
    "ask1d": {"zh": "同一份 10560 B brief，Q0–Q6：运转的可验收定义、三类动作族、两处约束裁决、路线、3 类构图 × 4 拍分镜表、量化指标、放行门槛。附现状证据与两次已否决路线。",
              "en": "One 10,560 B brief to all channels, Q0–Q6: verifiable definition of operation, three action families, two constraint rulings, routes, 3×4 storyboard, metrics, release gate. With current-state evidence and two rejected routes."},
    "ask2": {"zh": "答了什么", "en": "What came back"},
    "ask2d": {"zh": "根因是改像素不是改部件；① 必须放宽、② 2:1 受限放宽；代码语义状态机；4 拍；3→8→50 放行；不做全量图生视频。阈值在改色比例、消融幅度、轮盘转角上打架。",
              "en": "Root cause is pixel state, not part state; ① must relax, ② bounded relaxation 2:1; code semantic state machine; 4 beats; 3→8→50 gate; no full image-to-video. Thresholds diverge on recolor share, ablation drop and wheel angle."},
    "ask3": {"zh": "照做了什么", "en": "What we did"},
    "ask3d": {"zh": "归档三通道原文/清洗版/prompt/manifest，核实实际模型；写收敛记录与本可视化报告；更新 README 与记忆。没改正式 50 张 GIF、没跑小样、没上生成式、没替你统一阈值。",
              "en": "Archived raw/clean/prompt/manifest for all three, verified actual models; wrote convergence notes and this report; updated README and memory. Did not touch the 50 GIFs, run samples, use generative video, or pick thresholds."},
    "legend_agree": {"zh": "方向一致", "en": "Aligned"},
    "legend_split": {"zh": "实质分歧", "en": "Split"},
    "layer_main": {"zh": "主体", "en": "Subject"},
    "layer_power": {"zh": "电力", "en": "Power"},
    "layer_sub": {"zh": "次级", "en": "Secondary"},
    "roi_title": {"zh": "四拍声明 ROI 叠加（归一化坐标）", "en": "Declared beat ROIs overlaid (normalized)"},
    "freeze": {"zh": "5.4s 终态冻结", "en": "5.4s terminal freeze"},
    "branch_can": {"zh": "能做", "en": "Can do"},
    "branch_cannot": {"zh": "做不到 / 禁止", "en": "Cannot / forbidden"},
    "branch_cost": {"zh": "代价", "en": "Cost"},
    "branch_good": {"zh": "好处", "en": "Upside"},
    "vote": {"zh": "通道票数", "en": "Channel votes"},
    "lean": {"zh": "倾向分支 B · 按图启用 + 面积护栏 + 无填充对照",
             "en": "Lean toward B · per-asset + area guardrails + no-fill control"},
    "gate1": {"zh": "3 张语义小样", "en": "3 semantic samples"},
    "gate1d": {"zh": "01 价差 / 24 赔率 / 06 AI 吞电 · 3/3 通过 + 人工确认运转感",
               "en": "01 Spread / 24 Odds / 06 AI Power Draw · 3/3 pass + human check on the feel of operation"},
    "gate2": {"zh": "8 种构图验证集", "en": "8-layout validation set"},
    "gate2d": {"zh": "每种构图 1 张，含最稀疏蓝色 / 最细线 / 最复杂遮挡 · 8/8 通过",
               "en": "One per layout including sparsest blue, thinnest lines, hardest occlusion · 8/8 pass"},
    "gate3": {"zh": "50 张全量", "en": "Full 50 assets"},
    "gate3d": {"zh": "先制定部件清单与生产计划，再谈重制",
               "en": "Part inventory and production plan first, then re-rendering"},
    "b1": {"zh": "第三通道是单通道裁决，run.log 明确写了 NOT a converged review，不能说成三通道独立收敛。",
           "en": "The third channel is a single tiebreak; run.log explicitly says NOT a converged review."},
    "b2": {"zh": "三份答案都是方案与分镜，不是已核实的逐图部件标注；归一化 ROI 实施前需转成精确 mask。",
           "en": "All three answers are plans, not verified per-asset part annotations; normalized ROIs need exact masks."},
    "b3": {"zh": "阈值来自模型建议，未经本项目成片实测；本地诊断只测了当前通电层。",
           "en": "Thresholds are model proposals, untested on this project's footage; local diagnosis only covers the current power layer."},
    "b4": {"zh": "正式 50 张 GIF、Eagle 验收集合 MXU2JW85H9ZU6 与 site/index.html 本轮均未改动。",
           "en": "The 50 GIFs, Eagle collection MXU2JW85H9ZU6 and site/index.html are untouched."},
    "b5": {"zh": "待修：video_to_gif.py 为 91 帧 / 6.07s；2688×1536 是 7:4 不是 16:9，需等比缩放补白。",
           "en": "To fix: video_to_gif.py is 91 frames / 6.07s; 2688×1536 is 7:4, not 16:9 — scale-and-pad, never stretch."},
    "footer": {"zh": "keyword-visual-factory · Round 2 评审收敛 · 原始答案见 reviews/round2 与 reviews/round2-third",
               "en": "keyword-visual-factory · Round 2 convergence · raw answers in reviews/round2 and reviews/round2-third"},
}

DATA = {"channels": CHANNELS, "matrix": MATRIX, "storyboard": STORYBOARD,
        "thresholds": THRESHOLDS, "metrics": METRIC_DECISIONS, "branches": BRANCHES, "dont": DONT}

# ---------------------------------------------------------------- 模板
TPL = r"""<!DOCTYPE html><html lang="zh" data-theme="light"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>动画分镜评审 · 三通道收敛</title><style>
:root{--bg:#f7f8fa;--card:#fff;--ink:#181c23;--sub:#6b7280;--line:#e5e8ee;--blue:#4f8cff;
--soft:#eef3ff;--deep:#1646e1;--amber:#e8834a;--ambersoft:#fff1e8;--green:#3f9c78;
--greensoft:#eaf6f0;--shadow:0 1px 3px rgba(20,30,60,.05)}
html[data-theme=dark]{--bg:#12151b;--card:#1a1f28;--ink:#eef1f6;--sub:#9aa4b4;--line:#2a323e;
--blue:#6c9dff;--soft:#202b40;--deep:#7ea8ff;--amber:#f0a173;--ambersoft:#3a2a20;
--green:#69c39b;--greensoft:#1d332a;--shadow:0 1px 3px rgba(0,0,0,.25)}
*{box-sizing:border-box}html,body{margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",
-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;letter-spacing:.01em;line-height:1.6;
-webkit-font-smoothing:antialiased}
.wrap{max-width:1400px;margin:0 auto;padding:38px 30px 80px}
header{display:flex;align-items:flex-end;justify-content:space-between;gap:24px;flex-wrap:wrap;
padding-bottom:20px;border-bottom:1px solid var(--line);margin-bottom:26px}
h1{font-size:29px;font-weight:650;letter-spacing:-.02em;margin:0 0 7px}
.lead{color:var(--sub);font-size:13.5px;margin:0}
.tools{display:flex;gap:8px}
button{font:inherit;font-size:12.5px;color:var(--ink);background:var(--card);border:1px solid var(--line);
border-radius:8px;padding:7px 12px;cursor:pointer;transition:border-color .18s}
button:hover{border-color:var(--blue)}button.on{background:var(--blue);color:#fff;border-color:var(--blue)}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:30px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:15px 18px;box-shadow:var(--shadow)}
.kpi b{display:block;font-size:27px;font-weight:650;letter-spacing:-.03em;line-height:1.2}
.kpi span{display:block;font-size:12px;color:var(--sub);margin-top:4px}
.kpi.hi b{color:var(--blue)}
section{margin:0 0 36px}
h2{font-size:16.5px;font-weight:640;margin:0 0 3px;display:flex;align-items:center;gap:9px}
h2:before{content:"";width:3px;height:15px;background:var(--blue);border-radius:2px}
.hint{font-size:12px;color:var(--sub);margin:0 0 14px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 20px;box-shadow:var(--shadow)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.three{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
/* channel bars */
.ch{display:grid;grid-template-columns:132px 1fr 1fr 90px;align-items:center;gap:12px;padding:9px 0;
border-bottom:1px solid var(--line);font-size:12.5px}
.ch:last-child{border-bottom:0}
.ch .nm b{display:block;font-weight:620}
.ch .nm em{font-style:normal;font-size:10.5px;color:var(--sub);display:block;word-break:break-all}
.ch .md{font-size:11px;color:var(--blue);background:var(--soft);border-radius:5px;padding:3px 7px;display:inline-block}
.mini{height:8px;background:var(--soft);border-radius:4px;overflow:hidden}
.mini i{display:block;height:100%;background:var(--blue);border-radius:4px}
.mini.a i{background:var(--amber)}
.ch .vv{text-align:right;color:var(--sub);font-variant-numeric:tabular-nums;font-size:11.5px}
/* convergence matrix */
.mx{display:grid;grid-template-columns:44px repeat(3,1fr);gap:5px;font-size:11.5px}
.mx .hd{color:var(--sub);font-size:11px;padding:5px 8px;font-weight:600}
.mx .qh{display:flex;align-items:center;justify-content:center;font-weight:650;color:var(--ink);
background:var(--soft);border-radius:6px;font-size:12px}
.mx .qh small{display:block;font-size:9.5px;color:var(--sub);font-weight:400;line-height:1.3;padding:0 3px;text-align:center}
.mx .cc{border-radius:6px;padding:8px 10px;min-height:52px;display:flex;align-items:center;line-height:1.45}
.mx .cc.agree{background:var(--soft);color:var(--ink);border:1px solid transparent}
.mx .cc.split{background:var(--ambersoft);color:var(--amber);border:1px solid var(--amber);font-weight:600}
.legend{display:flex;gap:16px;font-size:11.5px;color:var(--sub);margin-top:12px}
.legend b{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:6px}
/* branches */
.br{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 20px;box-shadow:var(--shadow);position:relative}
.br.rec{border-color:var(--blue);box-shadow:0 0 0 2px var(--soft)}
.br .top{display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin-bottom:4px}
.br .top b{font-size:18px;font-weight:650}
.br .top em{font-style:normal;font-size:11px;color:var(--sub)}
.br .vote{font-size:11px;color:var(--blue);background:var(--soft);border-radius:5px;padding:3px 8px;white-space:nowrap}
.br.rec .vote{color:var(--amber);background:var(--ambersoft)}
.br .sub{font-size:12px;color:var(--sub);margin-bottom:14px}
.br .row{display:grid;grid-template-columns:76px 1fr;gap:8px;padding:7px 0;border-top:1px solid var(--line);font-size:12.2px;line-height:1.6}
.br .row span{color:var(--sub);font-size:11px;padding-top:2px}
.br .row p{margin:0}
.recbar{margin-top:14px;background:var(--soft);color:var(--deep);border-radius:8px;padding:10px 14px;font-size:12.5px;font-weight:600}
/* storyboard */
.sb{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;
margin-bottom:12px;box-shadow:var(--shadow)}
.sb .hd{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:12px}
.sb .hd .l{display:flex;align-items:center;gap:10px}
.sb .hd .ico{width:30px;height:30px;border:1px solid var(--line);border-radius:7px;display:flex;
align-items:center;justify-content:center}
.sb .hd b{font-size:14px;font-weight:640}
.sb .hd em{font-style:normal;font-size:11.5px;color:var(--sub)}
.sb .hd .tagx{font-size:10.5px;color:var(--blue);background:var(--soft);border-radius:5px;padding:3px 8px}
.axis{display:flex;gap:3px;height:auto}
.beat{border-radius:7px;padding:9px 10px;min-width:0;position:relative;overflow:hidden}
.beat.main{background:var(--soft);border:1px solid var(--blue)}
.beat.power{background:var(--card);border:1px dashed var(--blue)}
.beat.sub{background:var(--greensoft);border:1px solid var(--green)}
.beat .bt{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:5px}
.beat .bt b{font-size:11px;font-weight:650;font-variant-numeric:tabular-nums}
.beat .bt i{font-style:normal;font-size:10px;color:var(--sub);font-variant-numeric:tabular-nums}
.beat p{margin:0;font-size:11.4px;line-height:1.5;word-break:break-word}
.beat .rx{position:absolute;right:7px;bottom:7px;display:flex;gap:3px}
.beat .rx u{text-decoration:none;font-size:9.5px;color:#fff;background:var(--amber);border-radius:3px;
padding:0 4px;line-height:15px;height:15px}
.ruler{display:flex;gap:3px;margin-top:7px;position:relative;font-size:10px;color:var(--sub)}
.ruler div{flex:1;text-align:center}
.ruler .fz{position:absolute;right:0;top:-2px;color:var(--amber);font-weight:600}
.rois{display:flex;gap:3px;margin-top:12px;align-items:center}
.roibox{width:150px;aspect-ratio:16/9;border:1px solid var(--line);border-radius:5px;position:relative;
background:var(--card);flex:none;overflow:hidden}
.roibox i{position:absolute;border:1.5px solid var(--blue);border-radius:2px}
.roibox i:nth-child(2){border-style:dashed;border-color:var(--deep)}
.roibox i:nth-child(3){border-color:var(--amber)}
.roibox i:nth-child(4){border-style:dotted;border-color:var(--green)}
.rois .lab{font-size:11px;color:var(--sub)}
/* thresholds */
.thr{padding:11px 0;border-bottom:1px solid var(--line)}
.thr:last-child{border-bottom:0}
.thr .tn{font-size:12.5px;font-weight:600;display:flex;justify-content:space-between;gap:10px;margin-bottom:7px}
.thr .tn em{font-style:normal;font-size:11px;color:var(--sub);font-weight:400}
.track{height:24px;background:var(--soft);border-radius:5px;position:relative}
.track .seg{position:absolute;top:0;bottom:0;border-radius:5px;background:var(--blue);opacity:.75}
.track .pt{position:absolute;top:-4px;width:2px;height:32px;background:var(--deep);opacity:.85}
.track .lb{position:absolute;top:4px;font-size:10px;color:#fff;padding-left:6px;font-variant-numeric:tabular-nums}
.thr .nt{font-size:11px;color:var(--sub);margin-top:6px}
.dots{display:flex;gap:14px;font-size:11px;color:var(--sub);margin-top:10px;flex-wrap:wrap}
.dots b{display:inline-block;width:16px;height:3px;vertical-align:middle;margin-right:5px}
/* metric chips */
.mc{display:flex;flex-wrap:wrap;gap:8px}
.mc .m{display:flex;align-items:center;gap:7px;border-radius:7px;padding:7px 11px;font-size:12px;border:1px solid var(--line)}
.mc .m i{width:7px;height:7px;border-radius:50%;display:block}
.mc .m.keep{background:var(--card)}
.mc .m.demote{background:var(--card)}
.mc .m.rewrite{background:var(--ambersoft);color:var(--amber);border-color:var(--amber)}
.mc .m.new{background:var(--soft);color:var(--deep);border-color:var(--blue)}
/* funnel */
.fn{display:flex;align-items:stretch;gap:10px}
.fn .g{flex:1;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;position:relative}
.fn .g:before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--blue);border-radius:10px 0 0 10px}
.fn .g:nth-child(2):before{background:var(--deep)}
.fn .g:nth-child(3):before{background:var(--amber)}
.fn .g b{font-size:14px;display:block;margin-bottom:5px}
.fn .g p{font-size:11.8px;color:var(--sub);margin:0;line-height:1.55}
.fn .g .n{font-size:24px;font-weight:650;color:var(--blue);letter-spacing:-.03em;margin-bottom:2px}
.fn .arrow{display:flex;align-items:center;color:var(--sub);font-size:18px}
/* dont list */
.dl{display:flex;flex-wrap:wrap;gap:8px}
.dl .d{display:flex;align-items:center;gap:7px;background:var(--card);border:1px solid var(--line);
border-radius:7px;padding:8px 12px;font-size:12px}
.dl .d i{width:13px;height:13px;border:1.5px solid var(--amber);border-radius:50%;position:relative;flex:none}
.dl .d i:after{content:"";position:absolute;left:1px;right:1px;top:5px;height:1.5px;background:var(--amber);transform:rotate(-45deg)}
/* report three */
.rp{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:15px 17px}
.rp .n{width:24px;height:24px;border-radius:6px;background:var(--soft);color:var(--deep);
display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:650;margin-bottom:9px}
.rp b{font-size:13.5px;display:block;margin-bottom:6px}
.rp p{font-size:12px;color:var(--sub);line-height:1.7;margin:0}
/* bottom line svg + boundary */
.bl{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.bl .bx{border:1px solid var(--line);border-radius:8px;padding:10px 14px;background:var(--card);font-size:12px}
.bl .bx b{display:block;font-size:12.5px;margin-bottom:2px}
.bl .bx span{color:var(--sub);font-size:11px}
.bl .ar{color:var(--blue);font-size:15px}
.bl .bx.hot{border-color:var(--amber);background:var(--ambersoft)}
.bd{font-size:12px;color:var(--sub);line-height:1.85;margin:0;padding-left:16px}
.bd li{margin-bottom:5px}
footer{border-top:1px solid var(--line);padding-top:16px;font-size:11.5px;color:var(--sub)}
@media(max-width:1050px){.kpis{grid-template-columns:repeat(2,1fr)}.three{grid-template-columns:1fr}
.two{grid-template-columns:1fr}.fn{flex-direction:column}.fn .arrow{transform:rotate(90deg);justify-content:center}
.mx{grid-template-columns:36px repeat(3,1fr)}.ch{grid-template-columns:100px 1fr 70px}.ch .md{display:none}}
@media(max-width:680px){.wrap{padding:22px 14px 60px}.kpis{grid-template-columns:repeat(2,1fr)}
.mx .cc{font-size:10px;padding:6px}.roibox{width:100px}}
</style></head><body><div class="wrap">
<header><div><h1 data-i="title"></h1><p class="lead" data-i="lead"></p></div>
<div class="tools"><div id="lang"><button data-v="zh">中文</button><button data-v="en">EN</button></div>
<div id="theme"><button data-v="light">日间</button><button data-v="dark">夜间</button></div></div></header>
<div class="kpis">
 <div class="kpi hi"><b>3 / 3</b><span data-i="k1"></span></div>
 <div class="kpi"><b>7</b><span data-i="k2"></span></div>
 <div class="kpi"><b>1</b><span data-i="k3"></span></div>
 <div class="kpi hi"><b>4 × 6s</b><span data-i="k4"></span></div>
</div>
<section><h2 data-i="s1"></h2><p class="hint" data-i="s1h"></p>
<div class="panel"><div class="bl" id="bottomline"></div></div></section>
<section><h2 data-i="s2"></h2><p class="hint" data-i="s2h"></p>
<div class="panel" id="channels"></div></section>
<section><h2 data-i="s3"></h2><p class="hint" data-i="s3h"></p>
<div class="panel"><div class="mx" id="matrix"></div>
<div class="legend"><span><b style="background:var(--soft)"></b><span data-i="legend_agree"></span></span>
<span><b style="background:var(--ambersoft);border:1px solid var(--amber)"></b><span data-i="legend_split"></span></span></div></div></section>
<section><h2 data-i="s4"></h2><p class="hint" data-i="s4h"></p>
<div class="two" id="branches"></div><div class="recbar" id="lean" data-i="lean"></div></section>
<section><h2 data-i="s5"></h2><p class="hint" data-i="s5h"></p><div id="storyboard"></div></section>
<section><h2 data-i="s6"></h2><p class="hint" data-i="s6h"></p>
<div class="panel" id="thresholds"></div></section>
<section><h2 data-i="s7"></h2><p class="hint" data-i="s7h"></p>
<div class="panel"><div class="mc" id="metrics"></div></div></section>
<section><h2 data-i="s8"></h2><p class="hint" data-i="s8h"></p>
<div class="fn" id="funnel"></div></section>
<section><h2 data-i="s9"></h2><p class="hint" data-i="s9h"></p>
<div class="panel"><div class="dl" id="dont"></div></div></section>
<section><h2 data-i="s10"></h2><p class="hint" data-i="s10h"></p>
<div class="three" id="report"></div></section>
<section><h2 data-i="s11"></h2><div class="panel"><ul class="bd" id="boundary"></ul></div></section>
<footer><span data-i="footer"></span></footer>
</div><script>
const D=__DATA__, I=__I18N__;
let L='zh';
const t=o=>o&&(o[L]||o.zh)||'';
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function col(k){return {gpt:'var(--blue)',kimi:'var(--deep)',codex:'var(--amber)'}[k]}
/* 结论先行：五段流程线 */
function bottomline(){
 const x=[['GPT + Kimi','2 通道主审','2 primary seats'],['+ Codex','冲突升级裁决','tiebreak'],
  ['Q2② 分歧','2:1 受限放宽','2:1 bounded relax'],['等你拍板','A / B 分支','your call: A or B'],
  ['3 → 8 → 50','小样门槛','sample gate']];
 document.getElementById('bottomline').innerHTML=x.map((v,i)=>
  '<div class="bx'+(i===2?' hot':'')+'"><b>'+esc(L==='zh'?v[0]:v[0])+'</b><span>'+esc(L==='zh'?v[1]:v[2])+'</span></div>'+
  (i<4?'<span class="ar">→</span>':'')).join('');
}
/* 通道实况 */
function channels(){
 const mx=Math.max(...D.channels.map(c=>c.sec));
 document.getElementById('channels').innerHTML=D.channels.map(c=>
  '<div class="ch"><div class="nm"><b>'+esc(t(c))+'</b><em>'+esc(t(c.role_zh?{zh:c.role_zh,en:c.role_en}:{}))+'</em></div>'+
  '<div><span class="md">'+esc(c.model)+'</span></div>'+
  '<div><div class="mini'+(c.key==='codex'?' a':'')+'"><i style="width:'+(c.sec/mx*100).toFixed(1)+'%"></i></div></div>'+
  '<div class="vv">'+c.sec.toFixed(1)+'s · '+c.chars.toLocaleString()+'</div></div>').join('');
}
/* 收敛矩阵 */
function matrix(){
 let h='<div class="hd"></div>'+D.channels.map(c=>'<div class="hd">'+esc(t(c))+'</div>').join('');
 D.matrix.forEach(r=>{
  h+='<div class="qh">'+r.q+'<small style="display:none"></small></div>';
  D.channels.forEach(c=>{const cell=r.cells[c.key];
   h+='<div class="cc '+cell[0]+'" title="'+esc(t(cell[1]))+'">'+esc(t(cell[1]))+'</div>';});
 });
 document.getElementById('matrix').innerHTML=h;
}
/* 分支 */
function branches(){
 document.getElementById('branches').innerHTML=D.branches.map(b=>
  '<div class="br'+(b.key==='B'?' rec':'')+'"><div class="top"><b>'+esc(t(b.title))+'</b>'+
  '<span class="vote">'+t({zh:'通道票数',en:'Channel votes'})+' '+b.vote+'</span></div>'+
  '<div class="sub">'+esc(t(b.sub))+' · '+esc(b.side==='gpt'?'gpt-6-astra':'kimi-code/k3.1-pro + codex-auto-review')+'</div>'+
  [['branch_can','can'],['branch_cannot','cannot'],['branch_cost','cost'],['branch_good','good']].map(([k,f])=>
   '<div class="row"><span>'+t(I[k])+'</span><p>'+esc(t(b[f]))+'</p></div>').join('')+'</div>').join('');
}
/* 分镜时间轴 + ROI 叠加 */
function ico(kind){
 const c='var(--blue)',g='var(--sub)';
 if(kind==='chain')return '<svg width="17" height="17" viewBox="0 0 20 20" fill="none" stroke="'+c+'" stroke-width="1.4">'+
  '<rect x="1" y="6" width="5" height="8" rx="1"/><rect x="14" y="6" width="5" height="8" rx="1"/>'+
  '<path d="M6 10h8" stroke="'+c+'"/><circle cx="10" cy="10" r="1.6" fill="'+c+'"/></svg>';
 if(kind==='radial')return '<svg width="17" height="17" viewBox="0 0 20 20" fill="none" stroke="'+c+'" stroke-width="1.4">'+
  '<circle cx="10" cy="10" r="7.5"/><circle cx="10" cy="10" r="2" fill="'+c+'"/>'+
  '<path d="M10 2.5v5M10 12.5v5M2.5 10h5M12.5 10h5"/></svg>';
 return '<svg width="17" height="17" viewBox="0 0 20 20" fill="none" stroke="'+c+'" stroke-width="1.4">'+
  '<path d="M2 6l8-4 8 4v8l-8 4-8-4z"/><path d="M2 6l8 4 8-4M10 10v8" stroke="'+g+'"/></svg>';
}
function storyboard(){
 document.getElementById('storyboard').innerHTML=D.storyboard.map(s=>{
  const beats=s.beats.map((b,i)=>{
   const w=(b.t1-b.t0)/6*100;
   return '<div class="beat '+b.layer+'" style="width:'+w.toFixed(2)+'%" title="'+esc(t(b))+'">'+
    '<div class="bt"><b>'+s.id+'-B'+(i+1)+'</b><i>'+b.t0.toFixed(1)+'–'+b.t1.toFixed(1)+'s</i></div>'+
    '<p>'+esc(t(b))+'</p>'+
    (b.relax.length?'<div class="rx">'+b.relax.map(r=>'<u>'+(r==='1'?'①':'②')+'</u>').join('')+'</div>':'')+'</div>';
  }).join('');
  const ruler=[0,1,2,3,4,5,6].map(v=>'<div>'+v+'s</div>').join('');
  const rois=s.roi.map(r=>'<i style="left:'+(r[0]*100).toFixed(1)+'%;top:'+(r[1]*100).toFixed(1)+
   '%;width:'+((r[2]-r[0])*100).toFixed(1)+'%;height:'+((r[3]-r[1])*100).toFixed(1)+'%"></i>').join('');
  return '<div class="sb"><div class="hd"><div class="l"><div class="ico">'+ico(s.kind)+'</div>'+
   '<div><b>'+esc(t(s.asset))+'</b> <em>'+esc(t(s.cls))+'</em></div></div>'+
   '<span class="tagx">Fixed camera · 5.4s freeze</span></div>'+
   '<div class="axis">'+beats+'</div><div class="ruler">'+ruler+'<span class="fz">'+t(I.freeze)+'</span></div>'+
   '<div class="rois"><div class="roibox">'+rois+'</div><span class="lab">'+t(I.roi_title)+'</span></div></div>';
 }).join('');
}
/* 阈值刻度 */
function thresholds(){
 document.getElementById('thresholds').innerHTML=D.thresholds.map(th=>{
  let seg='';
  D.channels.forEach(c=>{
   const p=th.points[c.key];if(!p||p[0]==null)return;
   const a=p[0]/th.max*100,b=(p[1]??p[0])/th.max*100;
   seg+='<div class="seg" style="left:'+a.toFixed(1)+'%;width:'+Math.max(1.2,b-a).toFixed(1)+'%;'+
    'background:'+col(c.key)+';opacity:.22"></div>';
   seg+='<div class="pt" style="left:'+a.toFixed(1)+'%;background:'+col(c.key)+'"></div>';
   const val=(th.unit==='s'?p[0].toFixed(2):p[0]+(p[1]!==p[0]?'–'+p[1]:''))+th.unit;
   seg+='<div class="lb" style="left:'+a.toFixed(1)+'%;color:'+col(c.key)+
    ';text-shadow:0 0 3px var(--card)">'+esc(val)+'</div>';
  });
  return '<div class="thr"><div class="tn"><span>'+esc(t(th.name))+'</span><em>'+th.unit+' · 0 → '+th.max+'</em></div>'+
   '<div class="track">'+seg+'</div><div class="nt">'+esc(t(th.note))+'</div></div>';
 }).join('')+'<div class="dots">'+D.channels.map(c=>'<span><b style="background:'+col(c.key)+'"></b>'+
  esc(t(c))+' · '+c.model+'</span>').join('')+'</div>';
}
/* 指标处置 */
function metrics(){
 const c={keep:'var(--green)',demote:'var(--sub)',rewrite:'var(--amber)',new:'var(--blue)'};
 document.getElementById('metrics').innerHTML=D.metrics.map(m=>
  '<div class="m '+m.s+'"><i style="background:'+c[m.s]+'"></i>'+esc(t(m))+
  '<span style="color:var(--sub);font-size:10.5px">'+m.s+'</span></div>').join('');
}
/* 放行漏斗 */
function funnel(){
 const g=[['gate1','gate1d','3'],['gate2','gate2d','8'],['gate3','gate3d','50']];
 document.getElementById('funnel').innerHTML=g.map((x,i)=>
  '<div class="g"><div class="n">'+x[2]+'</div><b>'+t(I[x[0]])+'</b><p>'+t(I[x[1]])+'</p></div>'+
  (i<2?'<div class="arrow">→</div>':'')).join('');
}
function dont(){document.getElementById('dont').innerHTML=D.dont.map(d=>
 '<div class="d"><i></i>'+esc(t(d))+'</div>').join('')}
function report(){
 const r=[['ask1','ask1d'],['ask2','ask2d'],['ask3','ask3d']];
 document.getElementById('report').innerHTML=r.map((x,i)=>
  '<div class="rp"><div class="n">'+(i+1)+'</div><b>'+t(I[x[0]])+'</b><p>'+t(I[x[1]])+'</p></div>').join('');
}
function boundary(){document.getElementById('boundary').innerHTML=
 ['b1','b2','b3','b4','b5'].map(k=>'<li>'+t(I[k])+'</li>').join('')}
function render(){bottomline();channels();matrix();branches();storyboard();thresholds();metrics();funnel();dont();report();boundary();
 document.querySelectorAll('[data-i]').forEach(e=>{const o=I[e.dataset.i];if(o)e.textContent=t(o)})}
function setLang(l){L=l;document.documentElement.lang=l;
 document.querySelectorAll('#lang button').forEach(b=>b.classList.toggle('on',b.dataset.v===l));
 const u=new URL(location.href);u.searchParams.set('lang',l);history.replaceState(null,'',u);render()}
function setTheme(v){document.documentElement.dataset.theme=v;
 document.querySelectorAll('#theme button').forEach(b=>b.classList.toggle('on',b.dataset.v===v));
 const u=new URL(location.href);u.searchParams.set('theme',v);history.replaceState(null,'',u)}
const q=new URLSearchParams(location.search);
setLang(q.get('lang')==='en'?'en':'zh');setTheme(q.get('theme')==='dark'?'dark':'light');
document.querySelectorAll('#lang button').forEach(b=>b.onclick=()=>setLang(b.dataset.v));
document.querySelectorAll('#theme button').forEach(b=>b.onclick=()=>setTheme(b.dataset.v));
</script></body></html>
"""

html = (TPL.replace("__DATA__", json.dumps(DATA, ensure_ascii=False))
           .replace("__I18N__", json.dumps(I18N, ensure_ascii=False)))
if not OUT.parent.exists():
    OUT.parent.mkdir(parents=True)
OUT.write_text(html, encoding="utf-8")
print(f"wrote {OUT}  {len(html.encode('utf-8')):,} bytes")
print(f"channels {len(CHANNELS)} matrix {len(MATRIX)} storyboards {len(STORYBOARD)} "
      f"beats {sum(len(s['beats']) for s in STORYBOARD)} thresholds {len(THRESHOLDS)}")
