# 会议纪要 Agent（meeting-minutes-agent）

把一段会议录音 / 转写文本，跑成**能执行的纪要**：转写 → 结构化抽取 → 校验 → 待办落库 → 导出日历 → 追问（Tool Calling）→ 评测。

> 面向「会议助理 / 个人知识助理」类 Agent 场景的完整 MVP，重点不在于界面好看，而在于**哪些环节交给模型、哪些环节必须由确定性代码兜底**。

## 数据说明（先看这条）

- `sample_data/sample_transcript.txt` 里的会议是**虚构的**（日期 2027-01-05 也是编的），只用来演示和测试，
  **不是实习期间的真实会议**。实习时间是 2026.07–2026.09，本项目里没有任何一条数据来自那次实习。
- `sample_data/eval_cases.json` 的 50 段会议和待办标注是**合成数据**（大模型生成，`synthetic: true`），
  不是真人标注，也不是真实用户会议。

## 架构

```
音频/文本
   │
   ├─(可选) faster-whisper 本地转写 ──→ 转写文本 + 时间戳
   │
   ▼
LLM 结构化抽取（JSON）  ← Prompt 约束 + response_format=json_object
   ▼
Pydantic 校验 ←失败→ 把错误信息回传模型重试（最多 2 次）
   ▼
确定性执行：待办落库（SQLite）/ 标记完成 / 导出 .ics
   ▼
追问：Tool Calling 循环（模型自己决定查不查库、最多 4 轮防死循环）
   ▼
评测：合成标注待办 → 召回 / 精确
```

## 关键设计（面试可讲）

| 环节 | 做法 | 为什么 |
| --- | --- | --- |
| 抽取 | LLM + JSON Schema | 自然语言理解只有模型能做 |
| 校验 | Pydantic | 模型输出不可信，字段类型/枚举必须代码校验 |
| 重试 | 带错误信息二次请求 | 失败恢复：不是简单重试，而是把错因喂回去 |
| 执行 | 纯 Python 工具函数 | 写库、导出日历这类确定性操作不交给模型 |
| 追问 | Tool Calling + 最大轮数 | 模型决定调什么工具；限制轮数防止死循环 |
| 离线模式 | `MOCK_LLM=1` | 没 key 也能跑通流程 / CI |

## 快速开始

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 1. 复制 .env.example 为 .env，填入 DEEPSEEK_API_KEY
# 2. 跑界面
streamlit run app.py
# 3. 跑评测
python -m meeting_agent.eval
```

没有 key 时：`$env:MOCK_LLM="1"`，用内置样例跑通全流程。

## 语音转写（可选）

```python
from meeting_agent import transcribe
print(transcribe.transcribe("meeting.wav")["text"])
```

用的是 faster-whisper（本地、CPU 可跑），模型默认 `small`，可在 `.env` 里改。

## 目录结构

```
meeting-minutes-agent/
├── app.py                     # Streamlit 界面
├── meeting_agent/
│   ├── config.py              # 配置（环境变量）
│   ├── schema.py              # Pydantic 结构化输出模型
│   ├── llm.py                 # OpenAI 兼容客户端
│   ├── transcribe.py          # 本地语音转写
│   ├── extract.py             # 抽取 + 失败重试
│   ├── store.py               # SQLite 持久化
│   ├── tools.py               # 确定性工具函数
│   ├── agent.py               # 编排 + Tool Calling 循环
│   ├── eval.py                # 评测
│   └── mock.py                # 离线样例
├── sample_data/
│   ├── sample_transcript.txt  # 示例会议转写
│   └── eval_cases.json        # 评测集（人工标注待办）
└── data/                      # 运行时生成（sqlite / ics）
```

## 评测

`python -m meeting_agent.eval` 输出：

- `recall`：人工标注的待办被抽出来多少
- `precision`：抽出来的待办里有多少是对的
- `mock_mode`：是否离线模式（离线结果不代表真实模型）

> 2027-01-01 用 deepseek-chat 跑：50 段虚构会议、166 条合成标注待办，recall 0.928，precision 0.880（明细在 `sample_data/eval_result.json`）。合成评测集，只当回归测试。

## 测试

```powershell
python -m unittest discover -s tests -v
```

10 个用例，不调模型、不联网（LLM 用 mock 打桩）：schema 校验、校验失败后重试、重试耗尽报错、SQLite 落库 / 查询 / 标记完成、导出 ics、评测匹配规则。

## 已知局限

- 说话人分离没做（只保留转写文本里的「张工：」这类前缀）
- `due` 只做文本保留，没解析成日期，导出 `.ics` 时写在备注里
- 评测样本少，指标波动大
