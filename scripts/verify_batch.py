#!/usr/bin/env python3
"""50 张关键词视觉：整批机器验收 + 联系表 + 归一化 manifest。

检查：文件齐全 / 尺寸一致 / 白底 / 单一低饱和蓝 / 蓝像素占比落在合理带 / 无大面积色块。
零可读文字靠联系表目视复核，机器只给可疑度线索（高频细碎深色连通小块的密度）。
"""
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CHARTS = ROOT / "charts"
DATA = ROOT / "data"
OUT = ROOT / "site"
if not OUT.exists():
    OUT.mkdir(parents=True)

ITEMS = json.loads((DATA / "topics-50.json").read_text(encoding="utf-8"))["items"]


def metrics(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im.resize((672, 384), Image.BILINEAR)).astype(np.float32)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    white = (a.min(axis=2) > 225).astype(np.float32)
    strict_blue = ((b > 140) & (b > r + 28) & (b > g + 12)).astype(np.float32)
    blue_ish = ((b > 110) & (b > r + 22) & (b > g + 8)).astype(np.float32)
    dark = (a.max(axis=2) < 130).astype(np.float32)
    # 局部最大蓝块：24x14 网格，防止大面积蓝色扩散
    grid = Image.fromarray((blue_ish * 255).astype(np.uint8)).resize((24, 14), Image.BOX)
    blob = np.asarray(grid, dtype=np.float32) / 255.0
    return {
        "size": list(im.size),
        "white": round(float(white.mean()), 4),
        "strict_blue": round(float(strict_blue.mean()), 4),
        "blue_ish": round(float(blue_ish.mean()), 4),
        "dark": round(float(dark.mean()), 4),
        "max_blue_cell": round(float(blob.max()), 4),
    }


def font(sz):
    for p in ("/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
              "/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def contact_sheet(rows, path, cols=5, cw=300, ch=172, label_h=22):
    n = len(rows)
    r = (n + cols - 1) // cols
    W, H = cols * cw, r * (ch + label_h)
    sheet = Image.new("RGB", (W, H), "#F2F3F5")
    d = ImageDraw.Draw(sheet)
    f = font(14)
    for i, x in enumerate(rows):
        im = Image.open(x["path"]).convert("RGB")
        im.thumbnail((cw - 8, ch - 8), Image.LANCZOS)
        cx, cy = (i % cols) * cw, (i // cols) * (ch + label_h)
        sheet.paste(im, (cx + (cw - im.width) // 2, cy + (ch - im.height) // 2))
        d.text((cx + 8, cy + ch + 2), f"{x['id']} {x['topic']}", font=f, fill="#20242B")
    sheet.save(path)
    return path


def main():
    rows, missing = [], []
    for it in ITEMS:
        p = CHARTS / f"{it['id']}{it['topic']}.png"
        if not p.exists():
            missing.append(str(p.relative_to(ROOT)))
            continue
        m = metrics(p)
        x = {"id": it["id"], "topic": it["topic"], "en": it["en"],
             "family": it["family"], "freq": it["freq"], "batches": it["batches"],
             "composition": it["composition"], "path": str(p),
             "file": f"charts/{p.name}", **m}
        # 视觉规格阈值：白底 >=0.70，蓝色存在且不过量，深色线稿不过量
        flags = []
        if m["white"] < 0.70:
            flags.append("white_low")
        if m["strict_blue"] < 0.001:
            flags.append("blue_missing")
        if m["blue_ish"] > 0.20:
            flags.append("blue_excess")
        if m["max_blue_cell"] > 0.72:
            flags.append("blue_block")
        if m["dark"] > 0.18:
            flags.append("dark_excess")
        sizes = {tuple(y["size"]) for y in rows}
        x["flags"] = flags
        x["ok"] = not flags
        rows.append(x)

    sizes = {tuple(y["size"]) for y in rows}
    result = {
        "method": "PIL/numpy 像素统计 + 联系表目视复核（零文字不做 OCR 判定）",
        "count": len(rows), "missing": missing,
        "sizes": [list(s) for s in sorted(sizes)],
        "white_range": [min(x["white"] for x in rows), max(x["white"] for x in rows)],
        "strict_blue_range": [min(x["strict_blue"] for x in rows), max(x["strict_blue"] for x in rows)],
        "blue_ish_range": [min(x["blue_ish"] for x in rows), max(x["blue_ish"] for x in rows)],
        "dark_range": [min(x["dark"] for x in rows), max(x["dark"] for x in rows)],
        "flagged": [{"id": x["id"], "topic": x["topic"], "flags": x["flags"]} for x in rows if x["flags"]],
        "passed": sum(1 for x in rows if x["ok"]),
        "items": rows,
    }
    (DATA / "batch-verification.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "manifest-50.json").write_text(
        json.dumps([{k: x[k] for k in ("id", "topic", "en", "family", "freq", "batches",
                                       "composition", "file")} for x in rows],
                   ensure_ascii=False, indent=2), encoding="utf-8")

    contact_sheet(rows, OUT / "50张联系表.png")
    print(json.dumps({k: result[k] for k in ("count", "missing", "sizes", "white_range",
                                             "strict_blue_range", "blue_ish_range", "dark_range",
                                             "passed", "flagged")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
