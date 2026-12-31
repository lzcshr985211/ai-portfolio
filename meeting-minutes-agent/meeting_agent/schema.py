# -*- coding: utf-8 -*-
"""结构化输出的 Pydantic 模型 —— 模型只负责产数据，合法性由代码校验。"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class ActionItem(BaseModel):
    """一条待办事项。"""

    owner: str = Field(default="未指定", description="负责人；没听清就写 未指定")
    task: str = Field(description="要做的事，动词开头，一句话")
    due: str = Field(default="", description="截止时间，没提到就留空")
    priority: Literal["高", "中", "低"] = "中"


class Decision(BaseModel):
    """一个已明确的决定。"""

    text: str = Field(description="决定本身")
    rationale: str = Field(default="", description="依据 / 原因，没有就留空")


class MeetingMinutes(BaseModel):
    """一份会议纪要。"""

    title: str = Field(default="会议纪要")
    date: str = Field(default="")
    attendees: list[str] = Field(default_factory=list)
    summary: str = Field(default="")
    decisions: list[Decision] = Field(default_factory=list)
    action_items: list[ActionItem] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
