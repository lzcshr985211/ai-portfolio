# -*- coding: utf-8 -*-
"""Agent 可调用的工具：确定性代码。能手算、能查库的，就不交给模型。"""
from __future__ import annotations

import uuid
from pathlib import Path

from . import store
from .schema import MeetingMinutes


def save_meeting_tool(minutes: MeetingMinutes, transcript: str = "") -> dict:
    """把一份纪要落库：会议 1 条 + 待办 N 条。"""
    meeting_id = store.save_meeting(minutes, transcript)
    action_ids = [store.save_action_item(meeting_id, it) for it in minutes.action_items]
    store.log_tool("save_meeting_tool", f"meeting_id={meeting_id}", True)
    return {"meeting_id": meeting_id, "action_ids": action_ids}


def list_open_actions(owner: str | None = None) -> list[dict]:
    return store.list_open_actions(owner)


def complete_action(action_id: int) -> bool:
    return store.complete_action(action_id)


def search_meetings(query: str) -> list[dict]:
    return store.search_meetings(query)


def export_ics(items: list[dict], path: str | Path) -> str:
    """把待办导出成日历文件（.ics）。due 写进备注，不硬解析成日期。"""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//meeting-minutes-agent//CN"]
    for it in items:
        desc = f"负责人：{it.get('owner', '未指定')}；截止：{it.get('due') or '未定'}；优先级：{it.get('priority', '中')}"
        lines += [
            "BEGIN:VTODO",
            f"UID:{uuid.uuid4()}",
            f"SUMMARY:{_esc(it.get('task', ''))}",
            f"DESCRIPTION:{_esc(desc)}",
            "STATUS:NEEDS-ACTION",
            "END:VTODO",
        ]
    lines.append("END:VCALENDAR")
    Path(path).write_text("\r\n".join(lines), encoding="utf-8")
    return str(path)


def _esc(text: str) -> str:
    return text.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")
