# -*- coding: utf-8 -*-
"""改写建议：只能基于简历已有事实，不能编造。"""
from __future__ import annotations

from pydantic import ValidationError

from . import config
from .llm import chat_json
from .mock import MOCK_TAILOR
from .schema import MatchResult, ParsedJD, TailorResult

SYSTEM_PROMPT = """你是求职材料改写助手。基于候选人简历里已有的事实，针对 JD 给改写建议，只输出 JSON。
字段：bullets(3-5 条), intro(60-100 字), do_not_claim
- bullets：每条一句话，可以直接替换/补进简历要点；只能使用简历里已有的事实，不能编造经历、数字、证书
- intro：一段针对这个岗位的匹配自述
- do_not_claim：JD 要求但简历里没有证据的东西，面试时不能硬说会
"""


def suggest(jd: ParsedJD, resume: str, result: MatchResult) -> TailorResult:
    if config.MOCK:
        return TailorResult(**MOCK_TAILOR)
    user = (
        "【JD 要求】\n" + str(jd.model_dump())
        + "\n\n【匹配结果】\n" + str(result.model_dump())
        + "\n\n【候选人简历】\n" + resume
    )
    last_err = ""
    for _ in range(config.MAX_RETRIES + 1):
        prompt = user + (f"\n\n上次输出校验失败：{last_err}" if last_err else "")
        data = chat_json(SYSTEM_PROMPT, prompt)
        try:
            return TailorResult(**data)
        except ValidationError as exc:
            last_err = str(exc)[:500]
    raise RuntimeError(f"改写建议失败：{last_err}")
