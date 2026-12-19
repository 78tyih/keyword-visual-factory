#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 50 张通电动效 + 1 张零文字同步动态验收总览导入 Eagle 独立验收集合。

不 reset、不删除、不改动任何历史文件夹；写用 V2、读用 V1 回读校验。
"""
import argparse
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "http://localhost:41595"
FOLDER_NAME = "动态GIF · 推特高频词×量化Token算力视觉（50张）"
TAGS = ["推特高频词", "量化Token算力", "通电层动效", "6秒单次", "GIF", "零文字图示"]
RESULT = ROOT / "data" / "eagle-50-result.json"
MANIFEST = ROOT / "data" / "motion-manifest-50.json"
OVERVIEW = ROOT / "site" / "动态验收-50张.gif"


def req(method, path, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    r = urllib.request.Request(API + path, data=data,
                               headers={"Content-Type": "application/json"}, method=method)
    with urllib.request.urlopen(r, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def folder_list():
    return req("GET", "/api/folder/list").get("data", [])


def ensure_folder():
    for f in folder_list():
        if f.get("name") == FOLDER_NAME:
            return f["id"]
    r = req("POST", "/api/folder/create", {"folderName": FOLDER_NAME})
    if r.get("status") != "success":
        raise RuntimeError(f"建文件夹失败: {r}")
    fid = (r.get("data") or {}).get("id")
    time.sleep(0.5)
    if not any(f.get("id") == fid for f in folder_list()):
        raise RuntimeError("新建文件夹回读失败")
    return fid


def attach(item_id, folder_id):
    for _ in range(3):
        req("POST", "/api/v2/item/update", {"id": item_id, "folders": [folder_id]})
        time.sleep(0.35)
        d = (req("GET", f"/api/item/info?id={item_id}").get("data") or {})
        if folder_id in (d.get("folders") or []):
            return True
    return False


def collect():
    specs = {x["id"]: x for x in json.loads((ROOT / "data" / "power-specs-50.json").read_text(encoding="utf-8"))}
    recs = json.loads((ROOT / "data" / "motion-recipes-50.json").read_text(encoding="utf-8"))
    topics = {x["id"]: x for x in json.loads((ROOT / "data" / "topics-50.json").read_text(encoding="utf-8"))["items"]}
    out = []
    for x in recs:
        p = ROOT / x["out"]
        s = specs[x["id"]]
        t = topics[x["id"]]
        out.append((p, f"{x['id']} {x['topic']} · {s['axis']}向通电",
                    f"主题族群：{x['family']} · 跨批词频 {t['freq']} / {t['batches']} 批 · "
                    f"构图 {x['composition']} · 传导轴 {s['axis']} · {s['direction']} · "
                    f"分区 {s['layout']} · 波前标记轨道 {s['marker_lane']}",
                    x["id"]))
    out.append((OVERVIEW, "动态验收总览 · 50 张通电层同步播放",
                "零文字图示化 · 50 格同步 6 秒 · 单次播放不循环", None))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    lib = req("GET", "/api/library/info")["data"]["library"]
    print("资源库:", lib["name"])
    files = collect()
    missing = [str(p) for p, *_ in files if not p.exists()]
    if missing:
        raise SystemExit(f"缺 {len(missing)} 个文件: " + ", ".join(missing[:5]))
    prior = []
    if RESULT.exists():
        prior = [x for x in json.loads(RESULT.read_text(encoding="utf-8")).get("items", []) if x.get("ok")]
    done = {x["file"] for x in prior}
    files = [x for x in files if x[0].name not in done]
    print(f"待导入 {len(files)} 个（已入库 {len(prior)} 个，跳过）")
    if a.dry_run:
        for p, name, *_ in files:
            print(" -", name, "|", p.name)
        return
    fid = ensure_folder()
    print(f"目标文件夹: {FOLDER_NAME} ({fid})")
    results = []
    for i, (p, name, note, iid) in enumerate(files, 1):
        ann = (f"零文字图示 · {note}\n"
               "规格：6.0 秒 / 90 帧 / 15fps / 720×405 / 单次播放不循环\n"
               "动效：沿既有蓝线逐段通电 + 多 ROI 因果编排 + 锐利方形波前标记；"
               "不新增蓝色像素，无 glow / blur / trails / particles\n"
               "边界：代码通电层，非生成式真运动；主体部件不做刚体旋转或装配动作\n"
               f"来源：keyword-visual-factory · {p.name}")
        r = req("POST", "/api/v2/item/add",
                {"path": str(p), "name": name, "tags": TAGS, "annotation": ann})
        if r.get("status") != "success":
            results.append({"file": p.name, "ok": False, "error": r})
            print(f"[{i}/{len(files)}] x {name}: {r}")
            continue
        item_id = (r.get("data") or {}).get("id")
        ok = attach(item_id, fid)
        results.append({"file": p.name, "name": name, "eagle_item_id": item_id,
                        "folder_ok": ok, "ok": ok})
        print(f"[{i}/{len(files)}] {'v' if ok else 'x'} {name} -> {item_id}", flush=True)
        time.sleep(0.3)
    RESULT.write_text(json.dumps({"library": lib["name"], "folder": FOLDER_NAME,
                                  "folder_id": fid, "tags": TAGS, "items": prior + results},
                                 ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    good = sum(1 for x in results if x.get("ok"))
    print(f"完成: 本轮 {good}/{len(results)} 成功；总计 {len(prior)+good} 项")
    if good != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
