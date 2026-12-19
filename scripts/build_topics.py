#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_topics.py — 把 keywords.json 的高频主题编排成 50 张可直接生成的视觉 brief + prompt。

选题规则（写进交付物，不暗箱）：
  1) 跨批次词频前 30；
  2) 用户点名「硬件」方向，从「算力 / 硬件」族补 10 个未入选主题；
  3) 其余按词频补足 10 个，保证量化 / Token / 推特表达覆盖。
画面 brief 逐图写真实物件与蓝色路径语义；8 种构图语法轮转且不与主体重复。

输出：data/topics-50.json
用法：python3 scripts/build_topics.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

COMPOSITIONS_SHORT = [
    "left-to-right three-stage chain with a horizontal blue conduit",
    "central hub with radial spokes to a ring of small nodes",
    "two mirrored panels split by one fine horizontal rule",
    "isometric cutaway of a machine hall with vertical blue pipes",
    "seven stacked horizontal layers",
    "three central cards inside one outer dotted loop",
    "wide funnel narrowing into a single exit corridor",
    "scattered nodes joined by dotted arcs",
]

COMPOSITIONS = [
    "left-to-right three-stage chain with a horizontal blue conduit crossing all stages",
    "one central hub with radial spokes feeding a ring of small geometric nodes",
    "two mirrored panels separated by a single fine horizontal rule",
    "isometric cutaway of a machine hall with vertical blue pipes dropping to the floor",
    "seven stacked horizontal layers forming a value chain",
    "three central cards inside one outer dotted loop",
    "a wide funnel narrowing into a single exit corridor",
    "a scattered constellation of nodes joined by dotted arcs",
]

# topic: (English gloss, 主体物件, 蓝色路径语义, 构图序号)
ART = {
    "价差": ("price spread", "two nearly identical order-book towers with a measured gap between them and a caliper-like bracket", "blue lines marking the gap and carrying value from the lower tower to the higher", 1),
    "资金费率": ("funding rate", "a periodic dial, a stack of time slices and two opposing account trays", "blue dotted line stepping between time slices, alternating direction at each tick", 5),
    "验货": ("hardware inspection", "a row of server units on a bench, a magnifier frame and a checklist of geometric marks", "blue trace moving along the inspection lane from unit to unit", 1),
    "确权": ("title confirmation", "a document-like card, a seal ring and a ledger of small squares", "blue dotted arc linking the card to its sealed ledger entry", 2),
    "结算": ("settlement", "two ledgers facing each other with a central clearing node", "blue arrows converging into the clearing node and leaving as one solid line", 3),
    "AI吞电": ("AI electricity demand", "a power pylon, a transformer bank and a dense rack of accelerators", "thick blue conduit from the pylon through the transformer into the racks", 4),
    "下注": ("placing a bet", "a hand-sized chip stack, an odds ladder and a single terminal slot", "blue dotted path from the chip stack to the slot", 7),
    "信任资产": ("trust as an asset", "a vault-like box, a stack of reputation tokens and a balance scale", "blue line from repeated small handshake marks into the vault", 2),
    "信息差": ("information asymmetry", "two observation decks at different heights with different sight cones", "blue solid sight line on the higher deck, dotted blocked line on the lower", 3),
    "信息聚合": ("information aggregation", "many small sensor nodes around a central funnel mouth", "blue dotted streams merging into one solid trunk", 7),
    "出金": ("withdrawal", "a wallet chamber, a gate valve and an external account tray", "blue path passing the valve and exiting the frame edge", 1),
    "卖服务": ("selling a service", "a workshop bench, a service module and a queue of small client cards", "blue connector from the module to each client card in sequence", 2),
    "回撤": ("drawdown", "a rising ridge of columns followed by a descending notch and a recovery shelf", "blue line tracing the ridge then dipping into the notch", 5),
    "对冲双腿": ("two-legged hedge", "two symmetrical legs of a mechanical linkage joined at a pivot", "blue arms running down both legs to a shared base node", 3),
    "居间费": ("brokerage fee", "two counterpart cards with a narrow intermediary tile between them", "blue flow splitting at the tile and continuing to both sides", 1),
    "延迟套利": ("latency arbitrage", "two clocks at different positions feeding a single execution gate", "blue short path beating a longer dotted path into the gate", 2),
    "强平": ("forced liquidation", "a tall leverage column, a trigger switch and a collapsed position tray", "blue vertical line hitting the switch then dropping to the tray", 5),
    "托管": ("custody", "a locked cage around a set of asset tiles and a separate key ring", "blue dotted perimeter around the cage with one guarded entry", 6),
    "早一步": ("one step earlier", "a starting line, two offset runners-of-geometry and a finish marker", "blue short lane reaching the marker before the long lane", 7),
    "杠杆": ("leverage", "a long beam on a small fulcrum lifting a heavy block", "blue line along the beam from the fulcrum to the lifted block", 3),
    "现金流": ("cash flow", "a reservoir, a series of valves and an outlet manifold", "blue continuous pipe through the valves into the manifold", 4),
    "策略失效": ("strategy decay", "a once-aligned array of signal columns drifting out of alignment", "blue dashed guide line showing the original alignment", 8),
    "统计偏离": ("statistical deviation", "a dense dot cluster with a bell-shaped envelope and a few outlier marks", "blue envelope curve with dotted lines to the outliers", 8),
    "赔率": ("odds", "a balance of unequal weight stacks and a graduated ratio ladder", "blue beam along the balance arm touching the ladder", 2),
    "跨所价差": ("cross-exchange spread", "two separate exchange pavilions with a corridor between them", "blue bracket spanning the corridor with an arrow in each direction", 3),
    "验货盲区": ("inspection blind spot", "a row of racks with a shaded wedge where no marks appear", "blue inspection trace stopping at the wedge boundary", 4),
    "一致性": ("consistency", "a row of identical slices cut from one cylinder", "blue dotted line threading every slice center", 5),
    "信任": ("trust scale", "a scale with repeated small link marks on one pan", "blue chain of links feeding the heavier pan", 2),
    "女性主义": ("feminism", "two equal-height plinths with a shared horizontal beam", "blue dotted arc bridging the plinths without hierarchy", 3),
    "好奇心": ("curiosity", "a maze of doorways opening toward a bright empty center", "blue dotted path choosing one doorway through the maze", 7),
    "算力即权力": ("compute is power", "a rack silhouette, a control console and a tiered seat of authority", "blue bus line from the racks to the console and up the tiers", 5),
    "决策者": ("decision maker", "a single central chair-node surrounded by many advisory cards", "blue spokes converging on the chair-node", 2),
    "出口管制": ("export control", "a border gate, a stack of crates and a permit frame", "blue dotted route stopping at the permit frame", 1),
    "卡主": ("GPU owner", "a single accelerator card under a spotlight ring with many empty request slots", "blue dotted requests from the slots to the card", 8),
    "批文": ("approval document", "a stamped sheet, a queue of crates and an open gate", "blue dotted approval chain from the sheet to the gate", 6),
    "折旧": ("depreciation", "a row of identical rack outlines fading from solid to faint", "blue descending staircase along the fading racks", 5),
    "熟人价": ("relationship price", "two overlapping social circles with a price tag node in the overlap", "blue short arc through the overlap to the tag", 8),
    "白手套": ("white-glove intermediary", "a gloved hand symbol between a seller tile and a buyer tile", "blue dashed detour around the direct connector", 3),
    "算力交割": ("compute delivery", "a delivery dock, a rack crate and a signed handover tile", "blue conveyor from dock through handover to the crate", 1),
    "算力租客": ("compute tenant", "a large shared rack building with small tenant compartments", "blue bus splitting into each compartment", 4),
    "桥接": ("bridging", "two separated plateaus with a truss span between them", "blue dotted span crossing between the plateaus", 7),
    "钱包": ("wallet", "a folded wallet shell with key slots and a coin tray", "blue dotted arc from a key slot to the coin tray", 2),
    "Gas费": ("gas fee", "a fuel gauge, a queue of transaction tiles and a toll gate", "blue dotted line metering each tile through the gate", 1),
    "交易所热钱包": ("exchange hot wallet", "a large exchange pavilion with a small always-connected wallet chamber", "blue live line between the pavilion and the chamber", 6),
    "保证金": ("margin", "a base deposit block supporting a taller position column", "blue vertical bracket from the block to the column top", 5),
    "模型优势": ("model edge", "two competing model towers with different height signal arrays", "blue dotted line from the taller array to an output node", 3),
    "稳定币": ("stablecoin", "a coin stack held level by a pair of counterweights", "blue horizontal level line across the stack and weights", 3),
    "空投": ("airdrop", "a high release node scattering small tokens toward a field of empty trays", "blue dotted descent arcs into selected trays", 8),
    "质押": ("staking", "a lock chamber with layered deposit tiles and a yield spout", "blue dotted loop from the tiles through the lock to the spout", 6),
    "链上收益": ("on-chain yield", "a ledger column growing rings outward from a base tile", "blue concentric rings expanding from the base", 2),
}

NEG = ("NO readable text, NO letters, NO numbers, NO logos, NO watermarks. "
       "No gradients, neon, glassmorphism, 3D rendering, photographic shading, "
       "decorative background, large colored blocks, invented data points or fake axis labels. "
       "Wide 16:9 landscape. Zero text inside the image.")


def prompt(en, subjects, flow, comp):
    return ("Create one premium editorial concept infographic about " + en + ": " + subjects + ". "
            "Pure white background; fine black and cool-gray technical line art; flat design; "
            "high information density but calm and restrained; architectural drafting precision. "
            "Composition: " + COMPOSITIONS[comp - 1] + ". "
            "Use only one accent color: low-saturation blue #4F8CFF for " + flow + ". "
            "Dotted and solid connectors, small geometric nodes, sparse halftone detail, "
            "generous white margins. " + NEG)


def short_prompt(en, subjects, flow, comp):
    return (f"Editorial concept infographic about {en}: {subjects}. "
            "Pure white background, fine black/cool-gray technical line art, flat design, "
            "architectural drafting precision, high information density, restrained white space. "
            f"Composition: {COMPOSITIONS_SHORT[comp - 1]}. "
            f"Single accent low-saturation blue #4F8CFF for {flow}. "
            "Dotted and solid connectors, small geometric nodes. "
            "NO text, letters, numbers, logos, gradients, neon, glassmorphism, 3D, "
            "large color blocks, fake axis labels. 16:9 landscape.")


def main():
    kw = json.loads((ROOT / "data/keywords.json").read_text(encoding="utf-8"))
    ranked = kw["ranked"]
    by = {x["topic"]: x for x in ranked}
    top30 = [x["topic"] for x in ranked[:30]]
    hardware = [x["topic"] for x in ranked
                if x["family"] == "算力 / 硬件" and x["topic"] not in top30][:10]
    rest = [x["topic"] for x in ranked if x["topic"] not in top30 + hardware][:10]
    selected = top30 + hardware + rest
    assert len(selected) == 50 and len(set(selected)) == 50
    missing = [t for t in selected if t not in ART]
    if missing:
        raise SystemExit("缺画面 brief: " + ", ".join(missing))
    items = []
    for i, t in enumerate(selected, 1):
        x = by[t]
        en, subjects, flow, comp = ART[t]
        items.append({
            "id": f"{i:02d}", "topic": t, "en": en, "family": x["family"],
            "freq": x["count"], "batches": x["batch_count"],
            "evidence": [h["name"] for h in x["hits"][:6]],
            "composition": comp, "composition_desc": COMPOSITIONS[comp - 1],
            "subjects": subjects, "blue_flow": flow,
            "prompt": prompt(en, subjects, flow, comp),
            "short_prompt": short_prompt(en, subjects, flow, comp),
        })
    for it in items:
        it["file"] = f"charts/{it['id']}-{it['topic']}.png"
        it["gif"] = f"motion/{it['id']}-{it['topic']}.gif"
    out = {
        "method": kw["method"], "library": kw["library"],
        "selection": "跨批次词频前 30 + 硬件方向补 10（用户点名）+ 词频补足 10",
        "corpus_size": kw["corpus_size"], "distinct_topics": kw["distinct_topics"],
        "count": len(items),
        "family_sizes": {f: sum(1 for i in items if i["family"] == f)
                         for f in ["量化 / 交易", "Token / 链上", "算力 / 硬件", "资金 / 服务", "推特表达"]},
        "style": {"background": "#FFFFFF", "line": "black / cool-gray fine technical",
                  "accent": "#4F8CFF", "flat": True, "text_inside_image": False,
                  "aspect": "16:9", "negative": ["gradients", "neon", "glassmorphism", "3D",
                                                  "photographic shading", "large color blocks",
                                                  "readable text", "fake axis labels"]},
        "items": items,
    }
    p = ROOT / "data/topics-50.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    wc = [len(i["prompt"].split()) for i in items]
    print(p.relative_to(ROOT), "items", len(items), "prompt words", min(wc), "-", max(wc))
    print("families", out["family_sizes"])


if __name__ == "__main__":
    main()
