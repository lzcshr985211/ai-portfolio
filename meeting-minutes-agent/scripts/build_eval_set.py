# -*- coding: utf-8 -*-
"""生成会议纪要评测集：50 段虚构会议 + 待办标注。

用法（在 meeting-minutes-agent 目录下）：
    python scripts/build_eval_set.py

注意：这是**合成评测数据**，会议记录和标注都由大模型生成、不是真实会议，
只用来回归测试；它不是实习经历，也不代表真实用户数据。
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from meeting_agent import config  # noqa: E402
from meeting_agent.llm import get_client  # noqa: E402

OUT = ROOT / "sample_data" / "eval_cases.json"
TOTAL = 50
BATCH = 5

SCENARIOS = [
    "工程项目周例会", "软件需求评审会", "版本排期会", "线上故障复盘会",
    "校园活动筹备会", "社团招新讨论", "客户对接沟通会", "产品设计评审",
    "年度预算讨论", "安全大检查部署会", "培训课程安排会", "招聘面试安排会",
    "数据指标复盘会", "设备采购沟通会", "论文小组讨论", "客服投诉处理讨论",
    "开源项目例会", "产品发布准备会", "竞品分析会", "供应链协调会",
    "实验室安全会议", "志愿者排班会议", "仓库盘点安排会", "公众号运营例会",
    "展会筹备会",
]

SYSTEM = """你是评测数据生成助手。生成"虚构会议记录 + 人工标注待办"的评测样本，只输出 JSON：
{"cases":[
  {"id":"m001","date":"2027-01-xx","topic":"...",
   "transcript":"说话人：……（4-10 轮对话）",
   "gold_action_items":[{"owner":"张工","task":"要做的事"}],
   "synthetic":true,"notes":"虚构测试数据"}
]}
硬性要求：
1. transcript 是口语化中文会议记录，每轮以"姓名："开头，3-6 个说话人；至少 6 轮对话。
2. gold_action_items 是会议上明确要做、还没做的事；2-5 条。
3. 负责人写对话里出现过的名字；没明确说谁做就写"未指定"。
4. 对话里混入"已经做完的事""只是讨论/确认过的事""疑问"作为干扰项，它们不算待办。
5. 场景要具体，有公司/项目/数字，但公司与项目名要虚构，不要用真实公司名和人名。
6. 不要含个人隐私、真实联系方式、违法内容。
7. 每个 case 的 gold_action_items 必须能在这段 transcript 里找到依据。
"""


def gen_batch(n: int, start: int, scenario: str) -> list[dict]:
    client = get_client()
    prompt = (
        f"生成 {n} 条评测样本，场景：{scenario}。"
        f"id 从 m{start:03d} 到 m{start + n - 1:03d}。"
        "所有内容都是虚构数据，synthetic 填 true。"
    )
    resp = client.chat.completions.create(
        model=config.MODEL,
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.9,
        timeout=120,
    )
    data = json.loads(resp.choices[0].message.content or "{}")
    return data.get("cases", [])


def valid(case: dict) -> bool:
    t = case.get("transcript", "")
    gold = case.get("gold_action_items", [])
    return bool(t and len(t) > 150 and 2 <= len(gold) <= 5 and all(g.get("task") for g in gold))


def main():
    cases: list[dict] = []
    idx = 1
    attempt = 0
    while idx <= TOTAL and attempt < TOTAL * 4:
        scenario = SCENARIOS[(idx - 1) % len(SCENARIOS)]
        attempt += 1
        try:
            batch = gen_batch(min(BATCH, TOTAL - idx + 1), idx, scenario)
        except Exception as exc:  # noqa: BLE001
            print("batch failed:", exc)
            time.sleep(5)
            continue
        for c in batch:
            if idx > TOTAL:
                break
            if not valid(c):
                print("skip invalid case")
                continue
            c["id"] = f"m{idx:03d}"
            c["synthetic"] = True
            c.setdefault("notes", "虚构测试数据，由大模型合成")
            cases.append(c)
            idx += 1
        print(f"have {len(cases)}/{TOTAL}", flush=True)
        time.sleep(1)

    if len(cases) < TOTAL:
        print(f"WARNING: only {len(cases)} cases generated")
    OUT.write_text(json.dumps(cases[:TOTAL], ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved", OUT, len(cases[:TOTAL]))


if __name__ == "__main__":
    main()
