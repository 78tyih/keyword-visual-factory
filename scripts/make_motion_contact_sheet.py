#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_motion_contact_sheet.py — 把一批 GIF 的动画帧同步拼成一张「自己会动」的验收总览 GIF。

每个格子播放对应源 GIF 的第 i 帧，因此整张联系表里所有动图同时从头跑到尾。
规格与资产一致：90 帧 / 15fps / 精确 6.0 秒 / 无 loop 扩展。

用法：
  python3 scripts/make_motion_contact_sheet.py charts/motion/manifest.json \
      --out charts/motion/动态验收-概念图.gif --cols 5 --cell-w 240 --cell-h 155 \
      --title "概念视觉 · 10 张动效同步验收"
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = "/System/Library/Fonts/STHeiti Medium.ttc"
BLUE = (79, 140, 255)
INK = (24, 28, 34)
SUB = (110, 118, 130)
GRID = (226, 230, 236)


def frame_at(im, i, n_frames):
    idx = min(im.n_frames - 1, round(i / max(1, n_frames - 1) * (im.n_frames - 1)))
    im.seek(idx)
    return im.convert("RGB")


def fit(img, w, h):
    scale = min(w / img.width, h / img.height)
    nw, nh = max(1, round(img.width * scale)), max(1, round(img.height * scale))
    return img.resize((nw, nh), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--cell-w", type=int, default=240)
    ap.add_argument("--cell-h", type=int, default=155)
    ap.add_argument("--title", default="动效同步验收")
    ap.add_argument("--no-text", action="store_true",
                    help="图内零文字：去掉标题栏、编号与说明，只保留图示化网格")
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--sec", type=float, default=6.0)
    a = ap.parse_args()

    manifest = json.loads((ROOT / a.manifest).read_text(encoding="utf-8"))
    items = [(str(x.get("id", "")), ROOT / x["out"]) for x in manifest]
    items = [(i, p) for i, p in items if p.exists()]
    if not items:
        raise SystemExit("清单中的 GIF 均不存在")

    n_frames = int(a.fps * a.sec)
    rows = (len(items) + a.cols - 1) // a.cols
    head_h = 0 if a.no_text else 58
    W, H = a.cols * a.cell_w, head_h + rows * a.cell_h
    label_h = 0 if a.no_text else 20
    img_h = a.cell_h - label_h

    font_title = ImageFont.truetype(FONT, 20)
    font_label = ImageFont.truetype(FONT, 12)

    opened = [(i, Image.open(p)) for i, p in items]
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for f in range(n_frames):
            sheet = Image.new("RGB", (W, H), "white")
            d = ImageDraw.Draw(sheet)
            if not a.no_text:
                d.text((16, 16), a.title, font=font_title, fill=INK)
                d.text((W - 210, 22), f"6s · single play · {len(items)} items", font=font_label, fill=SUB)
                d.line([(16, head_h - 8), (W - 16, head_h - 8)], fill=GRID, width=1)
            for k, (label, im) in enumerate(opened):
                col, row = k % a.cols, k // a.cols
                x0, y0 = col * a.cell_w, head_h + row * a.cell_h
                d.rectangle([x0 + 3, y0 + 3, x0 + a.cell_w - 3, y0 + a.cell_h - 3],
                            outline=GRID, width=1)
                fr = frame_at(im, f, n_frames)
                fr = fit(fr, a.cell_w - 12, img_h - 6)
                sheet.paste(fr, (x0 + (a.cell_w - fr.width) // 2,
                                 y0 + (img_h - fr.height) // 2))
                if not a.no_text:
                    d.text((x0 + 8, y0 + img_h + 1), label, font=font_label, fill=BLUE)
            sheet.save(td / f"f_{f:04d}.png")

        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-framerate", str(a.fps), "-i", str(td / "f_%04d.png"),
            "-vf", "split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
            "-loop", "-1", "-an", str(out),
        ], check=True)

    im = Image.open(out)
    durations = []
    for i in range(im.n_frames):
        im.seek(i)
        durations.append(im.info.get("duration", 0))
    print(json.dumps({"out": str(out), "size": list(im.size), "items": len(items),
                      "frames": im.n_frames, "loop": im.info.get("loop", None),
                      "total_sec": round(sum(durations) / 1000, 2),
                      "bytes": out.stat().st_size}, ensure_ascii=False))


if __name__ == "__main__":
    main()
