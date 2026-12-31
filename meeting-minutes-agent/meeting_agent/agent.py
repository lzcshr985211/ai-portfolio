# -*- coding: utf-8 -*-
"""编排：转写文本 -> 抽取 -> 校验 -> 落库 -> 可追问（Tool Calling 循环）。"""
from __future__ import annotations

import json

from . import config, extract, store, tools

# 给模型看的工具清单（JSON Schema）
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_meetings",
            "description": "按关键词搜索历史会议纪要",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string", "description": "关键词"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_open_actions",
            "description": "列出还没完成的待办，可按负责人过滤",
            "parameters": {
                "type": "object",
                "properties": {"owner": {"type": "string", "description": "负责人，可不填"}},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "complete_action",
            "description": "把某条待办标记为已完成，需要 action_id",
            "parameters": {
                "type": "object",
                "properties": {"action_id": {"type": "integer"}},
                "required": ["action_id"],
            },
        },
    },
]


def process(transcript: str, date_hint: str = "", save: bool = True) -> dict:
    """主流程：一段会议记录 -> 结构化纪要（+ 落库）。"""
    minutes = extract.extract(transcript, date_hint)
    meeting_id, action_ids = None, []
    if save:
        store.init_db()
        res = tools.save_meeting_tool(minutes, transcript)
        meeting_id, action_ids = res["meeting_id"], res["action_ids"]
    return {"minutes": minutes, "meeting_id": meeting_id, "action_ids": action_ids}


def ask(question: str, max_rounds: int = 4) -> str:
    """Tool Calling：让模型自己决定要不要查库，查完再答。最多 max_rounds 轮防止死循环。"""
    store.init_db()
    if config.MOCK:
        return "离线模式没有调用模型。配好 DEEPSEEK_API_KEY 后，这里会由模型决定调用哪些工具来回答。"

    from openai import OpenAI

    client = OpenAI(api_key=config.API_KEY, base_url=config.BASE_URL)
    messages = [
        {
            "role": "system",
            "content": "你是会议纪要助手。优先用工具查数据，基于查询结果回答；查不到就说查不到，不要编。",
        },
        {"role": "user", "content": question},
    ]
    handlers = {
        "search_meetings": lambda **kw: tools.search_meetings(kw["query"]),
        "list_open_actions": lambda **kw: tools.list_open_actions(kw.get("owner")),
        "complete_action": lambda **kw: {"ok": tools.complete_action(kw["action_id"])},
    }

    for _ in range(max_rounds):
        resp = client.chat.completions.create(
            model=config.MODEL,
            messages=messages,
            tools=TOOL_SCHEMAS,
            temperature=0,
        )
        msg = resp.choices[0].message
        if not msg.tool_calls:
            return msg.content or ""

        messages.append(msg.model_dump())
        for tc in msg.tool_calls:
            name = tc.function.name
            try:
                args = json.loads(tc.function.arguments or "{}")
                out = handlers[name](**args)
                ok = True
            except Exception as exc:  # 工具失败也回给模型，让它自己决定怎么办
                args, out, ok = {}, {"error": str(exc)}, False
            store.log_tool(name, json.dumps(args, ensure_ascii=False), ok)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(out, ensure_ascii=False),
                }
            )

    return "工具调用轮数超过上限，已停止（防止死循环）。"
