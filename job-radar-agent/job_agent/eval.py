# -*- coding: utf-8 -*-
"""评测：人工标注的 JD 案例，看模型给的 verdict 是否与人工判断一致。

用法：
    python -m job_agent.eval
"""
from __future__ import annotations

import json
from pathlib import Path

from . import config, jd_parser, matcher

CASES_PATH = Path(__file__).resolve().parent.parent / "sample_data" / "eval_cases.json"
RESUME_PATH = Path(__file__).resolve().parent.parent / "sample_data" / "sample_resume.txt"


def evaluate(cases_path=None, verbose: bool = True) -> dict:
    if config.MOCK:
        out = {"mock_mode": True, "skipped": True, "note": "离线模式不跑评测，评测结果必须来自真实模型。"}
        if verbose:
            print(json.dumps(out, ensure_ascii=False, indent=2))
        return out
    cases = json.loads(Path(cases_path or CASES_PATH).read_text(encoding="utf-8"))
    resume = RESUME_PATH.read_text(encoding="utf-8")
    verdicts = ["强烈建议投", "建议投", "可以试试", "不建议"]
    conf = {e: {g: 0 for g in verdicts} for e in verdicts}
    rows, agree, adjacent = [], 0, 0
    for case in cases:
        parsed = jd_parser.parse_jd(case["jd"])
        result = matcher.match(parsed, resume)
        hit = result.verdict == case["expected_verdict"]
        agree += int(hit)
        if (
            case["expected_verdict"] in verdicts
            and result.verdict in verdicts
            and abs(verdicts.index(case["expected_verdict"]) - verdicts.index(result.verdict)) <= 1
        ):
            adjacent += 1
        if case["expected_verdict"] in verdicts:
            conf[case["expected_verdict"]][result.verdict] = conf[case["expected_verdict"]].get(result.verdict, 0) + 1
        rows.append(
            {
                "id": case.get("id", "?"),
                "expected": case["expected_verdict"],
                "got": result.verdict,
                "overall": result.overall,
                "agree": hit,
            }
        )
    out = {
        "cases": len(cases),
        "mock_mode": config.MOCK,
        "verdict_agreement": round(agree / len(cases), 3) if cases else 0.0,
        "adjacent_or_same": round(adjacent / len(cases), 3) if cases else 0.0,
        "confusion": conf,
        "rows": rows,
    }
    Path(CASES_PATH).with_name("eval_result.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if verbose:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        if config.MOCK:
            print("\n[注意] 离线 mock 模式，结果不代表真实模型效果。")
    return out


if __name__ == "__main__":
    evaluate()
