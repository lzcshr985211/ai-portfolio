# -*- coding: utf-8 -*-
"""集中配置：所有可调参数都从环境变量 / .env 读取。"""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# ---- 大模型（OpenAI 兼容接口，默认 DeepSeek）----
API_KEY = os.getenv("LLM_API_KEY") or os.getenv("DEEPSEEK_API_KEY") or os.getenv("OPENAI_API_KEY", "")
BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
MODEL = os.getenv("LLM_MODEL", "deepseek-chat")

# 没配 key 时走离线演示模式：用内置样例结果，方便本地 / CI 先跑通流程
MOCK = os.getenv("MOCK_LLM", "0") == "1" or not API_KEY

# ---- 路径 ----
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "meeting_agent.db"
DATA_DIR.mkdir(exist_ok=True)

# ---- 语音转写 ----
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")   # tiny / base / small / medium
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
WHISPER_COMPUTE = os.getenv("WHISPER_COMPUTE", "int8")

# ---- 抽取重试 ----
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "2"))
