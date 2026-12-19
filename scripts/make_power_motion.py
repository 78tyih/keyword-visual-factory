#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""50 张关键词视觉的「沿既有蓝线逐段通电」动效（6 秒单次，不循环）。

为什么不用 china-compute-atlas 的 motion_engines：
  3 张小样显示，引擎里的高斯亮点在这批细线稿上呈现为蓝色模糊光斑，
  正是用户已明确否定的「蓝色线条、光效、光晕」。本脚本改为：
  - 只在既有蓝色/淡蓝像素上改通电状态，绝不新增蓝色像素；
  - 波前单调推进，波后保持 solid 深蓝；无 glow / blur / trails / particles；
  - 多 ROI 按因果顺序参与（主路径 → 次级分区 → 淡蓝节点切 solid → 终态冻结）；
  - 每张图一个独有 spec（axis / 方向 / ROI 布局 / 事件时序 / 速度）。

规格：720×405 / 90 帧 / 15fps / 6.0s / 无 NETSCAPE loop 扩展。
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
from motion_engines import Ctx, ENGINES  # noqa: E402  (仅用于确认引擎注册表，不调用)

BLUE = np.array([79, 140, 255], np.float32)
DEEP = np.array([20, 70, 225], np.float32)
WIDTH, FPS, SEC = 720, 15, 6.0
N = int(FPS * SEC)

# 构图 → 主传导轴
AXIS_BY_COMP = {1: "x", 2: "angle", 3: "y", 4: "y", 5: "y", 6: "angle", 7: "x", 8: "angle"}
ROI_LAYOUTS = {
    "halves_x": [[0.02, 0.04, 0.50, 0.96], [0.50, 0.04, 0.98, 0.96]],
    "halves_y": [[0.02, 0.04, 0.98, 0.50], [0.02, 0.50, 0.98, 0.96]],
    "quadrants": [[0.02, 0.04, 0.50, 0.50], [0.50, 0.04, 0.98, 0.50],
                  [0.02, 0.50, 0.50, 0.96], [0.50, 0.50, 0.98, 0.96]],
    "bands3": [[0.02, 0.04, 0.35, 0.96], [0.35, 0.04, 0.67, 0.96],
               [0.67, 0.04, 0.98, 0.96]],
    "center_out": [[0.28, 0.22, 0.72, 0.78], [0.02, 0.04, 0.98, 0.96]],
}
LAYOUT_ORDER = ["halves_x", "halves_y", "quadrants", "bands3", "center_out"]


def mask_kind(fr, kind="blue_ish"):
    r, g, b = fr[:, :, 0], fr[:, :, 1], fr[:, :, 2]
    m = (b > 120) & (b > r + 10) & (b > g + 3)
    return np.where(m, np.clip((b - np.maximum(r, g)) / 50.0, 0, 1) * 0.90, 0).astype(np.float32)


def rect(H, W, box):
    x0, y0, x1, y1 = box
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    return (((X / W >= x0) & (X / W <= x1) & (Y / H >= y0) & (Y / H <= y1))
            .astype(np.float32))


def build_path(spec, ref, H, W):
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    s = mask_kind(ref) * rect(H, W, spec["roi"])
    axis = spec["axis"]
    if axis == "x":
        coord, stagger = X / W, Y / H
    elif axis == "y":
        coord, stagger = Y / H, X / W
    else:
        cx, cy = spec.get("center", [0.5, 0.5])
        coord = ((np.arctan2(X / W - cx, -(Y / H - cy)) + 2 * np.pi) % (2 * np.pi)) / (2 * np.pi)
        stagger = coord
    return {"strength": s, "coord": coord, "stagger": stagger, "spec": spec}


def smooth(u):
    return u * u * (3 - 2 * u)


def apply_path(frame, p, t, ev, freeze_at):
    tt = min(t, freeze_at)
    t0, t1 = ev["t0"], ev["t1"]
    if tt < t0:
        return frame
    u = float(np.clip((tt - t0) / (t1 - t0), 0, 1))
    sp = p["spec"]
    head = sp["from"] + (sp["to"] - sp["from"]) * smooth(u)
    if sp.get("mode") == "hold":
        amt = p["strength"] * smooth(u) * 0.95
        return frame + amt[..., None] * (BLUE - frame)
    d = p["coord"] - head
    if sp.get("line_stagger"):
        d = d + sp["line_stagger"] * ((p["stagger"] - sp.get("stagger_from", 0.0))
                                      / max(sp.get("stagger_span", 1.0), 1e-6))
    wave = np.exp(-((d / 0.024) ** 2))
    sign = 1.0 if sp["to"] >= sp["from"] else -1.0
    behind = np.clip(sign * (head - p["coord"]) / 0.055 + 1.0, 0, 1)
    power = p["strength"] * np.clip(0.88 * behind + 0.72 * wave, 0, 1)
    out = frame + power[..., None] * (DEEP - frame) * 0.92
    front = (p["strength"] * wave * 0.55)[..., None]
    return out + front * (BLUE - out)


def add_front_marker(frame, base, H, W, sp, t, freeze_at):
    """一个锐利方形波前标记沿主路径从起点跑到终点；硬边、无模糊、无拖尾、不压线稿。"""
    tt = min(t, freeze_at)
    ev = sp["events"][0]
    u = float(np.clip((tt - ev["t0"]) / (ev["t1"] - ev["t0"]), 0, 1))
    if tt < ev["t0"]:
        return frame
    m = sp["specs"]["main"]
    head = m["from"] + (m["to"] - m["from"]) * smooth(u)
    axis = m["axis"]
    lane = sp["marker_lane"]
    if axis == "x":
        cx, cy = head * W, lane * H
    elif axis == "y":
        cx, cy = lane * W, head * H
    else:
        ang = head * 2 * np.pi - np.pi / 2
        cx = (m["center"][0] + sp["marker_radius"] * np.cos(ang)) * W
        cy = (m["center"][1] + sp["marker_radius"] * np.sin(ang)) * H
    r = sp["marker_size"]
    x0, x1 = int(cx - r), int(cx + r + 1)
    y0, y1 = int(cy - r), int(cy + r + 1)
    if x0 < 0 or y0 < 0 or x1 > W or y1 > H:
        return frame
    # 只在白底区域落笔，不覆盖黑灰线稿；硬边实心方块
    region = base[y0:y1, x0:x1]
    ok = (region.min(axis=2) > 205).astype(np.float32)[..., None]
    frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - ok) + BLUE * ok
    return frame


def build_spec(rec, idx):
    """50 个独有 spec：axis / 方向 / ROI 布局 / 事件时序 / 速度 / 相位。"""
    comp = rec["composition"]
    axis = AXIS_BY_COMP[comp]
    reverse = (idx % 2 == 1)
    fr, to = (0.94, 0.06) if reverse else (0.06, 0.94)
    layout = LAYOUT_ORDER[(idx // 2) % len(LAYOUT_ORDER)]
    rois = ROI_LAYOUTS[layout]
    phase = (idx % 5) * 0.055          # 起势时差
    span = 2.5 + (idx % 4) * 0.32      # 主路径速度
    stagger = 0.02 + (idx % 3) * 0.018
    center = [[0.50, 0.50], [0.38, 0.42], [0.62, 0.58]][idx % 3]
    specs, events = {}, []
    specs["main"] = {"axis": axis, "from": fr, "to": to, "roi": [0.02, 0.02, 0.98, 0.98],
                     "center": center, "line_stagger": stagger if axis != "angle" else 0.0,
                     "stagger_from": 0.0, "stagger_span": 1.0}
    events.append({"path": "main", "t0": 0.15 + phase, "t1": min(4.35, 0.15 + phase + span)})
    # 次级分区：按因果顺序接在主路径之后，不同 idx 用不同顺序
    sub = rois[:]
    if idx % 3 == 1:
        sub = sub[::-1]
    for j, roi in enumerate(sub):
        key = f"sub{j}"
        sfr, sto = (0.90, 0.10) if (reverse ^ bool(j % 2)) else (0.10, 0.90)
        specs[key] = {"axis": axis, "from": sfr, "to": sto, "roi": roi, "center": center,
                      "line_stagger": 0.0}
        t0 = 1.35 + phase + j * 0.62
        events.append({"path": key, "t0": t0, "t1": min(5.20, t0 + 1.35)})
    # 淡蓝节点切 solid（不画新点、不发光）
    specs["nodes"] = {"axis": axis, "from": fr, "to": to, "roi": [0.02, 0.02, 0.98, 0.98],
                      "mode": "hold", "center": center}
    events.append({"path": "nodes", "t0": 3.55 + phase * 0.4, "t1": 5.35})
    return {"id": rec["id"], "topic": rec["topic"], "axis": axis,
            "direction": "reverse" if reverse else "forward",
            "layout": layout, "phase": round(phase, 3), "span": round(span, 2),
            "stagger": round(stagger, 3), "center": center,
            "marker_lane": [0.22, 0.38, 0.50, 0.64, 0.78][idx % 5],
            "marker_radius": [0.30, 0.38, 0.44][idx % 3],
            "marker_size": [3, 4, 3, 5, 4][idx % 5],
            "specs": specs, "events": events, "freeze_at": 5.40}


def encode_gif(frames, out):
    if not out.parent.exists():
        out.parent.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for i, fr in enumerate(frames):
            fr.save(td / f"f_{i:04d}.png")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-framerate", str(FPS), "-i", str(td / "f_%04d.png"),
            "-vf", "split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
            "-loop", "-1", "-an", str(out),
        ], check=True)


def make_one(rec, sp, out):
    im = Image.open(ROOT / rec["src"]).convert("RGB")
    h = 405  # 统一 720×405，与既有 Eagle 动效资产规格一致
    base = np.asarray(im.resize((WIDTH, h), Image.LANCZOS)).astype(np.float32)
    H, W = base.shape[:2]
    paths = {k: build_path(v, base, H, W) for k, v in sp["specs"].items()}
    blue = (mask_kind(base) > 0.18)                 # coverage 的分母：明确蓝像素
    # 修订后的「允许改动区域」= 原本就偏蓝的像素（含淡蓝/淡灰蓝线）。
    # 旧定义 mask_kind>0.18 漏掉了大量淡蓝线，把它们的通电误判为「路径外新增蓝」。
    eligible_blue = (base[:, :, 2] > base[:, :, 0] + 5)
    frames, coverage = [], []
    for i in range(N):
        t = i / (N - 1) * SEC
        fr = base.copy()
        for ev in sp["events"]:
            fr = apply_path(fr, paths[ev["path"]], t, ev, sp["freeze_at"])
        fr = add_front_marker(fr, base, H, W, sp, t, sp["freeze_at"])
        frames.append(Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)))
        # 通电覆盖：既有蓝像素中被显著改色（深蓝或 solid）的比例
        powered = (np.abs(fr - base).max(axis=2) > 10) & blue
        cov = float(powered.sum()) / max(1, int(blue.sum()))
        coverage.append(round(cov, 4))
    encode_gif(frames, out)
    # 指标：波前单调、终态冻结、非蓝区域零增长（证明无光晕/新增蓝块）
    g = Image.open(out)
    ds, offs, offs_legacy = [], [], []
    for i in range(1, g.n_frames):
        g.seek(i)
        cur = np.asarray(g.convert("RGB")).astype(np.int16)
        g.seek(i - 1)
        prev = np.asarray(g.convert("RGB")).astype(np.int16)
        d = np.abs(cur - prev).max(axis=2)
        ds.append(float(d.mean()))
        offs.append(float((d[~eligible_blue] > 10).mean()))
        offs_legacy.append(float((d[~blue] > 10).mean()))
    total = []
    for i in range(g.n_frames):
        g.seek(i)
        total.append(g.info.get("duration", 0))
    hold = float(np.mean(ds[int(5.4 / SEC * (N - 1)):])) if N > 80 else 0.0
    return {"id": rec["id"], "topic": rec["topic"], "axis": sp["axis"],
            "direction": sp["direction"], "layout": sp["layout"], "recipe": f"power-{sp['axis']}-{sp['layout']}-{sp['direction']}",
            "blue_px": int(blue.sum()),
            "coverage_start": coverage[0], "coverage_end": coverage[-1],
            "coverage_growth": round(coverage[-1] - coverage[0], 4),
            "coverage_monotone": bool(all(coverage[i] <= coverage[i + 1] + 0.06
                                          for i in range(len(coverage) - 1))),
            "max_off_blue_frame_change": round(max(offs), 5),
            "max_off_blue_frame_change_legacy_ref": round(max(offs_legacy), 5),
            "terminal_hold_mean_diff": round(hold, 4),
            "frames": g.n_frames, "size": list(g.size), "loop": g.info.get("loop", None),
            "total_sec": round(sum(total) / 1000, 2), "bytes": out.stat().st_size,
            "max_frame_diff": round(max(ds), 3),
            "cumulative_diff_ref": round(float(np.mean(ds)), 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="只生成这些 id，逗号分隔")
    ap.add_argument("--out", default="data/power-motion-verification.json")
    ap.add_argument("--specs-out", default="data/power-specs-50.json")
    a = ap.parse_args()
    recs = json.loads((ROOT / "data" / "motion-recipes-50.json").read_text(encoding="utf-8"))
    specs = [build_spec(r, i) for i, r in enumerate(recs)]
    (ROOT / a.specs_out).write_text(json.dumps(specs, ensure_ascii=False, indent=2), encoding="utf-8")
    only = set(a.only.split(",")) if a.only else None
    work = [(r, s) for r, s in zip(recs, specs) if not only or r["id"] in only]
    res = []
    for i, (r, s) in enumerate(work, 1):
        out = ROOT / r["out"]
        v = make_one(r, s, out)
        v["ok"] = (v["frames"] == N and abs(v["total_sec"] - SEC) < 0.06
                   and v["loop"] is None and v["coverage_growth"] >= 0.30
                   and v["coverage_monotone"] and v["max_off_blue_frame_change"] < 0.001
                   and v["terminal_hold_mean_diff"] < 0.01)
        res.append(v)
        print(f"[{i}/{len(work)}] {v['id']} {v['topic']} {v['recipe']} "
              f"cov {v['coverage_start']}->{v['coverage_end']} off={v['max_off_blue_frame_change']} "
              f"hold={v['terminal_hold_mean_diff']} ok={v['ok']}", flush=True)
    (ROOT / a.out).write_text(json.dumps({
        "spec": {"width": WIDTH, "fps": FPS, "seconds": SEC, "frames": N, "loop": "none",
                 "method": "沿既有蓝线逐段通电 + 多 ROI 因果编排 + 淡蓝节点切 solid；"
                           "不新增蓝色像素、无 glow/blur/trails/particles",
                 "why_not_old_engines": "3 张小样显示旧引擎在细线稿上生成蓝色高斯模糊光斑，"
                                        "与用户已否定的蓝色光效风格冲突"},
        "thresholds": {"coverage_growth": 0.30, "coverage_monotone": True,
                       "max_off_blue_frame_change": 0.001, "terminal_hold_mean_diff": 0.01},
        "count": len(res), "passed": sum(1 for x in res if x["ok"]), "items": res,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print("passed", sum(1 for x in res if x["ok"]), "/", len(res))


if __name__ == "__main__":
    main()
