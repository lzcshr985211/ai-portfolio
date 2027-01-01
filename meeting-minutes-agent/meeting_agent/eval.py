# -*- coding: utf-8 -*-
"""评测：把抽取结果和人工标注的待办对比，算召回 / 精确 / 虚构。

用法：
    python -m meeting_agent.eval
"""
from __future__ import annotations

import json
import re
from difflib import SequenceMatcher
from pathlib import Path

from . import config, extract

CASES_PATH = Path(__file__).resolve().parent.parent / "sample_data" / "eval_cases.json"


def _norm(text: str) -> str:
    return re.sub(r"[\s，。、；：,.!?！？]", "", text or "")


def _similar(a: str, b: str) -> float:
    return SequenceMatcher(None, _norm(a), _norm(b)).ratio()


def match_item(pred, gold: dict) -> bool:
    """待办是否算命中：负责人对得上（或 gold 未指定）且任务描述相似度 >= 0.45。"""
    owner = _norm(gold.get("owner", "未指定"))
    owner_ok = owner in ("未指定", "") or _norm(pred.owner) == owner
    return owner_ok and _similar(pred.task, gold.get("task", "")) >= 0.45


def evaluate(cases_path: str | Path | None = None, verbose: bool = True) -> dict:
    if config.MOCK:
        out = {"mock_mode": True, "skipped": True, "note": "离线模式不跑评测，评测结果必须来自真实模型。"}
        if verbose:
            print(json.dumps(out, ensure_ascii=False, indent=2))
        return out
    cases = json.loads(Path(cases_path or CASES_PATH).read_text(encoding="utf-8"))
    tp = fp = fn = 0
    rows = []
    for case in cases:
        minutes = extract.extract(case["transcript"], case.get("date", ""))
        used: set[int] = set()
        hit = 0
        for gold in case["gold_action_items"]:
            for i, pred in enumerate(minutes.action_items):
                if i in used:
                    continue
                if match_item(pred, gold):
                    used.add(i)
                    hit += 1
                    break
        n_gold = len(case["gold_action_items"])
        n_pred = len(minutes.action_items)
        tp += hit
        fn += n_gold - hit
        fp += n_pred - hit
        rows.append(
            {
                "id": case.get("id", "?"),
                "gold": n_gold,
                "pred": n_pred,
                "hit": hit,
                "recall": round(hit / n_gold, 3) if n_gold else None,
                "precision": round(hit / n_pred, 3) if n_pred else None,
            }
        )
    recall = round(tp / (tp + fn), 3) if tp + fn else 0.0
    precision = round(tp / (tp + fp), 3) if tp + fp else 0.0
    result = {
        "cases": len(cases),
        "mock_mode": config.MOCK,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "recall": recall,
        "precision": precision,
        "rows": rows,
    }
    Path(CASES_PATH).with_name("eval_result.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if verbose:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if config.MOCK:
            print("\n[注意] 当前是离线 mock 模式，结果来自内置样例，不代表真实模型效果。")
    return result


if __name__ == "__main__":
    evaluate()
