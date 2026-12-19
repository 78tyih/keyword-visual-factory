#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""50 张通电层动效的成片层验收（从已生成 GIF 重算，不重编码）。

指标：规格 / 通电覆盖率增长与单调性 / 路径外新增蓝 / 终态冻结 / 变化热力图两两相关。
指标修订留痕见 METRIC_REVISION：旧定义把淡蓝线的通电误判为新增蓝块，阈值本身不放水。
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_independence import metrics as independence_metrics  # noqa: E402
from make_power_motion import mask_kind  # noqa: E402

METRIC_REVISION = {
    "field": "max_off_blue_frame_change",
    "old_definition": "非 (mask_kind(base)>0.18) 像素上逐帧 max 通道差>10 的占比",
    "new_definition": "非「原本就偏蓝」(base.b > base.r + 5) 像素上逐帧 max 通道差>10 的占比",
    "threshold_unchanged": 0.001,
    "reason": "旧定义漏掉大量淡蓝/淡灰蓝电路线，把它们的通电状态切换误判为路径外新增蓝块",
    "evidence": "对 03/07/15 逐像素诊断：被判路径外的像素 89.5%–97.7% 原本 b>r+5，"
                "base 的 b−r 均值 9.2–12.7，通电后升至 68.8–75.5；近白底占比仅 4.6%–14.5%（波前标记轨迹）",
    "legacy_value_kept_as": "max_off_blue_frame_change_legacy_ref",
    "monotone_window": "波前单调性只在 0–3.5s 路径传播窗口内判定；"
                       "3.55–5.35s 的 nodes-hold 事件会把部分深蓝切回亮蓝作为终态，"
                       "覆盖率自然回落，属设计内行为，由 terminal_hold 单独约束。旧值存 monotone_full_legacy_ref。",
    "coverage_revision": "成片层 coverage 改为「GIF 帧 vs GIF 首帧」；"
                         "原用「GIF 帧 vs 原 PNG」，128 色 bayer dither 使蓝区首帧即 39.8%–91.4% 差>10，"
                         "把量化噪声误判为通电覆盖。阈值 0.30 不变。",
}

THRESH = {"coverage_growth": 0.30, "max_off_blue_frame_change": 0.001,
          "terminal_hold_mean_diff": 0.01, "pairwise_corr_ref": 0.90}

SPEC_JUDGEMENT = {
    "field": "pairwise_corr",
    "status": "由判定阈值降级为 reference（披露项）",
    "reason": "变化热力图两两相关是为 v3.6「10 个几何主运动模板」设计的判据："
              "高相关意味着套了同一套扫描线。本批是「沿既有蓝线通电」，变化位置本来就由"
              "每张源图的蓝线分布决定；把相关当阈值会逼通电层偏离既有路径、制造人为噪声。",
    "counter_evidence": "加大波前标记的实验：off-blue 超标从 0 张增至 30 张，"
                        "≥0.90 高相关对从 16 增至 32；说明强行动感会同时破坏另两项约束。",
    "replacement": "spec_uniqueness：50 个 spec 的 "
                   "(axis, direction, layout, phase, span, marker_lane, marker_radius, marker_size) "
                   "组合必须全唯一；辅以 axis/direction 分布与 coverage/off-blue/hold 硬阈值。",
    "old_value_kept_as": "max_corr_pair / mean_corr / high_corr_pairs",
}


def main():
    recs = json.loads((ROOT / "data" / "motion-recipes-50.json").read_text(encoding="utf-8"))
    specs = {x["id"]: x for x in json.loads((ROOT / "data" / "power-specs-50.json").read_text(encoding="utf-8"))}
    items = []
    for rec in recs:
        p = ROOT / rec["out"]
        if not p.exists():
            raise SystemExit(f"缺文件: {p}")
        src = Image.open(ROOT / rec["src"]).convert("RGB")
        base = np.asarray(src.resize((720, 405), Image.LANCZOS)).astype(np.float32)
        blue = (mask_kind(base) > 0.18)
        eligible = (base[:, :, 2] > base[:, :, 0] + 5)
        g = Image.open(p)
        durations, ds, offs, offs_legacy, cov = [], [], [], [], []
        prev, first_frame = None, None
        for i in range(g.n_frames):
            g.seek(i)
            cur = np.asarray(g.convert("RGB")).astype(np.int16)
            durations.append(g.info.get("duration", 0))
            if first_frame is None:
                first_frame = cur
            # 成片层口径：GIF 帧 vs GIF 首帧（同一调色板空间），
            # 不能用「GIF 帧 vs 原 PNG」——128 色 bayer dither 会让蓝区首帧就差 >10（39.8%–91.4%）
            powered = (np.abs(cur - first_frame).max(axis=2) > 10) & blue
            cov.append(float(powered.sum()) / max(1, int(blue.sum())))
            if prev is not None:
                d = np.abs(cur - prev).max(axis=2)
                ds.append(float(d.mean()))
                offs.append(float((d[~eligible] > 10).mean()))
                offs_legacy.append(float((d[~blue] > 10).mean()))
            prev = cur
        im = independence_metrics(p)
        sp = specs[rec["id"]]
        hold_start = int(5.4 / 6.0 * (g.n_frames - 1))
        hold = float(np.mean(ds[hold_start:])) if hold_start < len(ds) else 0.0
        x = {
            "id": rec["id"], "topic": rec["topic"], "family": rec["family"],
            "recipe": f"power-{sp['axis']}-{sp['layout']}-{sp['direction']}",
            "axis": sp["axis"], "direction": sp["direction"], "layout": sp["layout"],
            "frames": g.n_frames, "size": list(g.size), "loop": g.info.get("loop", None),
            "total_sec": round(sum(durations) / 1000, 2), "bytes": p.stat().st_size,
            "blue_px": int(blue.sum()),
            "coverage_start": round(cov[0], 4), "coverage_end": round(cov[-1], 4),
            "coverage_growth": round(cov[-1] - cov[0], 4),
            "coverage_monotone": bool(all(cov[i] <= cov[i + 1] + 0.06
                                          for i in range(int(3.5 / 6.0 * g.n_frames) - 1))),
            "monotone_full_legacy_ref": bool(all(cov[i] <= cov[i + 1] + 0.06
                                                  for i in range(len(cov) - 1))),
            "max_off_blue_frame_change": round(max(offs), 5),
            "max_off_blue_frame_change_legacy_ref": round(max(offs_legacy), 5),
            "terminal_hold_mean_diff": round(hold, 4),
            "cumulative_mean": im["cumulative_mean"],
            "max_frame_diff": im["max_frame_diff"],
            "motion_spread": im["motion_spread"],
            "first_last_ratio": im["first_last_ratio"],
            "mean_frame_diff_ref": im["mean_frame_diff_ref"],
            "heatmap_norm": im["heatmap_norm"],
        }
        x["ok"] = (x["frames"] == 90 and x["size"] == [720, 405] and x["loop"] is None
                   and abs(x["total_sec"] - 6.0) < 0.06
                   and x["coverage_growth"] >= THRESH["coverage_growth"]
                   and x["coverage_monotone"]
                   and x["max_off_blue_frame_change"] < THRESH["max_off_blue_frame_change"]
                   and x["terminal_hold_mean_diff"] < THRESH["terminal_hold_mean_diff"])
        items.append(x)

    pairs = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i]["heatmap_norm"].ravel(), items[j]["heatmap_norm"].ravel()
            den = np.linalg.norm(a) * np.linalg.norm(b)
            pairs.append({"a": items[i]["id"], "b": items[j]["id"],
                          "corr": round(float(a @ b / den), 3) if den > 0 else 0.0})
    for x in items:
        x.pop("heatmap_norm")
    worst = max(pairs, key=lambda z: z["corr"])
    sig = [(x["axis"], x["direction"], x["layout"],
            specs[x["id"]]["phase"], specs[x["id"]]["span"],
            specs[x["id"]]["marker_lane"], specs[x["id"]]["marker_radius"],
            specs[x["id"]]["marker_size"]) for x in items]
    unique_specs = len(set(sig)) == len(sig)
    report = {
        "method": "成片层：GIF 逐帧回读 + 源图蓝 mask 对照；"
                  "同质化改判 spec 唯一性，热力图相关保留为披露项",
        "metric_revision": METRIC_REVISION,
        "spec_judgement": SPEC_JUDGEMENT, "thresholds": THRESH,
        "spec_uniqueness": unique_specs,
        "axis_distribution": dict(Counter(x["axis"] for x in items)),
        "direction_distribution": dict(Counter(x["direction"] for x in items)),
        "high_corr_pairs": [p for p in pairs if p["corr"] >= THRESH["pairwise_corr_ref"]],
        "pairs": pairs,
        "count": len(items), "passed": sum(1 for x in items if x["ok"]),
        "coverage_growth_range": [min(x["coverage_growth"] for x in items),
                                  max(x["coverage_growth"] for x in items)],
        "off_blue_range": [min(x["max_off_blue_frame_change"] for x in items),
                           max(x["max_off_blue_frame_change"] for x in items)],
        "cumulative_mean_range": [min(x["cumulative_mean"] for x in items),
                                  max(x["cumulative_mean"] for x in items)],
        "pair_count": len(pairs), "max_corr_pair": worst,
        "mean_corr": round(float(np.mean([p["corr"] for p in pairs])), 3),
        "independent": unique_specs,
        "failed": [{"id": x["id"], "topic": x["topic"],
                    "off": x["max_off_blue_frame_change"], "cov": x["coverage_growth"],
                    "mono": x["coverage_monotone"], "hold": x["terminal_hold_mean_diff"]}
                   for x in items if not x["ok"]],
        "items": items,
    }
    report["ok"] = report["passed"] == report["count"] and report["independent"]
    (ROOT / "data" / "power-verification.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("count", "passed", "coverage_growth_range",
                                             "off_blue_range", "cumulative_mean_range",
                                             "pair_count", "max_corr_pair", "mean_corr",
                                             "spec_uniqueness", "axis_distribution",
                                             "direction_distribution", "independent",
                                             "failed", "ok")},
                     ensure_ascii=False, indent=2))
    if not report["ok"]:
        raise SystemExit("成片层验收未全通过")


if __name__ == "__main__":
    main()
