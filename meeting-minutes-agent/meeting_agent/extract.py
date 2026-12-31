# -*- coding: utf-8 -*-
"""会议纪要抽取：结构化输出 + 校验失败后带错误信息重试。"""
from __future__ import annotations

from pydantic import ValidationError

from . import config
from .llm import chat_json
from .schema import MeetingMinutes

SYSTEM_PROMPT = """你是会议纪要整理助手。根据会议记录，抽取结构化纪要，只输出 JSON。
字段：title, date, attendees, summary, decisions, action_items, open_questions
- decisions 每项：{"text": 决定本身, "rationale": 依据或原因}
- action_items 每项：{"owner": 负责人, "task": 要做的事, "due": 截止时间, "priority": "高/中/低"}
- summary 3-5 句，覆盖：会议目的、结论、下一步

硬性要求：
1. 只写对话里明确说过的内容，不脑补、不补全人名。
2. 没提到负责人就写「未指定」；没提到截止时间 due 留空字符串。
3. 待办必须是「要做的事」，不要把已经做完的动作写进去。
4. 不确定的地方放进 open_questions，而不是自己编答案。
"""


def extract(transcript: str, date_hint: str = "") -> MeetingMinutes:
    """从转写文本抽取纪要。校验失败时把错误信息回传给模型，最多重试 MAX_RETRIES 次。"""
    if config.MOCK:
        return MeetingMinutes(**MOCK_MINUTES_FALLBACK)

    user = f"会议时间参考：{date_hint or '未提供'}\n\n会议记录：\n{transcript}"
    last_err = ""
    for _ in range(config.MAX_RETRIES + 1):
        prompt = user
        if last_err:
            prompt += f"\n\n上一次输出未通过校验：{last_err}\n请修正后重新输出完整 JSON。"
        data = chat_json(SYSTEM_PROMPT, prompt)
        try:
            return MeetingMinutes(**data)
        except ValidationError as exc:
            last_err = str(exc)[:600]
    raise RuntimeError(f"纪要抽取连续 {config.MAX_RETRIES + 1} 次未通过校验：{last_err}")


# 延迟导入，避免 config.MOCK 判定前就引用
from .mock import MOCK_MINUTES as MOCK_MINUTES_FALLBACK  # noqa: E402
