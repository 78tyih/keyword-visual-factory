#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_independence.py — 不靠肉眼说"不一样"：量化动作可见度 + 变化热力图两两相关。

指标：
- mean_frame_diff：相邻帧 RGB 平均绝对差。仅作参考，不作阈值。
  理由：v3.5 的 0.845–0.883 是「全宽竖线扫描头」每帧平移 11px 制造的瞬时速度；
  v3.6 刻意取消统一模板，改成 10 种几何（累积生长 / 离散接力 / 闭环周游），
  它们的瞬时速度天然更低，但动作幅度与位移并不弱。用它当阈值会逼着所有图回到同一种线条。
- cumulative_mean：每帧相对首帧的平均绝对差的均值 —— 动作持续改变了多少画面（幅度）
- max_frame_diff：最大相邻帧差 —— 至少出现过一次明显变化（瞬时可读性）
- motion_spread：任意帧相对首帧 max 通道差 >10 的像素占比 —— 动作波及的画面范围
- first_last_ratio：首尾帧 max 通道差 >10 的像素占比（终态明显不同于起始）
- heatmap：平均逐帧差，降采样 48×28 后归一化，即"动作发生在哪里"
- pairwise_corr：任意两张 heatmap 的 Pearson 相关。高相关 = 同一套模板套不同图

阈值（任一不满足即失败）：
  cumulative_mean >= 0.80   max_frame_diff >= 0.08
  motion_spread >= 0.02     first_last_ratio >= 0.009
  pairwise_corr < 0.90      loop 扩展不存在

用法：
  python3 scripts/verify_independence.py charts/motion/manifest.json --only 01,05,06
  python3 scripts/verify_independence.py charts/motion/manifest.json \
      --out charts/motion/independence-report.json
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HM_W, HM_H = 48, 28


def metrics(path):
    im = Image.open(path)
    im.seek(0)
    first = np.array(im.convert("RGB")).astype(np.int16)
    prev = first
    diffs = []
    cumulative = []
    acc = np.zeros(first.shape[:2], np.float64)
    changed = np.zeros(first.shape[:2], bool)
    for i in range(1, im.n_frames):
        im.seek(i)
        cur = np.array(im.convert("RGB")).astype(np.int16)
        d = np.abs(cur - prev)
        diffs.append(float(d.mean()))
        cumulative.append(float(np.abs(cur - first).mean()))
        acc += d.max(axis=2)
        changed |= (np.abs(cur - first).max(axis=2) > 10)
        prev = cur
    last = prev
    fl = np.abs(first - last).max(axis=2)
    # 先 clip 再转 uint8：直接 astype 会在 >255 处回绕，导致热力图数值失真
    avg_full = acc / max(1, im.n_frames - 1)
    small = np.array(Image.fromarray(np.clip(avg_full, 0, 255).astype(np.uint8))
                     .resize((HM_W, HM_H), Image.BILINEAR)).astype(np.float64)
    norm = small - small.mean()
    return {
        "file": str(Path(path).relative_to(ROOT)) if Path(path).is_relative_to(ROOT) else str(path),
        "frames": im.n_frames,
        "mean_frame_diff_ref": round(float(np.mean(diffs)), 3),
        "cumulative_mean": round(float(np.mean(cumulative)), 3),
        "max_frame_diff": round(float(np.max(diffs)), 3),
        "motion_spread": round(float(changed.mean()), 4),
        "first_last_ratio": round(float((fl > 10).mean()), 4),
        "heatmap_norm": norm,
        "heatmap_raw_sum": round(float(small.sum()), 1),
        "loop": im.info.get("loop", None),
        "bytes": Path(path).stat().st_size,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--only", help="只验这些 id，逗号分隔")
    ap.add_argument("--out", help="归档 JSON 路径")
    ap.add_argument("--corr-threshold", type=float, default=0.90)
    ap.add_argument("--cum-threshold", type=float, default=0.80)
    ap.add_argument("--max-threshold", type=float, default=0.08)
    ap.add_argument("--spread-threshold", type=float, default=0.02)
    ap.add_argument("--fl-threshold", type=float, default=0.009)
    a = ap.parse_args()

    items = json.loads((ROOT / a.manifest).read_text(encoding="utf-8"))
    only = set(a.only.split(",")) if a.only else None
    items = [x for x in items if not only or x.get("id") in only]
    res = []
    for it in items:
        p = ROOT / it["out"]
        if not p.exists():
            raise SystemExit(f"缺文件: {p}")
        res.append({"id": it["id"], "recipe": it.get("recipe"),
                    "engine": it.get("engine"), **metrics(p)})

    pairs = []
    for i in range(len(res)):
        for j in range(i + 1, len(res)):
            x, y = res[i]["heatmap_norm"].ravel(), res[j]["heatmap_norm"].ravel()
            den = np.linalg.norm(x) * np.linalg.norm(y)
            c = float(x @ y / den) if den > 0 else 0.0
            pairs.append({"a": res[i]["id"], "b": res[j]["id"], "corr": round(c, 3)})

    for r in res:
        r["ok"] = (r["cumulative_mean"] >= a.cum_threshold
                   and r["max_frame_diff"] >= a.max_threshold
                   and r["motion_spread"] >= a.spread_threshold
                   and r["first_last_ratio"] >= a.fl_threshold
                   and r["loop"] is None)
        r.pop("heatmap_norm")
    worst = max(pairs, key=lambda x: x["corr"]) if pairs else None
    mean_corr = round(float(np.mean([p["corr"] for p in pairs])), 3) if pairs else None
    independent = all(p["corr"] < a.corr_threshold for p in pairs)
    report = {
        "thresholds": {"cumulative_mean": a.cum_threshold, "max_frame_diff": a.max_threshold,
                       "motion_spread": a.spread_threshold, "fl": a.fl_threshold,
                       "corr": a.corr_threshold},
        "baseline_note": "mean_frame_diff_ref 仅作参考；v3.5 全宽扫描线基线 0.845-0.883，"
                         "v3.6 取消统一模板后改用累积幅度/瞬时峰值/变化范围三项判据",
        "items": res, "pairs": pairs,
        "max_corr_pair": worst, "mean_corr": mean_corr,
        "all_motion_ok": all(r["ok"] for r in res),
        "independent": independent,
        "ok": all(r["ok"] for r in res) and independent,
    }
    for r in res:
        print(json.dumps(r, ensure_ascii=False))
    print(json.dumps({"pairs": len(pairs), "max_corr_pair": worst,
                      "mean_corr": mean_corr, "independent": independent,
                      "ok": report["ok"]}, ensure_ascii=False))
    if a.out:
        (ROOT / a.out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                 encoding="utf-8")
        print("归档:", a.out)
    if not report["ok"]:
        raise SystemExit("独立性/可见度验收失败")


if __name__ == "__main__":
    main()
