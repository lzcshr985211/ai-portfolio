# -*- coding: utf-8 -*-
"""Streamlit 界面：粘贴转写 → 生成纪要 → 待办确认 → 落库 → 导出 ics → 追问。"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from meeting_agent import agent, config, store, tools

ROOT = Path(__file__).parent
SAMPLE = (ROOT / "sample_data" / "sample_transcript.txt").read_text(encoding="utf-8")

st.set_page_config(page_title="会议纪要 Agent", page_icon="📝", layout="wide")
store.init_db()

st.title("会议纪要 Agent")
st.caption("会议转写 → 结构化纪要 → 待办落库 → 导出 .ics → 追问查库")
if config.MOCK:
    st.warning("当前离线演示模式（没配 API key 或 MOCK_LLM=1），结果是内置样例，不代表真实模型效果。")

tab_gen, tab_actions, tab_ask = st.tabs(["① 生成纪要", "② 待办清单", "③ 追问"])

with tab_gen:
    if "transcript" not in st.session_state:
        st.session_state.transcript = SAMPLE
    if st.button("载入示例会议记录"):
        st.session_state.transcript = SAMPLE
    text = st.text_area("会议转写文本", value=st.session_state.transcript, height=240)
    if st.button("生成纪要", type="primary"):
        with st.spinner("抽取中…"):
            try:
                result = agent.process(text, save=True)
                st.session_state["minutes"] = result["minutes"].model_dump()
                st.success(f"已保存，会议 ID：{result['meeting_id']}")
            except Exception as exc:  # 展示错误，不让页面崩
                st.error(f"生成失败：{exc}")

    m = st.session_state.get("minutes")
    if m:
        st.subheader(m["title"])
        st.write(m["summary"])
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**决定**")
            for d in m["decisions"]:
                line = f"- {d['text']}"
                if d.get("rationale"):
                    line += f"（{d['rationale']}）"
                st.write(line)
        with col_b:
            st.markdown("**待确认问题**")
            for q in m["open_questions"]:
                st.write(f"- {q}")
        st.markdown("**待办**")
        st.dataframe(
            pd.DataFrame(m["action_items"])[["owner", "task", "due", "priority"]],
            use_container_width=True,
        )

with tab_actions:
    items = store.list_open_actions()
    if not items:
        st.info("还没有待办。先去「生成纪要」。")
    else:
        df = pd.DataFrame(items)[["id", "owner", "task", "due", "priority", "status"]]
        st.dataframe(df, use_container_width=True)
        c1, c2, c3 = st.columns(3)
        with c1:
            aid = st.number_input("待办 ID", min_value=1, step=1)
            if st.button("标记完成"):
                ok = tools.complete_action(int(aid))
                st.success("已标记完成" if ok else "没找到这条待办")
        with c2:
            if st.button("导出 .ics"):
                path = tools.export_ics(items, ROOT / "data" / "actions.ics")
                st.success(f"已导出：{path}")
        with c3:
            path = ROOT / "data" / "actions.ics"
            if path.exists():
                st.download_button("下载 actions.ics", path.read_bytes(), file_name="actions.ics")

with tab_ask:
    q = st.text_input("问点什么", placeholder="比如：现在谁手里还有没完成的待办？")
    if st.button("问"):
        with st.spinner("查询中…"):
            st.session_state["answer"] = agent.ask(q)
    if st.session_state.get("answer"):
        st.write(st.session_state["answer"])
