import os
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / "config" / ".env")


class Settings(BaseSettings):
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    deepseek_model: str = "deepseek-chat"

    wechat_app_id: str = ""
    wechat_app_secret: str = ""

    unsplash_access_key: str = ""

    fernet_key: str = ""

    database_url: str = "sqlite+aiosqlite:///./data/app.db"

    preview_wxname: str = ""

    auto_publish_enabled: bool = False

    model_config = {"env_prefix": "", "env_file": str(BASE_DIR / "config" / ".env")}


settings = Settings()
