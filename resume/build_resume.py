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
style_run(p2.add_run("求职意向：AI Agent 应用研发工程师（科大讯飞 2027 届校招）   ·   2027 届本科"), size=9.0, color="333333")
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

entry(doc, "会议纪要 Agent（个人项目）", "2026.12 – 2027.01")
sub(doc, "Python · FastAPI · Streamlit · SQLite · OpenAI 兼容 API · faster-whisper")
bullet(
    doc,
    "从会议转写做一条可执行闭环：本地语音转写 → LLM 结构化抽取（决议 / 待办 / 待确认问题）→ Pydantic 校验 → 待办落库 → 导出 .ics。",
)
bullet(
    doc,
    "不信任模型输出：字段类型、优先级枚举都由 Pydantic 校验，校验失败时把错误信息回传模型重试（最多 2 次）。",
)
bullet(
    doc,
    "追问环节实现 Tool Calling 循环：模型自己决定调用 search_meetings / list_open_actions / complete_action，查完再答；限制最大轮数防止死循环。",
)
bullet(
    doc,
    "建了 2 段会议、8 条人工标注待办的评测集，按待办召回率 / 精确率做回归评测。",
)

entry(doc, "求职雷达 Agent（个人项目）", "2026.12 – 2027.01")
sub(doc, "Python · Streamlit · Pydantic · SQLite · OpenAI 兼容 API")
bullet(
    doc,
    "输入 JD 与简历，输出带证据的匹配结论：JD 解析成 must / nice 两档要求并给权重 → 分维度打分 → 缺口清单 → 改写建议。",
)
bullet(
    doc,
    "匹配结论强制引用简历原文作为 evidence，找不到就留空；另输出 do_not_claim 列表，提醒面试时不能硬说会的内容。",
)
bullet(doc, "投递台账落 SQLite；用 3 条人工标注 JD 做 verdict 一致性评测。")

entry(doc, "工程项目文档 RAG 问答助手（个人项目）", "2026.10 – 2026.11")
sub(doc, "Python · FastAPI · Chroma · Streamlit · DeepSeek API")
bullet(
    doc,
    "文档解析（PDF / Word）→ 切分 → Embedding 入库 → Top-K 检索 → Prompt 拼装 → 调用 DeepSeek，支持多轮对话与 SSE 流式输出。",
)
bullet(
    doc,
    "提示限定「仅依据检索内容回答」并展示原文出处，检索无命中时拒答；用 30 余条问答样本做回归测试。",
)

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
    "编程：Python（pandas、numpy、matplotlib、FastAPI、Streamlit）、C 语言、基础 SQL。",
)
bullet(
    doc,
    "大模型：Prompt / Context Engineering、结构化输出、Tool Calling、RAG、Embedding 与向量检索（Chroma）、OpenAI 兼容 API、SSE 流式输出。",
)
bullet(doc, "工具：Git / GitHub、VS Code、Anaconda、SQLite。")

# ---- 证书与荣誉 ----
section(doc, "证书与荣誉")
bullet(doc, "全国计算机二级（C 语言程序设计）· CET-4（453 分）· 校级二等奖学金 ×2 · 校级三好学生 · 校级数学建模竞赛三等奖（2024.10，负责编程）")

doc.save(OUT)
print("saved:", OUT)

