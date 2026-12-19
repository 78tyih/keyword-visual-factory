#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mine_keywords.py — 从 Eagle 本地 API 抽取推特/量化/GPU 主题素材的跨批次高频关键词。

证据口径（如实说明）：不是直连 Twitter API 的推文词频，而是用户自己 Eagle 资源库
「Sera 资源库」中 7 个推特表达 / 量化 / Web3 / GPU 主题文件夹的资产命名，
按「出现次数 + 跨批次数」统计主题重复度，作为其推特高频话题的可复核代理指标。

输出：data/keywords.json（词频、聚类、原始命名索引）
用法：python3 scripts/mine_keywords.py
"""
import json
import re
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "http://localhost:41595"
FOLDERS = {
    "推特持续表达": "MX26BADH5QU1F",
    "AI×Quant×GPU 关键词": "MX26N1PW89M7F",
    "Web3 × 交易主题": "MX2A31T5ZJKC0",
    "动态GIF · 推特表达×AI算力×Web3交易": "MX2Q596RV9VEQ",
    "动态GIF · 量化Web3×GPU价差×大宗贸易（50张大幅动作）": "MXCT3L6DFZ6X5",
    "算力经济社会学 · 大幅动作GIF（10条）": "MXFDJR257TDI1",
    "动态GIF · 固定话题": "MXMRQ0HU6BH1I",
}

# 规范主题词 → 资产命名里的实际写法（全部来自上述文件夹，不新增杜撰主题）
CANON = {
    "算力即权力": ["算力即权力"], "AI吞电": ["AI吞电"], "验货盲区": ["验货盲区"],
    "价差": ["-价差", "价差搬运", "跨所价差", "GPU价差", "价差-"],
    "策略失效": ["策略失效"], "回撤": ["回撤"], "资金费率": ["资金费率"],
    "跨所价差": ["跨所价差"], "出金": ["出金"], "居间费": ["居间费"],
    "信任资产": ["信任资产"], "卖服务": ["卖服务"],
    "价差搬运": ["价差搬运"], "统计偏离": ["统计偏离"], "对冲双腿": ["对冲双腿"],
    "延迟套利": ["延迟套利"], "赔率": ["赔率"], "信息聚合": ["信息聚合"],
    "下注": ["下注"], "结算": ["结算"], "资产上链": ["资产上链"], "托管": ["托管"],
    "现金流": ["现金流"], "确权": ["确权"], "杠杆": ["杠杆"], "保证金": ["保证金"],
    "强平": ["强平"], "信息差": ["信息差"], "早一步": ["早一步"],
    "模型优势": ["模型优势"], "信号": ["信号"],
    "链上收益": ["链上收益"], "零知识证明": ["零知识证明"], "交易所热钱包": ["交易所热钱包"],
    "链上身份": ["链上身份"], "空投": ["空投"], "验证者": ["验证者"],
    "质押": ["质押"], "Gas费": ["Gas费"], "预言机": ["预言机"], "稳定币": ["稳定币"],
    "钱包": ["钱包"], "智能合约": ["智能合约"], "流动性池": ["流动性池"],
    "Layer2": ["Layer2"], "DAO投票": ["DAO投票"], "NFT确权": ["NFT确权"],
    "MEV": ["MEV"], "清算": ["清算"],
    "算力交割": ["算力交割"], "算力货盘": ["算力货盘"], "黄金结算": ["黄金结算"],
    "黄金现货": ["黄金现货"],
    "算力配额": ["算力配额"], "卡主": ["卡主"], "批文": ["批文"], "白手套": ["白手套"],
    "验货": ["验货"], "折旧": ["折旧"], "出口管制": ["出口管制"],
    "算力租客": ["算力租客"], "熟人价": ["熟人价"], "决策者": ["决策者"],
    "一致性": ["consistency"], "女性主义": ["feminism"], "信任": ["trust"],
    "好奇心": ["curiosity"], "桥接": ["bridge"],
    "ToB AI终端": ["ToB AI终端"], "技术合伙人": ["技术合伙人"],
}

# 主题族（按用户自己的文件夹语义与话题内容归类）
FAMILY = {
    "量化 / 交易": ["价差", "跨所价差", "价差搬运", "统计偏离", "对冲双腿", "延迟套利",
                "赔率", "下注", "杠杆", "保证金", "强平", "资金费率", "回撤",
                "策略失效", "模型优势", "信号", "信息差", "早一步", "信息聚合", "清算", "MEV"],
    "Token / 链上": ["链上收益", "零知识证明", "交易所热钱包", "链上身份", "空投", "验证者",
                  "质押", "Gas费", "预言机", "稳定币", "钱包", "智能合约", "流动性池",
                  "Layer2", "DAO投票", "NFT确权", "资产上链", "确权", "结算", "托管", "现金流"],
    "算力 / 硬件": ["算力即权力", "AI吞电", "验货盲区", "验货", "算力配额", "卡主", "批文",
                 "白手套", "折旧", "出口管制", "算力租客", "熟人价", "决策者",
                 "算力交割", "算力货盘"],
    "资金 / 服务": ["出金", "居间费", "信任资产", "卖服务", "黄金结算", "黄金现货", "ToB AI终端", "技术合伙人"],
    "推特表达": ["一致性", "女性主义", "信任", "好奇心", "桥接"],
}
TOPIC_FAMILY = {t: f for f, ts in FAMILY.items() for t in ts}


def get(path):
    with urllib.request.urlopen(API + path, timeout=30) as r:
        return json.load(r)


def main():
    lib = get("/api/library/info")["data"]["library"]
    corpus = {}
    for name, fid in FOLDERS.items():
        corpus[name] = [x.get("name", "") for x in
                        get(f"/api/item/list?limit=1000&folders={fid}").get("data", [])]
    freq = {}
    for topic, needles in CANON.items():
        hits = []
        for folder, names in corpus.items():
            for n in names:
                if any(k.lower() in n.lower() for k in needles):
                    hits.append({"folder": folder, "name": n})
        if hits:
            freq[topic] = {"count": len(hits), "batch_count": len({h["folder"] for h in hits}),
                           "family": TOPIC_FAMILY.get(topic, "未分类"), "hits": hits}
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1]["batch_count"], -kv[1]["count"], kv[0]))
    out = {
        "method": "Eagle 本地 API 资产命名跨批次词频（推特主题素材，非直连 Twitter API 的推文词频）",
        "library": lib["name"], "folders": FOLDERS,
        "corpus_size": sum(len(v) for v in corpus.values()),
        "distinct_topics": len(freq),
        "family_sizes": {f: sum(1 for t in ts if t in freq) for f, ts in FAMILY.items()},
        "ranked": [{"topic": t, **v} for t, v in ranked],
        "corpus_names": corpus,
    }
    p = ROOT / "data/keywords.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("library", lib["name"], "corpus", out["corpus_size"], "topics", len(freq))
    print("top20:")
    for x in out["ranked"][:20]:
        print(f"  {x['topic']:<10} count={x['count']:<3} batches={x['batch_count']}  {x['family']}")


if __name__ == "__main__":
    main()
