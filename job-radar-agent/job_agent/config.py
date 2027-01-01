# -*- coding: utf-8 -*-
"""集中配置：所有可调参数都从环境变量 / .env 读取。"""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("LLM_API_KEY") or os.getenv("DEEPSEEK_API_KEY") or os.getenv("OPENAI_API_KEY", "")
BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
MODEL = os.getenv("LLM_MODEL", "deepseek-chat")
MOCK = os.getenv("MOCK_LLM", "0") == "1" or not API_KEY

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "job_radar.db"
DATA_DIR.mkdir(exist_ok=True)

MAX_RETRIES = int(os.getenv("MAX_RETRIES", "2"))
