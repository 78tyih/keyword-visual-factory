#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 50 张静态视觉编排成 50 条互不相同、且贴合构图的代码动效 recipe。

原则（沿用 china-compute-atlas v3.6 的逐图独立约束）：
- 一张图 = 一个 engine + 一组独有参数；禁止统一扫描线模板。
- engine 按构图类型软匹配，避免把竖向注入套到水平链上。
- 10 个 engine × 5 组参数变体 = 50 个唯一 (engine, variant) 组合。
- 变化热力图两两相关由 verify_independence.py 独立量化，不靠肉眼说"不一样"。
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# 8 种构图语法 → 几何上合适的引擎候选
COMP_ENGINES = {
    1: ["lane_particles", "segment_relay", "band_draw"],
    2: ["radial_wave", "concentric_rings", "bezier_relay"],
    3: ["three_column_cascade", "band_draw", "card_level_fill"],
    4: ["column_injection", "card_level_fill", "segment_relay"],
    5: ["band_draw", "three_column_cascade", "lane_particles"],
    6: ["concentric_rings", "closed_loop_relay", "radial_wave"],
    7: ["bezier_relay", "segment_relay", "column_injection"],
    8: ["bezier_relay", "closed_loop_relay", "radial_wave"],
}

# 每个 engine 5 组显著不同的参数（数量、延迟、位置、半径、相位）
V = {
    "lane_particles": [
        {"lanes": 7, "phases": [0.0, 0.16, 0.31], "dot_r": 8, "converge_at": [0.86, 0.44]},
        {"lanes": 11, "phases": [0.0, 0.09, 0.19], "dot_r": 7, "converge_at": [0.14, 0.60]},
        {"lanes": 5, "phases": [0.0, 0.22, 0.44], "dot_r": 11, "converge_at": [0.50, 0.24]},
        {"lanes": 9, "phases": [0.0, 0.05, 0.10], "dot_r": 6, "converge_at": [0.90, 0.78]},
        {"lanes": 13, "phases": [0.0, 0.20, 0.38], "dot_r": 9, "converge_at": [0.20, 0.22]},
    ],
    "bezier_relay": [
        {"arcs": 4, "stagger": 0.18, "dot_r": 8, "globe": [0.82, 0.68], "ring_max_r": 0.12},
        {"arcs": 6, "stagger": 0.11, "dot_r": 7, "globe": [0.18, 0.34], "ring_max_r": 0.16},
        {"arcs": 3, "stagger": 0.26, "dot_r": 11, "globe": [0.50, 0.78], "ring_max_r": 0.09},
        {"arcs": 7, "stagger": 0.08, "dot_r": 6, "globe": [0.70, 0.24], "ring_max_r": 0.18},
        {"arcs": 5, "stagger": 0.22, "dot_r": 9, "globe": [0.32, 0.55], "ring_max_r": 0.13},
    ],
    "segment_relay": [
        {"segments": 6, "icons": 7, "icon_origin": [0.74, 0.40]},
        {"segments": 9, "icons": 10, "icon_origin": [0.20, 0.62]},
        {"segments": 4, "icons": 5, "icon_origin": [0.52, 0.24]},
        {"segments": 8, "icons": 12, "icon_origin": [0.86, 0.74]},
        {"segments": 7, "icons": 8, "icon_origin": [0.38, 0.52]},
    ],
    "radial_wave": [
        {"center_top": [0.50, 0.30], "center_bottom": [0.54, 0.76], "lower_delay": 0.28, "wave_width": 0.09},
        {"center_top": [0.28, 0.42], "center_bottom": [0.76, 0.58], "lower_delay": 0.12, "wave_width": 0.06},
        {"center_top": [0.70, 0.22], "center_bottom": [0.30, 0.80], "lower_delay": 0.38, "wave_width": 0.13},
        {"center_top": [0.50, 0.50], "center_bottom": [0.50, 0.50], "lower_delay": 0.20, "wave_width": 0.05},
        {"center_top": [0.18, 0.70], "center_bottom": [0.84, 0.28], "lower_delay": 0.44, "wave_width": 0.11},
    ],
    "column_injection": [
        {"pipes": 6, "stagger": 0.10, "indicators": 8},
        {"pipes": 9, "stagger": 0.06, "indicators": 12},
        {"pipes": 4, "stagger": 0.20, "indicators": 6},
        {"pipes": 11, "stagger": 0.05, "indicators": 10},
        {"pipes": 7, "stagger": 0.15, "indicators": 14},
    ],
    "concentric_rings": [
        {"center": [0.50, 0.50], "rings": 3, "ring_delay": 0.22, "card_corners": 6},
        {"center": [0.32, 0.44], "rings": 5, "ring_delay": 0.12, "card_corners": 9},
        {"center": [0.68, 0.60], "rings": 2, "ring_delay": 0.36, "card_corners": 4},
        {"center": [0.50, 0.28], "rings": 6, "ring_delay": 0.09, "card_corners": 12},
        {"center": [0.44, 0.72], "rings": 4, "ring_delay": 0.28, "card_corners": 7},
    ],
    "band_draw": [
        {"bands": 4, "band_delay": 0.16, "donut_center": [0.68, 0.83], "donut_r": 0.042},
        {"bands": 7, "band_delay": 0.09, "donut_center": [0.22, 0.20], "donut_r": 0.030},
        {"bands": 3, "band_delay": 0.26, "donut_center": [0.50, 0.50], "donut_r": 0.055},
        {"bands": 9, "band_delay": 0.07, "donut_center": [0.84, 0.72], "donut_r": 0.026},
        {"bands": 5, "band_delay": 0.19, "donut_center": [0.34, 0.86], "donut_r": 0.048},
    ],
    "three_column_cascade": [
        {"columns": [[0.13, 0.36], [0.40, 0.63], [0.67, 0.90]], "delays": [0.0, 0.20, 0.40]},
        {"columns": [[0.10, 0.30], [0.36, 0.56], [0.62, 0.82]], "delays": [0.40, 0.20, 0.0]},
        {"columns": [[0.18, 0.44], [0.48, 0.72], [0.76, 0.94]], "delays": [0.12, 0.0, 0.30]},
        {"columns": [[0.08, 0.40], [0.42, 0.70], [0.72, 0.96]], "delays": [0.0, 0.34, 0.16]},
        {"columns": [[0.22, 0.38], [0.42, 0.58], [0.62, 0.78]], "delays": [0.28, 0.08, 0.44]},
    ],
    "card_level_fill": [
        {"cards": 6, "card_top": 0.36, "card_bottom": 0.71, "card_x": [0.12, 0.89], "stagger": 0.11},
        {"cards": 9, "card_top": 0.28, "card_bottom": 0.80, "card_x": [0.08, 0.92], "stagger": 0.07},
        {"cards": 4, "card_top": 0.42, "card_bottom": 0.64, "card_x": [0.22, 0.78], "stagger": 0.20},
        {"cards": 7, "card_top": 0.22, "card_bottom": 0.86, "card_x": [0.16, 0.84], "stagger": 0.14},
        {"cards": 5, "card_top": 0.48, "card_bottom": 0.76, "card_x": [0.30, 0.94], "stagger": 0.24},
    ],
    "closed_loop_relay": [
        {"loop_box": [0.07, 0.12, 0.93, 0.90], "corner_r": 0.07, "gear": [0.50, 0.49],
         "arrows": [[0.36, 0.50], [0.65, 0.50]]},
        {"loop_box": [0.16, 0.20, 0.84, 0.80], "corner_r": 0.12, "gear": [0.36, 0.42],
         "arrows": [[0.24, 0.62], [0.74, 0.38]]},
        {"loop_box": [0.04, 0.06, 0.96, 0.94], "corner_r": 0.04, "gear": [0.64, 0.58],
         "arrows": [[0.50, 0.20], [0.50, 0.80]]},
        {"loop_box": [0.22, 0.14, 0.78, 0.86], "corner_r": 0.16, "gear": [0.50, 0.30],
         "arrows": [[0.30, 0.72], [0.70, 0.28]]},
        {"loop_box": [0.10, 0.24, 0.90, 0.76], "corner_r": 0.09, "gear": [0.28, 0.66],
         "arrows": [[0.44, 0.44], [0.56, 0.56]]},
    ],
}

ACTION = {
    "lane_particles": "多条平行通道上的蓝色节点沿既定路线接力汇聚",
    "bezier_relay": "弧线路径上逐条发出蓝色信标并在终点触发环形响应",
    "segment_relay": "横向分段逐段通电，图标按段序依次点亮",
    "radial_wave": "以画面节点为源的上下两组径向波前扩散",
    "column_injection": "竖向管路按错位时差逐根注入并推高指示器",
    "concentric_rings": "同心环按延迟依次扩张并联动四周卡片角标",
    "band_draw": "水平条带从上到下逐段描绘，末端触发圆环读数",
    "three_column_cascade": "三列分区按不同延迟级联填充",
    "card_level_fill": "并排卡片内的液位按 staggering 逐格抬升",
    "closed_loop_relay": "闭环周游的蓝色信标经过齿轮与箭头节点",
}


def main():
    items = json.loads((DATA / "topics-50.json").read_text(encoding="utf-8"))["items"]
    seen, seq, used = Counter(), defaultdict(int), set()
    out = []
    for it in items:
        comp = it["composition"]
        cands = COMP_ENGINES[comp]
        k = seq[comp]
        seq[comp] += 1
        pref_engine = cands[k % len(cands)]
        base_v = (k // len(cands)) % 5 + 1
        # 保证 (engine, variant) 全批唯一：有限候选表，先近后远，必然在 50 组内终止
        order = []
        for dv in range(5):
            vv = (base_v - 1 + dv) % 5 + 1
            for ee in [pref_engine] + [e for e in cands if e != pref_engine]:
                order.append((ee, vv))
        for dv in range(5):
            vv = (base_v - 1 + dv) % 5 + 1
            for ee in V:
                order.append((ee, vv))
        engine, v = next(c for c in order if c not in used)
        used.add((engine, v))
        seen[engine] += 1
        name = f"{it['id']}{it['topic']}"
        out.append({
            "id": it["id"], "topic": it["topic"], "en": it["en"], "family": it["family"],
            "composition": comp,
            "src": f"charts/{name}.png",
            "out": f"motion/{name}.gif",
            "recipe": f"{engine}-v{v}",
            "engine": engine, "variant": v,
            "action": ACTION[engine],
            "params": V[engine][v - 1],
        })
    assert len(out) == 50 and len(used) == 50, (len(out), len(used))
    (DATA / "motion-recipes-50.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    # verify_independence.py 用的清单格式
    (DATA / "motion-manifest-50.json").write_text(
        json.dumps([{"id": x["id"], "out": x["out"], "recipe": x["recipe"],
                     "engine": x["engine"]} for x in out], ensure_ascii=False, indent=2),
        encoding="utf-8")
    print("recipes", len(out), "unique combos", len(used))
    print("engine distribution", dict(sorted(seen.items())))
    print("composition distribution", dict(sorted(Counter(x["composition"] for x in out).items())))


if __name__ == "__main__":
    main()
