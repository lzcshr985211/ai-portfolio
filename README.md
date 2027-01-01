# AI Agent 作品集（2027 届 · 李志成）

两个可直接运行、可演示的 AI Agent 项目，配套演示视频与讲解文档。

| 项目 | 一句话 | 对应岗位方向 |
| --- | --- | --- |
| [meeting-minutes-agent](<meeting-minutes-agent/README.md>) | 会议录音 → 结构化纪要 → 待办落库 → 追问 | 会议助理 / 语音 / Tool Calling |
| [job-radar-agent](<job-radar-agent/README.md>) | JD + 简历 → 证据化匹配打分 → 改写建议 → 投递台账 | 求职 Agent / 工作流编排 / 评测 |

## 技术栈总览

- Python 3.10+，Pydantic 结构化输出，OpenAI 兼容接口（DeepSeek）
- Streamlit 界面，SQLite 持久化
- 可选本地语音转写（faster-whisper）
- 评测脚本 + 离线 mock 模式（没有 key 也能跑通）

## 一键启动（给人看）

双击 `start_all.bat`，等 8 秒，浏览器会打开两个页面（8501 / 8502）。
完整的演示步骤、代码入口在哪看：[面试演示指南](<面试演示指南.md>)。

## 快速开始（开发者）

```powershell
cd meeting-minutes-agent
pip install -r requirements.txt
copy .env.example .env   # 填 DEEPSEEK_API_KEY
streamlit run app.py
```

```powershell
cd job-radar-agent
pip install -r requirements.txt
copy .env.example .env   # 填 DEEPSEEK_API_KEY
streamlit run app.py
```

## 演示视频

- [会议纪要 Agent 演示（MP4，32 秒）](<video/out/meeting_minutes_agent_demo.mp4>)
- [求职雷达 Agent 演示（MP4，30 秒）](<video/out/job_radar_agent_demo.mp4>)

> 视频和截图是 2027-01-01 用真模型（DeepSeek `deepseek-chat`）跑出来录的；没配 key 时会自动回到离线演示模式。

## 评测结果（2027-01-01，deepseek-chat）

评测集是**合成数据**（大模型生成，不是真人标注），只用做回归测试：

| 项目 | 指标 | 值 |
| --- | --- | --- |
| meeting-minutes-agent | recall / precision（50 段虚构会议、166 条待办标注） | 0.928 / 0.880 |
| job-radar-agent | verdict_agreement / 差一档以内（50 条合成 JD） | 0.48 / 1.00 |

明细、混淆矩阵、指标定义见 [评测说明](<成果展示/评测说明.md>)。

## 数据说明

- 两个项目的 `sample_data` 里所有会议、JD、待办标注都是**虚构 / 合成**的，不是真实用户数据；
- 会议纪要示例里的日期（如 2027-01-05）也是编的，**不是实习期间的真实时间**（实习是 2026.07–2026.09）。

## 文档

- [面试演示指南](<面试演示指南.md>)
- [项目思路与知识点拆解](<docs/项目思路与知识点拆解.md>)
- [演示视频脚本](<video/演示脚本.md>)
- [成果展示截图](<成果展示/README.md>)
- [简历（DOCX）](<resume/李志成_AI_Agent应用研发工程师_科大讯飞_新版.docx>) · [简历（PDF）](<resume/李志成_AI_Agent应用研发工程师_科大讯飞_新版.pdf>)

## 注意

- `.env` 不提交，`.gitignore` 已排除
- 配了 key 走真模型；没配 key 时自动走离线 mock 模式
- 先跑通，再录演示视频
