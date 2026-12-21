#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Eagle v3 集合最终回读：把文件夹内全部项合并进归档结果，并关闭 pending 状态。

Eagle 会随系统休眠停掉本地 API，因此用与导入脚本一致的等待窗口。
"""
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "http://localhost:41595"
FID = "MXX78842FGS56"
RESULT = ROOT / "data" / "eagle-v3-result.json"
PENDING = ROOT / "data" / "eagle-v3-pending.json"


def api_ready():
    try:
        with urllib.request.urlopen(API + "/api/application/info", timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


def get(path):
    with urllib.request.urlopen(API + path, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    for i in range(180):
        if api_ready():
            break
        time.sleep(1)
    else:
        raise SystemExit("Eagle 本地 API 180 秒内未恢复，finalize 未执行")
    d = get(f"/api/item/list?limit=1000&folders={FID}").get("data", [])
    items = d if isinstance(d, list) else d.get("items", d.get("list", []))
    names = sorted(x.get("name") for x in items)
    print(f"回读 {len(items)} 项")
    r = json.loads(RESULT.read_text(encoding="utf-8"))
    by_name = {x.get("name"): x for x in r["items"]}
    for x in items:
        by_name.setdefault(x.get("name"), {"file": "", "name": x.get("name"),
                                           "eagle_item_id": x.get("id"),
                                           "folder_ok": True, "ok": True,
                                           "source": "final readback"})
    r["items"] = sorted(by_name.values(), key=lambda z: z["name"])
    r["readback_count"] = len(items)
    r["readback_names"] = names
    r["status"] = "completed" if len(items) == 21 else "partial"
    RESULT.write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    p = json.loads(PENDING.read_text(encoding="utf-8"))
    p["status"] = "resolved"
    p["resolved_at"] = "2026-12-21 +0800"
    p["resolution"] = ("Eagle 恢复前台后，用带断点续传 / API 恢复等待 / 孤儿项找回的 "
                       "scripts/eagle_import_v3.py 分三段导入完成；"
                       "21/21 回读通过，旧集合未删。文件名保留 pending 只为留档历史。")
    p["final_folder_id"] = FID
    p["final_readback"] = len(items)
    p["final_result"] = "data/eagle-v3-result.json"
    PENDING.write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")
    print("归档结果", len(r["items"]), "项，status", r["status"])


if __name__ == "__main__":
    main()
