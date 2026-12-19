#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""量化「只有粒子在动」：画面参与度 / 分区参与数 / 首末态差异，并出零文字图示化诊断图。

关键口径：既有 `coverage_growth` 的分母是「蓝像素」，覆盖率 0.99 也可能只等于全画面 1% 在变。
这里改用全画面分母 + 5×3 分区，直接回答「整幅画面有多少区域按因果顺序参与了动作」。
"""
import json
import statistics
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"
SITE = ROOT / "site"
GW, GH = 5, 3
CELL_ACTIVE = 0.005  # 分区内变化像素占比 >0.5% 才算该区参与


def diagnose(path):
    g = Image.open(path)
    g.seek(0)
    first = np.asarray(g.convert("RGB")).astype(np.int16)
    H, W = first.shape[:2]
    changed = np.zeros((H, W), bool)
    for i in range(1, g.n_frames):
        g.seek(i)
        cur = np.asarray(g.convert("RGB")).astype(np.int16)
        changed |= (np.abs(cur - first).max(axis=2) > 10)
    g.seek(g.n_frames - 1)
    last = np.asarray(g.convert("RGB")).astype(np.int16)
    fl = (np.abs(first - last).max(axis=2) > 10)
    cells = []
    for r in range(GH):
        for c in range(GW):
            y0, y1 = int(r * H / GH), int((r + 1) * H / GH)
            x0, x1 = int(c * W / GW), int((c + 1) * W / GW)
            cells.append(float(changed[y0:y1, x0:x1].mean()))
    active = [c for c in cells if c > CELL_ACTIVE]
    return {"changed_ratio": round(float(changed.mean()), 5),
            "first_last_ratio": round(float(fl.mean()), 5),
            "active_cells": len(active), "cells": [round(c, 4) for c in cells]}


def sheet(items, path, cols=5, cw=240, ch=135):
    """零文字图示：每格 5×3 分区热力，蓝越深表示那块区域动得越多。"""
    rows = (len(items) + cols - 1) // cols
    out = Image.new("RGB", (cols * cw, rows * ch), "#F2F3F5")
    for i, x in enumerate(items):
        arr = np.zeros((ch, cw, 3), np.uint8)
        arr[:] = (255, 255, 255)
        for k, v in enumerate(x["cells"]):
            r, c = divmod(k, GW)
            y0, y1 = int(r * ch / GH), int((r + 1) * ch / GH)
            x0, x1 = int(c * cw / GW), int((c + 1) * cw / GW)
            a = min(1.0, v / 0.08)
            arr[y0:y1, x0:x1] = (round(255 - 176 * a), round(255 - 115 * a),
                                  round(255 - 0 * a))
        tile = Image.fromarray(arr)
        # 细网格线，无文字
        a = np.asarray(tile).copy()
        for r in range(1, GH):
            a[int(r * ch / GH), :] = (226, 230, 236)
        for c in range(1, GW):
            a[:, int(c * cw / GW)] = (226, 230, 236)
        tile = Image.fromarray(a)
        cx, cy = (i % cols) * cw, (i // cols) * ch
        out.paste(tile, (cx, cy))
    out.save(path)


def main():
    recs = json.loads((D / "motion-recipes-50.json").read_text(encoding="utf-8"))
    items = []
    for r in recs:
        x = diagnose(ROOT / r["out"])
        items.append({"id": r["id"], "topic": r["topic"], **x})
    nums = lambda k: [x[k] for x in items]
    report = {
        "method": "全画面分母 + 5×3 分区；分区内任意帧相对首帧 max 通道差>10 的像素占比 >0.005 算参与",
        "why": "既有 coverage_growth 的分母只有蓝像素，0.99 覆盖也可能只等于全画面 1% 在变",
        "count": len(items),
        "changed_ratio": {"min": min(nums("changed_ratio")),
                          "median": statistics.median(nums("changed_ratio")),
                          "max": max(nums("changed_ratio"))},
        "first_last_ratio": {"min": min(nums("first_last_ratio")),
                            "median": statistics.median(nums("first_last_ratio")),
                            "max": max(nums("first_last_ratio"))},
        "active_cells": {"min": min(nums("active_cells")),
                         "median": statistics.median(nums("active_cells")),
                         "max": max(nums("active_cells")),
                         "of": GW * GH},
        "full_frame_participation": sum(1 for x in items if x["active_cells"] >= 12),
        "items": items,
    }
    (D / "current-motion-diagnosis.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    sheet(items, SITE / "当前动效参与度诊断.png")
    print(json.dumps({k: report[k] for k in ("count", "changed_ratio", "first_last_ratio",
                                             "active_cells", "full_frame_participation")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
