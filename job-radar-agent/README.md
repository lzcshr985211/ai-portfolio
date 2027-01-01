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

> 下面的命令在 **PowerShell / cmd** 里执行，不是在 Python 的 `>>>` 交互模式里。
> 先进入 `job-radar-agent` 目录（按你的实际路径改）。

**Windows 一键启动**：双击上一级目录的 `start_job.bat`，然后打开 <http://127.0.0.1:8502>。

**手动启动**（需要 Python 3.9+）：

```powershell
# 从 ai-portfolio 仓库根目录进入
cd job-radar-agent

# 0) 确认当前 python 是 3.9+（版本太低请换一个或先建好 .venv）
python --version

# 1) 创建虚拟环境（只需一次）
python -m venv .venv

# 2) 安装依赖（只需一次）
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 3) 复制 .env.example 为 .env，填 DEEPSEEK_API_KEY（也可以先留空）
copy .env.example .env

# 4) 启动
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8502 --server.headless true
```

打开 http://127.0.0.1:8502 。没有 key 也能跑：`DEEPSEEK_API_KEY` 留空会自动进入离线演示模式；也可以设 `MOCK_LLM=1` 显式开启。

**启动报错速查**

- 终端出现 `>>>`：进到 Python 交互模式了，输入 `exit()` 回车退出，再重来。
- `'xxx' 不是内部或外部命令`：命令贴错终端或目录了；先 `cd` 到 `job-radar-agent`。
- `ModuleNotFoundError`：依赖没装，回到第 2 步。
- 页面出现 `Decompressor.decompress() got an unexpected keyword argument 'output_buffer_limit'`：本机 Brotli 版本太旧，重新执行第 2 步安装依赖（requirements 已带 `brotli>=1.2.0`）。
- 端口被占用：换一个端口，比如 `--server.port 8503`。

## 评测

`.\.venv\Scripts\python.exe -m job_agent.eval` 输出 `verdict_agreement`（模型 verdict 与人工标注一致的比例）。
2027-01-01 用 deepseek-chat 跑：50 条合成 JD，verdict_agreement 0.48，差一档以内 1.00
（错的全是差一档）；合成评测集，只当回归测试，明细在 `sample_data/eval_result.json`。

## 测试

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

6 个用例，不调模型、不联网：schema 校验、占位符 key 识别、mock 流程跑通、投递台账增查改。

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
