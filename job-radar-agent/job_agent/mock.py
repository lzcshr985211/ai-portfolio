# -*- coding: utf-8 -*-
"""离线演示数据：没配 API key 时用它跑通全流程。"""

MOCK_JD = {
    "company": "科大讯飞",
    "title": "AI Agent 应用研发工程师（J14187）",
    "location": "安徽省·合肥市",
    "education": "本科及以上，2027 届",
    "summary": "面向真实用户的 AI Agent 研发，覆盖会议助理、文档 Agent、求职 Agent、翻译 Agent、智能硬件 Agent 等方向。",
    "must": [
        {"text": "至少熟练掌握 Python / Java / Go / C++ / JS / TS 中的一种", "kind": "must", "weight": 4},
        {"text": "真正动手完成过大模型应用、AI Agent、智能助手或自动化工具", "kind": "must", "weight": 5},
        {"text": "理解 LLM 能力与局限，了解 Prompt / Context Engineering、Tool Calling、RAG、结构化输出", "kind": "must", "weight": 5},
        {"text": "能说清项目解决什么问题、为何这样设计、如何评测、经历过的失败与改进", "kind": "must", "weight": 4},
        {"text": "主动学习、问题拆解与协作能力", "kind": "must", "weight": 3},
    ],
    "nice": [
        {"text": "有可访问的 Agent Demo、GitHub 项目、技术博客或开源贡献", "kind": "nice", "weight": 5},
        {"text": "做过会议助手、个人知识库、语音助手、浏览器 Agent 或代码 Agent", "kind": "nice", "weight": 4},
        {"text": "有 MCP、复杂工作流、多智能体或 Agent Eval 实践", "kind": "nice", "weight": 4},
        {"text": "有语音识别、机器翻译、OCR、文档解析或多模态经验", "kind": "nice", "weight": 3},
    ],
    "keywords": ["Agent", "Tool Calling", "RAG", "MCP", "评测", "多模态", "语音识别", "结构化输出"],
}

MOCK_MATCH = {
    "overall": 62,
    "verdict": "可以试试",
    "dimensions": [
        {
            "name": "编程与工程基础",
            "score": 65,
            "evidence": ["Python（pandas、numpy、matplotlib、FastAPI、Streamlit）", "全国计算机二级（C 语言）"],
            "gap": "没有多人协作的工程化项目，GitHub 没有公开仓库",
        },
        {
            "name": "LLM 应用经验",
            "score": 72,
            "evidence": ["完成工程项目文档 RAG 问答助手", "了解 Function Calling"],
            "gap": "只做过 RAG，没有完整的 Agent（规划 / 工具调用 / 记忆）实践",
        },
        {
            "name": "Agent 核心能力理解",
            "score": 55,
            "evidence": ["Prompt 工程、RAG、Embedding 与向量检索"],
            "gap": "MCP、多 Agent 协作、评测体系、可观测还没有落地",
        },
        {
            "name": "项目表达与评测",
            "score": 48,
            "evidence": [],
            "gap": "没有可访问的 Demo 和量化评测结果",
        },
        {
            "name": "专业相关度",
            "score": 45,
            "evidence": ["环境工程 2027 届"],
            "gap": "非计算机专业，需要靠项目补",
        },
    ],
    "gaps": [
        "没有可访问的 Agent Demo / GitHub 项目",
        "Agent 评测（任务完成率、幻觉率）没有量化",
        "MCP / 多 Agent / 工作流编排无实践",
    ],
    "summary": "跨专业但方向对得上：有 RAG 和自动化脚本的动手经验，缺一个完整的 Agent 项目和可访问的 Demo。",
}

MOCK_TAILOR = {
    "bullets": [
        "工程项目文档 RAG 问答助手：实现文档解析 → 切分 → Embedding → Chroma 检索 → Prompt 拼装 → DeepSeek 调用的完整链路，支持多轮对话与 SSE 流式输出",
        "会议纪要 Agent：转写 → 结构化纪要 → 工具调用落库；Pydantic 校验模型输出，失败时带错误信息重试",
        "施工日报自动汇总脚本：pandas 合并多张日报与台账，计算偏差并输出异常清单",
    ],
    "intro": "2027 届环境工程本科，自学 Python 与大模型应用，做过 RAG 问答和会议纪要 Agent，方向是 AI Agent 应用研发。",
    "do_not_claim": ["不要说做过 MCP server", "不要说做过上线产品", "不要把课程项目说成实习项目"],
}
