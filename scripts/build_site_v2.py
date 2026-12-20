#!/usr/bin/env python3
"""直接替换 site/index.html：具象仿生临摹动图小样验收页（单文件）。

中文优先 + 内置 ZH/EN + 日/夜 + ?lang=&theme=；内嵌 3 张 GIF 与 3 张静态源帧。
数据源：data/figurative-manifest.json、motion-v2/verification.json、
motion-v2/motion-diagnosis.json、data/figurative-plan.json。
"""
import base64
import io
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "index.html"

manifest = json.loads((ROOT / "data" / "figurative-manifest.json").read_text(encoding="utf-8"))
plan = json.loads((ROOT / "data" / "figurative-plan.json").read_text(encoding="utf-8"))
diag = json.loads((ROOT / "motion-v2" / "motion-diagnosis.json").read_text(encoding="utf-8"))["items"]


def b64(rel, mime="image/gif"):
    p = ROOT / rel
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def still_b64(rel):
    """静态源帧只作对照，缩到 16:9 720x405 JPEG 内嵌，避免 2688x1536 原图撑大单文件。"""
    im = Image.open(ROOT / rel).convert("RGB").resize((720, 405), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=86)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


CARDS = []
for m, p in zip(manifest, plan["items"]):
    CARDS.append({
        "id": m["id"],
        "topic": p["topic"],
        "name": p["name"],
        "zh": p["one_line"],
        "en": {
            "01": "Two people hand an eight-GPU server box across a narrow bridge between two platforms",
            "06": "An engineer slides an eight-GPU tray into a rack; its fans start spinning, a colleague holds a blank clipboard",
            "24": "A large spoked wheel on a stand; one person nudges the rim, another watches the fixed pointer",
        }[m["id"]],
        "engine": m["engine"],
        "gif": b64(m["out"]),
        "still": still_b64(m["src"]),
        "motion_goal_zh": p["motion_goal"],
        "fixed_zh": p["fixed_structure"],
        "accent": p["accent"],
    })

COMPARE = [
    {"k": "changed", "zh": "变化像素占比（中位）", "en": "Changed pixels (median)", "old": 0.02290, "new": 0.1529, "scale": 0.20},
    {"k": "firstlast", "zh": "首尾态差异", "en": "First-to-last frame difference", "old": 0.01077, "new": 0.1862, "scale": 0.20},
    {"k": "cells", "zh": "参与分区 / 15", "en": "Active cells / 15", "old": 9.5, "new": 15, "scale": 15},
    {"k": "recolor", "zh": "纯改色占比（越低越好）", "en": "Recolor-only share (lower is better)", "old": 0.863, "new": 0.0, "scale": 1.0},
]

BEATS = [
    {"id": "01", "name": {"zh": "窄桥交接", "en": "Bridge handover"},
     "beats": [{"a": 0, "b": 1.2, "zh": "两人托住机箱", "en": "Both hold the box"},
               {"a": 1.2, "b": 3.0, "zh": "机箱横移过窄桥", "en": "Box crosses the gap"},
               {"a": 3.0, "b": 5.0, "zh": "右人接住并下放", "en": "Receiver takes and lowers it"},
               {"a": 5.0, "b": 6.0, "zh": "落到右平台，桥面空出", "en": "Set down, bridge clears"}]},
    {"id": "06", "name": {"zh": "机房推入", "en": "Rack insertion"},
     "beats": [{"a": 0, "b": 1.1, "zh": "托盘在导轨口", "en": "Tray at rail entry"},
               {"a": 1.1, "b": 3.2, "zh": "沿导轨推进", "en": "Slides along rails"},
               {"a": 3.2, "b": 4.8, "zh": "完全入柜卡位", "en": "Fully seated in rack"},
               {"a": 4.8, "b": 6.0, "zh": "风扇起转，旁人验收", "en": "Fans spin, colleague checks"}]},
    {"id": "24", "name": {"zh": "转盘定格", "en": "Wheel rotation"},
     "beats": [{"a": 0, "b": 0.6, "zh": "手部短促拨动", "en": "Short nudge"},
               {"a": 0.6, "b": 3.0, "zh": "内部辐条刚性加速", "en": "Spokes rotate rigidly"},
               {"a": 3.0, "b": 4.6, "zh": "减速至累计 130°", "en": "Decelerate to 130°"},
               {"a": 4.6, "b": 6.0, "zh": "终态冻结 1.4s", "en": "Terminal hold 1.4s"}]},
]

I18N = {
    "title": {"zh": "具象仿生临摹 · 动图小样", "en": "Figurative Comic Motion · Samples"},
    "lead": {"zh": "3 张真实人物与机械场景 · 6 秒单次播放 · 预览页已直接替换旧的 50 张高频词验收页",
             "en": "3 real human-and-machine scenes · 6s single play · this preview replaces the old 50-keyword page"},
    "k1": {"zh": "张具象小样", "en": "figurative samples"},
    "k2": {"zh": "秒单次播放", "en": "s single play"},
    "k3": {"zh": "净转角（轮盘）", "en": "net rotation (wheel)"},
    "k4": {"zh": "倍变化幅度", "en": "× change vs old layer"},
    "s1": {"zh": "三张动图（主视觉）", "en": "Three motion samples (main view)"},
    "s1h": {"zh": "纯白底 · 灰调墨线 · 单一橙红落点 · 图内零文字 · 固定机位；点卡片可看静态源帧",
            "en": "Pure white · ink line art · one muted orange-red focus · zero text · locked camera; click a card for its still frame"},
    "s2": {"zh": "新旧对比：画面是不是真的在运转", "en": "Old vs new: is the picture actually operating"},
    "s2h": {"zh": "旧 = 50 张抽象通电层（已归档）；新 = 本批小样。全部从解码后的 GIF 帧测",
            "en": "Old = 50 abstract power-layer GIFs (archived); new = this batch. All measured from decoded GIF frames"},
    "s3": {"zh": "四拍动作链", "en": "Four-beat action chains"},
    "s3h": {"zh": "宽度 = 真实时长；每张一个完整动作，有始有终，状态不复位",
            "en": "Width = real duration; one complete action per image, no state reset"},
    "s4": {"zh": "风格锁与验收", "en": "Style lock & verification"},
    "s4h": {"zh": "风格固定串来自 editorial-comic-style v2；验收按 editorial-comic-motion 三层",
            "en": "Style string from editorial-comic-style v2; verification follows editorial-comic-motion's three layers"},
    "s5": {"zh": "24 轮盘：失败、重做与路线切换", "en": "24 Wheel: failure, redo, route switch"},
    "s5h": {"zh": "生成式两次都无法做刚性旋转，改代码局部刚体旋转；如实记录，不当成全部通过",
            "en": "Generative motion failed rigid rotation twice; switched to code-level local rigid rotation. Recorded honestly."},
    "s6": {"zh": "边界与放行", "en": "Boundaries & release"},
    "s6h": {"zh": "预览已替换，50 张全量未放量", "en": "Preview replaced; full 50 not released"},
    "legend_old": {"zh": "旧 · 抽象通电层", "en": "Old · abstract power layer"},
    "legend_new": {"zh": "新 · 具象小样", "en": "New · figurative samples"},
    "still": {"zh": "静态源帧", "en": "Still frame"},
    "motion": {"zh": "动图", "en": "Motion"},
    "engine_gen": {"zh": "生成式真运动", "en": "Generative true motion"},
    "engine_code": {"zh": "代码局部刚体旋转", "en": "Code local rigid rotation"},
    "spec": {"zh": "720×405 · 90 帧 · 15fps · 6.0s · 无 loop 扩展",
             "en": "720×405 · 90 frames · 15fps · 6.0s · no loop extension"},
    "fail1": {"zh": "第 1 版：净转角仅 ±8.5°，辐条局部抖动，四帧初筛几乎一样 → 失败",
              "en": "Take 1: net rotation only ±8.5°, spokes wobble locally, four-frame screening nearly identical → fail"},
    "fail2": {"zh": "第 2 版（保守提示词重做）：尾帧 0° 相关 0.972，等于转回起点 → 仍失败",
              "en": "Take 2 (conservative redo): last-frame 0° correlation 0.972, i.e. back to start → still fail"},
    "fail3": {"zh": "第 3 版：代码局部刚体旋转 130°，仅环形 mask 内变化；轮毂、指针、支架、人物、背景全锁死",
              "en": "Take 3: code-level rigid rotation of 130° inside an annular mask only; hub, pointer, stand, figures and background locked"},
    "fail4": {"zh": "末段冻结 1.4s，逐帧差 0；全帧扫描白底 0.875–0.878、橙红 0.00016–0.00019、串图峰/中位 1.22",
              "en": "Terminal hold 1.4s with zero frame delta; full-frame scan: white 0.875–0.878, accent 0.00016–0.00019, jump peak/median 1.22"},
    "b1": {"zh": "旧 50 张 PNG/GIF 与旧预览页未删除，归档在本地 archive/v1/ 与 charts/、motion/，不入库。",
           "en": "The old 50 PNGs/GIFs and old preview are not deleted; archived locally in archive/v1/, charts/ and motion/, excluded from the repo."},
    "b2": {"zh": "Eagle 旧集合 MXU2JW85H9ZU6 保留未删；新资产导入独立替换集合。",
           "en": "Old Eagle collection MXU2JW85H9ZU6 is kept, not deleted; new assets go to a separate replacement collection."},
    "b3": {"zh": "3 张只是小样门禁：50 张全量静态 + 50 条动图约 2750–5500 credits，未放量。",
           "en": "These 3 are the sample gate only; full 50 stills + 50 motion clips ≈ 2750–5500 credits, not released."},
    "b4": {"zh": "关键词口径仍是 Eagle 本地资产命名跨批次词频代理，不是直连 Twitter API 的推文词频。",
           "en": "Keyword source is still Eagle local asset-name frequency proxy, not direct Twitter API tweet frequency."},
    "b5": {"zh": "源片实测 1344×768（7:4）、6.58s；GIF 阶段等比缩放补白到 720×405 并 -t 6 裁齐，禁止拉伸。",
           "en": "Source MP4 measured 1344×768 (7:4), 6.58s; GIF stage scales-and-pads to 720×405 and trims with -t 6, never stretches."},
    "b6": {"zh": "24 的动作幅度弱于 01/06（细线旋转，变化 0.0262 vs 0.1529/0.1263），但方向正确且终态冻结；不冒充同等强度。",
           "en": "24's amplitude is weaker than 01/06 (thin-line rotation, 0.0262 vs 0.1529/0.1263); direction is right and terminal hold is clean — not claimed as equally strong."},
    "footer": {"zh": "keyword-visual-factory · v2 具象仿生临摹小样 · 风格与动效规范见 data/figurative-plan.json 与 data/figurative-motion-brief.md",
               "en": "keyword-visual-factory · v2 figurative samples · specs in data/figurative-plan.json and data/figurative-motion-brief.md"},
}

DATA = {"cards": CARDS, "compare": COMPARE, "beats": BEATS}

TPL = r"""<!DOCTYPE html><html lang="zh" data-theme="light"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>具象仿生临摹 · 动图小样</title><style>
:root{--bg:#f7f8fa;--card:#fff;--ink:#181c23;--sub:#6b7280;--line:#e5e8ee;--accent:#d88060;
--soft:#fbf1ed;--blue:#4f8cff;--bluesoft:#eef3ff;--shadow:0 1px 3px rgba(20,30,60,.05)}
html[data-theme=dark]{--bg:#12151b;--card:#1a1f28;--ink:#eef1f6;--sub:#9aa4b4;--line:#2a323e;
--accent:#e8a085;--soft:#332621;--blue:#6c9dff;--bluesoft:#202b40;--shadow:0 1px 3px rgba(0,0,0,.25)}
*{box-sizing:border-box}html,body{margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",
-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;letter-spacing:.01em;line-height:1.6;-webkit-font-smoothing:antialiased}
.wrap{max-width:1480px;margin:0 auto;padding:38px 30px 80px}
header{display:flex;align-items:flex-end;justify-content:space-between;gap:24px;flex-wrap:wrap;
padding-bottom:20px;border-bottom:1px solid var(--line);margin-bottom:26px}
h1{font-size:29px;font-weight:650;letter-spacing:-.02em;margin:0 0 7px}
.lead{color:var(--sub);font-size:13.5px;margin:0}
.tools{display:flex;gap:8px}
button{font:inherit;font-size:12.5px;color:var(--ink);background:var(--card);border:1px solid var(--line);
border-radius:8px;padding:7px 12px;cursor:pointer;transition:border-color .18s}
button:hover{border-color:var(--accent)}button.on{background:var(--accent);color:#fff;border-color:var(--accent)}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:30px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:15px 18px;box-shadow:var(--shadow)}
.kpi b{display:block;font-size:27px;font-weight:650;letter-spacing:-.03em;line-height:1.2}
.kpi span{display:block;font-size:12px;color:var(--sub);margin-top:4px}
.kpi.hi b{color:var(--accent)}
section{margin:0 0 36px}
h2{font-size:16.5px;font-weight:640;margin:0 0 3px;display:flex;align-items:center;gap:9px}
h2:before{content:"";width:3px;height:15px;background:var(--accent);border-radius:2px}
.hint{font-size:12px;color:var(--sub);margin:0 0 14px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 20px;box-shadow:var(--shadow)}
/* main cards */
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;box-shadow:var(--shadow)}
.card .stage{position:relative;background:#fff;aspect-ratio:16/9}
.card .stage img{display:block;width:100%;height:100%;object-fit:contain}
.card .stage img.still{display:none}
.card.showstill .stage img.gif{display:none}
.card.showstill .stage img.still{display:block}
.card .sw{position:absolute;right:8px;top:8px;display:flex;gap:4px}
.card .sw button{font-size:10.5px;padding:4px 9px;border-radius:6px;background:rgba(255,255,255,.92)}
.card .body{padding:13px 15px 15px}
.card .body .top{display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin-bottom:6px}
.card .body b{font-size:14.5px;font-weight:640}
.card .body em{font-style:normal;font-size:11px;color:var(--accent)}
.card .body p{margin:0 0 9px;font-size:12px;color:var(--sub);line-height:1.6;min-height:38px}
.card .body .tag{display:inline-block;font-size:10.5px;color:var(--accent);background:var(--soft);
border-radius:5px;padding:3px 8px;margin-right:6px}
.card .body .tag.b{color:var(--blue);background:var(--bluesoft)}
.card .body .sp{font-size:10.5px;color:var(--sub);margin-top:9px}
/* compare bars */
.cmp{display:grid;grid-template-columns:190px 1fr 1fr;gap:12px;align-items:center;padding:11px 0;
border-bottom:1px solid var(--line);font-size:12.5px}
.cmp:last-child{border-bottom:0}
.cmp .nm{line-height:1.4}
.cmp .tr{height:12px;background:var(--bluesoft);border-radius:6px;overflow:hidden;position:relative}
.cmp .tr i{display:block;height:100%;background:var(--blue);border-radius:6px;opacity:.75}
.cmp .tr.n{background:var(--soft)}
.cmp .tr.n i{background:var(--accent);opacity:1}
.cmp .vl{position:absolute;right:6px;top:-1px;font-size:10px;color:var(--ink);font-variant-numeric:tabular-nums}
.legend{display:flex;gap:18px;font-size:11.5px;color:var(--sub);margin-top:12px}
.legend b{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:6px}
/* beats */
.bt{margin-bottom:12px}
.bt .hd{display:flex;align-items:center;gap:9px;font-size:12.5px;margin-bottom:6px}
.bt .hd b{font-weight:640}.bt .hd span{color:var(--sub);font-size:11px}
.bt .axis{display:flex;gap:3px;height:38px}
.bt .axis div{display:flex;align-items:center;justify-content:center;border-radius:6px;font-size:11px;
background:var(--soft);border:1px solid var(--accent);text-align:center;padding:0 4px;overflow:hidden;
white-space:nowrap;text-overflow:ellipsis}
.bt .axis div:nth-child(2){background:var(--card)}
.bt .axis div:nth-child(4){background:var(--bluesoft);border-color:var(--blue)}
/* style lock + verification */
.two{display:grid;grid-template-columns:1fr 1.1fr;gap:14px}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chips .c{display:flex;align-items:center;gap:7px;background:var(--card);border:1px solid var(--line);
border-radius:7px;padding:8px 11px;font-size:12px}
.chips .c i{width:8px;height:8px;border-radius:50%;background:var(--accent);display:block}
.vl{display:grid;grid-template-columns:1fr 1fr;gap:9px}
.vl .v{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:11px 13px}
.vl .v b{display:block;font-size:13px;margin-bottom:3px}
.vl .v span{font-size:11px;color:var(--sub);line-height:1.55}
/* failure timeline */
.fl{display:flex;gap:10px;align-items:stretch}
.fl .g{flex:1;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:13px 15px;position:relative}
.fl .g:before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--sub);border-radius:10px 0 0 10px}
.fl .g:last-child:before{background:var(--accent)}
.fl .g b{display:block;font-size:12.5px;margin-bottom:5px}
.fl .g p{font-size:11.7px;color:var(--sub);line-height:1.6;margin:0}
.fl .ar{display:flex;align-items:center;color:var(--accent)}
.bd{font-size:12px;color:var(--sub);line-height:1.85;margin:0;padding-left:16px}
.bd li{margin-bottom:5px}
footer{border-top:1px solid var(--line);padding-top:16px;font-size:11.5px;color:var(--sub)}
@media(max-width:1050px){.cards{grid-template-columns:1fr 1fr}.kpis{grid-template-columns:repeat(2,1fr)}
.two{grid-template-columns:1fr}.fl{flex-direction:column}.fl .ar{transform:rotate(90deg);justify-content:center}}
@media(max-width:680px){.wrap{padding:22px 14px 60px}.cards{grid-template-columns:1fr}
.cmp{grid-template-columns:110px 1fr 1fr}.vl{grid-template-columns:1fr}}
</style></head><body><div class="wrap">
<header><div><h1 data-i="title"></h1><p class="lead" data-i="lead"></p></div>
<div class="tools"><div id="lang"><button data-v="zh">中文</button><button data-v="en">EN</button></div>
<div id="theme"><button data-v="light">日间</button><button data-v="dark">夜间</button></div></div></header>
<div class="kpis">
 <div class="kpi hi"><b>3</b><span data-i="k1"></span></div>
 <div class="kpi"><b>6.0s</b><span data-i="k2"></span></div>
 <div class="kpi"><b>130°</b><span data-i="k3"></span></div>
 <div class="kpi hi"><b>24×</b><span data-i="k4"></span></div>
</div>
<section><h2 data-i="s1"></h2><p class="hint" data-i="s1h"></p><div class="cards" id="cards"></div></section>
<section><h2 data-i="s2"></h2><p class="hint" data-i="s2h"></p><div class="panel" id="compare"></div></section>
<section><h2 data-i="s3"></h2><p class="hint" data-i="s3h"></p><div class="panel" id="beats"></div></section>
<section><h2 data-i="s4"></h2><p class="hint" data-i="s4h"></p><div class="two">
 <div class="panel"><div class="chips" id="chips"></div></div>
 <div class="panel"><div class="vl" id="verify"></div></div></div></section>
<section><h2 data-i="s5"></h2><p class="hint" data-i="s5h"></p><div class="fl" id="failure"></div></section>
<section><h2 data-i="s6"></h2><p class="hint" data-i="s6h"></p><div class="panel"><ul class="bd" id="boundary"></ul></div></section>
<footer><span data-i="footer"></span></footer>
</div><script>
const D=__DATA__, I=__I18N__; let L='zh';
const t=o=>o&&(o[L]||o.zh)||'';
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function cards(){
 document.getElementById('cards').innerHTML=D.cards.map(c=>
  '<div class="card" id="card-'+c.id+'"><div class="stage">'+
   '<img class="gif" src="'+c.gif+'" alt="'+esc(c.name)+'">'+
   '<img class="still" src="'+c.still+'" alt="'+esc(c.name)+' still">'+
   '<div class="sw"><button data-m="motion" class="on">'+t(I.motion)+'</button>'+
   '<button data-m="still">'+t(I.still)+'</button></div></div>'+
  '<div class="body"><div class="top"><b>'+esc(c.topic)+' · '+esc(c.name)+'</b><em>'+c.id+'</em></div>'+
  '<p>'+esc(L==='zh'?c.zh:c.en)+'</p>'+
  '<span class="tag'+(c.engine==='code-local-rigid-rotation'?' b':'')+'">'+
   (c.engine==='code-local-rigid-rotation'?t(I.engine_code):t(I.engine_gen))+'</span>'+
  '<span class="tag b">'+esc(c.accent.split('（')[0])+'</span>'+
  '<div class="sp">'+t(I.spec)+'</div></div></div>').join('');
 document.querySelectorAll('.card').forEach(card=>
  card.querySelectorAll('.sw button').forEach(b=>b.onclick=()=>{
   card.classList.toggle('showstill',b.dataset.m==='still');
   card.querySelectorAll('.sw button').forEach(x=>x.classList.toggle('on',x===b));}));
}
function compare(){
 document.getElementById('compare').innerHTML='<div class="cmp"><div class="nm"></div>'+
  '<div style="font-size:11px;color:var(--blue)">'+t(I.legend_old)+'</div>'+
  '<div style="font-size:11px;color:var(--accent)">'+t(I.legend_new)+'</div></div>'+
  D.compare.map(c=>{
   const fmt=v=>c.scale<=1? (c.scale===1? (v*100).toFixed(1)+'%' : v.toFixed(4)) : (c.scale===15? v.toFixed(1) : v.toFixed(4));
   return '<div class="cmp"><div class="nm">'+esc(t(c))+'</div>'+
    '<div class="tr"><i style="width:'+Math.min(100,c.old/c.scale*100).toFixed(1)+'%"></i>'+
    '<span class="vl">'+fmt(c.old)+'</span></div>'+
    '<div class="tr n"><i style="width:'+Math.min(100,c.new/c.scale*100).toFixed(1)+'%"></i>'+
    '<span class="vl">'+fmt(c.new)+'</span></div></div>';
  }).join('')+'<div class="legend"><span><b style="background:var(--blue)"></b>'+t(I.legend_old)+
  '</span><span><b style="background:var(--accent)"></b>'+t(I.legend_new)+'</span></div>';
}
function beats(){
 document.getElementById('beats').innerHTML=D.beats.map(b=>
  '<div class="bt"><div class="hd"><b>'+b.id+' · '+t(b.name)+'</b><span>0 — 6.0s</span></div>'+
  '<div class="axis">'+b.beats.map(x=>'<div style="width:'+((x.b-x.a)/6*100).toFixed(2)+'%" title="'+
  esc(L==='zh'?x.zh:x.en)+'">'+esc(L==='zh'?x.zh:x.en)+'</div>').join('')+'</div></div>').join('');
}
function chips(){
 const c=[['纯白底 #FFFFFF','Pure white #FFFFFF'],['灰调墨线 + 灰水洗','Ink line art + grey washes'],
  ['单一橙红 #D88060','One muted orange-red #D88060'],['图内零文字','Zero text in image'],
  ['16:9 等比补白','16:9 scale-and-pad'],['固定机位单镜头','Locked single shot'],
  ['主体完成一个可读动作','One readable action'],['末段冻结','Terminal hold']];
 document.getElementById('chips').innerHTML=c.map(x=>'<div class="c"><i></i>'+esc(L==='zh'?x[0]:x[1])+'</div>').join('');
}
function verify(){
 const v=[[['机器规格','Machine spec'],['90 帧 / 6.0s / 720×405 / 无 loop 扩展，3/3 通过','90 frames / 6.0s / 720×405 / no loop, 3/3 pass']],
  [['四帧初筛','Four-frame screening'],['0 / 2 / 4 / 5.8s 拼联系表，逐行目视','0 / 2 / 4 / 5.8s contact sheet, visually checked']],
  [['90 帧全扫','Full 90-frame scan'],['白底、橙红、亮度、逐帧差峰值均无异常','White ratio, accent, luma and frame-delta peaks all stable']],
  [['量化对比','Quantified comparison'],['旧层 86.3% 纯改色；新层为部件位置/形状变化','Old layer 86.3% recolor-only; new layer changes part position/shape']]];
 document.getElementById('verify').innerHTML=v.map(x=>'<div class="v"><b>'+esc(L==='zh'?x[0][0]:x[0][1])+
  '</b><span>'+esc(L==='zh'?x[1][0]:x[1][1])+'</span></div>').join('');
}
function failure(){
 const f=['fail1','fail2','fail3','fail4'];
 document.getElementById('failure').innerHTML=f.map((k,i)=>'<div class="g"><b>'+(i+1)+' / 4</b><p>'+t(I[k])+'</p></div>'+
  (i<3?'<div class="ar">→</div>':'')).join('');
}
function boundary(){document.getElementById('boundary').innerHTML=
 ['b1','b2','b3','b4','b5','b6'].map(k=>'<li>'+t(I[k])+'</li>').join('')}
function render(){cards();compare();beats();chips();verify();failure();boundary();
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
OUT.write_text(html, encoding="utf-8")
print(f"replaced {OUT}  {len(html.encode('utf-8')):,} bytes  cards={len(CARDS)}")
