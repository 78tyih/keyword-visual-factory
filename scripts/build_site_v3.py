#!/usr/bin/env python3
"""直接替换 site/index.html：20 张具象仿生临摹动图验收页（单文件）。

中文优先 + 内置 ZH/EN + 日/夜 + ?lang=&theme=。
内嵌 20 条轻量预览 GIF（400x225 / 60帧 / 6.0s / 无 loop）与 20 张静态源帧 JPEG；
全规格 720x405 GIF 保留在 motion-v2/batch20/gif/ 与 Eagle，不塞进单文件。
"""
import base64
import io
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "index.html"

man = json.loads((ROOT / "data" / "batch20-manifest.json").read_text(encoding="utf-8"))
plan = {x["id"]: x for x in json.loads((ROOT / "data" / "batch20-plan.json").read_text(encoding="utf-8"))["items"]}
dia = {x["id"]: x for x in json.loads((ROOT / "motion-v2" / "batch20" / "motion-diagnosis.json").read_text(encoding="utf-8"))["items"]}
ver = {x["id"]: x for x in json.loads((ROOT / "motion-v2" / "batch20" / "verification.json").read_text(encoding="utf-8"))}


def b64(path):
    return "data:image/gif;base64," + base64.b64encode(Path(path).read_bytes()).decode("ascii")


def still_b64(path):
    im = Image.open(path).convert("RGB").resize((400, 225), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


CARDS = []
for m in man:
    p, d, v = plan[m["id"]], dia[m["id"]], ver[m["id"]]
    CARDS.append({
        "id": m["id"], "group": m["group"], "g": "M" if m["group"].startswith("宏观") else "C",
        "name": m["name"], "topic": p["topic"],
        "zh": p["one_line"], "en": p.get("one_line_en") or p["name"],
        "goal": p["motion_goal"], "moving": p["moving_part"], "fixed": p["fixed_structure"],
        "accent": p["accent"], "chg": d["changed_med"], "fl": d["first_last"],
        "cells": d["cells"], "luma": d["luma_min"], "warm": d["warm_max"],
        "gif": b64(ROOT / "motion-v2" / "batch20" / "preview" / f"{m['id']}.gif"),
        "still": still_b64(ROOT / m["frame"]),
    })

I18N = {
    "title": {"zh": "具象仿生临摹 · 20 张动图", "en": "Figurative Comic Motion · 20 Clips"},
    "lead": {"zh": "宏观场景 10 张 + 认知与 AI 10 张 · 6 秒单次播放 · 预览已直接替换上一版",
             "en": "10 macro scenes + 10 cognition/AI scenes · 6s single play · this preview replaces the previous version"},
    "k1": {"zh": "张具象动图", "en": "figurative clips"},
    "k2": {"zh": "秒单次播放", "en": "s single play"},
    "k3": {"zh": "规格与全帧验收通过", "en": "spec + full-frame checks passed"},
    "k4": {"zh": "组题材：宏观 / 认知", "en": "themes: macro / cognition"},
    "s1": {"zh": "20 张动图（主视觉）", "en": "20 motion clips (main view)"},
    "s1h": {"zh": "纯白底 · 灰调墨线 · 单一橙红落点 · 图内零文字 · 固定机位；点卡片可看静态源帧与动作字段",
            "en": "Pure white · ink line art · one muted orange-red focus · zero text · locked camera; click a card for its still frame and motion fields"},
    "s2": {"zh": "动作幅度矩阵", "en": "Motion amplitude matrix"},
    "s2h": {"zh": "条长 = 解码 GIF 帧中 |帧−首帧|>18 的像素占比中位数；旧抽象通电层中位 0.0229 作基线",
            "en": "Bar = median share of pixels with |frame − first|>18 in decoded GIF frames; old abstract power-layer median 0.0229 as baseline"},
    "s3": {"zh": "5×3 分区参与热力格", "en": "5×3 participation heat cells"},
    "s3h": {"zh": "每格表示该区域是否有可测变化；空 = 静止区。旧通电层中位 9.5/15 分区",
            "en": "Each cell shows whether that region has measurable change; empty = static. Old power-layer median 9.5/15"},
    "s4": {"zh": "6 秒动作时间轴", "en": "6-second action timeline"},
    "s4h": {"zh": "每张一个固定机位单镜头、一个明确动作；末段定格，状态不复位",
            "en": "One locked-camera single shot and one clear action per clip; terminal hold, no state reset"},
    "s5": {"zh": "验收漏斗与一次重做", "en": "Verification funnel & one redo"},
    "s5h": {"zh": "规格、四帧初筛、90 帧全扫三层；C08 源片淡黑，重做 1 次后通过",
            "en": "Three layers: spec, four-frame screening, 90-frame full scan; C08 source faded to black, passed after one redo"},
    "s6": {"zh": "边界与未放量", "en": "Boundaries & what was not released"},
    "s6h": {"zh": "预览已替换；旧资产未删除；不做清单照旧",
            "en": "Preview replaced; old assets not deleted; the no-do list still applies"},
    "all": {"zh": "全部 20", "en": "All 20"},
    "macroShort": {"zh": "宏观 · 10", "en": "Macro · 10"},
    "cognitionShort": {"zh": "认知 · 10", "en": "Cognition · 10"},
    "macro": {"zh": "宏观 · 人类社会/城市/山川/东数西算", "en": "Macro · society / city / landscape / east-data-west-computing"},
    "cognition": {"zh": "认知 · AI/智能/Token/思维链/思考/大脑", "en": "Cognition · AI / intelligence / Token / chain-of-thought / thinking / brain"},
    "still": {"zh": "静态源帧", "en": "Still"},
    "motion": {"zh": "动图", "en": "Motion"},
    "goal": {"zh": "动作", "en": "Action"},
    "moving": {"zh": "允许动的部件", "en": "Parts allowed to move"},
    "fixed": {"zh": "锁死的结构", "en": "Locked structure"},
    "accent": {"zh": "橙红落点", "en": "Orange-red focus"},
    "spec": {"zh": "720×405 · 90 帧 · 15fps · 6.0s · 无 loop 扩展（预览为 400×225 / 10fps 轻量版）",
             "en": "720×405 · 90 frames · 15fps · 6.0s · no loop extension (preview is a 400×225 / 10fps lightweight version)"},
    "f1": {"zh": "20 张静态图：白底 / 墨线 / 橙红单焦点 / 零文字机器验收 + 联系表目视 + OCR 分诊",
           "en": "20 stills: white / ink / single accent / zero text — machine check + contact-sheet review + OCR triage"},
    "f2": {"zh": "20 条 6 秒图生视频：逐条声明动作、可动部件与锁死结构；3 条 UPSTREAM_ERROR 按状态机重试 1 次",
           "en": "20 six-second image-to-video clips: per-clip action, moving parts, locked structure; 3 UPSTREAM_ERROR retried once per state machine"},
    "f3": {"zh": "20/20 GIF 规格通过：720×405 / 90 帧 / 6.0s / 无 loop 扩展",
           "en": "20/20 GIF spec passed: 720×405 / 90 frames / 6.0s / no loop extension"},
    "f4": {"zh": "90 帧全扫：白底、橙红、亮度、逐帧跳变峰值、首尾差、5×3 分区、末段冻结",
           "en": "90-frame full scan: white, accent, luma, frame-jump peak, first-last difference, 5×3 cells, terminal hold"},
    "f5": {"zh": "C08 第 1 版源片 2.5s 起淡黑（6s luma=0）；重做 1 次后 luma 233–237 稳定、动作 0.0632",
           "en": "C08 take 1 faded to black from 2.5s (6s luma=0); after one redo luma stable 233–237, amplitude 0.0632"},
    "b1": {"zh": "旧 3 张小样、旧 50 张高频词 PNG/GIF 与旧预览页均未删除；归档在本地 archive/v1/ 与 charts/、motion/，不入库。",
           "en": "The prior 3 samples, old 50 keyword PNGs/GIFs and old preview are not deleted; archived locally in archive/v1/, charts/, motion/, outside the repo."},
    "b2": {"zh": "Eagle 新集合独立导入；旧集合 MXU2JW85H9ZU6 与 MXV9FUQF99HA8 原样保留。",
           "en": "New assets go to a separate Eagle collection; MXU2JW85H9ZU6 and MXV9FUQF99HA8 are kept untouched."},
    "b3": {"zh": "轻量预览为 400×225 / 10fps，全规格 GIF 在 motion-v2/batch20/gif/ 与 Eagle；单文件体积可控不等于降质交付。",
           "en": "The embedded preview is 400×225 / 10fps; full-spec GIFs live in motion-v2/batch20/gif/ and Eagle. Compressed preview ≠ downgraded deliverable."},
    "b4": {"zh": "C03 托腮空盒动作幅度最弱（0.0082），只让盒盖开合；M08 / C10 亦偏弱，如实标注不冒充强动作。",
           "en": "C03 is the weakest (0.0082): only the box lid opens; M08 / C10 are also mild — labeled honestly, not claimed as strong motion."},
    "b5": {"zh": "源片仍为 1344×768（7:4）/ 6.58s；GIF 阶段等比补白 + -t 6 裁齐，禁止拉伸。",
           "en": "Source MP4 still 1344×768 (7:4) / 6.58s; GIF stage scales-and-pads and trims with -t 6, never stretches."},
    "b6": {"zh": "不无限探索工具、不从零造轮子、不过早规模化：本轮 20 张仍不是 50 张全量。",
           "en": "No endless tool scouting, no rebuilding from scratch, no premature scaling: this batch of 20 is still not the full 50."},
    "footer": {"zh": "keyword-visual-factory · v3 具象仿生临摹 20 张 · 规格见 data/batch20-plan.json，验收见 motion-v2/batch20/verification.json",
               "en": "keyword-visual-factory · v3 20 figurative clips · spec in data/batch20-plan.json, checks in motion-v2/batch20/verification.json"},
}

DATA = {"cards": CARDS, "i": I18N}

TPL = r"""<!DOCTYPE html><html lang="zh" data-theme="light"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>具象仿生临摹 · 20 张动图</title><style>
:root{--bg:#f7f8fa;--card:#fff;--ink:#181c23;--sub:#6b7280;--line:#e5e8ee;--accent:#d88060;
--soft:#fbf1ed;--blue:#4f8cff;--bluesoft:#eef3ff;--shadow:0 1px 3px rgba(20,30,60,.05)}
html[data-theme=dark]{--bg:#12151b;--card:#1a1f28;--ink:#eef1f6;--sub:#9aa4b4;--line:#2a323e;
--accent:#e8a085;--soft:#332621;--blue:#6c9dff;--bluesoft:#202b40;--shadow:0 1px 3px rgba(0,0,0,.25)}
*{box-sizing:border-box}html,body{margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",
-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;letter-spacing:.01em;line-height:1.6;-webkit-font-smoothing:antialiased}
.wrap{max-width:1500px;margin:0 auto;padding:38px 30px 80px}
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
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:13px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;box-shadow:var(--shadow)}
.card .stage{position:relative;background:#fff;aspect-ratio:16/9;cursor:pointer}
.card .stage img{display:block;width:100%;height:100%;object-fit:contain}
.card .stage img.still{display:none}
.card.showstill .stage img.gif{display:none}
.card.showstill .stage img.still{display:block}
.card .sw{position:absolute;right:7px;top:7px;display:flex;gap:4px}
.card .sw button{font-size:10px;padding:3px 8px;border-radius:6px;background:rgba(255,255,255,.93)}
.card .body{padding:11px 13px 13px}
.card .body .top{display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin-bottom:4px}
.card .body b{font-size:13.5px;font-weight:640}
.card .body em{font-style:normal;font-size:10.5px;color:var(--accent);white-space:nowrap}
.card .body p{margin:0;font-size:11.5px;color:var(--sub);line-height:1.55}
.bar{height:3px;background:var(--line);border-radius:2px;margin-top:9px;overflow:hidden}
.bar i{display:block;height:100%;background:var(--blue)}
.card[data-g="C"] .bar i{background:var(--accent)}
.detail{display:none;margin-top:9px;padding-top:9px;border-top:1px solid var(--line);font-size:11px;color:var(--sub)}
.card.open .detail{display:block}
.detail div{margin-bottom:4px}
.detail em{font-style:normal;color:var(--ink);font-weight:600}
.filters{display:flex;gap:8px;margin-bottom:14px;flex-wrap:wrap}
.matrix{display:grid;grid-template-columns:repeat(2,1fr);gap:6px 26px}
.mrow{display:grid;grid-template-columns:112px 1fr 46px;align-items:center;gap:9px;font-size:11px}
.mrow span:first-child{color:var(--sub);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mrow .track{height:12px;background:var(--line);border-radius:3px;position:relative;overflow:hidden}
.mrow .track i{display:block;height:100%;background:var(--blue);border-radius:3px}
.mrow.c .track i{background:var(--accent)}
.mrow .track u{position:absolute;top:0;bottom:0;width:1px;background:var(--ink);opacity:.55}
.mrow b{font-weight:600;text-align:right;font-variant-numeric:tabular-nums}
.heat{display:grid;grid-template-columns:repeat(10,1fr);gap:10px}
.hu{background:var(--card);border:1px solid var(--line);border-radius:9px;padding:9px 10px}
.hu .lab{font-size:10px;color:var(--sub);margin-bottom:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hg{display:grid;grid-template-columns:repeat(5,1fr);gap:2px}
.hg i{aspect-ratio:1;border-radius:2px;background:var(--line)}
.hg i.a{background:var(--blue);opacity:.75}
.hu.c .hg i.a{background:var(--accent);opacity:.75}
.tl{position:relative;height:66px;margin:6px 0 4px}
.tl .seg{position:absolute;top:14px;height:34px;border-radius:5px;background:var(--bluesoft);
border:1px solid var(--line);display:flex;align-items:center;justify-content:center;font-size:10.5px;overflow:hidden}
.tl .seg.hold{background:var(--soft)}
.tl .axis{position:absolute;top:54px;left:0;right:0;height:1px;background:var(--line)}
.tl .tick{position:absolute;top:53px;width:1px;height:7px;background:var(--sub)}
.tl .tick s{position:absolute;top:8px;left:-8px;font-size:10px;color:var(--sub);text-decoration:none}
.steps{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}
.step{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:13px 14px;position:relative}
.step .n{font-size:10px;color:var(--accent);font-weight:700;letter-spacing:.08em}
.step p{font-size:11.5px;line-height:1.55;margin:5px 0 0}
.step.warn{border-color:var(--accent);background:var(--soft)}
.chips{display:flex;flex-wrap:wrap;gap:7px}
.chip{font-size:11.5px;padding:5px 11px;border:1px solid var(--line);border-radius:20px;background:var(--card)}
.chip.a{border-color:var(--accent);color:var(--accent)}
.blist{display:grid;grid-template-columns:repeat(2,1fr);gap:8px 24px;margin:0;padding:0;list-style:none}
.blist li{font-size:12px;color:var(--sub);padding-left:14px;position:relative;line-height:1.6}
.blist li:before{content:"";position:absolute;left:0;top:9px;width:5px;height:5px;border-radius:50%;background:var(--accent)}
footer{border-top:1px solid var(--line);padding-top:16px;font-size:11.5px;color:var(--sub)}
@media(max-width:1100px){.cards{grid-template-columns:repeat(3,1fr)}.matrix,.blist{grid-template-columns:1fr}.heat{grid-template-columns:repeat(5,1fr)}.steps{grid-template-columns:repeat(2,1fr)}}
@media(max-width:720px){.cards{grid-template-columns:repeat(2,1fr)}.kpis{grid-template-columns:repeat(2,1fr)}.heat{grid-template-columns:repeat(3,1fr)}}
</style></head><body><div class="wrap">
<header><div><h1 data-i="title"></h1><p class="lead" data-i="lead"></p></div>
<div class="tools"><button id="bzh" class="on" onclick="setLang('zh')">中文</button><button id="ben" onclick="setLang('en')">EN</button>
<button id="blight" class="on" onclick="setTheme('light')">日间</button><button id="bdark" onclick="setTheme('dark')">夜间</button></div></header>
<div class="kpis">
<div class="kpi hi"><b>20</b><span data-i="k1"></span></div>
<div class="kpi"><b>6.0<span style="font-size:15px">s</span></b><span data-i="k2"></span></div>
<div class="kpi"><b>20/20</b><span data-i="k3"></span></div>
<div class="kpi"><b>2</b><span data-i="k4"></span></div></div>
<section><h2 data-i="s1"></h2><p class="hint" data-i="s1h"></p>
<div class="filters"><button id="fAll" class="on" onclick="setFilter('all')" data-i="all"></button>
<button id="fM" onclick="setFilter('M')" data-i="macroShort"></button>
<button id="fC" onclick="setFilter('C')" data-i="cognitionShort"></button></div>
<div class="cards" id="cards"></div></section>
<section><h2 data-i="s2"></h2><p class="hint" data-i="s2h"></p>
<div class="panel"><div class="matrix" id="matrix"></div></div></section>
<section><h2 data-i="s3"></h2><p class="hint" data-i="s3h"></p>
<div class="heat" id="heat"></div></section>
<section><h2 data-i="s4"></h2><p class="hint" data-i="s4h"></p>
<div class="panel"><div class="tl" id="tl"></div><div style="font-size:11px;color:var(--sub)" id="specline"></div></div></section>
<section><h2 data-i="s5"></h2><p class="hint" data-i="s5h"></p><div class="steps" id="steps"></div></section>
<section><h2 data-i="s6"></h2><p class="hint" data-i="s6h"></p>
<div class="panel"><div class="chips" id="chips"></div><ul class="blist" id="blist" style="margin-top:14px"></ul></div></section>
<footer data-i="footer"></footer></div>
<script>
const D=__DATA__, I=D.i, C=D.cards; let L='zh',F='all';
function t(k){return (I[k]||{})[L]||k}
function render(){
 document.documentElement.lang=L;
 document.querySelectorAll('[data-i]').forEach(e=>e.textContent=t(e.dataset.i));
 document.getElementById('specline').textContent=t('spec');
 document.getElementById('bzh').classList.toggle('on',L==='zh');document.getElementById('ben').classList.toggle('on',L==='en');
 ['fAll','fM','fC'].forEach(x=>document.getElementById(x).classList.remove('on'));
 document.getElementById(F==='all'?'fAll':F==='M'?'fM':'fC').classList.add('on');
 const list=C.filter(c=>F==='all'||c.g===F);
 document.getElementById('cards').innerHTML=list.map(c=>{
  const g=L==='zh'?c.goal:c.en;
  return `<div class="card" data-g="${c.g}" onclick="this.classList.toggle('open')">
   <div class="stage"><img class="gif" src="${c.gif}" alt="${c.id}"><img class="still" src="${c.still}" alt="${c.id}">
   <div class="sw"><button onclick="event.stopPropagation();this.closest('.card').classList.remove('showstill')">${t('motion')}</button>
   <button onclick="event.stopPropagation();this.closest('.card').classList.add('showstill')">${t('still')}</button></div></div>
   <div class="body"><div class="top"><b>${c.id} ${c.name}</b><em>${c.topic}</em></div>
   <p>${L==='zh'?c.zh:c.en}</p><div class="bar"><i style="width:${Math.min(100,c.chg/0.18*100)}%"></i></div>
   <div class="detail"><div><em>${t('goal')}</em> · ${g}</div>
   <div><em>${t('moving')}</em> · ${c.moving}</div>
   <div><em>${t('fixed')}</em> · ${c.fixed}</div>
   <div><em>${t('accent')}</em> · ${c.accent} · ${(c.chg).toFixed(4)} / ${c.cells}15</div></div></div></div>`}).join('');
 document.getElementById('matrix').innerHTML=C.map(c=>{
  const base=0.0229/0.18*100;
  return `<div class="mrow ${c.g==='C'?'c':''}"><span>${c.id} ${c.name}</span>
  <div class="track"><i style="width:${Math.min(100,c.chg/0.18*100)}%"></i><u style="left:${base}%"></u></div>
  <b>${c.chg.toFixed(3)}</b></div>`}).join('');
 document.getElementById('heat').innerHTML=C.map(c=>{
  const k=c.cells, cells=Array.from({length:15},(_,j)=>`<i class="${j<k?'a':''}"></i>`).join('');
  return `<div class="hu ${c.g==='C'?'c':''}"><div class="lab">${c.id} ${c.name} · ${k}/15</div><div class="hg">${cells}</div></div>`}).join('');
 const segs=[[0,10,'0–1.0s',0],[10,10,'1.0–2.0s',0],[20,35,'2.0–4.5s',0],[55,15,'4.5–5.4s',0],[70,30,'5.4–6.0s',1]];
 document.getElementById('tl').innerHTML=segs.map(s=>`<div class="seg ${s[3]?'hold':''}" style="left:${s[0]}%;width:${s[1]}%">${s[2]}</div>`).join('')+
  [0,1,2,3,4,5,6].map(i=>`<div class="tick" style="left:${i/6*100}%"><s>${i}s</s></div>`).join('');
 const sk=['f1','f2','f3','f4','f5'];
 document.getElementById('steps').innerHTML=sk.map((k,i)=>`<div class="step ${i===4?'warn':''}"><div class="n">0${i+1} / ${i===4?'REDO':'PASS'}</div><p>${t(k)}</p></div>`).join('');
 const gs=['M','C'];
 document.getElementById('chips').innerHTML=`<span class="chip a">${t('spec')}</span>`+
  gs.map(g=>`<span class="chip">${g==='M'?t('macro'):t('cognition')} · ${C.filter(c=>c.g===g).length}</span>`).join('')+
  `<span class="chip">20/20</span><span class="chip">90f × 20</span><span class="chip">Editorial comic v2</span>`;
 document.getElementById('blist').innerHTML=['b1','b2','b3','b4','b5','b6'].map(k=>`<li>${t(k)}</li>`).join('');
}
function setLang(x){L=x;render()}
function setTheme(x){document.documentElement.dataset.theme=x;
 document.getElementById('blight').classList.toggle('on',x==='light');document.getElementById('bdark').classList.toggle('on',x==='dark');
 try{const u=new URL(location.href);u.searchParams.set('theme',x);history.replaceState(null,'',u)}catch(e){}}
function setFilter(x){F=x;render()}
const q=new URLSearchParams(location.search);
if(q.get('lang')==='en')L='en';if(q.get('theme')==='dark')setTheme('dark');render();
</script></body></html>
"""

html = TPL.replace("__DATA__", json.dumps(DATA, ensure_ascii=False, separators=(",", ":")))
OUT.write_text(html, encoding="utf-8")
print("wrote", OUT, round(OUT.stat().st_size / 1024 / 1024, 2), "MB", "gifs", html.count("data:image/gif;base64,"))
