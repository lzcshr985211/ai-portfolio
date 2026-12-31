# -*- coding: utf-8 -*-
"""投递台账（SQLite）。"""
from __future__ import annotations

import sqlite3
from datetime import datetime

from . import config

_SCHEMA = """
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company TEXT, title TEXT, overall INTEGER, verdict TEXT,
    status TEXT DEFAULT '待投', note TEXT, jd TEXT, created_at TEXT
);
"""


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = _conn()
    try:
        conn.executescript(_SCHEMA)
        conn.commit()
    finally:
        conn.close()


def add_application(company: str, title: str, overall: int, verdict: str, jd: str = "") -> int:
    conn = _conn()
    try:
        cur = conn.execute(
            "INSERT INTO applications (company, title, overall, verdict, status, jd, created_at) VALUES (?,?,?,?,?,?,?)",
            (company, title, overall, verdict, "待投", jd, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def list_applications() -> list[dict]:
    conn = _conn()
    try:
        rows = conn.execute("SELECT * FROM applications ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def update_status(app_id: int, status: str) -> bool:
    conn = _conn()
    try:
        cur = conn.execute("UPDATE applications SET status=? WHERE id=?", (status, app_id))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()
