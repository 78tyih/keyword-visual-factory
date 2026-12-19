#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 Kimi Q1(c) 语法做「动态逻辑分镜验收图」小样（3 张，零文字图示化）。

左侧主 GIF + 右侧四拍终态缩略 + 下方无文字六秒时间轨与蓝色播放头；
播到某拍时仅对应缩略帧外侧出现蓝色细边框，不用光晕。

重要边界：这演示的是**验收图的呈现语法**，主画面仍是当前通电层成片（波前/改色），
不是 Kimi 推荐的语义状态机成片；语义状态机需要先拍板约束修订。
"""
import base64
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = ROOT / "reviews" / "round1"
BLUE = (79, 140, 255)
SOFT = (219, 232, 255)
GRID = (226, 230, 236)
INK = (24, 28, 34)

# 四拍时间窗（秒），取自 Kimi Q3 分镜表
BEATS = {
    "01": [(0.00, 1.00), (1.00, 2.20), (2.20, 4.30), (4.30, 6.00)],
    "21": [(0.00, 1.10), (1.10, 2.25), (2.25, 4.35), (4.35, 6.00)],
    "50": [(0.00, 1.00), (1.00, 2.35), (2.35, 4.35), (4.35, 6.00)],
}
TOPICS = {"01": "价差", "21": "现金流", "50": "链上收益"}
MW, MH = 480, 270          # 主画面
TW, TH = 196, 110          # 缩略
TRACK_H = 18
PAD = 12
W = MW + PAD * 3 + TW * 2
H = PAD * 2 + MH + TRACK_H


def frame_at(gif, t):
    im = Image.open(gif)
    i = min(im.n_frames - 1, round(t / 6.0 * (im.n_frames - 1)))
    im.seek(i)
    return im.convert("RGB")


def make_one(iid):
    src = ROOT / "motion" / f"{iid}{TOPICS[iid]}.gif"
    beats = BEATS[iid]
    thumbs = [frame_at(src, b[1] - 0.02).resize((TW, TH), Image.LANCZOS) for b in beats]
    im = Image.open(src)
    n = im.n_frames
    out_frames = []
    for k in range(n):
        t = k / (n - 1) * 6.0
        im.seek(k)
        canvas = Image.new("RGB", (W, H), "#FFFFFF")
        canvas.paste(im.convert("RGB").resize((MW, MH), Image.LANCZOS), (PAD, PAD))
        # 右侧 2×2 四拍终态缩略；当前拍只加细蓝边框
        active = next((j for j, b in enumerate(beats) if b[0] <= t < b[1]), 3)
        for j, th in enumerate(thumbs):
            x = PAD * 2 + MW + (j % 2) * TW
            y = PAD + (j // 2) * TH + (j // 2) * 8
            if j == active:
                canvas.paste(Image.new("RGB", (TW + 4, TH + 4), BLUE), (x - 2, y - 2))
            canvas.paste(th, (x, y))
        # 无文字六秒时间轨：四段浅蓝底 + 蓝色播放头
        a = np.asarray(canvas).copy()
        y0 = PAD + MH + 4
        x0, track_w = PAD, MW
        a[y0:y0 + TRACK_H - 6, x0:x0 + track_w] = (246, 249, 255)
        for j, b in enumerate(beats):
            xa = x0 + int(b[0] / 6.0 * track_w)
            xb = x0 + int(b[1] / 6.0 * track_w)
            a[y0:y0 + TRACK_H - 6, xa:xb] = SOFT if j % 2 == 0 else (235, 243, 255)
            if xa < x0 + track_w:
                a[y0:y0 + TRACK_H - 6, xa:xa + 1] = GRID
        hx = min(x0 + track_w - 2, x0 + int(t / 6.0 * track_w))
        a[y0 - 2:y0 + TRACK_H - 4, hx:hx + 3] = BLUE
        out_frames.append(Image.fromarray(a))
    out = SITE / f"分镜验收-{iid}.gif"
    encode(out_frames, out)
    v = Image.open(out)
    ds = []
    for i in range(v.n_frames):
        v.seek(i)
        ds.append(v.info.get("duration", 0))
    return {"id": iid, "topic": TOPICS[iid], "file": str(out.relative_to(ROOT)),
            "size": list(v.size), "frames": v.n_frames,
            "loop": v.info.get("loop", None), "total_sec": round(sum(ds) / 1000, 2),
            "beats": beats, "bytes": out.stat().st_size}


def encode(frames, out):
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for i, fr in enumerate(frames):
            fr.save(td / f"f_{i:04d}.png")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-framerate", "15", "-i", str(td / "f_%04d.png"),
            "-vf", "split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
            "-loop", "-1", "-an", str(out)], check=True)


HTML = """<!DOCTYPE html><html lang="zh" data-theme="light"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>逻辑分镜验收图 · 3 张小样</title>
<style>
:root{--bg:#f7f8fa;--card:#fff;--ink:#181c23;--sub:#6b7280;--line:#e5e8ee;--blue:#4f8cff;--soft:#eef3ff}
html[data-theme=dark]{--bg:#12151b;--card:#1a1f28;--ink:#eef1f6;--sub:#9aa4b4;--line:#2a323e;--blue:#6c9dff;--soft:#202b40}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",-apple-system,sans-serif;line-height:1.7}
.wrap{max-width:1100px;margin:0 auto;padding:36px 28px 70px}
header{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;flex-wrap:wrap;
border-bottom:1px solid var(--line);padding-bottom:20px;margin-bottom:26px}
h1{font-size:26px;font-weight:650;margin:0 0 6px}.lead{color:var(--sub);font-size:13px;margin:0}
button{font:inherit;font-size:13px;background:var(--card);color:var(--ink);border:1px solid var(--line);
border-radius:8px;padding:7px 12px;cursor:pointer}button:hover{border-color:var(--blue)}
button.on{background:var(--blue);color:#fff;border-color:var(--blue)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px;margin-bottom:22px}
h2{font-size:16px;margin:0 0 4px}.hint{font-size:12px;color:var(--sub);margin:0 0 14px}
img{display:block;width:100%;height:auto;border-radius:8px;background:#fff}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.note{font-size:12.5px;color:var(--sub);line-height:1.9}.note b{color:var(--ink)}
table{width:100%;border-collapse:collapse;font-size:12px;margin-top:8px}
th,td{text-align:left;padding:7px 9px;border-bottom:1px solid var(--line)}
th{color:var(--sub);font-weight:500}
@media(max-width:760px){.two{grid-template-columns:1fr}}
</style></head><body><div class="wrap">
<header><div><h1 data-i="title"></h1><p class="lead" data-i="lead"></p></div>
<div><button id="lg" onclick="tgl()"></button> <button id="th" onclick="thm()"></button></div></header>
<div class="card"><h2 data-i="s1"></h2><p class="hint" data-i="s1h"></p>__IMAGES__</div>
<div class="card"><h2 data-i="s2"></h2><p class="hint" data-i="s2h"></p>__TABLE__</div>
<div class="card"><h2 data-i="s3"></h2><div class="note"><span data-i="n1"></span></div></div>
</div><script>
const I=__I18N__;let L=new URLSearchParams(location.search).get('lang')==='en'?'en':'zh';
let T=new URLSearchParams(location.search).get('theme')==='dark'?'dark':'light';
function ap(){document.documentElement.lang=L;document.documentElement.dataset.theme=T;
document.querySelectorAll('[data-i]').forEach(e=>{const x=I[e.dataset.i];if(x)e.innerHTML=x[L]});
document.getElementById('lg').textContent=L==='zh'?'EN':'中文';
document.getElementById('th').textContent=T==='light'?'夜间':'日间';
const u=new URL(location.href);u.searchParams.set('lang',L);u.searchParams.set('theme',T);
history.replaceState(null,'',u)}
function tgl(){L=L==='zh'?'en':'zh';ap()}function thm(){T=T==='light'?'dark':'light';ap()}ap();
</script></body></html>"""

I18N = {
    "title": {"zh": "动态逻辑分镜验收图 · 3 张小样", "en": "Dynamic Logical Storyboard Review · 3 Samples"},
    "lead": {"zh": "Kimi 单通道评审后的呈现语法验证 · 图内零文字 · 6 秒单次播放",
             "en": "Presentation grammar validated after single-channel Kimi review · no text in images · 6s single play"},
    "s1": {"zh": "三张动态分镜验收图", "en": "Three dynamic storyboard review GIFs"},
    "s1h": {"zh": "左侧主画面 + 右侧四拍终态缩略 + 下方无文字六秒时间轨与蓝色播放头；当前拍仅加细蓝边框",
            "en": "Main clip left + four beat terminal thumbnails right + text-free 6s track with blue playhead; active beat gets a thin blue frame"},
    "s2": {"zh": "验收规格", "en": "Verification spec"},
    "s2h": {"zh": "时间窗取自 Kimi Q3 分镜表；成片规格逐张回读",
            "en": "Beat windows from Kimi Q3 storyboard; footage specs read back per file"},
    "s3": {"zh": "边界（必须说清）", "en": "Boundary (be explicit)"},
    "n1": {"zh": "这演示的是<b>验收图的呈现语法</b>，主画面仍是当前「沿既有蓝线通电」成片，不是 Kimi 推荐的语义状态机成片。实测显示当前成片 86.3% 的变化是纯改色、消融后次级分区保留 99.8%（只是时间编排不是因果编排）。要真正做出「整幅画面的逻辑分镜」，需先拍板两处硬约束修订：① 允许预先声明的运动部件局部形变/旋转；② 允许在该部件的语义 mask 内填充蓝色（否则跨距闭合、闭弧、管路接续都做不了）。这两处没拍板前，不改动 50 张正式资产。",
           "en": "This demonstrates the <b>review-sheet grammar only</b>; the main clip is still the current power-on footage, not the semantic state machine Kimi recommends. Local tests: 86.3% of changes are recolor-only; ablation retains 99.8% of sub-beat completion (clock-based, not causal). A real logical storyboard needs two constraint decisions first: (1) allow local deformation/rotation of declared parts; (2) allow blue fill inside that part's semantic mask. Until then the 50 official assets stay untouched."},
}


def build_html(results):
    imgs = "".join(
        f'<div style="margin-bottom:14px"><img src="{base64.b64encode((ROOT / x["file"]).read_bytes()).decode()}" '
        f'alt="{x["id"]} {x["topic"]}" style="border:1px solid var(--line)"></div>'
        for x in results)
    # 上面忘了 data: 前缀
    imgs = imgs.replace('src="', 'src="data:image/gif;base64,')
    rows = "".join(
        f'<tr><td>{x["id"]} {x["topic"]}</td><td>{x["size"][0]}×{x["size"][1]}</td>'
        f'<td>{x["frames"]} 帧 / {x["total_sec"]}s</td><td>loop={x["loop"]}</td>'
        f'<td>{" · ".join(f"{a:.2f}–{b:.2f}s" for a, b in x["beats"])}</td></tr>' for x in results)
    table = ('<table><tr><th>图</th><th>尺寸</th><th>帧/时长</th><th>循环</th><th>四拍时间窗</th></tr>'
             + rows + '</table>')
    s = (HTML.replace("__IMAGES__", imgs).replace("__TABLE__", table)
         .replace("__I18N__", json.dumps(I18N, ensure_ascii=False)))
    (SITE / "storyboard-review.html").write_text(s, encoding="utf-8")


def main():
    results = [make_one(k) for k in BEATS]
    (OUT / "storyboard-review-spec.json").write_text(
        json.dumps({"grammar": "Kimi Q1(c) 动态逻辑分镜验收图", "count": len(results),
                    "boundary": "呈现语法验证；主画面仍为当前通电层成片，非语义状态机成片",
                    "items": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    build_html(results)
    for x in results:
        print(x["id"], x["topic"], x["size"], x["frames"], "frames", x["total_sec"], "s", "loop", x["loop"])
    print("html", (SITE / "storyboard-review.html").stat().st_size, "bytes")


if __name__ == "__main__":
    main()
