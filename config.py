"""配置管理：从 .env 文件和环境变量读取配置"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")


class QQConfig:
    APP_ID = os.getenv("QQ_BOT_APP_ID", "")
    APP_SECRET = os.getenv("QQ_BOT_APP_SECRET", "")


class LLMConfig:
    API_KEY = os.getenv("LLM_API_KEY", "")
    BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
    MODEL = os.getenv("LLM_MODEL", "deepseek-chat")
    MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2048"))
    TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))


class WeatherConfig:
    API_KEY = os.getenv("WEATHER_API_KEY", "")
    API_HOST = os.getenv("WEATHER_API_HOST", "devapi.qweather.com")


class AmapConfig:
    API_KEY = os.getenv("AMAP_API_KEY", "")
