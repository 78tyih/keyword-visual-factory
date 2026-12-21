#!/usr/bin/env python3
"""生成 20 张具象仿生临摹批次的规格与提示词。

风格锁直接复用 editorial-comic-style v2 固定串与 no-text 强约束段，不重写。
10 张宏观（人类社会/城市/山川/东数西算）+ 10 张认知 AI。
主体 B 类 human_metaphor：真实人物 + 具象机械/场景道具，一句话说清谁对什么做什么。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "batch20-plan.json"

STYLE = ("Editorial comic illustration, clean black ink line art with selective grey washes, "
         "pure white background (#FFFFFF), no beige or off-white tint, no paper texture, "
         "flat 2D, low-saturation palette, ONE muted orange-red accent (#D88060) as a single visual focus, "
         "no extra bright color blocks, 16:9 wide landscape composition.")
TAIL = ("Style: minimalist editorial manga / economic essay illustration, confident ink outlines, "
        "subtle grey wash shadows, restrained detail density, no photorealism.")
NOTEXT = ("CRITICAL: absolutely NO TEXT anywhere in the image. No letters, no words, no labels, "
          "no numbers, no signatures, no readable characters of any kind. "
          "All documents, screens, seals and coins must be completely blank.")

# id, 主题, 文件名, 视角, 场景主体句, 橙红落点, 一句话, 固定结构, 允许移动部件, 期望动作
ITEMS = [
    # ---------------- 宏观 10 张 ----------------
    ("M01", "东数西算", "山谷调度台", "WIDE THREE-QUARTER VIEW",
     "two workers on a high platform between a western mountain range with a wind turbine and a distant eastern city skyline, jointly unrolling a thick cable from a large spool toward the city",
     "the spool hub", "西部山地与东部城市之间，两人把一卷线缆向城市方向展开",
     "mountain ridges, turbine tower, city skyline, platform outline", "the two workers' arms and the cable unwinding from the spool",
     "cable unrolls from the spool across the platform toward the city and reaches the far edge"),
    ("M02", "城市", "街区嵌模块", "ELEVATED THREE-QUARTER VIEW",
     "one person standing before a tabletop-scale city block of plain grey buildings, lowering a clearly recognizable eight-GPU-card server module into an empty slot at the block center",
     "the module handle", "一人把八卡机柜模块嵌入城市街区中心的空位",
     "all surrounding buildings, street lines and the person's legs and stance", "the person's arms and the server module",
     "module lowers into the empty central slot and seats flush with the block"),
    ("M03", "山川", "跨谷拉线", "WIDE FRONT VIEW",
     "two people on opposite mountain ridges pulling a single cable taut across a valley, a small blank junction box at the midpoint, contour-like ridge lines under their feet",
     "the junction box", "两人在山脊两侧把一条线缆拉直跨越山谷",
     "both ridge outlines, valley shape and both figures' stances", "the cable, the junction box and both figures' arms",
     "cable rises from slack to taut and the junction box closes at the midpoint"),
    ("M04", "人类社会", "配额窗口", "FRONT VIEW",
     "a queue of ordinary people at a plain service window, one clerk inside handing a completely blank card to the first person, a low counter and simple canopy above",
     "the window frame edge", "一排人在窗口前排队，窗口里递出一张空白卡片",
     "window frame, canopy, counter and the queue's standing positions", "the clerk's hand, the blank card and the first person's hands",
     "blank card passes from the clerk to the first person and the queue advances one step"),
    ("M05", "城市", "窗对机房", "CROSS-SECTION SIDE VIEW",
     "one person leaning at an apartment window looking across a narrow street at an open machine hall full of plain rack cabinets, a single cable running between the two buildings",
     "the machine hall door", "居民楼窗口的人望向街对面的机房，中间一条线缆相连",
     "both building outlines, window frame, street line and rack cabinet geometry", "the person's upper body lean and the cable's small status lights",
     "machine hall door opens inward and the cable's blank lamps along it come on in sequence"),
    ("M06", "东数西算", "分界换车", "WIDE FRONT VIEW",
     "two short lines of people on either side of a single painted ground line pushing small carts loaded with blank server modules toward each other, a low marker post at the center",
     "the center marker post", "两列人隔着分界线，各推着装模块的小车相向而行",
     "ground line, marker post, horizon baseline and the carts' wheel geometry", "the carts, the people's arms and legs",
     "both carts meet at the marker post and exchange one module between them"),
    ("M07", "枢纽建设", "吊装就位", "LOW THREE-QUARTER VIEW",
     "a small crane lowering a clearly recognizable eight-GPU-card server rack onto a low concrete plinth while two workers steady it with both hands, plain construction railings behind",
     "the crane hook", "吊车把八卡机柜吊到基座上，两名工人双手扶稳",
     "crane mast, boom, plinth, railings and background skyline", "the hanging rack, the hook and the two workers' arms",
     "rack descends along the vertical cable and settles onto the plinth, hook releases"),
    ("M08", "山地风电", "叶轮巡检", "LOW FRONT VIEW",
     "one engineer at the base of a wind turbine tower looking up at its large three-blade rotor, a second person holding a completely blank clipboard beside a small open tower door",
     "the tower door edge", "一人仰头看风机叶轮，另一人持空白记录板站在塔门旁",
     "tower body, nacelle, ground line and both figures' bodies", "the three-blade rotor and the clipboard holder's hand",
     "rotor turns through a clear angle around its hub while the tower stays fixed"),
    ("M09", "城市地下", "管廊接口", "ONE-POINT PERSPECTIVE SIDE VIEW",
     "two people inside an underground utility corridor alongside a long row of parallel cables, one crouching to inspect a blank connector box while the other holds a small lamp",
     "the connector box latch", "两人在地下管廊检查线缆，一人蹲下查看接口盒",
     "corridor walls, ceiling, cable rows, perspective lines and the standing figure", "the crouching figure's arms, the connector lid and the small lamp",
     "connector lid opens, the crouching figure reaches in and the lid closes again"),
    ("M10", "跨区调度", "沙盘落子", "TOP-DOWN THREE-QUARTER VIEW",
     "two people leaning over a large blank relief table with raised ridge shapes but no markings, one placing a small plain module onto a specific spot while the other points elsewhere",
     "the placed module", "两人俯身看空白地形沙盘，一人把小模块放到某处",
     "relief table outline, ridge shapes, both figures' bodies and the pointing arm", "the placing hand and the small module",
     "module moves from the hand to the chosen spot on the relief and stays there"),
    # ---------------- 认知 / AI 10 张 ----------------
    ("C01", "贩卖Token", "摊位递方块", "FRONT VIEW",
     "a stall keeper behind a plain counter handing small identical blank cubes one by one to a short queue of people, a completely blank price card on a stand beside the cubes",
     "one cube in the keeper's hand", "摊主在柜台后把一枚枚空白小方块递给排队的人",
     "counter, stall canopy, price card stand and the queue's positions", "the keeper's hand, one cube and the receiving person's hands",
     "one cube passes from the keeper to the first customer and joins the customer's small stack"),
    ("C02", "思维链", "串卡成链", "THREE-QUARTER VIEW",
     "one person seated at a long plain table threading completely blank cards onto a single cord in a receding sequence, cards spread from near to far across the table",
     "the last card at the far end", "一人把空白卡片按顺序串成一条由近及远的链",
     "table outline, chair, the cord's near anchor and the already threaded cards", "the person's hands and the next blank card",
     "one more blank card slides along the cord to join the end of the chain"),
    ("C03", "思考", "托腮空盒", "SIDE VIEW",
     "one person in profile sitting at a small table with chin resting on one hand, gazing at a small transparent empty box with a hinged lid on the table, a single thin floor line below",
     "the box lid edge", "一人托腮侧坐，凝视桌上一只带盖的透明空盒",
     "table, chair, figure's torso and head outline, floor line", "the box lid only",
     "box lid lifts open and settles back, ending clearly open"),
    ("C04", "大脑", "头颅抽屉", "PROFILE CROSS-SECTION VIEW",
     "a large side-profile human head outline drawn as a sectional cutaway containing a neat grid of small plain drawers, one tiny figure inside pulling a single drawer open by its handle",
     "that drawer handle", "头颅侧剖面里是一排排小抽屉，一个小人拉开其中一格",
     "head outline, all other drawers, neck line and background", "one drawer and the tiny figure's arms",
     "one drawer slides fully out and its interior is visible"),
    ("C05", "智能", "机械臂调钮", "THREE-QUARTER VIEW",
     "one person adjusting a single knob on a plainly drawn articulated mechanical arm mounted on a bench, a second person watching with hands behind their back",
     "the knob", "一人调节机械臂上的旋钮，另一人背手旁观",
     "bench, arm base, arm segments, second figure and background", "the knob, the adjusting hand and the arm's end segment",
     "knob turns and the articulated arm's end segment lifts to a new held position"),
    ("C06", "AI", "长桌传递", "WIDE SIDE VIEW",
     "a line of people along a long plain table passing identical blank server modules hand to hand from one end toward a clearly recognizable open eight-GPU-card rack at the far end",
     "the last module at the rack end", "一排人沿长桌把模块依次传递到末端的八卡机柜",
     "table, all figures' bodies, rack outline and background", "the modules and the passing hands",
     "modules advance one position along the line and the last one enters the rack"),
    ("C07", "推理", "空白板路径", "FRONT VIEW",
     "one person standing before a large completely blank board, tracing a drawn stepwise line path on it with one finger, a second person seated nearby watching",
     "the fingertip marker", "一人沿空白板上的折线路径用手指逐段移动",
     "board frame, drawn path geometry, seated figure and room lines", "the tracing hand only",
     "tracing hand moves along the path from its start to its end and stops there"),
    ("C08", "记忆", "多层抽屉", "THREE-QUARTER VIEW",
     "one person filing completely blank cards into a tall chest of many small drawers, one drawer pulled open at chest height, a short stack of cards on a side stool",
     "the open drawer front", "一人把空白卡片逐层放进多层抽屉柜",
     "chest frame, all other drawers, stool and the person's stance", "the filing hand, one card and the open drawer",
     "one card slides into the open drawer and the drawer closes"),
    ("C09", "训练迭代", "模具取放", "THREE-QUARTER VIEW",
     "one person at a bench pressing the same plain block into a simple mould then lifting it out, three small time-slice silhouettes of the same gesture faintly behind",
     "the mould rim", "一人反复把同一个方块压入模具再取出，背景有淡淡的时间切片",
     "bench, mould body, time-slice silhouettes and background", "the person's hand and the block",
     "block presses fully into the mould and lifts out to a clearly higher position"),
    ("C10", "智能体分工", "分卡片", "FRONT VIEW",
     "one coordinator in the center handing a single completely blank card to one of three people each standing at a plain terminal cabinet, the other two waiting with hands down",
     "the offered card", "中间一人把一张空白卡片分给三台终端前的其中一人",
     "three terminal cabinets, coordinator's torso, other two figures and floor line", "the coordinator's arm, the card and the receiving hand",
     "card travels from the coordinator to the chosen person and is held up at their terminal"),
]


def build_prompt(scene, accent):
    return (STYLE + "\n\n" +
            "Main subject: " + scene + ". " +
            f"ONE muted orange-red accent (#D88060) at {accent} as the single visual focus. " +
            "All cards, boards, screens, seals, labels and documents must be completely blank. " +
            "Allow a small local ground shadow or thin baseline where needed; keep all other background pure white. " +
            "Keep the composition graphic, readable, well-spaced.\n\n" +
            TAIL + "\n\n" + NOTEXT)


def build_motion(fixed, moving, goal, accent):
    return ("Locked static camera, single 6-second shot. ONE action only: " + goal +
            ". Only " + moving + " move; " + fixed +
            " must stay exactly fixed in every frame. Keep pure white background, black ink line art, "
            "grey washes and one muted orange-red accent at " + accent + ", never spread it. "
            "No camera movement, zoom, rotation, warping, morphing, new objects, readable text, glow or blur. "
            "Final frame must clearly differ from the first.")


items = []
for (iid, topic, name, view, scene, accent, one_line, fixed, moving, goal) in ITEMS:
    items.append({
        "id": iid, "topic": topic, "name": name, "view": view,
        "group": "宏观 / 人类社会·城市·山川·东数西算" if iid.startswith("M") else "认知 / AI·智能·Token·思维链·思考·大脑",
        "one_line": one_line, "accent": accent,
        "fixed_structure": fixed, "moving_part": moving, "motion_goal": goal,
        "prompt": build_prompt(scene, accent),
        "motion_prompt": build_motion(fixed, moving, goal, accent),
        "chart": f"charts-v2/batch20/{iid}{name}.png",
        "frame": f"charts-v2/batch20/frames/{iid}{name}.png",
        "gif": f"motion-v2/gif/{iid}{name}.gif",
    })

OUT.write_text(json.dumps({
    "version": "batch20-figurative",
    "style_lock": STYLE,
    "no_text": NOTEXT,
    "count": len(items),
    "groups": {"M": 10, "C": 10},
    "items": items,
}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"wrote {OUT}  items={len(items)}")
for x in items[:2]:
    print(x["id"], x["name"], "prompt words", len(x["prompt"].split()),
          "motion words", len(x["motion_prompt"].split()))
