# 求职雷达 Agent（job-radar-agent）

把一份 JD 和一份简历，跑成**有证据的匹配结论**：JD 结构化解析 → 匹配打分（每条分数都要有简历原文作证据）→ 缺口清单 → 改写建议 → 投递台账。

> 面向「求职 Agent」场景的完整 MVP。它解决的核心问题是：**让模型下结论，但必须给出证据，且不能替候选人编经历**。

## 数据说明

`sample_data/eval_cases.json` 的 50 条 JD 和期望结论都是**合成数据**（大模型生成，`synthetic: true`），
不是真实招聘信息，也不是 HR 的真实判断，只用来做回归测试。

## 架构

```
JD 文本 ──→ LLM 结构化解析 → ParsedJD（must / nice 两档 + 权重）
                                  │
简历文本 ─────────────────────────┤
                                  ▼
                        LLM 匹配打分 → MatchResult
                    （overall / verdict / 分维度 / evidence / gaps）
                                  ▼
                        改写建议 → TailorResult
                    （bullets 只能引用简历已有事实 + do_not_claim）
                                  ▼
                          投递台账（SQLite）
```

## 关键设计（面试可讲）

| 环节 | 做法 | 为什么 |
| --- | --- | --- |
| JD 解析 | 结构化 JSON + 权重 | 把「要求」变成可打分的条目，而不是整段文字 |
| 打分 | 分维度 + overall | 总分没法解释，维度分才能指出缺哪块 |
| 证据 | 强制引用简历原句，找不到留空 | 防止「彩虹屁」，可追溯到简历 |
| 改写 | prompt 里明确禁止编造 | 简历真实性是底线，`do_not_claim` 列出面试不能乱说的 |
| 结果校验 | Pydantic + 失败带错重试 | 模型输出不可信 |
| 离线模式 | `MOCK_LLM=1` | 没 key 也能跑通 UI 和评测 |

## 快速开始

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 复制 .env.example 为 .env，填 DEEPSEEK_API_KEY
streamlit run app.py

# 评测（50 条合成 JD，看 verdict 一致性）
python -m job_agent.eval
```

没有 key：`$env:MOCK_LLM="1"`。

## 评测

`python -m job_agent.eval` 输出 `verdict_agreement`（模型 verdict 与人工标注一致的比例）。
2027-01-01 用 deepseek-chat 跑：50 条合成 JD，verdict_agreement 0.48，差一档以内 1.00
（错的全是差一档）；合成评测集，只当回归测试，明细在 `sample_data/eval_result.json`。

## 测试

```powershell
python -m unittest discover -s tests -v
```

5 个用例，不调模型、不联网：schema 校验、mock 流程跑通、投递台账增查改。

## 目录结构

```
job-radar-agent/
├── app.py
├── job_agent/
│   ├── config.py       # 配置
│   ├── schema.py       # Pydantic 模型（ParsedJD / MatchResult / TailorResult）
│   ├── jd_parser.py    # JD → 结构化要求
│   ├── matcher.py      # 要求 × 简历 → 打分 + 证据 + 缺口
│   ├── tailor.py       # 改写建议（只基于已有事实）
│   ├── store.py        # 投递台账 SQLite
│   ├── eval.py         # 评测
│   ├── mock.py         # 离线样例
│   └── llm.py          # OpenAI 兼容客户端
└── sample_data/
    ├── sample_jd.txt
    ├── sample_resume.txt
    └── eval_cases.json
```

## 已知局限

- 只支持单份简历匹配，没有多版本简历管理
- 没有做 JD 自动抓取（只靠粘贴文本）
- 投递台账没有导出
- 评测只有 verdict 一致性，没有细到「缺口是否真的缺」
