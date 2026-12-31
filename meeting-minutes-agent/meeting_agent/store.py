# -*- coding: utf-8 -*-
"""SQLite 持久化：会议纪要 / 待办 / 工具调用日志。"""
from __future__ import annotations

import sqlite3
from datetime import datetime

from . import config
from .schema import ActionItem, MeetingMinutes

_SCHEMA = """
CREATE TABLE IF NOT EXISTS meetings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT, date TEXT, summary TEXT, transcript TEXT,
    created_at TEXT
);
CREATE TABLE IF NOT EXISTS action_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    meeting_id INTEGER,
    owner TEXT, task TEXT, due TEXT, priority TEXT,
    status TEXT DEFAULT 'open', created_at TEXT
);
CREATE TABLE IF NOT EXISTS tool_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tool TEXT, args TEXT, ok INTEGER, created_at TEXT
);
"""


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def init_db() -> None:
    conn = _conn()
    try:
        conn.executescript(_SCHEMA)
        conn.commit()
    finally:
        conn.close()


def save_meeting(minutes: MeetingMinutes, transcript: str = "") -> int:
    conn = _conn()
    try:
        cur = conn.execute(
            "INSERT INTO meetings (title, date, summary, transcript, created_at) VALUES (?,?,?,?,?)",
            (minutes.title, minutes.date, minutes.summary, transcript, _now()),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def save_action_item(meeting_id: int, item: ActionItem) -> int:
    conn = _conn()
    try:
        cur = conn.execute(
            "INSERT INTO action_items (meeting_id, owner, task, due, priority, created_at) VALUES (?,?,?,?,?,?)",
            (meeting_id, item.owner, item.task, item.due, item.priority, _now()),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def list_open_actions(owner: str | None = None) -> list[dict]:
    conn = _conn()
    try:
        if owner:
            rows = conn.execute(
                "SELECT * FROM action_items WHERE status='open' AND owner LIKE ? ORDER BY id DESC",
                (f"%{owner}%",),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM action_items WHERE status='open' ORDER BY id DESC"
            ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def complete_action(action_id: int) -> bool:
    conn = _conn()
    try:
        cur = conn.execute(
            "UPDATE action_items SET status='done' WHERE id=? AND status='open'", (action_id,)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def search_meetings(query: str) -> list[dict]:
    conn = _conn()
    try:
        rows = conn.execute(
            "SELECT id, title, date, summary FROM meetings WHERE title LIKE ? OR summary LIKE ? ORDER BY id DESC LIMIT 10",
            (f"%{query}%", f"%{query}%"),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def log_tool(tool: str, args: str, ok: bool) -> None:
    conn = _conn()
    try:
        conn.execute(
            "INSERT INTO tool_log (tool, args, ok, created_at) VALUES (?,?,?,?)",
            (tool, args, 1 if ok else 0, _now()),
        )
        conn.commit()
    finally:
        conn.close()
