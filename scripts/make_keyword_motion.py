#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""50 张关键词视觉的代码驱动动效：逐图独立 recipe，6 秒单次播放不循环。

规格：720×405 / 90 帧 / 15fps / 6.0s / GIF 不写 NETSCAPE loop 扩展。
静态线稿逐帧不动，变化只落在既有蓝色像素和白底允许区上的蓝色部件。

用法：
  python3 scripts/make_keyword_motion.py --only 01,21,50   # 小样
  python3 scripts/make_keyword_motion.py                   # 全量 50 张
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion_engines import Ctx, ENGINES  # noqa: E402

RECIPES = ROOT / "data" / "motion-recipes-50.json"
WIDTH, FPS, SEC = 720, 15, 6.0


def blue_mask(arr):
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    m = (b > 110) & (b > r + 22) & (b > g + 8)
    strength = np.clip((b - np.maximum(r, g)) / 55.0, 0, 1)
    return np.where(m, strength, 0).astype(np.float32)


def build_ctx(im, width=WIDTH):
    h = round(width * im.height / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    arr = np.array(im).astype(np.float32)
    mask = blue_mask(arr)
    H, W = mask.shape
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    white = (arr.min(axis=2) > 225).astype(np.float32)
    allow = np.clip(mask + white * 0.85, 0, 1).astype(np.float32)
    return Ctx(arr=arr, mask=mask, allow=allow, X=X, Y=Y, H=H, W=W)


def encode_gif(frames, out, fps=FPS):
    if not out.parent.exists():
        out.parent.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for i, fr in enumerate(frames):
            fr.save(td / f"f_{i:04d}.png")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-framerate", str(fps), "-i", str(td / "f_%04d.png"),
            "-vf", "split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
            "-loop", "-1", "-an", str(out),
        ], check=True)


def verify(p):
    im = Image.open(p)
    durations = []
    for i in range(im.n_frames):
        im.seek(i)
        durations.append(im.info.get("duration", 0))
    return {"frames": im.n_frames, "size": list(im.size),
            "loop": im.info.get("loop", None),
            "total_sec": round(sum(durations) / 1000, 2)}


def make_one(rec):
    src, out = ROOT / rec["src"], ROOT / rec["out"]
    fn = ENGINES[rec["engine"]]
    ctx = build_ctx(Image.open(src).convert("RGB"))
    blue_px = int((ctx.mask > 0.25).sum())
    if blue_px < 100:
        raise ValueError(f"{rec['id']}: 蓝色像素 {blue_px} 过少，动效无法生效")
    n = int(FPS * SEC)
    frames = []
    for i in range(n):
        t = i / (n - 1)
        fr = fn(ctx, t, rec["params"])
        frames.append(Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)))
    encode_gif(frames, out)
    v = verify(out)
    ok = v["frames"] == n and abs(v["total_sec"] - SEC) < 0.06 and v["loop"] is None
    return {"id": rec["id"], "topic": rec["topic"], "recipe": rec["recipe"],
            "engine": rec["engine"], "variant": rec["variant"],
            "blue_px": blue_px, "bytes": out.stat().st_size, **v, "ok": ok}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="只生成这些 id，逗号分隔")
    ap.add_argument("--out", default="data/motion-verification.json")
    a = ap.parse_args()
    recs = json.loads(RECIPES.read_text(encoding="utf-8"))
    only = set(a.only.split(",")) if a.only else None
    recs = [x for x in recs if not only or x["id"] in only]
    res = []
    for i, r in enumerate(recs, 1):
        v = make_one(r)
        res.append(v)
        print(f"[{i}/{len(recs)}] {v['id']} {v['topic']} {v['recipe']} "
              f"{v['frames']}f {v['total_sec']}s loop={v['loop']} ok={v['ok']}", flush=True)
    (ROOT / a.out).write_text(json.dumps({
        "spec": {"width": WIDTH, "fps": FPS, "seconds": SEC, "frames": int(FPS * SEC),
                 "loop": "none", "method": "代码驱动，逐图独立 engine + 独有参数；非生成式真运动"},
        "count": len(res), "passed": sum(1 for x in res if x["ok"]), "items": res,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print("passed", sum(1 for x in res if x["ok"]), "/", len(res))


if __name__ == "__main__":
    main()
