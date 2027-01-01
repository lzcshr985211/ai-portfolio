# -*- coding: utf-8 -*-
"""生成一页中文简历：李志成 · 科大讯飞 AI Agent 应用研发工程师（2027 届校招）。"""
from docx import Document
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

OUT = r"C:\Users\lenovo\Documents\deepseek-harness\default-workspace\ai-portfolio\resume\李志成_AI_Agent应用研发工程师_科大讯飞.docx"
CN_FONT = "微软雅黑"
EN_FONT = "Calibri"


def style_run(run, size=9.0, bold=False, color=None):
    run.font.name = EN_FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), CN_FONT)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    return run


def para(doc, space_before=0, space_after=2, line=1.0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
    return p


def add_bottom_border(p, color="4F4F4F", size="8"):
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def section(doc, text):
    p = para(doc, space_before=6, space_after=2)
    style_run(p.add_run(text), size=10.8, bold=True, color="1F3864")
    add_bottom_border(p)
    p.paragraph_format.keep_with_next = True
    return p


def entry(doc, left, right=""):
    """条目行：左边加粗，右边日期靠右对齐。"""
    p = para(doc, space_before=3, space_after=1)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.95), WD_TAB_ALIGNMENT.RIGHT)
    style_run(p.add_run(left), size=9.6, bold=True)
    if right:
        style_run(p.add_run("\t" + right), size=8.8, color="595959")
    p.paragraph_format.keep_with_next = True
    return p


def sub(doc, text):
    p = para(doc, space_after=1)
    style_run(p.add_run(text), size=8.8, color="404040")
    p.paragraph_format.keep_with_next = True
    return p


def bullet(doc, text):
    p = para(doc, space_after=1.5, line=1.05)
    p.paragraph_format.left_indent = Cm(0.32)
    p.paragraph_format.first_line_indent = Cm(-0.32)
    style_run(p.add_run("• "), size=9.0, color="1F3864")
    style_run(p.add_run(text), size=9.0)
    return p


doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(1.25)
sec.bottom_margin = Cm(1.1)
sec.left_margin = Cm(1.55)
sec.right_margin = Cm(1.55)

# ---- 头部 ----
p = para(doc, space_after=1)
style_run(p.add_run("李志成"), size=19, bold=True)
p2 = para(doc, space_after=0)
style_run(p2.add_run("求职意向：AI Agent 应用研发工程师（科大讯飞 2027 届校招）   ·   2027 届本科   ·   可实习"), size=9.0, color="333333")
p3 = para(doc, space_after=0)
style_run(
    p3.add_run("183-2680-5968   ｜   2705794017@qq.com   ｜   github.com/lzcshr985211"),
    size=9.2,
    color="333333",
)

# ---- 教育背景 ----
section(doc, "教育背景")
entry(doc, "安徽建筑大学　·　环境与能源工程学院　·　环境工程（本科）", "2023.09 – 2027.06")
bullet(doc, "加权平均分 82.31，专业排名第 3；自学 Python、SQL 与大模型应用。")
bullet(
    doc,
    "计算机相关课程：C 语言程序设计 79、人工智能导论 83、概率论与数理统计 86、线性代数 91。",
)

# ---- 项目经历 ----
section(doc, "项目经历")

entry(doc, "会议纪要 Agent（个人项目）", "2027.01")
sub(doc, "Python · Streamlit · SQLite · DeepSeek API")
bullet(
    doc,
    "实习时每周要记例会纪要，就自己做了个小工具：把会议记录贴进去，自动拆出摘要、决定和待办。",
)
bullet(
    doc,
    "待办字段用 Pydantic 定死（负责人 / 任务 / 截止时间 / 优先级）。模型偶尔会漏字段或把优先级写错，遇到这种情况就把报错原文发回去让它重写，最多两次。",
)
bullet(
    doc,
    "待办存在 SQLite 里，能导出 .ics；另有一个追问窗口，模型自己决定要不要查库（查待办、搜历史纪要、标记完成）。",
)
bullet(
    doc,
    "拿 2 段自己写的例会记录、8 条手工标注的待办，对了一遍召回率和精确率。",
)

entry(doc, "求职雷达 Agent（个人项目）", "2027.01")
sub(doc, "Python · Streamlit · SQLite · DeepSeek API")
bullet(
    doc,
    "秋招投简历时做的：把岗位 JD 和简历放在一起看，这个岗位到底值不值得投。",
)
bullet(
    doc,
    "先把 JD 拆成硬性要求和加分项，再逐项对简历打分；每项分数都要引简历里的原话当依据，原文里找不到就写「没证据」。",
)
bullet(
    doc,
    "最后给出还缺什么、简历哪句可以怎么改，另附一份「面试先别提」的清单（JD 写了但简历没有证据的）。",
)
bullet(doc, "拿 3 条 JD 标了人工结论，对比它给的建议跟我判断得一致不一致。")

entry(doc, "工程项目文档 RAG 问答助手（个人项目）", "2026.10 – 2026.11")
sub(doc, "Python · Chroma · Streamlit · DeepSeek API")
bullet(
    doc,
    "把工程规范和技术文件切块放进向量库，提问时先检索再让模型回答，回答里带原文出处，检索不到就直接说不知道。",
)
bullet(doc, "用 30 多条问答样本调了切分粒度和 Top-K。")

# ---- 实习经历 ----
section(doc, "实习经历")
entry(doc, "中铁上海工程局市政环保公司　·　工程技术部", "2026.07 – 2026.09")
sub(doc, "襄丹水厂项目部（湖北襄阳 · 城市水源替代工程）")
bullet(doc, "负责施工日报与工程量台账的整理核对，用 Excel 汇总当日计划 / 实际工程量并计算偏差。")
bullet(doc, "参与图纸会审、技术交底与验收资料整理，参与质量、安全巡查并跟踪整改。")

# ---- 核心技能 ----
section(doc, "核心技能")
bullet(
    doc,
    "编程：Python（pandas、matplotlib、FastAPI、Streamlit）、C 语言、基础 SQL。",
)
bullet(
    doc,
    "大模型：RAG、Embedding 检索（Chroma）、结构化输出、Tool Calling、OpenAI 兼容接口、SSE 流式输出。",
)
bullet(doc, "工具：Git / GitHub、VS Code、Anaconda、SQLite。")

# ---- 证书与荣誉 ----
section(doc, "证书与荣誉")
bullet(doc, "全国计算机二级（C 语言程序设计）· CET-4（453 分）· 校级二等奖学金 ×2 · 校级三好学生 · 校级数学建模竞赛三等奖（2024.10，负责编程）")

try:
    doc.save(OUT)
    print("saved:", OUT)
except PermissionError:
    alt = OUT.replace(".docx", "_新版.docx")
    doc.save(alt)
    print("原文件被占用（可能在 Word 里开着），已另存为:", alt)

