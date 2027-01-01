# -*- coding: utf-8 -*-
"""生成求职雷达评测集：50 条虚构 JD + 期望结论。

用法（在 job-radar-agent 目录下）：
    python scripts/build_eval_set.py

注意：JD 和"人工结论"都是**合成数据**，不是真实岗位与真实 HR 判断，
只用来做回归测试。
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from job_agent import config  # noqa: E402
from job_agent.llm import get_client  # noqa: E402

OUT = ROOT / "sample_data" / "eval_cases.json"
RESUME = ROOT / "sample_data" / "sample_resume.txt"
TOTAL = 50
BATCH = 10

# 每批 10 条，四档大致均衡
MIX = {"强烈建议投": 2, "建议投": 3, "可以试试": 3, "不建议": 2}

SYSTEM = """你是评测数据生成助手。根据给定的候选人简历，生成虚构的岗位 JD 和对应的"期望结论"。
只输出 JSON：{"cases":[{"id":"j001","jd":"岗位描述全文","expected_verdict":"强烈建议投|建议投|可以试试|不建议","reason":"一句话理由"}]}
硬性要求：
1. 每条 JD 有岗位名、岗位职责、任职要求，150-400 字，公司名要虚构（不要真实公司）。
2. expected_verdict 按简历与 JD 的匹配度来定：
   - 强烈建议投：硬条件全符合，核心能力有明确证据
   - 建议投：基本符合，有小缺口
   - 可以试试：跨方向或经验不足，但有一定相关性
   - 不建议：明显不匹配（如硬性专业/年限/技术栈不符）
3. 岗位类型要多样：AI 应用/大模型、后端、前端、数据分析、环境工程、EHS、产品、运营、测试、算法、硬件等。
4. JD 和 reason 都不能提到"这份简历"这种元信息，要从招聘方视角写。
5. 所有 JD 是虚构的，synthetic=true。
"""


def gen_batch(n: int, start: int, resume: str, mix: dict) -> list[dict]:
    client = get_client()
    mix_txt = "、".join(f"{k} {v} 条" for k, v in mix.items())
    prompt = (
        f"生成 {n} 条，id 从 j{start:03d} 到 j{start + n - 1:03d}。"
        f"四档数量：{mix_txt}。岗位类型尽量分散。\n\n候选人简历：\n{resume}"
    )
    resp = client.chat.completions.create(
        model=config.MODEL,
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.9,
        timeout=180,
    )
    data = json.loads(resp.choices[0].message.content or "{}")
    return data.get("cases", [])


def valid(case: dict) -> bool:
    return (
        len(case.get("jd", "")) > 80
        and case.get("expected_verdict") in MIX
        and bool(case.get("reason"))
    )


def main():
    resume = RESUME.read_text(encoding="utf-8")
    cases: list[dict] = []
    idx = 1
    attempt = 0
    while idx <= TOTAL and attempt < TOTAL * 3:
        attempt += 1
        try:
            batch = gen_batch(BATCH, idx, resume, MIX)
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
            c["id"] = f"j{idx:03d}"
            c["synthetic"] = True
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
