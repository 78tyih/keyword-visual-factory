#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 3 张具象仿生临摹动图 + 1 张零文字同步动态验收总览导入 Eagle 替换集合。

不 reset、不删除、不改动历史文件夹（MXU2JW85H9ZU6 原样保留）。
"""
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "http://localhost:41595"
FOLDER_NAME = "动态GIF · 具象仿生临摹（替换高频词 · 3张小样）"
TAGS = ["具象仿生临摹", "editorial comic", "灰调墨线", "6秒单次", "GIF", "零文字图示"]
RESULT = ROOT / "data" / "eagle-v2-result.json"
OVERVIEW = ROOT / "site" / "动态验收-具象3张.gif"

NOTES = {
    "01": "两人窄桥交接八卡服务器箱：托住 → 横移 → 右人接住下放 → 落到右平台；生成式真运动。",
    "06": "机房托盘沿导轨推入机柜并卡位，风扇起转，旁人持空白板验收；生成式真运动。",
    "24": "转盘内部辐条绕固定轮毂刚性旋转 130° 后停位，末段冻结 1.4s；"
          "生成式两次失败（±8.5° 抖动 / 转回起点），改代码局部刚体旋转。",
}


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
    items = json.loads((ROOT / "data" / "figurative-manifest.json").read_text(encoding="utf-8"))
    out = []
    for x in items:
        out.append((ROOT / x["out"], x["caption"], x["id"]))
    out.append((OVERVIEW, "动态验收总览 · 3 张具象动图同步播放", None))
    return out


def main():
    lib = req("GET", "/api/library/info")["data"]["library"]
    print("资源库:", lib["name"])
    files = collect()
    missing = [str(p) for p, *_ in files if not p.exists()]
    if missing:
        raise SystemExit(f"缺 {len(missing)} 个文件: {missing}")
    fid = ensure_folder()
    print(f"目标文件夹: {FOLDER_NAME} ({fid})")
    results = []
    for i, (p, name, iid) in enumerate(files, 1):
        note = NOTES.get(iid, "零文字图示化 · 3 格同步 6 秒 · 单次播放不循环")
        ann = (f"纯白底灰调墨线 editorial comic · 单一橙红 #D88060 落点 · 图内零文字 · 固定机位\n"
               f"{note}\n"
               "规格：6.0 秒 / 90 帧 / 15fps / 720×405 / 单次播放不循环\n"
               "风格锁来源：editorial-comic-style v2；验收：editorial-comic-motion 三层 + 90 帧全扫\n"
               "边界：3 张小样门禁，50 张全量未放量；旧高频词通电层集合 MXU2JW85H9ZU6 保留未删\n"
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
                                  "folder_id": fid, "tags": TAGS,
                                  "old_collection_kept": "MXU2JW85H9ZU6",
                                  "items": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    # V1 回读
    d = req("GET", f"/api/item/list?limit=1000&folders={fid}").get("data", [])
    got = d if isinstance(d, list) else d.get("items", d.get("list", []))
    print(f"回读 {len(got)}/{len(files)} 项；成功 {sum(1 for x in results if x['ok'])}/{len(results)}")


if __name__ == "__main__":
    main()
