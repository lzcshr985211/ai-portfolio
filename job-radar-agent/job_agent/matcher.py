# -*- coding: utf-8 -*-
"""匹配打分：JD 要求 × 简历证据，输出分数 + 证据 + 缺口。"""
from __future__ import annotations

import json

from pydantic import ValidationError

from . import config
from .llm import chat_json
from .mock import MOCK_MATCH
from .schema import MatchResult, ParsedJD

SYSTEM_PROMPT = """你是求职匹配评估助手。根据 JD 的结构化要求和候选人的简历，给出匹配打分，只输出 JSON。
字段：overall(0-100), verdict(强烈建议投/建议投/可以试试/不建议), dimensions, gaps, summary
- dimensions 每项：{"name": 维度名, "score": 0-100, "evidence": [简历原句], "gap": 缺口}
- evidence 必须是简历里原文里能找到的句子（可以截短），找不到就留空数组，禁止编造
- gaps：JD 要了但简历没有证据的点
- 不管分数高低，都要指出具体缺口；不要用空话
- 跨专业、无相关实习都不直接判死刑，按证据说话
"""


def match(jd: ParsedJD, resume: str) -> MatchResult:
    if config.MOCK:
        return MatchResult(**MOCK_MATCH)
    user = (
        "【JD 结构化要求】\n"
        + json.dumps(jd.model_dump(), ensure_ascii=False, indent=2)
        + "\n\n【候选人简历】\n"
        + resume
    )
    last_err = ""
    for _ in range(config.MAX_RETRIES + 1):
        prompt = user + (f"\n\n上次输出校验失败：{last_err}" if last_err else "")
        data = chat_json(SYSTEM_PROMPT, prompt)
        try:
            return MatchResult(**data)
        except ValidationError as exc:
            last_err = str(exc)[:500]
    raise RuntimeError(f"匹配打分失败：{last_err}")
