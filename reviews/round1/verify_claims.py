#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""实测 Kimi Q0 的三条可证伪论断，再决定采纳与否。

C1 多 ROI 只是时间编排不是因果编排 → 依赖消融：强制 main 失败，看 sub 是否照常完成
C2 验收图呈现方式会放大问题 → 降采样对照：720×405 / 288×162 / 网格单元 240×135
C3 除标记外几乎全是 recolor_only → 变化三分类：recolor / shape_state_change / rigid_motion
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
RAY = ROOT / "reviews" / "round1"
from make_power_motion import (  # noqa: E402
    build_path, apply_path, BLUE, mask_kind, WIDTH, FPS, SEC,
)


def load_specs():
    return {x["id"]: x for x in json.loads(
        (ROOT / "data" / "power-specs-50.json").read_text(encoding="utf-8"))}


def base_of(rec):
    im = Image.open(ROOT / rec["src"]).convert("RGB").resize((WIDTH, 405), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)


def frames_of(rec, sp, drop_main_final=False, n=90):
    """复用原合成器重放帧；drop_main_final=True 即 Kimi 说的『禁用 main 最终状态』消融。"""
    base = base_of(rec)
    H, W = base.shape[:2]
    paths = {k: build_path(v, base, H, W) for k, v in sp["specs"].items()}
    out = []
    for i in range(n):
        t = i / (n - 1) * SEC
        fr = base.copy()
        for ev in sp["events"]:
            if drop_main_final and ev["path"] == "main":
                # 只保留时间占位：把 main 的最终通电态压回到 15% 强度
                fr = apply_path(fr, paths["main"], t, ev, sp["freeze_at"])
                fr = base + (fr - base) * 0.15
                continue
            fr = apply_path(fr, paths[ev["path"]], t, ev, sp["freeze_at"])
        out.append(np.clip(fr, 0, 255).astype(np.uint8))
    return base, np.stack(out)


def roi_change(frames, base, roi, first_i=0, last_i=89):
    H, W = base.shape[:2]
    x0, y0, x1, y1 = roi
    sl = (slice(int(y0 * H), int(y1 * H)), slice(int(x0 * W), int(x1 * W)))
    d = np.abs(frames[last_i].astype(np.int16)[sl] - frames[first_i].astype(np.int16)[sl]).max(axis=2)
    return float((d > 10).mean())


def c1_ablation(rec, sp):
    """sub 是否依赖 main 的最终状态：比较正常 / 消融下 sub ROI 的完成度。"""
    base, normal = frames_of(rec, sp)
    _, ablated = frames_of(rec, sp, drop_main_final=True)
    subs = [ev for ev in sp["events"] if ev["path"].startswith("sub")]
    rows = []
    for ev in subs:
        roi = sp["specs"][ev["path"]]["roi"]
        a = roi_change(normal, base, roi)
        b = roi_change(ablated, base, roi)
        rows.append({"path": ev["path"], "roi": roi,
                     "normal_change": round(a, 4), "ablated_change": round(b, 4),
                     "retained_ratio": round(b / a, 3) if a > 0 else None})
    retained = np.mean([r["retained_ratio"] for r in rows if r["retained_ratio"] is not None])
    return {"sub_events": rows, "mean_retained_ratio": round(float(retained), 3),
            "causal": bool(retained < 0.5),
            "interpretation": "retained≈1 说明 sub 只按钟表触发，不依赖 main 的最终状态"}


def c2_downsample(rec, sp):
    """Kimi：单张可测、网格中不可测 = 呈现问题；单张也只有标记动 = 设计问题。"""
    base, frames = frames_of(rec, sp)
    out = {}
    for label, size in [("原生 720x405", (720, 405)), ("288x162", (288, 162)),
                        ("网格单元 240x135", (240, 135))]:
        vals = []
        for i in (0, 15, 30, 45, 60, 75, 89):
            a = np.asarray(Image.fromarray(frames[0]).resize(size, Image.LANCZOS)).astype(np.int16)
            b = np.asarray(Image.fromarray(frames[i]).resize(size, Image.LANCZOS)).astype(np.int16)
            vals.append(float((np.abs(a - b).max(axis=2) > 10).mean()))
        out[label] = {"per_beat_changed_ratio": [round(v, 4) for v in vals],
                      "max": round(max(vals), 4)}
    return out


def c3_change_types(rec, sp):
    """三分类：recolor_only / shape_state_change / rigid_motion 的像素占比。"""
    base, frames = frames_of(rec, sp)
    first, last = frames[0].astype(np.int16), frames[-1].astype(np.int16)
    blue_first = mask_kind(base) > 0.18
    r0, g0, b0 = first[:, :, 0], first[:, :, 1], first[:, :, 2]
    r1, g1, b1 = last[:, :, 0], last[:, :, 1], last[:, :, 2]
    is_blue0 = (b0 > r0 + 22) & (b0 > g0 + 8)
    is_blue1 = (b1 > r1 + 22) & (b1 > g1 + 8)
    d = np.abs(last - first).max(axis=2) > 10
    # 形状态变化：蓝色占据集合发生变化（含减少/新增/连通关系变化）
    shape = d & (is_blue0 != is_blue1)
    # recolor_only：蓝色像素仍在，只是明暗/饱和度变了
    recolor = d & is_blue0 & is_blue1 & ~shape
    # rigid_motion：黑灰线稿发生位移（本项目里应恒为 0）
    dark0 = first.min(axis=2) < 130
    dark1 = last.min(axis=2) < 130
    rigid = dark0 != dark1
    n = d.size
    return {"changed_px": int(d.sum()),
            "recolor_only_ratio": round(float(recolor.sum()) / n, 5),
            "shape_state_change_ratio": round(float(shape.sum()) / n, 5),
            "rigid_motion_ratio": round(float(rigid.sum()) / n, 5),
            "recolor_share_of_change": round(float(recolor.sum()) / max(1, int(d.sum())), 3),
            "blue_first_ratio": round(float(blue_first.mean()), 5)}


def main():
    recs = {x["id"]: x for x in json.loads(
        (ROOT / "data" / "motion-recipes-50.json").read_text(encoding="utf-8"))}
    specs = load_specs()
    ids = ["01", "21", "50"]
    result = {"method": "复用原合成器重放帧 + 消融 / 降采样 / 变化三分类；只测 3 张代表图",
              "items": {}}
    for i in ids:
        result["items"][i] = {"c1_ablation": c1_ablation(recs[i], specs[i]),
                              "c2_downsample": c2_downsample(recs[i], specs[i]),
                              "c3_change_types": c3_change_types(recs[i], specs[i])}
    ra = [result["items"][i]["c1_ablation"]["mean_retained_ratio"] for i in ids]
    rs = [result["items"][i]["c3_change_types"]["recolor_share_of_change"] for i in ids]
    grid = [result["items"][i]["c2_downsample"]["网格单元 240x135"]["max"] for i in ids]
    native = [result["items"][i]["c2_downsample"]["原生 720x405"]["max"] for i in ids]
    result["verdict"] = {
        "C1_因果编排": {"mean_retained_ratio": round(float(np.mean(ra)), 3),
                    "supported": bool(np.mean(ra) > 0.5)},
        "C2_呈现放大": {"native_max": round(float(np.mean(native)), 4),
                    "grid_max": round(float(np.mean(grid)), 4),
                    "supported": bool(np.mean(grid) < np.mean(native))},
        "C3_recolor主导": {"mean_recolor_share": round(float(np.mean(rs)), 3),
                        "supported": bool(np.mean(rs) > 0.5)},
    }
    (RAY / "claim-tests.json").write_text(json.dumps(result, ensure_ascii=False, indent=2),
                                          encoding="utf-8")
    print(json.dumps(result["verdict"], ensure_ascii=False, indent=2))
    for i in ids:
        a = result["items"][i]
        print(i, "retained", a["c1_ablation"]["mean_retained_ratio"],
              "recolor_share", a["c3_change_types"]["recolor_share_of_change"],
              "native/grid", a["c2_downsample"]["原生 720x405"]["max"],
              a["c2_downsample"]["网格单元 240x135"]["max"])


if __name__ == "__main__":
    main()
