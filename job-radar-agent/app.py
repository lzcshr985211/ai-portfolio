# -*- coding: utf-8 -*-
"""Streamlit 界面：JD 解析 → 匹配打分 → 改写建议 → 投递台账。"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from job_agent import config, jd_parser, matcher, store, tailor

ROOT = Path(__file__).parent
SAMPLE_JD = (ROOT / "sample_data" / "sample_jd.txt").read_text(encoding="utf-8")
SAMPLE_RESUME = (ROOT / "sample_data" / "sample_resume.txt").read_text(encoding="utf-8")

st.set_page_config(page_title="求职雷达 Agent", page_icon="🎯", layout="wide")
store.init_db()

st.title("求职雷达 Agent")
st.caption("JD 解析 → 匹配打分（带简历证据）→ 改写建议 → 投递台账")
if config.MOCK:
    st.warning("当前离线演示模式（没配 API key 或 MOCK_LLM=1），结果是内置样例。")

with st.sidebar:
    st.header("我的简历")
    resume = st.text_area("简历文本（每次匹配都复用）", value=SAMPLE_RESUME, height=360)

tab_match, tab_log = st.tabs(["① 岗位匹配", "② 投递台账"])

with tab_match:
    jd = st.text_area("岗位 JD", value=SAMPLE_JD, height=260)
    if st.button("开始匹配", type="primary"):
        with st.spinner("解析 JD、比对简历…"):
            try:
                parsed = jd_parser.parse_jd(jd)
                result = matcher.match(parsed, resume)
                tips = tailor.suggest(parsed, resume, result)
                st.session_state.update(parsed=parsed, result=result, tips=tips, jd_text=jd)
            except Exception as exc:
                st.error(f"匹配失败：{exc}")

    parsed = st.session_state.get("parsed")
    result = st.session_state.get("result")
    tips = st.session_state.get("tips")

    if result:
        c1, c2, c3 = st.columns(3)
        c1.metric("匹配分", result.overall)
        c2.metric("建议", result.verdict)
        c3.metric("岗位", parsed.title or "—")
        st.progress(result.overall / 100)
        st.write(result.summary)

        st.subheader("各维度")
        st.dataframe(
            pd.DataFrame(
                [{"维度": d.name, "得分": d.score, "缺口": d.gap} for d in result.dimensions]
            ),
            use_container_width=True,
        )
        with st.expander("证据（简历原文）"):
            for d in result.dimensions:
                st.markdown(f"**{d.name}**")
                for ev in d.evidence:
                    st.write(f"- {ev}")

        st.subheader("缺口")
        for gap in result.gaps:
            st.write(f"- {gap}")

        st.subheader("改写建议")
        for b in tips.bullets:
            st.write(f"- {b}")
        st.info(tips.intro)
        if tips.do_not_claim:
            st.warning("面试前别乱说：" + "；".join(tips.do_not_claim))

        if st.button("记入投递台账"):
            aid = store.add_application(
                parsed.company, parsed.title, result.overall, result.verdict,
                st.session_state.get("jd_text", ""),
            )
            st.success(f"已记入台账，编号 {aid}")

with tab_log:
    apps = store.list_applications()
    if not apps:
        st.info("还没有记录。先去「① 岗位匹配」匹配一个岗位。")
    else:
        st.dataframe(pd.DataFrame(apps), use_container_width=True)
