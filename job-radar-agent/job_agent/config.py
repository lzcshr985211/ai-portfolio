# -*- coding: utf-8 -*-
"""集中配置：所有可调参数都从环境变量 / .env 读取。"""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# 空值或示例占位符都算「没配 key」，这样没填 key 时会自动走离线模式
_RAW_API_KEY = (
    os.getenv("LLM_API_KEY")
    or os.getenv("DEEPSEEK_API_KEY")
    or os.getenv("OPENAI_API_KEY", "")
)
_PLACEHOLDER_HINTS = ("替换", "your-", "your_", "sk-xxx", "<")


def _usable_key(value: str) -> str:
    value = value.strip()
    if not value or any(hint in value.lower() for hint in _PLACEHOLDER_HINTS):
        return ""
    return value


API_KEY = _usable_key(_RAW_API_KEY)
BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
MODEL = os.getenv("LLM_MODEL", "deepseek-chat")
MOCK = os.getenv("MOCK_LLM", "0") == "1" or not API_KEY

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "job_radar.db"
DATA_DIR.mkdir(exist_ok=True)

MAX_RETRIES = int(os.getenv("MAX_RETRIES", "2"))
