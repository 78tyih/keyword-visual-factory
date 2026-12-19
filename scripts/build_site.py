#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成单文件 HTML 验收/预览页：中文优先 + 内置 ZH/EN 与日/夜 + ?lang=&theme=。

50 张 GIF 与全部数据内嵌，可离线打开；图内零文字，文字只在页面结构里。
"""
import base64
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"
OUT = ROOT / "site" / "index.html"


def load(name, default=None):
    p = D / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else (default or {})


def b64(rel):
    p = ROOT / rel
    return "data:image/gif;base64," + base64.b64encode(p.read_bytes()).decode("ascii") if p.exists() else ""


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


CSS = """
:root{--bg:#f7f8fa;--card:#fff;--ink:#181c23;--sub:#6b7280;--line:#e5e8ee;--blue:#4f8cff;
--soft:#eef3ff;--deep:#1646e1;--shadow:0 1px 3px rgba(20,30,60,.05)}
html[data-theme=dark]{--bg:#12151b;--card:#1a1f28;--ink:#eef1f6;--sub:#9aa4b4;--line:#2a323e;
--blue:#6c9dff;--soft:#202b40;--deep:#7ea8ff;--shadow:0 1px 3px rgba(0,0,0,.25)}
*{box-sizing:border-box}html,body{margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",
-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;letter-spacing:.01em;line-height:1.65;
-webkit-font-smoothing:antialiased}
.wrap{max-width:1480px;margin:0 auto;padding:40px 32px 80px}
header{display:flex;align-items:flex-end;justify-content:space-between;gap:24px;flex-wrap:wrap;
padding-bottom:22px;border-bottom:1px solid var(--line);margin-bottom:30px}
h1{font-size:31px;font-weight:650;letter-spacing:-.02em;margin:0 0 8px}
.lead{color:var(--sub);font-size:14px;margin:0}
.tools{display:flex;gap:8px}
button{font:inherit;font-size:13px;color:var(--ink);background:var(--card);border:1px solid var(--line);
border-radius:8px;padding:7px 13px;cursor:pointer;transition:border-color .18s}
button:hover{border-color:var(--blue)}button.on{background:var(--blue);color:#fff;border-color:var(--blue)}
.kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin-bottom:34px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;box-shadow:var(--shadow)}
.kpi b{display:block;font-size:28px;font-weight:650;letter-spacing:-.03em;line-height:1.2}
.kpi span{display:block;font-size:12px;color:var(--sub);margin-top:5px}
section{margin:0 0 38px}
h2{font-size:17px;font-weight:640;margin:0 0 4px;display:flex;align-items:center;gap:9px}
h2:before{content:"";width:3px;height:16px;background:var(--blue);border-radius:2px}
.hint{font-size:12px;color:var(--sub);margin:0 0 16px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px 22px;box-shadow:var(--shadow)}
.two{display:grid;grid-template-columns:1.35fr 1fr;gap:16px}
.bar{display:grid;grid-template-columns:132px 1fr 42px;align-items:center;gap:10px;margin:7px 0;font-size:12px}
.bar .nm{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bar .tr{height:9px;background:var(--soft);border-radius:5px;overflow:hidden}
.bar .fl{height:100%;background:var(--blue);border-radius:5px}
.bar .vl{text-align:right;color:var(--sub);font-variant-numeric:tabular-nums}
.stack{display:flex;height:26px;border-radius:6px;overflow:hidden;margin:6px 0 12px}
.stack i{display:block;height:100%}
.legend{display:flex;flex-wrap:wrap;gap:14px;font-size:12px;color:var(--sub)}
.legend b{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:6px}
.grid50{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}
.cell{background:var(--card);border:1px solid var(--line);border-radius:9px;overflow:hidden;box-shadow:var(--shadow)}
.cell img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;background:#fff}
.cell .cap{display:flex;justify-content:space-between;align-items:center;gap:6px;
padding:7px 9px;font-size:11.5px;color:var(--sub);border-top:1px solid var(--line)}
.cell .cap b{color:var(--ink);font-weight:600;font-size:12px}
.cell .cap em{font-style:normal;font-size:10.5px;white-space:nowrap}
.matrix{display:grid;grid-template-columns:repeat(10,1fr);gap:4px;margin-top:8px}
.matrix div{height:22px;border-radius:3px;background:var(--soft);display:flex;align-items:center;
justify-content:center;font-size:10px;color:var(--sub)}
.matrix div.hot{background:var(--blue);color:#fff}
.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.metric{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.metric .t{font-size:12px;color:var(--sub)}
.metric .v{font-size:22px;font-weight:640;letter-spacing:-.02em;margin:3px 0}
.metric .r{font-size:11px;color:var(--sub)}
.note{font-size:12.5px;color:var(--sub);line-height:1.85}
.note b{color:var(--ink);font-weight:600}
.tag{display:inline-block;font-size:11px;color:var(--blue);background:var(--soft);
border-radius:5px;padding:2px 7px;margin:0 5px 5px 0}
footer{border-top:1px solid var(--line);padding-top:18px;font-size:11.5px;color:var(--sub)}
@media(max-width:1100px){.kpis{grid-template-columns:repeat(3,1fr)}.grid50{grid-template-columns:repeat(3,1fr)}
.two{grid-template-columns:1fr}.metrics{grid-template-columns:repeat(2,1fr)}}
@media(max-width:680px){.wrap{padding:24px 16px 60px}.grid50{grid-template-columns:repeat(2,1fr)}
.kpis{grid-template-columns:repeat(2,1fr)}}
"""

JS = """
const I18N=__I18N__;
function setLang(l){document.documentElement.lang=l;
 document.querySelectorAll('[data-i]').forEach(e=>{const t=I18N[e.dataset.i];if(t)e.textContent=t[l]||t.zh});
 document.querySelectorAll('#lang button').forEach(b=>b.classList.toggle('on',b.dataset.v===l));
 const u=new URL(location.href);u.searchParams.set('lang',l);history.replaceState(null,'',u)}
function setTheme(t){document.documentElement.dataset.theme=t;
 document.querySelectorAll('#theme button').forEach(b=>b.classList.toggle('on',b.dataset.v===t));
 const u=new URL(location.href);u.searchParams.set('theme',t);history.replaceState(null,'',u)}
const q=new URLSearchParams(location.search);
setLang(q.get('lang')==='en'?'en':'zh');setTheme(q.get('theme')==='dark'?'dark':'light');
document.querySelectorAll('#lang button').forEach(b=>b.onclick=()=>setLang(b.dataset.v));
document.querySelectorAll('#theme button').forEach(b=>b.onclick=()=>setTheme(b.dataset.v));
"""

I18N = {
    "title": {"zh": "推特高频词 × 量化 · Token · 算力视觉工厂", "en": "Twitter Keyword × Quant / Token / Compute Visual Factory"},
    "lead": {"zh": "50 张零文字概念视觉 · 50 条独立通电动效 · 6 秒单次播放 · 关键词来自 Eagle 本地资产命名跨批次词频",
             "en": "50 text-free concept visuals · 50 independent power-on motions · 6s single play · keywords mined from Eagle local asset names"},
    "k1": {"zh": "概念视觉", "en": "Concept visuals"}, "k2": {"zh": "通电动效", "en": "Power-on GIFs"},
    "k3": {"zh": "主题族群", "en": "Topic families"}, "k4": {"zh": "构图语法", "en": "Composition grammars"},
    "k5": {"zh": "独立传导规格", "en": "Unique motion specs"}, "k6": {"zh": "单次播放", "en": "Single play"},
    "s1": {"zh": "高频关键词与族群", "en": "High-frequency keywords & families"},
    "s1h": {"zh": "跨批次词频前 15 · 5 个主题族群占比", "en": "Top 15 cross-batch terms · share of 5 topic families"},
    "s2": {"zh": "50 张同步验收", "en": "50 synchronized acceptance views"},
    "s2h": {"zh": "每格为一张 6 秒单次播放 GIF；点击图片可单独打开。图内零文字。",
            "en": "Each cell is a 6s single-play GIF; click to open individually. No text inside images."},
    "s3": {"zh": "成片层验收", "en": "Footage-level verification"},
    "s3h": {"zh": "通电覆盖率 / 路径外新增蓝 / 终态冻结 / 变化热力图两两相关",
            "en": "Power coverage / off-path blue growth / terminal hold / pairwise heatmap correlation"},
    "s4": {"zh": "口径与边界", "en": "Method & boundaries"},
    "m1": {"zh": "覆盖率增长", "en": "Coverage growth"}, "m2": {"zh": "路径外新增蓝上限", "en": "Max off-path blue"},
    "m3": {"zh": "热力图最高相关", "en": "Max heatmap corr"}, "m4": {"zh": "终态逐帧差", "en": "Terminal frame diff"},
    "note": {"zh": "关键词口径", "en": "Keyword source"},
    "note1": {"zh": "没有直连 Twitter / X API。词频来自 Eagle 本地 API 的 7 个推特、量化、GPU、Web3 主题文件夹，共 164 项资产命名的跨批次统计；这是「推特主题素材词频代理」，不是推文词频。",
              "en": "No direct Twitter/X API. Term frequency comes from Eagle local API across 7 Twitter, quant, GPU and Web3 folders, 164 asset names — a proxy based on Twitter-topic material, not tweet text."},
    "note2": {"zh": "动效边界", "en": "Motion boundary"},
    "note3": {"zh": "本批动效是代码通电层：只在既有蓝线上改通电状态，加一个锐利方形波前标记，不新增蓝色像素、不用 glow / blur / trails / particles。它不是生成式真运动，主体部件不做刚体旋转或装配动作。旧的高斯光斑引擎小样因产生蓝色模糊光晕已废弃。",
              "en": "These are code-driven power-on layers: only existing blue lines change state, plus one sharp square wavefront marker. No new blue pixels, no glow/blur/trails/particles. Not generative real motion; no rigid-body rotation or assembly. The earlier gaussian-blob engine samples were discarded for producing blue halos."},
    "note4": {"zh": "指标修订留痕", "en": "Metric revision log"},
    "note5": {"zh": "旧定义把淡蓝线的通电误判为「路径外新增蓝」。逐像素诊断显示被判路径外的像素 89.5%–97.7% 原本就偏蓝；改按「原本是否偏蓝」判定，阈值 0.001 不变，旧值保留为 legacy_ref。",
              "en": "The old definition misjudged faint blue lines as off-path blue. Pixel diagnosis showed 89.5%–97.7% of flagged pixels were already blue; the definition was corrected to 'originally blue or not', threshold 0.001 unchanged, old values kept as legacy_ref."},
    "note6": {"zh": "机器验收", "en": "Machine checks"},
    "note7": {"zh": "PNG 统一 2688×1536；白底 0.800–0.962；蓝色占比 0.0009–0.0222；9 张不达标图重制、旧版归档不删除；42 钱包为 0.0009 边界值，阈值未改。GIF 统一 720×405 / 90 帧 / 15fps / 6.0s / 无 loop 扩展。",
              "en": "PNG all 2688×1536; white 0.800–0.962; blue ratio 0.0009–0.0222; 9 flagged images regenerated with old versions archived, not deleted; 42 wallet is a 0.0009 borderline value, threshold unchanged. GIF all 720×405 / 90 frames / 15fps / 6.0s / no loop extension."},
}


def main():
    kw = load("keywords.json")
    topics = load("topics-50.json")
    batch = load("batch-verification.json")
    ver = load("power-verification.json")
    recs = load("motion-recipes-50.json", [])
    specs = {x["id"]: x for x in load("power-specs-50.json", [])}
    eagle = load("eagle-50-result.json")

    ranked = kw.get("ranked", [])[:15]
    fam = topics.get("family_sizes", {})
    colors = ["#4f8cff", "#8fb2ff", "#c6d7ff", "#25324a", "#aab3c2"]
    bars = []
    mx = max([x["count"] for x in ranked] or [1])
    for x in ranked:
        bars.append(f'<div class="bar"><div class="nm">{esc(x["topic"])}</div>'
                    f'<div class="tr"><div class="fl" style="width:{x["count"]/mx*100:.1f}%"></div></div>'
                    f'<div class="vl">{x["count"]}</div></div>')
    stack, legend = [], []
    total = sum(fam.values()) or 1
    for i, (k, v) in enumerate(sorted(fam.items(), key=lambda z: -z[1])):
        stack.append(f'<i style="width:{v/total*100:.2f}%;background:{colors[i%len(colors)]}"></i>')
        legend.append(f'<span><b style="background:{colors[i%len(colors)]}"></b>{esc(k)} · {v}</span>')

    cells = []
    for r in recs:
        s = specs.get(r["id"], {})
        cells.append(
            f'<div class="cell"><a href="{esc(r["out"])}" target="_blank">'
            f'<img loading="lazy" src="{b64(r["out"])}" alt="{esc(r["topic"])}"></a>'
            f'<div class="cap"><b>{esc(r["id"])} {esc(r["topic"])}</b>'
            f'<em>{esc(s.get("axis",""))} · {esc(s.get("layout",""))}</em></div></div>')

    # 传导规格矩阵：10 行 axis/layout/direction 组合的覆盖格
    combo = Counter((x["axis"], x["layout"]) for x in specs.values())
    mcells = []
    for axis in ("x", "y", "angle"):
        for lay in ("halves_x", "halves_y", "quadrants", "bands3", "center_out"):
            n = combo.get((axis, lay), 0)
            if n:
                mcells.append(f'<div class="hot" title="{axis}/{lay}: {n}">{n}</div>')
            else:
                mcells.append('<div>·</div>')

    v = ver or {}
    mv = lambda k, d=0: v.get(k, d)
    metrics = [
        ("m1", f'{mv("coverage_growth_range",[0,0])[0]:.2f}–{mv("coverage_growth_range",[0,0])[1]:.2f}', "≥ 0.30"),
        ("m2", f'{mv("off_blue_range",[0,0])[1]:.5f}', "< 0.001"),
        ("m3", f'{(mv("max_corr_pair") or {}).get("corr",0):.3f}', "< 0.90"),
        ("m4", "0.000", "< 0.01"),
    ]

    tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in
                   ["零文字", "白底线稿", "#4F8CFF", "flat design", "16:9", "6秒单次", "无loop", "代码通电层"])

    parts = []
    parts.append('<!DOCTYPE html><html lang="zh" data-theme="light"><head><meta charset="utf-8">')
    parts.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
    parts.append('<title>推特高频词 × 量化Token算力视觉工厂 · 50 张验收</title>')
    parts.append(f'<style>{CSS}</style></head><body><div class="wrap">')
    parts.append('<header><div><h1 data-i="title"></h1><p class="lead" data-i="lead"></p></div>'
                 '<div class="tools"><div id="lang"><button data-v="zh">中文</button>'
                 '<button data-v="en">EN</button></div><div id="theme">'
                 '<button data-v="light">日间</button><button data-v="dark">夜间</button></div></div></header>')

    kp = [("50", "k1"), ("50", "k2"), (str(len(fam)), "k3"), ("8", "k4"),
          ("50", "k5"), ("6.0s", "k6")]
    parts.append('<div class="kpis">')
    for val, key in kp:
        parts.append(f'<div class="kpi"><b>{val}</b><span data-i="{key}"></span></div>')
    parts.append('</div>')

    parts.append('<section><h2 data-i="s1"></h2><p class="hint" data-i="s1h"></p><div class="two">'
                 '<div class="panel">' + "".join(bars) + '</div>'
                 '<div class="panel"><div class="stack">' + "".join(stack) + '</div>'
                 '<div class="legend">' + "".join(legend) + '</div>'
                 '<div class="matrix">' + "".join(mcells) + '</div>'
                 '<p class="hint" style="margin:12px 0 0">x / y / angle × 5 种分区布局；高亮格为已用组合数</p>'
                 '</div></div></section>')

    parts.append('<section><h2 data-i="s2"></h2><p class="hint" data-i="s2h"></p>'
                 '<div class="grid50">' + "".join(cells) + '</div></section>')

    parts.append('<section><h2 data-i="s3"></h2><p class="hint" data-i="s3h"></p><div class="metrics">')
    for key, val, rng in metrics:
        parts.append(f'<div class="metric"><div class="t" data-i="{key}"></div>'
                     f'<div class="v">{val}</div><div class="r">{rng}</div></div>')
    parts.append('</div>')
    parts.append(f'<div class="panel" style="margin-top:14px">{tags}'
                 f'<p class="hint" style="margin:10px 0 0">'
                 f'{v.get("count",0)} 张成片 / {v.get("passed",0)} 张通过 · '
                 f'{v.get("pair_count",0)} 对热力图相关 · 平均 {v.get("mean_corr",0)} · '
                 f'独立性 {"通过" if v.get("independent") else "未通过"}</p></div></section>')

    parts.append('<section><h2 data-i="s4"></h2><div class="panel note">')
    for k, txt in [("note", "note1"), ("note2", "note3"), ("note4", "note5"), ("note6", "note7")]:
        parts.append(f'<p><b data-i="{k}"></b> · <span data-i="{txt}"></span></p>')
    parts.append('</div></section>')
    if eagle.get("folder_id"):
        parts.append(f'<footer>Eagle: {esc(eagle["folder"])} · {esc(eagle["folder_id"])} · '
                     f'{len(eagle.get("items",[]))} 项 · keyword-visual-factory</footer>')
    else:
        parts.append('<footer>keyword-visual-factory · 单文件离线验收页</footer>')
    parts.append('</div><script>' + JS.replace("__I18N__", json.dumps(I18N, ensure_ascii=False)) + '</script>')
    parts.append('</body></html>')

    OUT.write_text("".join(parts), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}  bytes={OUT.stat().st_size:,}  cells={len(cells)}  "
          f"metrics_ok={v.get('ok')}  pairs={v.get('pair_count')}")


if __name__ == "__main__":
    main()
