# -*- coding: utf-8 -*-
"""LLM 客户端：OpenAI 兼容接口（默认 DeepSeek）。"""
from __future__ import annotations

import json
from typing import Any

from . import config

_client = None


def get_client():
    """懒加载，避免没配 key 时 import 就炸。"""
    global _client
    if _client is None:
        from openai import OpenAI

        _client = OpenAI(api_key=config.API_KEY, base_url=config.BASE_URL)
    return _client


def chat(system: str, user: str, *, temperature: float = 0.0) -> str:
    resp = get_client().chat.completions.create(
        model=config.MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=temperature,
    )
    return resp.choices[0].message.content or ""


def chat_json(system: str, user: str, *, temperature: float = 0.0) -> dict[str, Any]:
    """让模型返回 JSON 字符串，再由这里解析 —— 不信任模型的输出格式。"""
    resp = get_client().chat.completions.create(
        model=config.MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        response_format={"type": "json_object"},
        temperature=temperature,
    )
    text = resp.choices[0].message.content or "{}"
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # 模型偶尔会包一层 ```json ... ```，剥掉再试一次
        cleaned = text.strip().strip("`")
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].lstrip()
        return json.loads(cleaned)
