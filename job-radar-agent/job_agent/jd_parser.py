# -*- coding: utf-8 -*-
"""JD 解析：把一段招聘描述变成结构化要求。"""
from __future__ import annotations

from pydantic import ValidationError

from . import config
from .llm import chat_json
from .mock import MOCK_JD
from .schema import ParsedJD

SYSTEM_PROMPT = """你是招聘 JD 解析助手。把岗位描述拆成结构化要求，只输出 JSON。
字段：company, title, location, education, summary, must, nice, keywords
- must / nice 每项：{"text": 要求原文改写的一句话, "kind": "must" 或 "nice", "weight": 1-5}
- weight 按该要求在 JD 中的重要程度打分
- keywords：技能关键词数组
- 只抽取 JD 里写了的，不要脑补
"""


def parse_jd(jd_text: str) -> ParsedJD:
    if config.MOCK:
        return ParsedJD(**MOCK_JD)
    last_err = ""
    for _ in range(config.MAX_RETRIES + 1):
        prompt = jd_text + (f"\n\n上次输出校验失败：{last_err}" if last_err else "")
        data = chat_json(SYSTEM_PROMPT, prompt)
        try:
            return ParsedJD(**data)
        except ValidationError as exc:
            last_err = str(exc)[:500]
    raise RuntimeError(f"JD 解析失败：{last_err}")
